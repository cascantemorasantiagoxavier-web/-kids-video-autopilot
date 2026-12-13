"""cropcheck - flag animated layers that the camera will crop while they are on screen.

    python3 tools/cropcheck.py 2026-12-09            # from the repo root, after make_plan.py
    python3 tools/cropcheck.py 2026-12-09 --margin 30

The camera (engine/render._camera) zooms up to 12 % and pans across 12 % of the picture, so a label that
looks fine in the flat SVG can lose its first letters during a pan. For every illustration layer this
rasterises the layer, finds its visible box, estimates when it appears (its on_word position in the
narration) and checks the camera window from then to the end of the scene. Big layers (characters
filling a quarter of the frame or more) are skipped. Exit code 1 when something is cut by more than
--margin pixels (default 12).
"""
import json
import os
import re
import subprocess
import sys
import tempfile

from PIL import Image

sys.path.insert(0, os.getcwd())
from engine.render import _camera  # noqa: E402


def window(motion, p, focus):
    scale, cx, cy = _camera(motion, p)
    if focus:
        cx += (focus[0] - 0.5) * (1 - 1 / scale)
        cy += (focus[1] - 0.5) * (1 - 1 / scale)
    v = 1 / scale
    cx = min(max(cx, v / 2), 1 - v / 2)
    cy = min(max(cy, v / 2), 1 - v / 2)
    return (cx - v / 2) * 1920, (cy - v / 2) * 1080, (cx + v / 2) * 1920, (cy + v / 2) * 1080


def main():
    date = sys.argv[1]
    margin = float(sys.argv[sys.argv.index("--margin") + 1]) if "--margin" in sys.argv else 12
    d = os.path.join("plans", date)
    plan = json.load(open(os.path.join(d, "plan.json")))
    tmp = tempfile.mkdtemp()
    bad = 0
    for s in plan["scenes"]:
        if s["type"] != "illustration":
            continue
        words = re.findall(r"[a-z0-9']+", s["narration"].lower())
        for L in s.get("layers", []):
            png = os.path.join(tmp, L["svg"] + ".png")
            subprocess.run(["rsvg-convert", "-w", "960", os.path.join(d, "scenes", L["svg"]), "-o", png], check=True)
            b = Image.open(png).getchannel("A").getbbox()
            if not b:
                continue
            b = [v * 2 for v in b]
            if (b[2] - b[0]) * (b[3] - b[1]) > 1920 * 1080 * 0.25:
                continue
            p0 = 0.0
            if L.get("on_word"):
                idx = next((i for i, w in enumerate(words) if w.startswith(L["on_word"].lower().split("#")[0])), None)
                if idx is None:
                    print(f"{s['id']:5s} {L['svg']}: on_word '{L['on_word']}' is not in the narration")
                    bad += 1
                    continue
                p0 = idx / max(1, len(words))
            cut = 0.0
            for k in range(21):
                p = p0 + (1 - p0) * k / 20
                x0, y0, x1, y1 = window(s.get("motion", "zoom_in"), 3 * p * p - 2 * p ** 3, s.get("focus"))
                cut = max(cut, x0 - b[0], b[2] - x1, y0 - b[1])
            if cut > margin:
                bad += 1
                print(f"{s['id']:5s} {L['svg']:24s} cut by {cut:.0f}px (box {b}, motion {s.get('motion')})")
    print("cropcheck:", "OK" if not bad else f"{bad} layer(s) to move")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
