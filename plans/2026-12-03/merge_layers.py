"""Merge layers.json (from build_art.py) into plan.json: moving parts, ambient effects, flat quiz pictures."""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
plan = json.load(open(os.path.join(HERE, "plan.json")))
lay = json.load(open(os.path.join(HERE, "layers.json")))
quiz_pics = {"s08": "s07_full.svg", "s12": "s13_full.svg"}
for sc in plan["scenes"]:
    for k in ("layers", "ambient"):
        sc.pop(k, None)
    if sc["id"] in lay and sc["type"] == "illustration":
        sc.update({k: v for k, v in lay[sc["id"]].items() if v})
    if sc["id"] in quiz_pics:
        sc["svg"] = quiz_pics[sc["id"]]
json.dump(plan, open(os.path.join(HERE, "plan.json"), "w"), indent=1, ensure_ascii=False)
print("merged", sum(1 for s in plan["scenes"] if s.get("layers")), "animated scenes")
