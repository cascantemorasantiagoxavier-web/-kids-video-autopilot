"""Phone notifications through ntfy.sh (free app for Android/iOS, no account).

Set the GitHub secret NTFY_TOPIC to a long random topic name and subscribe to that same topic in
the ntfy app. Without the secret, notifications only go to the dashboard feed.
"""
from __future__ import annotations

import os
import urllib.request

from .core import log


def push(title, message, tags="", url=None, priority="default"):
    log("notify", f"{title} - {message}")
    topic = os.environ.get("NTFY_TOPIC")
    if not topic:
        return False
    headers = {"Title": title.encode("ascii", "ignore").decode() or "Kids autopilot",
               "Tags": tags, "Priority": priority}
    if url:
        headers["Click"] = url
    req = urllib.request.Request(f"https://ntfy.sh/{topic}", data=message.encode("utf-8"), headers=headers,
                                 method="POST")
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            return 200 <= r.status < 300
    except Exception as e:
        log("warning", f"ntfy notification failed: {e}")
        return False
