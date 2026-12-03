"""Merge layers.json (from build_art.py) into plan.json: moving parts, ambient effects, flat quiz pictures."""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
plan = json.load(open(os.path.join(HERE, "plan.json")))
lay = json.load(open(os.path.join(HERE, "layers.json")))
quiz_pics = {"s08": "s07_full.svg", "s12": "s13_full.svg", "s16": "q16.svg"}
card_pics = {"s03": "c03.svg", "s06": "c06.svg", "s09": "c09.svg", "s11": "c11.svg", "s14": "c14.svg"}
for sc in plan["scenes"]:
    for k in ("layers", "ambient"):
        sc.pop(k, None)
    if sc["id"] in lay and sc["type"] == "illustration":
        sc.update({k: v for k, v in lay[sc["id"]].items() if v})
    if sc["id"] == "s07":
        sc["motion"] = "still"  # the herd walks across; a still camera keeps every CLICK bubble in frame
    if sc["id"] in card_pics:
        sc["icon_svg"] = card_pics[sc["id"]]
    if sc["id"] in quiz_pics:
        sc["svg"] = quiz_pics[sc["id"]]
for sc in plan["short"]["scenes"]:
    sc["fit"] = "wide"  # split screens and side labels: keep the whole picture in the Short
json.dump(plan, open(os.path.join(HERE, "plan.json"), "w"), indent=1, ensure_ascii=False)
print("merged", sum(1 for s in plan["scenes"] if s.get("layers")), "animated scenes")
