"""The daily state machine. `tick()` runs on every push of a plan and every hour, looks at each
recent day and moves it forward by as many stages as it can:

    waiting_plan -> planned -> produced -> uploaded -> live
                 \\-> plan_rejected (brain pushes a fix -> re-validated)
    any stage    -> failed after N attempts (retry with `python -m engine retry DATE`)
    uploaded     -> locked_private when YouTube keeps an API upload private (project not audited)

Finished files are stored as GitHub Release assets (tag day-YYYY-MM-DD), so the upload step can
run on a different machine, hours later, after a crash or a restart, without re-rendering.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import os
import shutil
import subprocess

from . import notify, plan as P, youtube as Y
from .core import (BUILD, DATA, HISTORY_PATH, PLANS, can_retry, commit, config, day, iso, load_json,
                   local_time_on, log, now, parse_iso, progress, record_error, save_json, save_state,
                   set_stage, spend, state, today_local)

FINAL = {"live", "failed", "skipped"}
CHANNEL_CACHE = os.path.join(DATA, "channel.json")


def _plan_hash(date_iso):
    h = hashlib.sha1()
    d = P.plan_dir(date_iso)
    for root, _, files in sorted(os.walk(d)):
        for f in sorted(files):
            h.update(f.encode())
            h.update(open(os.path.join(root, f), "rb").read())
    return h.hexdigest()[:12]


def _in_actions():
    return os.environ.get("GITHUB_ACTIONS") == "true"


def _gh(*args, check=True):
    return subprocess.run(["gh", *args], capture_output=True, text=True, check=check)


def store_release(date_iso, files, notes):
    """Keep the finished files: GitHub Release assets in Actions, build/ folder locally."""
    if not _in_actions():
        return None
    tag = f"day-{date_iso}"
    paths = [p for p in files.values() if p and os.path.exists(p)]
    if _gh("release", "view", tag, check=False).returncode != 0:
        _gh("release", "create", tag, *paths, "--title", f"Video {date_iso}", "--notes", notes, "--prerelease")
    else:
        _gh("release", "upload", tag, *paths, "--clobber")
    return tag


def fetch_release(date_iso, names):
    out = os.path.join(BUILD, date_iso)
    os.makedirs(out, exist_ok=True)
    missing = [n for n in names if not os.path.exists(os.path.join(out, n))]
    if missing and _in_actions():
        args = ["release", "download", f"day-{date_iso}", "-D", out, "--clobber"]
        for n in missing:
            args += ["-p", n]
        _gh(*args, check=False)
    return {n: os.path.join(out, n) for n in names if os.path.exists(os.path.join(out, n))}


def full_description(plan, chapters):
    parts = [plan["description"].strip()]
    if chapters:
        parts.append("\n".join(chapters))
    srcs = (plan.get("research") or {}).get("sources") or []
    if srcs:
        parts.append("Fact sources:\n" + "\n".join(f"- {s.get('title', '').strip()}: {s['url']}" for s in srcs[:6]))
    parts.append("Made with original artwork, original music and an AI narrator voice.")
    return "\n\n".join(parts)


def _channel_cached():
    return load_json(CHANNEL_CACHE, {})


# ------------------------------------------------------------------ stages

def stage_plan(s, d, date_iso):
    h = _plan_hash(date_iso)
    if d.get("plan_hash") == h and d["status"] in ("plan_rejected",):
        return False
    rep = P.validate(date_iso)
    d["plan_hash"] = h
    d["plan_qa"] = {k: rep.get(k) for k in ("ok", "errors", "warnings", "estimated_seconds", "words")}
    plan = P.load(date_iso) or {}
    d["topic"], d["title"], d["format"] = plan.get("topic"), plan.get("title"), plan.get("format")
    if rep["ok"]:
        d["attempts"].pop("plan", None)
        set_stage(s, d, "planned")
        log("info", f"{date_iso}: plan approved by QA - \"{plan.get('title')}\" (~{rep['estimated_seconds']}s)")
        return True
    set_stage(s, d, "plan_rejected")
    log("error", f"{date_iso}: plan rejected by QA: " + " | ".join(rep["errors"][:6]))
    return False


def stage_produce(s, d, date_iso):
    from . import render, tts
    if not can_retry(d, "produce"):
        return False
    plan = P.load(date_iso)
    cc = _channel_cached()
    if cc.get("title") and not config()["channel"].get("name"):
        config()["channel"]["name"] = cc["title"]
    # counted up front, so a runner that dies mid-render (out of memory, cancelled) also uses an attempt
    d["attempts"]["produce"] = d["attempts"].get("produce", 0) + 1
    set_stage(s, d, "producing")
    commit(f"{date_iso}: producing")
    try:
        res = render.produce(plan, date_iso, tts.synth)
    except Exception as e:
        record_error(s, d, "produce", f"{type(e).__name__}: {e}", count=False)
        if d["status"] != "failed":
            d["status"] = "planned"
            save_state(s)
        return False
    spend("render_seconds", res.get("render_seconds", 0))
    if not res["qa"]["ok"]:
        record_error(s, d, "produce", "final QA: " + "; ".join(res["qa"]["errors"]), count=False)
        if d["status"] != "failed":
            d["status"] = "planned"
            save_state(s)
        return False
    tag = store_release(date_iso, res["files"], f"{plan['title']}\n\n{plan['topic']}")
    d.update(release=tag, duration=round(res["qa"]["video"]["duration"], 1), chapters=res["chapters"],
             loudness=res["qa"].get("loudness_lufs"), render_seconds=res.get("render_seconds"),
             has_short="short" in res["files"], short_duration=res.get("short_duration"),
             produced_at=iso(now()))
    hist = [h for h in load_json(HISTORY_PATH, []) if h.get("date") != date_iso]
    hist.append(P.history_entry(date_iso, plan))
    save_json(HISTORY_PATH, sorted(hist, key=lambda h: h["date"]))
    set_stage(s, d, "produced")
    log("info", f"{date_iso}: video produced ({d['duration']:.0f}s, {d['loudness']} LUFS"
                f"{', plus a Short' if d['has_short'] else ''})")
    return True


def _publish_time(date_iso, hhmm):
    t = local_time_on(date_iso, hhmm)
    if t < now() + dt.timedelta(minutes=config()["schedule"]["min_lead_minutes"]):
        return None  # time already passed (catch-up after an outage): publish right away
    return t


def stage_upload(s, d, date_iso):
    if not Y.connected():
        if not d.get("waiting_youtube"):
            d["waiting_youtube"] = True
            save_state(s)
            log("warning", f"{date_iso}: video is ready but YouTube is not connected yet (add the YT_* secrets)")
            notify.push("Video ready - YouTube not connected", f"{d.get('title')} is rendered and waiting.", "warning")
        return False
    if not can_retry(d, "upload"):
        return False
    plan = P.load(date_iso)
    first = config()["publishing"].get("upload_from_date")
    if first and date_iso < first:
        # an older channel's video (e.g. Zoomy Facts before the switch to Baby Leo): kept in Releases, never uploaded here
        if not d.get("held_old_channel"):
            d["held_old_channel"] = True
            save_state(s)
            log("info", f"{date_iso}: not uploading - made before {first} for the previous channel format")
        return
    if plan.get("hold_for_review") and not plan.get("approved"):
        # the owner reviews these first: upload only after "approved": true is set in the plan
        if not d.get("waiting_review"):
            d["waiting_review"] = True
            save_state(s)
            log("info", f"{date_iso}: produced and waiting for the owner's approval before upload")
        return
    files = fetch_release(date_iso, ["video.mp4", "thumb.jpg", "captions.srt", "short.mp4"])
    if "video.mp4" not in files:
        record_error(s, d, "upload", "finished video file not found in the release - it will be re-rendered")
        d["status"] = "planned" if d["status"] != "failed" else "failed"
        save_state(s)
        return False
    try:
        ch = Y.channel()
        save_json(CHANNEL_CACHE, {**ch, "fetched_at": iso(now())})
        vid = Y.find_recent_upload(plan["title"], ch["uploads"])
        publish_at = _publish_time(date_iso, config()["schedule"]["publish_time"])
        if vid:
            log("warning", f"{date_iso}: found this video already on the channel ({vid}); not uploading it twice")
        else:
            log("info", f"{date_iso}: uploading \"{plan['title']}\"")
            progress(date_iso, "upload", 0, "uploading to YouTube")
            vid = Y.upload(files["video.mp4"], plan["title"], full_description(plan, d.get("chapters")),
                           (plan.get("tags") or []) + config()["channel"]["default_tags"], publish_at,
                           log=lambda m: progress(date_iso, "upload", float(m.split()[-1].rstrip("%")), m.strip())
                           if m.strip().endswith("%") else print(m))
        st = Y.video_status(vid)
        if not st:
            raise RuntimeError(f"YouTube returned id {vid} but the video cannot be read back")
        if st["upload"] in ("failed", "rejected", "deleted"):
            raise RuntimeError(f"YouTube {st['upload']} the upload: {st.get('failure') or st.get('rejection')}")
    except Y.NotConnected as e:
        log("warning", str(e))
        return False
    except Exception as e:
        msg = Y.error_reason(e) if hasattr(e, "content") else f"{type(e).__name__}: {e}"
        record_error(s, d, "upload", msg)
        notify.push("Upload problem", f"{date_iso}: {msg[:200]}", "warning")
        return False
    url = f"https://www.youtube.com/watch?v={vid}"
    d.update(video_id=vid, url=url, publish_at=iso(publish_at) if publish_at else None, uploaded_at=iso(now()),
             youtube_status=st)
    d.pop("waiting_youtube", None)
    for what, fn in (("thumbnail", lambda: Y.set_thumbnail(vid, files["thumb.jpg"])),
                     ("captions", lambda: Y.upload_captions(vid, files["captions.srt"]) if config()["publishing"]["upload_captions"] else None)):
        try:
            fn()
            d[f"{what}_ok"] = True
        except Exception as e:
            d[f"{what}_ok"] = False
            log("warning", f"{date_iso}: {what} not set - {Y.error_reason(e) if hasattr(e, 'content') else e}"
                + (" (custom thumbnails need a phone-verified channel)" if what == "thumbnail" else ""))
    hist = load_json(HISTORY_PATH, [])
    for h in hist:
        if h["date"] == date_iso:
            h.update(video_id=vid, url=url)
    save_json(HISTORY_PATH, hist)
    set_stage(s, d, "uploaded")
    progress(date_iso, "scheduled" if publish_at else "publishing", None, d["url"])
    when = f"scheduled for {local_time_on(date_iso, config()['schedule']['publish_time']).strftime('%H:%M')} (Costa Rica)" \
        if publish_at else "publishing now"
    notify.push("Video uploaded to YouTube", f"{plan['title']} - {when}", "tada", url)
    if d.get("has_short") and "short.mp4" in files and plan.get("short"):
        upload_short(s, d, date_iso, plan, files["short.mp4"], ch)
    return True


def upload_short(s, d, date_iso, plan, path, ch):
    sh = plan["short"]
    try:
        vid = Y.find_recent_upload(sh["title"], ch["uploads"])
        if not vid:
            t = _publish_time(date_iso, config()["shorts"]["publish_time"])
            desc = (sh.get("description") or "") + f"\n\nFull video: {d.get('url')}"
            vid = Y.upload(path, sh["title"], desc, (plan.get("tags") or [])[:8] + ["shorts"], t)
            d["short_publish_at"] = iso(t) if t else None
        if not Y.video_status(vid):
            raise RuntimeError("Short id cannot be read back")
        d.update(short_id=vid, short_url=f"https://www.youtube.com/shorts/{vid}", short_status="uploaded")
        save_state(s)
        log("info", f"{date_iso}: Short uploaded ({vid})")
    except Exception as e:
        d["short_status"] = "error"
        d["short_error"] = Y.error_reason(e) if hasattr(e, "content") else str(e)
        save_state(s)
        log("warning", f"{date_iso}: Short upload failed: {d['short_error']}")


def stage_verify(s, d, date_iso):
    if not Y.connected():
        return False
    due = parse_iso(d["publish_at"]) if d.get("publish_at") else parse_iso(d["uploaded_at"])
    if now() < due:
        return False
    try:
        st = Y.video_status(d["video_id"])
    except Exception as e:
        log("warning", f"{date_iso}: could not check the video: {e}")
        return False
    if st is None:
        record_error(s, d, "verify", "the uploaded video no longer exists on YouTube")
        return False
    d["youtube_status"] = st
    if st["privacy"] == "public":
        set_stage(s, d, "live", live_confirmed_at=iso(now()))
        progress(date_iso, "live", 100, d.get("url") or "")
        notify.push("Video is LIVE", d.get("title") or date_iso, "white_check_mark", d.get("url"))
        log("info", f"{date_iso}: confirmed public on YouTube - {d.get('url')}")
        return True
    grace = dt.timedelta(minutes=config()["publishing"]["confirm_public_grace_minutes"])
    if st["privacy"] == "private" and now() > due + grace and d["status"] != "locked_private":
        set_stage(s, d, "locked_private")
        msg = ("YouTube kept the video private. Videos uploaded through the API stay private until your "
               "Google Cloud project passes YouTube's API audit (see README). You can make it public by hand in Studio.")
        log("error", f"{date_iso}: {msg}")
        notify.push("Video stuck as private", msg[:240], "warning", d.get("url"), "high")
    return False


def verify_short(s, d):
    if d.get("short_status") != "uploaded" or not Y.connected():
        return
    due = parse_iso(d["short_publish_at"]) if d.get("short_publish_at") else None
    if due and now() < due:
        return
    try:
        st = Y.video_status(d["short_id"])
    except Exception:
        return
    if st and st["privacy"] == "public":
        d["short_status"] = "live"
        save_state(s)
        log("info", f"{d['date']}: Short confirmed public")


# ------------------------------------------------------------------ tick

def candidate_dates(s):
    """New plans from the last 2 days (and tomorrow, if the brain works ahead), plus any unfinished
    day from the last 14 days - a video that rendered while YouTube was disconnected is not lost."""
    today = dt.date.fromisoformat(today_local())
    ahead = int(config()["schedule"].get("lookahead_days", 1))  # how many future days of plans to produce early
    window = {(today + dt.timedelta(days=k)).isoformat() for k in range(-2, 1 + max(1, ahead))}
    backlog = {(today - dt.timedelta(days=k)).isoformat() for k in range(0, 15)}
    on_disk = {n for n in os.listdir(PLANS) if os.path.isdir(os.path.join(PLANS, n))} if os.path.isdir(PLANS) else set()
    dates = {x for x in on_disk if x in window}
    dates |= {k for k, v in s["days"].items() if k in backlog and v.get("status") not in FINAL
              and (k in window or v.get("status") in ("planned", "producing", "produced", "uploaded", "locked_private"))}
    return sorted(dates)


def _uploaded_backlog_today(s):
    today = today_local()
    for k, v in s["days"].items():
        if k < today and v.get("uploaded_at") and \
                parse_iso(v["uploaded_at"]).astimezone(config_tz()).date().isoformat() == today:
            return True
    return False


def config_tz():
    from .core import tz
    return tz()


def tick():
    s = state()
    s["system"]["last_tick"] = iso(now())
    s["system"]["youtube_connected"] = Y.connected()
    save_state(s)
    for date_iso in candidate_dates(s):
        d = day(s, date_iso)
        st = d["status"]
        if st in ("waiting_plan", "plan_rejected") and P.load(date_iso) is not None:
            stage_plan(s, d, date_iso)
            commit(f"{date_iso}: plan {d['status']}")
        if d["status"] in ("planned", "producing"):
            stage_produce(s, d, date_iso)
            commit(f"{date_iso}: {d['status']}")
        if d["status"] == "produced" and (date_iso >= today_local() or not _uploaded_backlog_today(s)):
            # older ready videos drain one per day, so a reconnect never dumps a week of uploads at once
            stage_upload(s, d, date_iso)
            commit(f"{date_iso}: {d['status']}")
        if d["status"] in ("uploaded", "locked_private"):
            stage_verify(s, d, date_iso)
        verify_short(s, d)
        commit(f"{date_iso}: {d['status']}")
    deadline_check(s)
    commit("tick")


def deadline_check(s):
    today = today_local()
    cfg = config()["schedule"]
    if today < cfg.get("start_date", today):
        return
    if now() < local_time_on(today, cfg["plan_deadline"]):
        return
    d = s["days"].get(today)
    if d and d.get("status") not in ("waiting_plan",):
        return
    if P.load(today) is not None:
        return
    d = day(s, today)
    if not d.get("deadline_alerted"):
        d["deadline_alerted"] = True
        save_state(s)
        log("error", f"{today}: no plan by {cfg['plan_deadline']} - the morning research task did not deliver")
        notify.push("No video plan today", "Claude's morning task has not pushed today's plan yet.", "warning",
                    priority="high")


def retry(date_iso):
    s = state()
    d = day(s, date_iso)
    stage = d.get("failed_stage") or ""
    d["attempts"] = {}
    back = {"produce": "planned", "upload": "produced", "verify": "uploaded", "plan": "waiting_plan"}
    d["status"] = back.get(stage, "waiting_plan" if not d.get("video_id") else "uploaded")
    d.pop("failed_stage", None)
    d.pop("plan_hash", None)
    save_state(s)
    log("info", f"{date_iso}: reset to '{d['status']}' for another try")


# ------------------------------------------------------------------ stats

def stats():
    if not Y.connected():
        log("info", "stats: YouTube not connected yet")
        return
    path = os.path.join(DATA, "stats.json")
    st = load_json(path, {"channel": {}, "videos": {}})
    ch = Y.channel()
    save_json(CHANNEL_CACHE, {**ch, "fetched_at": iso(now())})
    series = st["channel"].get("series", [])
    series.append({"at": iso(now()), "subscribers": ch["subscribers"], "views": ch["views"], "videos": ch["videos"]})
    st["channel"] = {**{k: ch[k] for k in ("id", "title", "subscribers", "views", "videos")}, "series": series[-500:]}
    s = state()
    ids, meta = [], {}
    for date_iso, d in s["days"].items():
        for key, kind in (("video_id", "video"), ("short_id", "short")):
            if d.get(key):
                ids.append(d[key])
                meta[d[key]] = {"date": date_iso, "kind": kind, "title": d.get("title")}
    if ids:
        vs = Y.video_stats(ids)
        try:
            an = Y.analytics(ids, min(m["date"] for m in meta.values()))
        except Exception as e:
            an = {}
            log("warning", f"stats: YouTube Analytics unavailable ({Y.error_reason(e) if hasattr(e, 'content') else e})")
        for vid, v in vs.items():
            row = st["videos"].setdefault(vid, {"series": []})
            row.update(meta.get(vid, {}), **v)
            if vid in an:
                row["analytics"] = an[vid]
            row["series"] = (row["series"] + [{"at": iso(now()), "views": v["views"], "likes": v["likes"],
                                               "comments": v["comments"]}])[-200:]
    st["updated"] = iso(now())
    save_json(path, st)
    log("info", f"stats: channel has {ch['subscribers']} subscribers, {ch['views']} views; {len(ids)} videos tracked")
