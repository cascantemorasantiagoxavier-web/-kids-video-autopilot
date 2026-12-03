"""Shared plumbing: paths, config, time, the persistent state store and the activity log.

Everything the system knows lives in data/*.json and is committed to the repository after every
step, so a crashed runner, a restarted server or a cancelled job never loses work: the next run
reads the state and resumes from the stage that did not finish.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import subprocess
import tempfile
from zoneinfo import ZoneInfo

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
PLANS = os.environ.get("AUTOPILOT_PLANS") or os.path.join(ROOT, "plans")
BUILD = os.environ.get("AUTOPILOT_BUILD") or os.path.join(ROOT, "build")
ASSETS = os.path.join(ROOT, "assets")
FONTS = os.path.join(ASSETS, "fonts")
SKILLS = os.path.join(ROOT, "skills", "youtube-agent-skill", "skills")

# Stages of one day's video, in order. A run only ever moves forward, or into FAILED.
STAGES = ["planned", "produced", "uploaded", "live"]


def load_json(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return default


def save_json(path, obj):
    """Atomic write: a killed process never leaves half a JSON file behind."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path), suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=1, ensure_ascii=False)
        f.write("\n")
    os.replace(tmp, path)


_CONFIG = None


def config():
    global _CONFIG
    if _CONFIG is None:
        _CONFIG = load_json(os.path.join(ROOT, "config.json"), {})
    return _CONFIG


def tz():
    return ZoneInfo(config()["schedule"]["timezone"])


def now():
    return dt.datetime.now(dt.timezone.utc)


def today_local():
    return now().astimezone(tz()).date().isoformat()


def local_time_on(date_iso: str, hhmm: str) -> dt.datetime:
    h, m = (int(x) for x in hhmm.split(":"))
    d = dt.date.fromisoformat(date_iso)
    return dt.datetime(d.year, d.month, d.day, h, m, tzinfo=tz())


def iso(t: dt.datetime) -> str:
    return t.astimezone(dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def parse_iso(s: str) -> dt.datetime:
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00"))


# --------------------------------------------------------------------------- state

STATE_PATH = os.path.join(DATA, "state.json")
HISTORY_PATH = os.path.join(DATA, "history.json")
ACTIVITY_PATH = os.path.join(DATA, "activity.json")
COSTS_PATH = os.path.join(DATA, "costs.json")


def state():
    s = load_json(STATE_PATH, {})
    s.setdefault("days", {})
    s.setdefault("system", {})
    return s


def save_state(s):
    s["updated"] = iso(now())
    save_json(STATE_PATH, s)


def day(s, date_iso):
    d = s["days"].setdefault(date_iso, {"date": date_iso, "status": "waiting_plan",
                                        "attempts": {}, "errors": [], "events": []})
    d.setdefault("attempts", {})
    d.setdefault("errors", [])
    d.setdefault("events", [])
    return d


def set_stage(s, d, status, **fields):
    d["status"] = status
    d.update(fields)
    d["events"].append({"at": iso(now()), "status": status})
    d["events"] = d["events"][-40:]
    save_state(s)


def record_error(s, d, stage, message, count=True):
    if count:
        d["attempts"][stage] = d["attempts"].get(stage, 0) + 1
    d["errors"].append({"at": iso(now()), "stage": stage, "message": str(message)[:800]})
    d["errors"] = d["errors"][-20:]
    limit = config()["limits"]["max_attempts_per_stage"]
    if d["attempts"][stage] >= limit:
        d["status"] = "failed"
        d["failed_stage"] = stage
    save_state(s)
    log("error", f"{d['date']}: {stage} failed (attempt {d['attempts'][stage]}/{limit}): {message}")


def can_retry(d, stage):
    return d.get("status") != "failed" and d["attempts"].get(stage, 0) < config()["limits"]["max_attempts_per_stage"]


# --------------------------------------------------------------------------- activity log

def log(level, message, **extra):
    """Append to data/activity.json (the dashboard's notification feed) and print it."""
    print(f"[{level}] {message}", flush=True)
    items = load_json(ACTIVITY_PATH, [])
    items.append({"at": iso(now()), "level": level, "message": message, **extra})
    save_json(ACTIVITY_PATH, items[-300:])


# --------------------------------------------------------------------------- costs and quota

QUOTA = {"videos.insert": 1600, "thumbnails.set": 50, "captions.insert": 400, "list": 1,
         "analytics": 0}


def spend(kind, amount=1, date_iso=None):
    """Track YouTube quota units and TTS characters per day so a loop can never burn a budget."""
    c = load_json(COSTS_PATH, {})
    k = date_iso or now().date().isoformat()  # YouTube quota resets at midnight Pacific; UTC is close enough for a guard
    row = c.setdefault(k, {"youtube_units": 0, "tts_chars": 0, "render_seconds": 0})
    if kind in QUOTA:
        row["youtube_units"] += QUOTA[kind] * amount
    elif kind in row:
        row[kind] += amount
    for old in sorted(c)[:-60]:
        c.pop(old)
    save_json(COSTS_PATH, c)
    return row


def spent_today():
    return load_json(COSTS_PATH, {}).get(now().date().isoformat(),
                                         {"youtube_units": 0, "tts_chars": 0, "render_seconds": 0})


def check_budget(kind, amount):
    lim = config()["limits"]
    row = spent_today()
    if kind == "youtube_units" and row["youtube_units"] + amount > lim["youtube_daily_quota"]:
        raise RuntimeError(f"YouTube quota guard: {row['youtube_units']}+{amount} would pass "
                           f"{lim['youtube_daily_quota']} units today")
    if kind == "tts_chars" and row["tts_chars"] + amount > lim["max_tts_chars_per_day"]:
        raise RuntimeError(f"TTS guard: {row['tts_chars']}+{amount} characters would pass the daily cap")


# --------------------------------------------------------------------------- git persistence

def commit(message):
    """Commit data/ (and nothing else) and push, rebasing on top of anything pushed meanwhile.

    Only runs inside GitHub Actions; locally it is a no-op so tests never push.
    """
    if os.environ.get("GITHUB_ACTIONS") != "true":
        return
    def git(*a, check=True):
        return subprocess.run(["git", "-C", ROOT, *a], check=check, capture_output=True, text=True)
    git("add", "data")
    if git("diff", "--cached", "--quiet", check=False).returncode == 0:
        return
    git("commit", "-m", message)
    for _ in range(4):
        if git("push", check=False).returncode == 0:
            return
        r = git("pull", "--rebase", "-X", "theirs", check=False)
        if r.returncode != 0:
            git("rebase", "--abort", check=False)
    raise RuntimeError("could not push data/ after 4 attempts")


# --------------------------------------------------------------------------- live progress

LIVE_PATH = os.path.join(DATA, "live.json")
_LAST_LIVE = {"stage": None, "t": 0.0}


def progress(date_iso, stage, pct=None, detail=""):
    """What is happening right now, for the dashboard. Committed when the stage changes and at
    most once a minute otherwise, so the control room stays live without flooding the history."""
    import time as _t
    save_json(LIVE_PATH, {"date": date_iso, "stage": stage, "pct": pct, "detail": detail, "at": iso(now())})
    if stage != _LAST_LIVE["stage"] or _t.time() - _LAST_LIVE["t"] > 60:
        _LAST_LIVE.update(stage=stage, t=_t.time())
        try:
            commit(f"live: {date_iso} {stage} {'' if pct is None else f'{pct:.0f}%'}")
        except Exception as e:  # progress is cosmetic; never let it break production
            print(f"[warning] live progress not pushed: {e}")
