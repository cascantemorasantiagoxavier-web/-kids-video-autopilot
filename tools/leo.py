"""Shared helpers for building a Baby Leo song-story plan (art layers + plan.json) from one script per day.

    from tools.leo import Episode
    ep = Episode("2026-12-13")
    ep.bg("s01", farm_pro(1))                       # the scene background
    ep.char("s01", "leo", lambda f: baby_leo_pro(...face=f...), bob=8)   # a character layer that blinks
    ep.lay("s01", "moo", pro_label(...), on_word="moo")                   # any other layer
    ep.write_plan({...})                            # merges layers into the scenes and writes plan.json

Dancing: in sung scenes, ep.beat gives the bob period that matches the song's tempo (two beats).
"""
import json
import os
import sys

sys.path.insert(0, os.getcwd())
from tools.svgkit import layer_doc, scene  # noqa: E402


class Episode:
    def __init__(self, date, bpm=104):
        self.date = date
        self.dir = os.path.join("plans", date)
        self.out = os.path.join(self.dir, "scenes")
        os.makedirs(self.out, exist_ok=True)
        for f in os.listdir(self.out):
            os.remove(os.path.join(self.out, f))
        self.layers = {}
        self.bpm = bpm
        self.beat = round(2 * 60 / bpm, 3)  # one bob up-and-down every two beats

    def save(self, name, svg):
        with open(os.path.join(self.out, name), "w") as f:
            f.write(svg)

    def bg(self, sid, *parts):
        self.save(f"{sid}.svg", scene(*parts))

    def lay(self, sid, name, frag, **motion):
        fn = f"{sid}_{name}.svg"
        self.save(fn, layer_doc(frag))
        self.layers.setdefault(sid, {"layers": [], "ambient": []})["layers"].append({"svg": fn, **motion})

    def char(self, sid, name, build, face="happy", **motion):
        fn = f"{sid}_{name}.svg"
        self.save(fn, layer_doc(build(face)))
        L = {"svg": fn, **motion}
        if face not in ("joy", "blink", "wink", "laugh"):
            b = fn.replace(".svg", "_blink.svg")
            self.save(b, layer_doc(build("blink")))
            L["blink"] = b
        self.layers.setdefault(sid, {"layers": [], "ambient": []})["layers"].append(L)

    def ambient(self, sid, *names):
        self.layers.setdefault(sid, {"layers": [], "ambient": []})["ambient"] = list(names)

    def write_plan(self, plan):
        for sc in plan["scenes"]:
            if sc["id"] in self.layers and sc["type"] == "illustration":
                sc.update({k: v for k, v in self.layers[sc["id"]].items() if v})
        for sc in (plan.get("short") or {}).get("scenes", []):
            keep = sc.pop("keep", None)
            if keep and sc.get("from") in self.layers:
                src = self.layers[sc["from"]]
                sc["layers"] = [dict(L) for L in src["layers"] if any(L["svg"].endswith(f"_{k}.svg") for k in keep)]
                sc["ambient"] = src["ambient"]
        with open(os.path.join(self.dir, "plan.json"), "w") as f:
            json.dump(plan, f, indent=1, ensure_ascii=False)


def sung(sid, svg, tune, lines, motion="zoom_in", voice="singer", **kw):
    """A sung scene: narration = the lines (for captions, history and QA); the renderer times each line to the bars."""
    d = {"id": sid, "type": "illustration", "svg": svg, "motion": motion, "narration": " ".join(lines),
         "sung": {"tune": tune, "lines": lines, "voice": voice, "bars": 2}}
    d.update(kw)
    return d


def talk(sid, svg, lines, motion="zoom_in", **kw):
    """A spoken story scene: lines = [(voice, text), ...] with voice None (narrator) or "leo";
    ("sfx", "cow_moo") plays a real sound from assets/sfx at that point of the story."""
    dlg = [{"sound": t, "gain": 0.55} if v == "sfx" else {"voice": v, "text": t} for v, t in lines]
    d = {"id": sid, "type": "illustration", "svg": svg, "motion": motion,
         "narration": " ".join(t for v, t in lines if v != "sfx"), "dialogue": dlg}
    d.update(kw)
    return d
