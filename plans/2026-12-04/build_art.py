"""Artwork for 2026-12-04 (octopus), pro style with animated layers.
Run from the repo root:  python3 plans/2026-12-04/build_art.py
Writes scenes/*.svg and layers.json (the moving parts of each scene, merged into plan.json by make_plan.py).
"""
import json
import os
import sys

sys.path.insert(0, os.getcwd())
from tools.svgkit import *  # noqa: E402,F403
from tools.svgkit import _shade  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "scenes")
os.makedirs(OUT, exist_ok=True)
for f in os.listdir(OUT):
    os.remove(os.path.join(OUT, f))
LAYERS = {}
INK = "#1b1d3a"


def save(name, svg):
    with open(os.path.join(OUT, name), "w") as f:
        f.write(svg)


def lay(scene_id, name, svg, **motion):
    save(name, layer_doc(svg))
    LAYERS.setdefault(scene_id, {"layers": [], "ambient": []})["layers"].append({"svg": name, **motion})


def octo_layer(scene_id, name, x, y, s, **kw):
    motion = kw.pop("motion", {})
    save(name, layer_doc(octo(x, y, s, **kw)))
    blink = None
    if kw.get("face", "happy") not in ("joy", "blink", "wink") and not kw.get("xray"):
        blink = name.replace(".svg", "_blink.svg")
        save(blink, layer_doc(octo(x, y, s, **{**kw, "face": "blink"})))
    L = {"svg": name, "anchor": [x / 1920, (y + 60 * s) / 1080], **motion}
    if blink:
        L["blink"] = blink
    LAYERS.setdefault(scene_id, {"layers": [], "ambient": []})["layers"].append(L)


def ambient(scene_id, *names):
    LAYERS.setdefault(scene_id, {"layers": [], "ambient": []})["ambient"] = list(names)


def reef_bg(seed=1, sand_y=880, top="#5ee0ff", mid="#1a9be0", bottom="#0b4a93", far1="#3a95cf", far2="#2b7fbd"):
    return (ocean(top, mid, bottom) + surface_ripples() + far_reef(sand_y - 160, far1, seed, 6) +
            far_reef(sand_y - 80, far2, seed + 1, 3) + seabed(sand_y, seed=seed + 3))


# ---------------------------------------------------------------- s01 hook: the reef and its star
save("s01.svg", scene(reef_bg(1), coral_tree(250, 930, 1.15, "#ff7a8a", 1), anemone(520, 965, 0.9),
                      sea_fan(1440, 935, 1.0), brain_coral(1660, 960, 0.75), seaweed(95, 970, 540),
                      seaweed(1835, 970, 500, color="#2fb36e"), starfish(800, 1010, 0.8, rot=15), shell(1190, 1020, 0.7),
                      ground_shadow(960, 905, 560, 60, 0.32)))
octo_layer("s01", "s01_octo.svg", 960, 400, 1.05, palette="pink", face="happy", pose="float",
           motion={"bob": 16, "period": 3.6, "sway": 2.0})
lay("s01", "s01_fish.svg", fish_school(450, 560, 5, 0.38, "#ffd23f", seed=4, spread=0.55), move=[200, -20], bob=8, period=2.6, phase=1)
lay("s01", "s01_b1.svg", pro_bubble(330, 220, "3 HEARTS!", 58), on_word="three", bob=6, phase=0.5)
lay("s01", "s01_b2.svg", pro_bubble(1590, 220, "BLUE BLOOD!", 58), on_word="blue", bob=6, phase=1.3)
lay("s01", "s01_b3.svg", pro_bubble(1590, 520, "THINKING ARMS!", 52), on_word="arms", bob=6, phase=2.1)
ambient("s01", "rays", "bubbles", "motes")

# ---------------------------------------------------------------- s02 meet the octopus: a kelp garden
save("s02.svg", scene(reef_bg(2, 900, "#8af5e4", "#1fb3c9", "#0b5e86", "#3fb5c7", "#2a98b4"),
                      seaweed(1300, 990, 700, 1.0, "#3cc47c"), seaweed(1430, 990, 620, 1.1, "#2fb36e", -1),
                      seaweed(1580, 990, 760, 0.9, "#46d08a"), seaweed(1750, 990, 640, 1.0, "#2fa565", -1),
                      seaweed(140, 990, 560, 1.0, "#36b874"), coral_tree(1880, 980, 0.9, "#ff9f43", 5),
                      brain_coral(330, 990, 0.7, "#ff8fab"), anemone(1100, 1000, 0.8, "#ffd23f", "#ffffff"),
                      starfish(560, 1030, 0.7, "#ff5a5f", -10), shell(1220, 1040, 0.6, "#fff0c2"),
                      ground_shadow(780, 925, 620, 60, 0.3)))
octo_layer("s02", "s02_octo.svg", 780, 420, 1.0, palette="orange", face="curious", pose="spread", look=(10, 2),
           motion={"bob": 12, "period": 3.2, "sway": 1.5})
lay("s02", "s02_fish.svg", fish_school(1500, 330, 7, 0.38, "#ff7f50", "#ffffff", seed=9, flip=True), move=[-320, 20],
    bob=6, period=2.4)
lay("s02", "s02_8.svg", badge(330, 200, "8 ARMS", 64, "#ffd23f"), on_word="eight", bob=5)
lay("s02", "s02_t.svg", pro_bubble(1450, 210, "ARMS, NOT TENTACLES!", 46), on_word="tentacles", bob=5, phase=1)
ambient("s02", "rays", "bubbles", "motes")

# ---------------------------------------------------------------- s04 three hearts: an x-ray scanner
gid, gdef = radial([(0, "#1d5fb8", 1), (0.6, "#0d2e6b", 1), (1, "#07163d", 1)], cx=0.5, cy=0.45, r=0.75)
grid = "".join(f'<path d="M{x} 0 V1080" stroke="#4fc3ff" stroke-width="2" opacity="0.12"/>' for x in range(0, 1920, 80))
grid += "".join(f'<path d="M0 {y} H1920" stroke="#4fc3ff" stroke-width="2" opacity="0.12"/>' for y in range(0, 1080, 80))
rings = "".join(f'<circle cx="960" cy="460" r="{r}" fill="none" stroke="#7fe0ff" stroke-width="4" opacity="{0.25 - r / 4000:.2f}"/>'
                for r in (300, 420, 540))
corners = "".join(f'<path d="{d}" stroke="#7fe0ff" stroke-width="10" fill="none" stroke-linecap="round" opacity="0.8"/>' for d in
                  ("M90 200 V110 H180", "M1830 200 V110 H1740", "M90 820 V910 H180", "M1830 820 V910 H1740"))
save("s04.svg", scene(gdef, f'<rect width="1920" height="1080" fill="url(#{gid})"/>', grid, rings, corners,
                      pro_label(960, 95, "OCTOPUS X-RAY", 70, "#7fe0ff")))
HB = {"bob": 10, "period": 3.4}
octo_layer("s04", "s04_octo.svg", 960, 430, 1.05, palette="xray", face="happy", xray=True, spots=False, pose="float",
           motion=dict(HB))
gl, gldef = glow_filter(18, "#ff7aa2", 0.9)
lay("s04", "s04_h1.svg", gldef + f'<g filter="url(#{gl})">{glossy_heart(860, 330, 0.4, "#ff7aa2")}{glossy_heart(1060, 330, 0.4, "#ff7aa2")}</g>',
    pulse=0.12, pulse_period=0.95, anchor=[960 / 1920, 330 / 1080], **HB)
gl2, gl2def = glow_filter(22, "#ff3b6b", 0.95)
lay("s04", "s04_h2.svg", gl2def + f'<g filter="url(#{gl2})">{glossy_heart(960, 285, 0.6, "#ff3b6b")}</g>',
    pulse=0.14, pulse_period=0.95, phase=0.15, anchor=[960 / 1920, 285 / 1080], **HB)
lay("s04", "s04_l1.svg", pro_label(330, 300, "GILL HEART", 54, "#ffd23f") + arrow(470, 320, 800, 330, "#ffd23f", 10) +
    pro_label(1590, 300, "GILL HEART", 54, "#ffd23f") + arrow(1450, 320, 1120, 330, "#ffd23f", 10), on_word="gill", **HB)
lay("s04", "s04_l2.svg", pro_label(1560, 160, "BODY HEART", 58, "#ff9ec0") + arrow(1400, 175, 1050, 270, "#ff9ec0", 10),
    on_word="third", **HB)
ambient("s04", "motes")

# ---------------------------------------------------------------- s06 blood: a little science lab
gid, gdef = linear([(0, "#6a5cff", 1), (1, "#2b1b7a", 1)])
shelf = (f'<rect x="0" y="800" width="1920" height="280" fill="#3b2a8f"/><rect x="0" y="790" width="1920" height="26" fill="#8f7dff"/>')


def flask(cx, liquid, label):
    lg, ldef = linear([(0, _shade(liquid, 0.25), 1), (1, _shade(liquid, -0.25), 1)])
    body = f"M{cx - 60} 330 V470 C {cx - 250} 520, {cx - 250} 790, {cx} 790 C {cx + 250} 790, {cx + 250} 520, {cx + 60} 470 V330 Z"
    liq = f"M{cx - 205} 600 C {cx - 120} 575, {cx + 120} 625, {cx + 205} 600 C {cx + 215} 720, {cx + 150} 786, {cx} 786 C {cx - 150} 786, {cx - 215} 720, {cx - 205} 600 Z"
    return (ldef + f'<path d="{liq}" fill="url(#{lg})"/>'
            f'<path d="{body}" fill="#ffffff" fill-opacity="0.18" stroke="#ffffff" stroke-width="10" stroke-linejoin="round"/>'
            f'<rect x="{cx - 78}" y="310" width="156" height="34" rx="14" fill="#ffffff" opacity="0.9"/>'
            f'<path d="M{cx - 150} 560 C {cx - 175} 640, {cx - 150} 720, {cx - 100} 750" stroke="#ffffff" stroke-width="16" fill="none" opacity="0.5" stroke-linecap="round"/>'
            f'<circle cx="{cx + 90}" cy="690" r="14" fill="#ffffff" opacity="0.5"/><circle cx="{cx + 40}" cy="730" r="8" fill="#ffffff" opacity="0.5"/>'
            + pro_label(cx, 230, label, 64, "#ffffff"))


save("s06.svg", scene(gdef, f'<rect width="1920" height="1080" fill="url(#{gid})"/>', shelf,
                      flask(520, "#e63950", "YOUR BLOOD"), flask(1400, "#2f7bff", "OCTOPUS BLOOD"),
                      sparkle(960, 300, 30), sparkle(900, 420, 18), sparkle(1020, 520, 22)))
lay("s06", "s06_d1.svg", glossy_drop(220, 520, 0.8, "#e63950", "#5a0f1c"), bob=14, period=3.0)
lay("s06", "s06_d2.svg", glossy_drop(1700, 470, 0.8, "#2f7bff"), bob=14, period=3.0, phase=1.4)


def metal(cx, cy, name, col, ink):
    mg, mdef = radial([(0, _shade(col, 0.6), 1), (0.6, col, 1), (1, _shade(col, -0.35), 1)], cx=0.35, cy=0.3, r=0.8)
    return (mdef + f'<circle cx="{cx - 120}" cy="{cy}" r="44" fill="url(#{mg})" stroke="{ink}" stroke-width="7"/>'
            f'<ellipse cx="{cx - 135}" cy="{cy - 16}" rx="14" ry="8" fill="#ffffff" opacity="0.7"/>' +
            badge(cx + 40, cy, name, 50, "#ffffff", ink, w=250))


lay("s06", "s06_m1.svg", metal(520, 880, "IRON", "#9aa3b5", "#2b3140"), on_word="iron", bob=4)
lay("s06", "s06_m2.svg", metal(1400, 880, "COPPER", "#e08a4a", "#5a2a0c"), on_word="copper", bob=4, phase=1)
octo_layer("s06", "s06_peek.svg", 1830, 760, 0.42, palette="teal", face="wink", pose="rest", motion={"bob": 8, "period": 2.8})
ambient("s06", "bubbles", "sparkles")

# ---------------------------------------------------------------- s09 brainy arms: deep, glowing water
save("s09.svg", scene(reef_bg(9, 900, "#3a7fe0", "#1b4fb0", "#0b1f5e", "#2a5fb0", "#204f9e"),
                      seaweed(140, 990, 520, color="#2b9e78"), sea_fan(1700, 960, 0.9, "#9a6bff"),
                      coral_tree(380, 990, 0.8, "#ff6fb5", 8), ground_shadow(960, 930, 560, 60, 0.35)))
BB = {"bob": 12, "period": 3.6}
octo_layer("s09", "s09_octo.svg", 960, 380, 1.08, palette="pink", face="happy", pose="spread", brain=True, motion=dict(BB))
lay("s09", "s09_n.svg", octo(960, 380, 1.08, pose="spread", neurons_only=True), twinkle=0.6, anchor=[0.5, 0.41], **BB)
lay("s09", "s09_b1.svg", pro_bubble(330, 220, "BIG BRAIN", 56), on_word="brain", bob=5)
lay("s09", "s09_b2.svg", pro_bubble(1580, 200, "BRAINY ARMS!", 56), on_word="arms", bob=5, phase=1)
ambient("s09", "motes", "bubbles")

# ---------------------------------------------------------------- s10 the arms can taste
save("s10.svg", scene(reef_bg(10, 900), rock(1430, 960, 560, 330, "#7b88a3"), rock(1760, 970, 360, 220, "#6c7a92"),
                      seaweed(1880, 990, 480), anemone(1210, 1000, 0.7, "#ff9f43"), brain_coral(220, 990, 0.7, "#ff8fab"),
                      ground_shadow(560, 925, 520, 60, 0.3)))
octo_layer("s10", "s10_octo.svg", 560, 420, 0.95, palette="purple", face="curious", pose="rest", look=(16, 6),
           reach={7: ((1330 - 560) / 0.95, (690 - 420) / 0.95)}, motion={"bob": 6, "period": 3.4})
lay("s10", "s10_crab.svg", crab(1420, 650, 0.75), bob=6, period=1.6, phase=0.4)
lay("s10", "s10_yum.svg", pro_bubble(900, 170, "YUM, CRAB!", 60), on_word="taste", bob=5)
ambient("s10", "rays", "bubbles")


# ---------------------------------------------------------------- s12 camouflage: can you spot it?
def mottled_rock(x, y, w, h, seed):
    rr = random.Random(seed)
    spots = "".join(f'<circle cx="{x + rr.uniform(-w * 0.4, w * 0.4):.0f}" cy="{y - rr.uniform(10, h * 0.85):.0f}" r="{rr.uniform(8, 26):.0f}" '
                    f'fill="{rr.choice(["#6b675d", "#a39f93", "#b9b5aa", "#7d796e"])}" opacity="0.75"/>' for _ in range(36))
    cid = f"rc{seed}"
    path = (f'M{x - w / 2} {y} C {x - w / 2} {y - h * 0.9}, {x - w * 0.15} {y - h * 1.1}, {x + w * 0.1} {y - h} '
            f'S {x + w / 2} {y - h * 0.5}, {x + w / 2} {y} Z')
    return (f'<clipPath id="{cid}"><path d="{path}"/></clipPath><path d="{path}" fill="#8d8a80" stroke="#4a463d" stroke-width="9"/>'
            f'<g clip-path="url(#{cid})">{spots}</g>')


save("s12.svg", scene(reef_bg(12, 900, "#64d2ff", "#1f8fd0", "#0b4a93"), mottled_rock(960, 960, 900, 520, 1),
                      mottled_rock(300, 975, 520, 300, 2), mottled_rock(1650, 975, 560, 330, 3),
                      seaweed(1880, 990, 520), seaweed(60, 990, 480, color="#2fb36e"), anemone(560, 1010, 0.6),
                      fish_school(1450, 250, 4, 0.36, "#ffd23f", seed=3, flip=True)))
octo_layer("s12", "s12_camo.svg", 960, 600, 0.72, palette="camo", face="calm", pose="spread", spots=True, bumps=True,
           motion={"bob": 3, "period": 4.0})
lay("s12", "s12_color.svg", octo(960, 600, 0.72, palette="red", face="happy", pose="spread"),
    fade=[1, 0, 0.22, 0.5], bob=3, period=4.0, anchor=[0.5, 0.6])
lay("s12", "s12_q.svg", pro_bubble(400, 200, "CAN YOU SEE ME?", 56), on_word="spot", bob=5)
ambient("s12", "rays", "bubbles")

# ---------------------------------------------------------------- s13 skin under a magnifying glass
gid, gdef = linear([(0, "#3ec6ff", 1), (1, "#1559b8", 1)])
sg, sgdef = radial([(0, "#ffd0dc", 1), (1, "#f59ab4", 1)], cx=0.5, cy=0.5, r=0.6)
rr = random.Random(13)
small = "".join(f'<circle cx="{rr.uniform(600, 1320):.0f}" cy="{rr.uniform(160, 880):.0f}" r="{rr.uniform(8, 20):.0f}" '
                f'fill="{rr.choice(["#c1121f", "#8a4b2a", "#ffb703", "#ff7a5c"])}" opacity="0.7"/>' for _ in range(90))
cells = "".join(f'<circle cx="{x}" cy="{y}" r="44" fill="none" stroke="#ffffff" stroke-width="3" opacity="0.25"/>'
                for x in range(560, 1400, 76) for y in range(140, 920, 76))
lens = (f'<clipPath id="lens"><circle cx="960" cy="520" r="380"/></clipPath>'
        f'<g clip-path="url(#lens)"><rect x="560" y="120" width="800" height="800" fill="url(#{sg})"/>{cells}{small}</g>')
frame_ = ('<path d="M1235 800 L1450 1015" stroke="#5a3a1e" stroke-width="70" stroke-linecap="round"/>'
          '<path d="M1235 800 L1450 1015" stroke="#8a5a35" stroke-width="48" stroke-linecap="round"/>'
          '<circle cx="960" cy="520" r="392" fill="none" stroke="#2b2f4a" stroke-width="40"/>'
          '<circle cx="960" cy="520" r="392" fill="none" stroke="#c9d2ff" stroke-width="18"/>'
          '<path d="M700 300 A 330 330 0 0 1 900 180" stroke="#ffffff" stroke-width="22" fill="none" opacity="0.55" stroke-linecap="round"/>')
save("s13.svg", scene(gdef, f'<rect width="1920" height="1080" fill="url(#{gid})"/>', sgdef, light_rays(5, 13, 0.08),
                      lens, frame_, pro_label(960, 85, "OCTOPUS SKIN, UP CLOSE", 62)))
rr = random.Random(31)
for k, (cx, cy) in enumerate([(820, 400), (1110, 360), (900, 660), (1150, 640), (980, 500)]):
    col = ["#c1121f", "#ffb703", "#8a4b2a", "#ff7a5c", "#e85d04"][k]
    dots = ""
    for _ in range(4):
        dx, dy, r_ = cx + rr.uniform(-80, 80), cy + rr.uniform(-70, 70), rr.uniform(26, 46)
        dg, ddef = radial([(0, _shade(col, 0.45), 1), (0.7, col, 1), (1, _shade(col, -0.3), 1)], cx=0.38, cy=0.35, r=0.7)
        dots += (ddef + f'<circle cx="{dx:.0f}" cy="{dy:.0f}" r="{r_:.0f}" fill="url(#{dg})" stroke="{_shade(col, -0.5)}" stroke-width="4"/>'
                 f'<circle cx="{dx - r_ * 0.35:.0f}" cy="{dy - r_ * 0.35:.0f}" r="{r_ * 0.2:.0f}" fill="#ffffff" opacity="0.7"/>')
    lay("s13", f"s13_c{k + 1}.svg", dots, breathe=0.3, period=2.2 + k * 0.35, phase=k * 0.7, anchor=[cx / 1920, cy / 1080])
lay("s13", "s13_tag.svg", badge(340, 520, "COLOR BALLOONS", 44, "#ffd23f", w=440) +
    arrow(560, 520, 680, 470, "#ffd23f", 10), on_word="balloons", bob=5)
ambient("s13", "motes")

# ---------------------------------------------------------------- s16 the great squeeze
wall_path = "M1080 120 C 1040 300, 1100 700, 1060 990 L1260 990 C 1300 700, 1240 300, 1280 120 Z"
wr = random.Random(16)
wall_spots = "".join(f'<circle cx="{wr.uniform(1050, 1290):.0f}" cy="{wr.uniform(120, 990):.0f}" r="{wr.uniform(8, 24):.0f}" '
                     f'fill="{wr.choice(["#6f6a7e", "#9c97a8", "#8a8496", "#7a7488"])}" opacity="0.8"/>' for _ in range(60))
barnacles = "".join(f'<circle cx="{x}" cy="{y}" r="13" fill="#f2efe6" stroke="#5e5a6b" stroke-width="5"/><circle cx="{x}" cy="{y}" r="4" fill="#5e5a6b"/>'
                    for x, y in [(1110, 300), (1240, 420), (1120, 760), (1230, 860), (1100, 880)])
algae = "".join(f'<path d="M{x} 125 q -12 40 6 80" stroke="#3cc47c" stroke-width="12" fill="none" stroke-linecap="round"/>' for x in (1120, 1170, 1230))
wall = (f'<clipPath id="wallc"><path d="{wall_path}"/></clipPath>'
        f'<path d="{wall_path}" fill="#857f92" stroke="#2b3550" stroke-width="10"/>'
        f'<g clip-path="url(#wallc)">{wall_spots}<path d="M1250 120 C 1290 300 1230 700 1260 990 L1300 990 V120Z" fill="#000" opacity="0.15"/></g>'
        + barnacles + algae +
        '<ellipse cx="1172" cy="540" rx="40" ry="52" fill="#06182f" stroke="#2b3550" stroke-width="10"/>'
        '<ellipse cx="1162" cy="528" rx="18" ry="22" fill="#0e2a4f"/>')
save("s16.svg", scene(reef_bg(16, 900), wall, seaweed(1500, 990, 460, color="#2fb36e"), coral_tree(1750, 990, 0.9, "#ff9f43", 3),
                      brain_coral(220, 990, 0.6, "#ff8fab"), ground_shadow(640, 925, 520, 60, 0.3),
                      fish(1560, 380, 0.75, "#ffd23f", flip=True)))
octo_layer("s16", "s16_octo.svg", 580, 430, 0.95, palette="red", face="curious", pose="float", look=(18, 4),
           reach={7: ((1138 - 700) / 0.95, (545 - 430) / 0.95)}, motion={"bob": 5, "period": 3.0, "move": [120, 0]})
lay("s16", "s16_hole.svg", pro_label(1172, 400, "TINY HOLE!", 60, "#ffd23f") + arrow(1172, 420, 1172, 470, "#ffd23f", 10),
    on_word="squeeze", bob=4)
lay("s16", "s16_q.svg", badge(1560, 210, "QUARTER-SIZE!", 46, "#ffffff", w=420), on_word="quarter", bob=5)
lay("s16", "s16_s.svg", pro_bubble(320, 180, "NO BONES!", 58), on_word="bones", bob=5, phase=1)
ambient("s16", "rays", "bubbles")

# ---------------------------------------------------------------- s17 ink + jet escape
save("s17.svg", scene(reef_bg(17, 920, "#6fe3ff", "#1d9ad8", "#0b4a93"), seaweed(1820, 1000, 560), seaweed(1700, 1000, 460, color="#2fb36e"),
                      coral_tree(150, 1000, 0.9, "#ff6fb5", 6), anemone(1300, 1010, 0.7, "#ffd23f")))
lay("s17", "s17_fish.svg", fish(330, 470, 1.25, "#7ec8e3", "#d9f4ff") +
    pro_bubble(330, 250, "WHERE DID IT GO?", 46), bob=8, period=2.8, on_word="confuse")
ink = "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#24133f" opacity="0.92"/>' for x, y, r in
              [(700, 520, 170), (590, 610, 140), (820, 640, 130), (560, 470, 110), (760, 400, 120), (900, 520, 100), (650, 720, 90)])
ink += "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#3d2466" opacity="0.6"/>' for x, y, r in [(660, 480, 60), (780, 600, 50)])
lay("s17", "s17_ink.svg", ink, grow=[0.35, 1.15], fade=[0, 1, 0.05, 0.35], anchor=[720 / 1920, 560 / 1080], on_word="squirts")
lines = "".join(f'<path d="M{980 + k * 30} {360 + k * 90} h -200" stroke="#ffffff" stroke-width="12" stroke-linecap="round" opacity="0.7"/>' for k in range(4))
lay("s17", "s17_octo.svg", lines + octo(1180, 480, 0.8, palette="teal", face="surprised", pose="jet", rotate=62),
    move=[330, -110], anchor=[1180 / 1920, 480 / 1080], bob=6, period=1.8)
lay("s17", "s17_w.svg", pro_bubble(1010, 170, "WHOOSH!", 72), on_word="rocket", bob=5)
ambient("s17", "bubbles", "rays")

# ---------------------------------------------------------------- s19 recap
save("s19.svg", scene(reef_bg(19), coral_tree(140, 990, 0.9, "#ff7a8a", 2), brain_coral(1780, 990, 0.7),
                      seaweed(1880, 990, 460), anemone(470, 1010, 0.7), sea_fan(1450, 990, 0.8),
                      ground_shadow(960, 905, 520, 60, 0.3)))
octo_layer("s19", "s19_octo.svg", 960, 420, 0.95, palette="orange", face="joy", pose="float",
           motion={"bob": 14, "period": 3.0, "sway": 3})
items = [("hearts", 330, 230, "3 HEARTS", glossy_heart(0, 0, 0.32)), ("blood", 1590, 230, "BLUE BLOOD", glossy_drop(0, 0, 0.32)),
         ("brainy", 330, 450, "BRAINY ARMS", None), ("hiding", 1590, 450, "COLOR MAGIC", None),
         ("bendy", 330, 670, "NO BONES", None)]
for k, (word, x, y, text, icon) in enumerate(items):
    num = (f'<circle cx="{x - 210}" cy="{y}" r="44" fill="#ffffff" stroke="{INK}" stroke-width="7"/>'
           f'<text x="{x - 210}" y="{y + 17}" font-family="Luckiest Guy" font-size="50" fill="{INK}" text-anchor="middle">{k + 1}</text>')
    lay("s19", f"s19_i{k + 1}.svg", badge(x + 30, y, text, 46, ["#ffd23f", "#7fd8ff", "#ffb3d1", "#b9f6ca", "#ffcc80"][k], w=400) + num,
        on_word=word, bob=5, phase=k * 0.6)
ambient("s19", "sparkles", "bubbles", "rays")

# ---------------------------------------------------------------- quiz pictures (shown beside the options)
save("q1.svg", scene(reef_bg(21), octo(960, 430, 1.05, palette="pink", face="curious", pose="float", look=(-6, -10)),
                     pro_label(700, 250, "?", 150, "#ffd23f"), pro_label(1230, 220, "?", 120, "#ffd23f")))
save("q2.svg", scene(reef_bg(22, 900, "#8af5e4", "#1fb3c9", "#0b5e86"), octo(960, 430, 1.05, palette="purple", face="surprised", pose="spread"),
                     pro_label(960, 120, "HARD OR SOFT?", 80, "#ffd23f")))
sp = ('<rect x="952" y="0" width="16" height="1080" fill="#ffffff"/>')
save("q3.svg", scene(f'<clipPath id="L"><rect width="960" height="1080"/></clipPath><clipPath id="R"><rect x="960" width="960" height="1080"/></clipPath>'
                     f'<g clip-path="url(#L)">{ocean("#ffb3c7", "#ff6f9c", "#b0205a", 480)}'
                     f'{glossy_heart(300, 520, 0.9)}{glossy_heart(480, 420, 0.9)}{glossy_heart(660, 520, 0.9)}</g>'
                     f'<g clip-path="url(#R)">{reef_bg(23)}{crab(1680, 760, 0.9)}'
                     f'{octo(1330, 420, 0.75, palette="purple", face="happy", reach={7: ((1610 - 1330) / 0.75, (700 - 420) / 0.75)})}</g>',
                     sp, pro_label(480, 140, "3 HEARTS", 80), pro_label(1440, 140, "TASTY ARMS", 80)))

# ---------------------------------------------------------------- fact cards (small framed pictures)
save("c1.svg", scene(ocean("#ffd0dc", "#ff8fab", "#c2185b", 960), glossy_heart(640, 560, 1.1), glossy_heart(960, 470, 1.5),
                     glossy_heart(1280, 560, 1.1), sparkle(400, 260, 40), sparkle(1520, 300, 34)))
save("c2.svg", scene(ocean("#a8e6ff", "#2f9bff", "#0b3a8f", 960), glossy_drop(960, 560, 2.4), sparkle(640, 300, 44), sparkle(1300, 360, 34)))
save("c3.svg", scene(ocean("#3a7fe0", "#1b4fb0", "#0b1f5e", 960), octo(960, 330, 0.95, palette="pink", face="joy", pose="spread", brain=True),
                     octo(960, 330, 0.95, pose="spread", neurons_only=True)))
save("c4.svg", scene(ocean("#64d2ff", "#1f8fd0", "#0b4a93"), mottled_rock(960, 1000, 1500, 760, 4),
                     octo(960, 560, 0.9, palette="camo", face="wink", pose="spread", bumps=True)))
save("c5.svg", scene(reef_bg(25), wall, octo(620, 430, 0.9, palette="red", face="happy", pose="float", look=(18, 0)),
                     pro_label(620, 110, "SQUISH!", 90, "#ffd23f")))

# ---------------------------------------------------------------- thumbnail
tg, tgdef = radial([(0, "#9ff3ff", 1), (0.5, "#25a7ff", 1), (1, "#0a2f86", 1)], cx=0.47, cy=0.42, r=0.7)
burst = "".join(f'<path d="M900 460 L{900 + math.cos(a) * 1600:.0f} {460 + math.sin(a) * 1600:.0f} L{900 + math.cos(a + 0.12) * 1600:.0f} {460 + math.sin(a + 0.12) * 1600:.0f} Z" fill="#ffffff" opacity="0.1"/>'
                for a in [k * 0.4 for k in range(16)])
save("thumb.svg", scene(tgdef, f'<rect width="1920" height="1080" fill="url(#{tg})"/>', burst, bubbles(20, 21),
                        octo(880, 420, 1.3, palette="pink", face="surprised", pose="spread", reach={7: (300, 300)}),
                        glossy_drop(1290, 800, 1.5), sparkle(1120, 700, 40), sparkle(1420, 640, 30), sparkle(1200, 980, 26)))

with open(os.path.join(HERE, "layers.json"), "w") as f:
    json.dump(LAYERS, f, indent=1)
print("art written:", len(os.listdir(OUT)), "files")
