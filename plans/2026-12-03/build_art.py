"""Artwork for 2026-12-03 (reindeer superpowers), pro style with animated layers.
Run from the repo root:  python3 plans/2026-12-03/build_art.py
Writes scenes/*.svg and layers.json; merge_layers.py puts the moving parts into plan.json.
"""
import json
import os
import random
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
FULL = {}  # scene id -> list of fragments, to build a flat picture (quiz images)
INK = "#1b1d3a"


def save(name, svg):
    with open(os.path.join(OUT, name), "w") as f:
        f.write(svg)


def bg(sid, *parts):
    FULL[sid] = list(parts)
    save(f"{sid}.svg", scene(*parts))


def lay(sid, name, frag, **motion):
    save(name, layer_doc(frag))
    FULL.setdefault(sid, []).append(frag)
    LAYERS.setdefault(sid, {"layers": [], "ambient": []})["layers"].append({"svg": name, **motion})


def deer_layer(sid, name, x, y, s, anchor_y=None, **kw):
    motion = kw.pop("motion", {})
    frag = deer(x, y, s, **kw)
    save(name, layer_doc(frag))
    FULL.setdefault(sid, []).append(frag)
    L = {"svg": name, "anchor": [x / 1920, (anchor_y or (y - 250 * s)) / 1080], **motion}
    if kw.get("face", "happy") not in ("joy", "blink"):
        blink = name.replace(".svg", "_blink.svg")
        save(blink, layer_doc(deer(x, y, s, **{**kw, "face": "blink"})))
        L["blink"] = blink
    LAYERS.setdefault(sid, {"layers": [], "ambient": []})["layers"].append(L)


def ambient(sid, *names):
    LAYERS.setdefault(sid, {"layers": [], "ambient": []})["ambient"] = list(names)


def night(seed=1, aurora=True, moon=True):
    return (arctic_sky("night") + glow_stars(90, seed) + (aurora_pro(240, seed=seed) if aurora else "") +
            (moon_pro(260, 170, 60) if moon else ""))


def panel(x, y, w, h, fill, r=44):
    sid, sdef = shadow_filter(0, 10, 10, 0.35)
    return sdef + f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="#ffffff" stroke-width="10" filter="url(#{sid})"/>'


# ---------------------------------------------------------------- s01 hook: Arctic night, glowing blue eyes
bg("s01", arctic_sky("night"), glow_stars(100, 1), snow_hills(760), snowfield(860),
   pine_pro(170, 900, 1.0), pine_pro(1770, 905, 1.2), pine_pro(1610, 885, 0.8), lichen_pro(1160, 1000, 0.9))
lay("s01", "s01_aurora.svg", aurora_pro(240, seed=1), twinkle=0.35, twinkle_period=5.0, anchor=[0.5, 0.2])
lay("s01", "s01_moon.svg", moon_pro(260, 170, 60), bob=5, period=5.0)
deer_layer("s01", "s01_deer.svg", 760, 965, 0.98, eye="blue", glow=True, motion={"bob": 4, "period": 4.2, "sway": 0.6})
deer_layer("s01", "s01_calf.svg", 1340, 985, 0.6, coat="calf", antlers=0.0, face="joy", motion={"bob": 6, "period": 2.6, "phase": 1})
lay("s01", "s01_b.svg", pro_bubble(1460, 280, "MY EYES TURN BLUE!", 50), on_word="eyes", bob=5)
ambient("s01", "snow", "sparkles")

# ---------------------------------------------------------------- s02 summer sun all day vs winter dark all day
left = (f'<clipPath id="L"><rect width="960" height="1080"/></clipPath><clipPath id="R"><rect x="960" width="960" height="1080"/></clipPath>'
        f'<g clip-path="url(#L)">{arctic_sky("summer")}{tundra_summer(800)}{pine_pro(110, 870, 0.8, snow=False)}</g>'
        f'<g clip-path="url(#R)">{arctic_sky("night")}{glow_stars(60, 4)}{snow_hills(770)}{snowfield(860)}{pine_pro(1820, 880, 0.9)}</g>'
        f'<rect x="952" y="0" width="16" height="1080" fill="#ffffff"/>')
bg("s02", left)
lay("s02", "s02_sun.svg", f'<clipPath id="L2"><rect width="955" height="1080"/></clipPath><g clip-path="url(#L2)">{sun_pro(480, 260, 100)}</g>',
    sway=6, period=5, anchor=[480 / 1920, 260 / 1080], bob=6)
lay("s02", "s02_moon.svg", moon_pro(1440, 250, 70), bob=8, period=4.5, anchor=[1440 / 1920, 250 / 1080])
deer_layer("s02", "s02_d1.svg", 380, 990, 0.62, coat="light", motion={"bob": 4, "period": 3.0})
deer_layer("s02", "s02_d2.svg", 1360, 990, 0.62, eye="blue", motion={"bob": 4, "period": 3.4, "phase": 1})
lay("s02", "s02_l1.svg", badge(480, 110, "SUMMER: SUN ALL DAY", 46, "#ffd23f", w=560), on_word="summer", bob=4)
lay("s02", "s02_l2.svg", badge(1440, 110, "WINTER: DARK ALL DAY", 46, "#9fc4ff", w=560), on_word="winter", bob=4)


# ---------------------------------------------------------------- s04 the eye's mirror: gold in summer, blue in winter
def big_eye(cx, cy, r, color):
    c = {"gold": "#f4b400", "blue": "#2f7bff"}[color]
    gg, gdef = radial([(0, c, 0.65), (1, c, 0)])
    ig, idef = radial([(0, _shade(c, 0.6), 1), (0.65, c, 1), (1, _shade(c, -0.5), 1)], cx=0.5, cy=0.6, r=0.6)
    lid = "#6e4322"
    return (gdef + idef + f'<circle cx="{cx}" cy="{cy}" r="{r * 1.8}" fill="url(#{gg})"/>'
            f'<path d="M{cx - r * 1.35} {cy} C {cx - r * 0.8} {cy - r * 1.15}, {cx + r * 0.8} {cy - r * 1.15}, {cx + r * 1.35} {cy} '
            f'C {cx + r * 0.8} {cy + r * 1.05}, {cx - r * 0.8} {cy + r * 1.05}, {cx - r * 1.35} {cy} Z" fill="#9a6438" stroke="#3b2414" stroke-width="10"/>'
            f'<ellipse cx="{cx}" cy="{cy}" rx="{r * 0.98}" ry="{r * 0.88}" fill="#ffffff" stroke="#3b2414" stroke-width="8"/>'
            f'<circle cx="{cx}" cy="{cy + r * 0.05}" r="{r * 0.72}" fill="url(#{ig})"/>'
            f'<circle cx="{cx}" cy="{cy + r * 0.05}" r="{r * 0.34}" fill="#120f1f"/>'
            f'<circle cx="{cx + r * 0.25}" cy="{cy - r * 0.25}" r="{r * 0.17}" fill="#ffffff"/>'
            f'<circle cx="{cx - r * 0.22}" cy="{cy + r * 0.3}" r="{r * 0.08}" fill="#ffffff"/>'
            + "".join(f'<path d="M{cx + dx * r} {cy - r * 0.78} l {dx * r * 0.25} {-r * 0.32}" stroke="#3b2414" stroke-width="9" stroke-linecap="round"/>'
                      for dx in (-0.6, -0.2, 0.2, 0.6)))


gid, gdef = linear([(0, "#18287a", 1), (1, "#4b3f9e", 1)])
bg("s04", gdef, f'<rect width="1920" height="1080" fill="url(#{gid})"/>', glow_stars(50, 7, 1000),
   panel(110, 170, 780, 760, "#ffe9a8"), panel(1030, 170, 780, 760, "#bcd4ff"),
   sun_pro(250, 300, 46), moon_pro(1690, 300, 44))
lay("s04", "s04_e1.svg", big_eye(500, 560, 190, "gold"), breathe=0.025, period=3.6, anchor=[500 / 1920, 560 / 1080])
lay("s04", "s04_e2.svg", big_eye(1420, 560, 190, "blue"), breathe=0.025, period=3.6, phase=1.8, anchor=[1420 / 1920, 560 / 1080])
lay("s04", "s04_l1.svg", pro_label(500, 135, "SUMMER: GOLD", 76, "#ffd23f"), on_word="summer", bob=4)
lay("s04", "s04_l2.svg", pro_label(1420, 135, "WINTER: BLUE", 76, "#9fc4ff"), on_word="winter", bob=4)
ambient("s04", "sparkles")

# ---------------------------------------------------------------- s05 why blue: seeing in the long winter twilight
bg("s05", arctic_sky("twilight"), glow_stars(50, 9, 420), aurora_pro(260, ("#7fb2ff", "#b98cff", "#3dffb4"), seed=5, opacity=0.6),
   snow_hills(780, "#9a9be0", "#eef0ff", "#c3c6f0"), snowfield(870, 5, "#eef0ff", "#c8cdf2"),
   pine_pro(200, 900, 0.9), pine_pro(330, 890, 0.6), lichen_pro(1500, 985, 1.1), lichen_pro(1640, 1005, 0.9))
deer_layer("s05", "s05_deer.svg", 760, 980, 0.95, eye="blue", glow=True, pose="walk",
           motion={"bob": 5, "period": 1.6, "move": [180, 0]})
lay("s05", "s05_l.svg", badge(1560, 760, "LICHEN = FOOD!", 44, "#c8e6a0", w=420), on_word="find", bob=4)
ambient("s05", "snow")

# ---------------------------------------------------------------- s07 click, click: a herd walking in the fog
bg("s07", arctic_sky("fog"), snow_hills(760, "#c3cfe3", "#f4f7fc", "#dbe4f1"), snowfield(860, 7, "#f4f7fc", "#dbe4f1"))
deer_layer("s07", "s07_far.svg", 420, 900, 0.6, coat="dark", pose="walk", motion={"bob": 4, "period": 1.5, "move": [140, 0]})
deer_layer("s07", "s07_far2.svg", 1480, 905, 0.62, pose="walk", motion={"bob": 4, "period": 1.7, "move": [120, 0], "phase": 0.7})
fid, fdef = blur_filter(30)
fog = fdef + "".join(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="70" fill="#ffffff" opacity="0.75" filter="url(#{fid})"/>'
                     for x, y, rx in [(300, 760, 420), (1000, 820, 520), (1700, 770, 420), (650, 900, 380)])
lay("s07", "s07_fog.svg", fog, move=[-160, 0])
deer_layer("s07", "s07_near.svg", 860, 1000, 0.92, coat="light", pose="walk", motion={"bob": 5, "period": 1.4, "move": [160, 0], "phase": 0.3})
for k, (x, y, d) in enumerate([(540, 330, 0.0), (1000, 200, 0.45), (1560, 290, 0.9)]):
    lay("s07", f"s07_c{k + 1}.svg", pro_bubble(x, y, "CLICK!", 66), on_word="click", delay=d, bob=6, phase=k)
ambient("s07", "snow")


# ---------------------------------------------------------------- s10 hooves: soft summer pads vs sharp winter rims
def hoof_pro(cx, cy, winter):
    rim, pad = ("#2b1d16", "#c9a27a") if winter else ("#8a6a50", "#f2c9a0")
    ps = 0.62 if winter else 0.93
    out = ""
    for dx in (-88, 88):
        rg, rdef = radial([(0, _shade(rim, 0.35), 1), (1, rim, 1)], cx=0.35, cy=0.3)
        pg, pdef = radial([(0, _shade(pad, 0.45), 1), (1, _shade(pad, -0.1), 1)], cx=0.4, cy=0.35)
        out += (rdef + pdef + f'<g transform="translate({cx + dx} {cy})">'
                f'<path d="M0 -200 C 100 -178 118 40 64 178 C 32 220 -32 220 -64 178 C -118 40 -100 -178 0 -200 Z" fill="url(#{rg})" stroke="#1b1208" stroke-width="9"/>'
                f'<g transform="scale({ps})"><path d="M0 -160 C 74 -138 90 32 48 138 C 22 170 -22 170 -48 138 C -90 32 -74 -138 0 -160 Z" fill="url(#{pg})"/>'
                + ("".join(f'<circle cx="{px}" cy="{py}" r="9" fill="#ffffff" opacity="0.35"/>' for px, py in [(-20, -60), (15, 0), (-10, 60)]) if not winter else "")
                + '</g>'
                + (f'<path d="M-60 -150 C -96 -40 -92 80 -54 160" stroke="#d9e6ff" stroke-width="8" fill="none" opacity="0.8" stroke-linecap="round"/>' if winter else "")
                + '</g>')
    return out


gid, gdef = linear([(0, "#1f3c88", 1), (1, "#5aa9e6", 1)])
bg("s10", gdef, f'<rect width="1920" height="1080" fill="url(#{gid})"/>',
   panel(110, 180, 780, 760, "#d6f5c9"), panel(1030, 180, 780, 760, "#eef4ff"),
   lichen_pro(1690, 890, 0.8))
lay("s10", "s10_h1.svg", hoof_pro(500, 560, False), bob=6, period=3.2)
lay("s10", "s10_h2.svg", hoof_pro(1420, 560, True), bob=6, period=3.2, phase=1.6)
lay("s10", "s10_l1.svg", pro_label(500, 150, "SUMMER: SOFT", 78, "#7ff07a"), on_word="summer", bob=4)
lay("s10", "s10_l2.svg", pro_label(1420, 150, "WINTER: SHARP", 78, "#ffffff"), on_word="winter", bob=4)
ambient("s10", "sparkles")

# ---------------------------------------------------------------- s13 mom keeps her antlers; dad has dropped his
bg("s13", arctic_sky("day"), cloud(380, 200, 1.0), cloud(1420, 150, 0.8), sun_pro(1720, 150, 60),
   snow_hills(770, "#cfe0f7", "#ffffff", "#dbe7fa"), snowfield(860),
   '<ellipse cx="1220" cy="980" rx="230" ry="56" fill="#c9d6ee"/>', lichen_pro(1160, 975, 1.0), lichen_pro(1290, 985, 0.85),
   pine_pro(1830, 900, 0.9))
deer_layer("s13", "s13_dad.svg", 330, 960, 0.72, coat="dark", antlers=0.0, face="happy", flip=False, motion={"bob": 4, "period": 3.6})
deer_layer("s13", "s13_mom.svg", 900, 995, 0.98, coat="brown", motion={"bob": 4, "period": 3.0, "phase": 1})
deer_layer("s13", "s13_calf.svg", 1560, 1000, 0.55, coat="calf", antlers=0.0, face="joy", flip=True,
           motion={"bob": 7, "period": 2.2, "phase": 0.5})
lay("s13", "s13_l1.svg", badge(430, 330, "BOYS: DROP THEM", 42, "#9fc4ff", w=440), on_word="boys", bob=4)
lay("s13", "s13_l2.svg", badge(1480, 250, "GIRLS: KEEP THEM", 42, "#ffb3d1", w=460), on_word="girls", bob=4, phase=1)
lay("s13", "s13_mom_b.svg", pro_bubble(1430, 560, "MOM!", 66), on_word="moms", bob=6)
ambient("s13", "snow")

# ---------------------------------------------------------------- s15 hollow hairs: a warm coat that also floats
river_g, rdef = linear([(0, "#5bc0ff", 1), (1, "#1f6fd1", 1)])
river = (rdef + f'<path d="M0 640 C 400 600 800 700 1200 640 S 1700 600 1920 640 V 1080 H 0 Z" fill="url(#{river_g})"/>'
         '<path d="M0 700 C 400 660 800 760 1200 700 S 1700 660 1920 700" stroke="#bfe6ff" stroke-width="10" fill="none" opacity="0.7"/>'
         '<path d="M0 820 C 400 780 800 880 1200 820 S 1700 780 1920 820" stroke="#bfe6ff" stroke-width="8" fill="none" opacity="0.5"/>')
bg("s15", arctic_sky("summer"), cloud(300, 170, 0.9), cloud(900, 120, 0.6), tundra_summer(560).replace("M-20 560", "M-20 560"), river)
deer_layer("s15", "s15_deer.svg", 560, 820, 0.95, coat="brown", pose="swim", face="joy", shadow=False, anchor_y=640,
           motion={"bob": 10, "period": 2.4, "sway": 2, "move": [140, 0]})
water_front = (f'<path d="M0 760 C 400 730 800 800 1200 760 S 1700 730 1920 760 V 1080 H 0 Z" fill="#2a86e0" opacity="0.55"/>')
lay("s15", "s15_water.svg", water_front, bob=6, period=2.4, phase=0.6)
zg, zdef = radial([(0, "#fffaf0", 1), (1, "#f1e2c8", 1)])
zoom = (zdef + f'<circle cx="1500" cy="330" r="235" fill="url(#{zg})" stroke="#1b1d3a" stroke-width="10"/>'
        + "".join(f'<rect x="{1350 + k * 75}" y="190" width="48" height="285" rx="24" fill="#c89a6a" stroke="#1b1d3a" stroke-width="5"/>'
                  f'<rect x="{1362 + k * 75}" y="206" width="24" height="252" rx="12" fill="#e9f6ff"/>' for k in range(4)))
lay("s15", "s15_zoom.svg", zoom + arrow(1270, 430, 880, 600, "#1b1d3a", 10), on_word="hollow", bob=4)
air = "".join(f'<circle cx="{1374 + k * 75}" cy="{250 + j * 70}" r="9" fill="#5bb6ff"/>' for k in range(4) for j in range(3))
lay("s15", "s15_air.svg", air, on_word="hollow", delay=0.6, breathe=0.04, period=1.6, anchor=[1490 / 1920, 320 / 1080])
lay("s15", "s15_l.svg", pro_label(1500, 640, "AIR INSIDE!", 64, "#ffd23f"), on_word="air", bob=4)
ambient("s15", "sparkles")

# ---------------------------------------------------------------- s17 recap: the herd under the northern lights
bg("s17", arctic_sky("night"), glow_stars(110, 21), snow_hills(780), snowfield(870),
   pine_pro(120, 900, 0.9), pine_pro(1830, 905, 1.0))
lay("s17", "s17_aurora.svg", aurora_pro(230, seed=21), twinkle=0.35, twinkle_period=5.0)
deer_layer("s17", "s17_d1.svg", 560, 990, 0.7, coat="dark", eye="blue", motion={"bob": 4, "period": 3.4})
deer_layer("s17", "s17_d2.svg", 980, 1005, 0.82, eye="blue", motion={"bob": 4, "period": 3.0, "phase": 1})
deer_layer("s17", "s17_calf.svg", 1400, 1010, 0.5, coat="calf", antlers=0.0, face="joy", motion={"bob": 6, "period": 2.2})
for k, (word, x, y, text) in enumerate([("eyes", 440, 250, "BLUE EYES"), ("legs", 990, 190, "CLICKING LEGS"),
                                        ("hooves", 1500, 250, "SNOW-BOOT HOOVES"), ("antlers", 440, 430, "GIRL ANTLERS"),
                                        ("fluffy", 1500, 430, "FLOATY COAT")]):
    num = (f'<circle cx="{x - 230}" cy="{y}" r="42" fill="#ffffff" stroke="{INK}" stroke-width="7"/>'
           f'<text x="{x - 230}" y="{y + 16}" font-family="Luckiest Guy" font-size="48" fill="{INK}" text-anchor="middle">{k + 1}</text>')
    lay("s17", f"s17_i{k + 1}.svg", badge(x + 20, y, text, 40, ["#9fc4ff", "#ffd23f", "#b9f6ca", "#ffb3d1", "#ffcc80"][k], w=420) + num,
        on_word=word, bob=4, phase=k * 0.5)
ambient("s17", "snow", "sparkles")

# ---------------------------------------------------------------- flat pictures for quizzes (characters included)
for sid in ("s07", "s13"):
    save(f"{sid}_full.svg", scene(*[uniq_ids(f, f"p{k}_") for k, f in enumerate(FULL[sid])]))

# ---------------------------------------------------------------- would-you-rather picture
save("q16.svg", scene(f'<clipPath id="QL"><rect width="960" height="1080"/></clipPath><clipPath id="QR"><rect x="960" width="960" height="1080"/></clipPath>'
                      f'<g clip-path="url(#QL)">{arctic_sky("night")}{glow_stars(50, 51)}{aurora_pro(260, seed=51)}{big_eye(480, 600, 200, "blue")}</g>'
                      f'<g clip-path="url(#QR)">{arctic_sky("fog")}{snowfield(860, 9, "#f4f7fc", "#dbe4f1")}'
                      f'{uniq_ids(deer(1300, 990, 0.82, coat="light", pose="walk"), "qd_")}{pro_bubble(1660, 330, "CLICK!", 70)}</g>',
                      '<rect x="952" y="0" width="16" height="1080" fill="#ffffff"/>',
                      pro_label(480, 150, "BLUE EYES", 84, "#9fc4ff"), pro_label(1440, 150, "CLICKY LEGS", 84, "#ffd23f")))

# ---------------------------------------------------------------- superpower cards (small framed pictures)
save("c03.svg", scene(arctic_sky("night"), glow_stars(60, 41), aurora_pro(260, seed=41), big_eye(960, 600, 230, "blue")))
save("c06.svg", scene(arctic_sky("fog"), snow_hills(760, "#c3cfe3", "#f4f7fc", "#dbe4f1"), snowfield(860, 7, "#f4f7fc", "#dbe4f1"),
                      deer(760, 990, 0.95, coat="light", pose="walk"), pro_bubble(1450, 300, "CLICK!", 90)))
save("c09.svg", scene(arctic_sky("day"), snowfield(820), hoof_pro(960, 540, True)))
save("c11.svg", scene(arctic_sky("day"), cloud(400, 180, 1.0), snow_hills(770, "#cfe0f7", "#ffffff", "#dbe7fa"), snowfield(860),
                      deer(700, 1000, 1.0, coat="brown"), pro_label(1450, 300, "GIRLS TOO!", 96, "#ffb3d1")))
save("c14.svg", scene(arctic_sky("summer"), tundra_summer(560), river, deer(760, 820, 0.95, pose="swim", face="joy", shadow=False),
                      water_front, pro_label(1450, 300, "SPLASH!", 96, "#ffd23f")))

# ---------------------------------------------------------------- thumbnail: the glowing blue winter eye, up close
save("thumb.svg", scene(arctic_sky("night"), glow_stars(90, 31), aurora_pro(220, seed=31), snow_hills(820),
                        deer(240, 1430, 2.25, eye="blue", glow=True, face="surprised"),
                        f'<circle cx="807" cy="413" r="210" fill="url(#eyeglow)"/>'
                        '<defs><radialGradient id="eyeglow"><stop offset="0.32" stop-color="#5aa8ff" stop-opacity="0"/>'
                        '<stop offset="0.4" stop-color="#5aa8ff" stop-opacity="0.3"/><stop offset="1" stop-color="#5aa8ff" stop-opacity="0"/></radialGradient></defs>',
                        sparkle(1000, 300, 34), sparkle(640, 330, 26), sparkle(1250, 260, 40), sparkle(1400, 520, 28)))

with open(os.path.join(HERE, "layers.json"), "w") as f:
    json.dump(LAYERS, f, indent=1)
print("art written:", len(os.listdir(OUT)), "files")
