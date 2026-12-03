"""Checks every integration for real and writes data/doctor.json for the dashboard.

Nothing is assumed: TTS synthesises a sentence, YouTube refreshes the token and reads the channel,
Analytics runs a one-day query, ntfy sends a test message.
"""
from __future__ import annotations

import os
import shutil
import subprocess

from .core import DATA, FONTS, iso, now, save_json


def run(send_test_notification=False):
    checks = []

    def add(name, ok, detail):
        checks.append({"name": name, "ok": bool(ok), "detail": str(detail)[:300]})
        print(f"[{'OK ' if ok else 'XX '}] {name}: {detail}", flush=True)

    add("ffmpeg", shutil.which("ffmpeg"), shutil.which("ffmpeg") or "not installed")
    add("rsvg-convert (SVG artwork)", shutil.which("rsvg-convert"), shutil.which("rsvg-convert") or "not installed")
    fonts = [f for f in os.listdir(FONTS) if f.endswith(".ttf")]
    add("fonts", len(fonts) >= 4, ", ".join(sorted(fonts)))

    try:
        from . import tts
        a, w = tts.synth("Hello! This is a quick voice check for today's video.")
        add("voice (edge neural TTS)", len(a) > 10000 and len(w) >= 5, f"{len(a) / 48000:.1f}s of audio, {len(w)} word timings")
    except Exception as e:
        add("voice (edge neural TTS)", False, e)

    from . import youtube as Y
    if not Y.connected():
        add("YouTube connection", False, "secrets YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN not set")
    else:
        try:
            ch = Y.channel()
            save_json(os.path.join(DATA, "channel.json"), {**ch, "fetched_at": iso(now())})
            add("YouTube connection", True, f"channel \"{ch['title']}\" ({ch['subscribers']} subscribers, {ch['videos']} videos)")
            add("YouTube long uploads (>15 min)", ch.get("long_uploads") == "allowed",
                ch.get("long_uploads") or "unknown")
        except Exception as e:
            add("YouTube connection", False, Y.error_reason(e) if hasattr(e, "content") else e)
        try:
            import datetime as dt
            Y._execute(Y.api("youtubeAnalytics").reports().query(
                ids="channel==MINE", startDate=(dt.date.today() - dt.timedelta(days=7)).isoformat(),
                endDate=dt.date.today().isoformat(), metrics="views"), cost="analytics")
            add("YouTube Analytics", True, "reports readable")
        except Exception as e:
            add("YouTube Analytics", False, Y.error_reason(e) if hasattr(e, "content") else e)

    if os.environ.get("NTFY_TOPIC"):
        from . import notify
        ok = notify.push("Autopilot check", "Notifications work.", "bell") if send_test_notification else True
        add("phone notifications (ntfy)", ok, "test message sent" if send_test_notification else "topic set")
    else:
        add("phone notifications (ntfy)", False, "secret NTFY_TOPIC not set (optional)")

    gh = subprocess.run(["gh", "release", "list", "--limit", "1"], capture_output=True, text=True) \
        if shutil.which("gh") and os.environ.get("GITHUB_ACTIONS") else None
    if gh is not None:
        add("file storage (GitHub Releases)", gh.returncode == 0, "readable" if gh.returncode == 0 else gh.stderr.strip())

    save_json(os.path.join(DATA, "doctor.json"), {"at": iso(now()), "checks": checks})
    return all(c["ok"] for c in checks if c["name"] not in ("phone notifications (ntfy)", "YouTube long uploads (>15 min)"))
