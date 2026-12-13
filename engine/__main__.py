"""Command line.

  python -m engine validate DATE        QA gate for plans/DATE/plan.json (exit 1 if it fails)
  python -m engine preview DATE         key frames + thumbnail as images, no voice needed
  python -m engine tick                 advance every recent day by as many stages as possible
  python -m engine stats                refresh data/stats.json from YouTube
  python -m engine doctor [--notify]    check every integration for real
  python -m engine retry DATE           give a failed day a fresh set of attempts
  python -m engine rerender DATE...     render ready (not yet uploaded) days again
  python -m engine status               print the state of recent days
python -m engine mix-audio DATE OUT   the day's soundtrack as a WAV (no picture), for listening
python -m engine voice-cache DATE...  synthesise all lines of those days and keep the voice cache (release dev-voices)
  python -m engine legacy               list channel videos the autopilot did not make (read-only)
  python -m engine delete-videos IDS    permanently delete listed legacy videos (ids from `legacy` only)
  python -m engine test-render          render the test fixture offline (tone instead of voice)
"""
from __future__ import annotations

import json
import os
import sys

from .core import BUILD, commit, config, state


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    cmd, args = argv[0], argv[1:]

    if cmd == "validate":
        from .plan import validate
        rep = validate(args[0])
        if "--json" in args:
            print(json.dumps(rep, indent=1))
        else:
            print(f"\n{'PASS' if rep['ok'] else 'FAIL'}  {args[0]}  (~{rep.get('estimated_seconds', '?')}s, {rep.get('words', '?')} words)")
            for e in rep["errors"]:
                print("  x", e)
            for w in rep["warnings"]:
                print("  !", w)
            for h in rep.get("hooks", [])[:5]:
                print(f"  hook {h['verdict']:3d} {h['band']:<8} {h['formula']:<22} {h['hook'][:70]}")
            if rep.get("title"):
                t = rep["title"]
                print(f"  title {t['score']}/100  " + "; ".join(m for _, m in t["issues"]))
        return 0 if rep["ok"] else 1

    if cmd == "preview":
        from . import render, tts
        from .plan import load
        date = args[0]
        plan = load(date)
        out = os.path.join(BUILD, "preview", date)
        os.makedirs(out, exist_ok=True)
        from . import core
        core.ACTIVITY_PATH = os.path.join(out, "activity.json")
        core.LIVE_PATH = os.path.join(out, "live.json")
        tl = render.build(plan, date, tts.silent_synth)
        render.contact_sheet(tl, plan, os.path.join(out, "frames.jpg"), n=min(16, max(8, len(tl.scenes) * 2)))
        render.thumbnail(plan, date, os.path.join(out, "thumb.jpg"))
        if plan.get("short"):
            st = render.build(plan, date, tts.silent_synth, vertical=True)
            render.contact_sheet(st, plan, os.path.join(out, "short.jpg"), n=4)
        print(f"preview written to {out} (frames.jpg, thumb.jpg{', short.jpg' if plan.get('short') else ''})")
        return 0

    if cmd == "tick":
        from .pipeline import tick
        tick()
        return 0

    if cmd == "stats":
        from .pipeline import stats
        stats()
        commit("stats")
        return 0

    if cmd == "doctor":
        from .doctor import run
        ok = run(send_test_notification="--notify" in args)
        commit("doctor")
        return 0 if ok else 1

    if cmd == "retry":
        from .pipeline import retry
        retry(args[0])
        commit(f"{args[0]}: retry")
        return 0

    if cmd == "rerender":
        # render a produced-but-not-uploaded day again (e.g. after changing music or voice settings)
        from .core import save_state
        from .pipeline import tick
        s = state()
        for date in args:  # one or more days: rerender 2026-12-13 2026-12-14
            d = s["days"].get(date)
            if not d or d.get("video_id"):
                print(f"{date}: only a day that is produced and not yet uploaded can be re-rendered")
                return 1
            d.update(status="planned", attempts={})
        save_state(s)
        tick()
        return 0

    if cmd == "legacy":
        # list videos on the channel that the autopilot did NOT make (the old GTA uploads), read-only
        from . import youtube as Y
        from .core import DATA, iso, now, save_json
        s = state()
        ours = {d.get(k) for d in s["days"].values() for k in ("video_id", "short_id") if d.get(k)}
        ch = Y.channel()
        old = [v for v in Y.list_uploads(ch["uploads"]) if v["id"] not in ours]
        save_json(os.path.join(DATA, "legacy.json"), {"at": iso(now()), "channel": ch["title"], "videos": old})
        for v in old:
            print(f"{v['id']}  {(v['published'] or '')[:10]}  {v['title']}")
        print(f"{len(old)} videos not made by the autopilot (saved to data/legacy.json)")
        commit("legacy video list")
        return 0

    if cmd == "delete-videos":
        # permanently delete ONLY ids listed in data/legacy.json - never an autopilot video
        from . import youtube as Y
        from .core import DATA, load_json, log
        allowed = {v["id"] for v in load_json(os.path.join(DATA, "legacy.json"), {}).get("videos", [])}
        ids = [x.strip() for x in " ".join(args).replace(",", " ").split() if x.strip()]
        bad = [x for x in ids if x not in allowed]
        if bad or not ids:
            print("refused: every id must come from data/legacy.json (run `legacy` first): " + ", ".join(bad))
            return 1
        for vid in ids:
            Y.delete_video(vid)
            log("warning", f"deleted old video {vid} from the channel (owner's request)")
        commit(f"deleted {len(ids)} old videos")
        return 0

    if cmd == "mix-audio":
        # the finished soundtrack of a day (voice, songs, music, effects) without rendering the picture: for listening
        from . import render, tts
        from .plan import load
        date, out = args[0], args[1]
        p = load(date)
        tl = render.build(p, date, tts.synth)
        render.write_wav(out, render.mix_audio(tl, sum(map(ord, p["topic_key"])) % 10_000))
        print(f"{out}: {tl.duration:.1f}s")
        return 0

    if cmd == "voice-cache":
        # synthesise every line of the given days (narration, dialogue, sung lines, the Short) and keep the voice
        # cache as a release asset, so audio work can be checked offline with the real voices
        import subprocess
        from . import render, tts
        from .pipeline import _gh, _in_actions
        from .plan import load
        for date in args:
            p = load(date)
            render.build(p, date, tts.synth)
            if p.get("short"):
                render.build(p, date, tts.synth, vertical=True)
        tar = os.path.join(BUILD, "tts_cache.tar.gz")
        subprocess.run(["tar", "czf", tar, "-C", BUILD, "tts_cache"], check=True)
        print(f"voice cache: {tar} ({os.path.getsize(tar) // 1024} KB)")
        if _in_actions():
            if _gh("release", "view", "dev-voices", check=False).returncode != 0:
                _gh("release", "create", "dev-voices", tar, "--title", "Voice cache (dev)", "--notes",
                    "Synthesised voice lines for offline audio checks. Not a video.", "--prerelease")
            else:
                _gh("release", "upload", "dev-voices", tar, "--clobber")
        return 0

    if cmd == "status":
        s = state()
        for date in sorted(s["days"])[-10:]:
            d = s["days"][date]
            print(f"{date}  {d['status']:<15} {d.get('title') or ''}  {d.get('url') or ''}")
        return 0

    if cmd == "test-render":
        here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        os.environ.setdefault("AUTOPILOT_PLANS", os.path.join(here, "tests", "fixture"))
        import importlib
        from . import core
        core.PLANS = os.environ["AUTOPILOT_PLANS"]
        os.makedirs(BUILD, exist_ok=True)  # keep test logs and live status out of data/
        core.ACTIVITY_PATH = os.path.join(BUILD, "test_activity.json")
        core.LIVE_PATH = os.path.join(BUILD, "test_live.json")
        from . import plan as P, render, tts
        importlib.reload(P)
        render.plan_dir = P.plan_dir
        config()["video"]["min_seconds"] = 10
        p = P.load("2026-01-01")
        res = render.produce(p, "2026-01-01", tts.silent_synth)
        print(json.dumps(res["qa"], indent=1))
        return 0 if res["qa"]["ok"] else 1

    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
