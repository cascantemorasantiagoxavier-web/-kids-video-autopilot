"""Artwork for 2026-12-06 (guess the winter animal from 3 clues), pro style with animated layers.
Run from the repo root:  python3 plans/2026-12-06/build_art.py
Writes scenes/*.svg and layers.json (the moving parts of each scene, merged into plan.json by make_plan.py).
New reusable svgkit pieces used here: arctic_fox_pro, snowy_owl_pro, emperor_penguin_pro, polar_bear_pro,
wood_frog_pro (each with a "silhouette" palette for guessing games), snow_globe_pro, leaf_pro, earth_poles, sea_ice,
plus the fur helpers bez_pts, ribbon, fluffy and smooth_d.
"""
import json
import math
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
INK = "#1b1d3a"


def save(name, svg):
    with open(os.path.join(OUT, name), "w") as f:
        f.write(svg)


def lay(scene_id, name, svg, **motion):
    save(name, layer_doc(svg))
    LAYERS.setdefault(scene_id, {"layers": [], "ambient": []})["layers"].append({"svg": name, **motion})


def char(scene_id, name, build, face="happy", **motion):
    """A character layer plus its closed-eyes copy for blinking. build(face) -> fragment."""
    save(name, layer_doc(build(face)))
    L = {"svg": name, **motion}
    if face not in ("joy", "blink", "wink"):
        b = name.replace(".svg", "_blink.svg")
        save(b, layer_doc(build("blink")))
        L["blink"] = b
    LAYERS.setdefault(scene_id, {"layers": [], "ambient": []})["layers"].append(L)


def ambient(scene_id, *names):
    LAYERS.setdefault(scene_id, {"layers": [], "ambient": []})["ambient"] = list(names)


def rect_fill(gdef_gid):
    gid, gdef = gdef_gid
    return gdef + f'<rect width="1920" height="1080" fill="url(#{gid})"/>'


def num_badge(x, y, n, fill="#ffd23f", r=40):
    return (f'<circle cx="{x}" cy="{y + 5}" r="{r}" fill="#000000" opacity="0.2"/>'
            f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{INK}" stroke-width="7"/>'
            f'<ellipse cx="{x - r * 0.3:.0f}" cy="{y - r * 0.45:.0f}" rx="{r * 0.4:.0f}" ry="{r * 0.18:.0f}" fill="#ffffff" opacity="0.5"/>'
            f'<text x="{x}" y="{y + r * 0.42:.0f}" font-family="Luckiest Guy" font-size="{r * 1.2:.0f}" fill="{INK}" text-anchor="middle">{n}</text>')


CLUE_COLORS = ["#ffd23f", "#7fd8ff", "#ffb3d1"]


def clue(x, y, n, text, w=None, size=40, icon=""):
    """A numbered clue tag: number disc at x, text pill to the right of it (sized to the text)."""
    w = int(len(text) * size * 0.62) + 70
    return badge(x + 20 + w / 2, y, text, size, "#ffffff", w=w) + num_badge(x, y, n, CLUE_COLORS[n - 1], 44) + icon


def question(x, y, size=220):
    return pro_label(x, y, "?", size, "#ffd23f")


def rocks(seed, n, y0, y1, color="#8a93b3"):
    r = random.Random(seed)
    out = ""
    for _ in range(n):
        x, y, w = r.uniform(80, 1840), r.uniform(y0, y1), r.uniform(50, 120)
        out += (f'<ellipse cx="{x:.0f}" cy="{y + 6:.0f}" rx="{w * 0.6:.0f}" ry="{w * 0.12:.0f}" fill="#000000" opacity="0.12"/>'
                f'<path d="M{x - w / 2:.0f} {y:.0f} C {x - w * 0.4:.0f} {y - w * 0.5:.0f}, {x + w * 0.3:.0f} {y - w * 0.55:.0f}, {x + w / 2:.0f} {y:.0f} Z" fill="{color}" stroke="#5a6386" stroke-width="5"/>'
                f'<path d="M{x - w * 0.32:.0f} {y - w * 0.3:.0f} C {x - w * 0.1:.0f} {y - w * 0.44:.0f}, {x + w * 0.1:.0f} {y - w * 0.44:.0f}, {x + w * 0.28:.0f} {y - w * 0.34:.0f}" '
                f'stroke="#ffffff" stroke-width="{w * 0.12:.0f}" fill="none" stroke-linecap="round"/>')
    return out


def tundra(seed=1, kind="twilight", aurora=True, hills=720):
    out = arctic_sky(kind)
    if kind in ("night", "twilight"):
        out += glow_stars(60, seed, 520)
    if aurora:
        out += aurora_pro(250, seed=seed)
    out += snow_hills(hills, far="#a9b8ea" if kind != "day" else "#bcd4f5", near="#eef3ff")
    out += snowfield(860, seed + 3) + rocks(seed + 7, 4, 880, 960)
    return out


def ice_cliffs(y=700, seed=2):
    r = random.Random(seed)
    gid, gdef = linear([(0, "#ffffff", 1), (1, "#b9d6f5", 1)])
    out = gdef
    x = -40
    while x < 1960:
        w, h = r.uniform(160, 320), r.uniform(80, 210)
        out += (f'<path d="M{x:.0f} {y} L{x + w * 0.1:.0f} {y - h:.0f} L{x + w * 0.9:.0f} {y - h * r.uniform(0.85, 1.05):.0f} L{x + w:.0f} {y} Z" '
                f'fill="url(#{gid})" stroke="#9cc0e8" stroke-width="5" stroke-linejoin="round"/>'
                f'<path d="M{x + w * 0.3:.0f} {y - h * 0.9:.0f} L{x + w * 0.34:.0f} {y - 10}" stroke="#a9cdf2" stroke-width="6" opacity="0.6"/>')
        x += w * 0.85
    return out


def antarctic(seed=3, kind="night"):
    out = arctic_sky(kind) + glow_stars(70, seed, 560)
    out += aurora_pro(240, colors=("#3dffb4", "#ff8fd8", "#b98cff"), seed=seed)
    out += ice_cliffs(730, seed) + snowfield(800, seed + 2)
    return out


def arctic_sea(seed=5, kind="day", sun=True):
    out = arctic_sky(kind)
    if sun:
        out += sun_pro(1660, 170, 80)
    out += cloud_pro(420, 230, 520, seed, "day", shadow=False) + cloud_pro(1100, 160, 380, seed + 1, "day", shadow=False)
    out += sea_ice(700, seed)
    return out


def big_floe(x, y, w, seed=1):
    r = random.Random(seed)
    pts = [(x + math.cos(a) * w * r.uniform(0.85, 1.0), y + math.sin(a) * w * 0.16 * r.uniform(0.85, 1.0)) for a in [i / 9 * math.tau for i in range(9)]]
    d = smooth_d(pts)
    gid, gdef = linear([(0, "#ffffff", 1), (1, "#d8e8fb", 1)])
    return (gdef + f'<path d="{d}" fill="#6fa6dc" transform="translate(0 34)"/>'
            f'<path d="{d}" fill="#8fbbe6" transform="translate(0 18)"/>'
            f'<path d="{d}" fill="url(#{gid})" stroke="#9cc4ec" stroke-width="6"/>')


def tree(x, y, h=900, w=110, color="#7a5232"):
    gid, gdef = linear([(0, _shade(color, 0.25), 1), (0.6, color, 1), (1, _shade(color, -0.35), 1)], x1=0, y1=0, x2=1, y2=0)
    return (gdef + f'<path d="M{x - w / 2} {y} C {x - w * 0.45} {y - h * 0.5}, {x - w * 0.35} {y - h * 0.8}, {x - w * 0.3} {y - h} '
            f'L{x + w * 0.3} {y - h} C {x + w * 0.35} {y - h * 0.8}, {x + w * 0.45} {y - h * 0.5}, {x + w / 2} {y} Z" fill="url(#{gid})" stroke="{_shade(color, -0.5)}" stroke-width="6"/>'
            f'<path d="M{x - w * 0.1} {y - h * 0.2} C {x - w * 0.15} {y - h * 0.4}, {x - w * 0.05} {y - h * 0.6}, {x - w * 0.12} {y - h * 0.8}" stroke="{_shade(color, -0.3)}" stroke-width="6" fill="none" opacity="0.6"/>')


LEAF_COLORS = ["#e0782c", "#c4451c", "#e8a93a", "#b5651d", "#d9572a"]


def leaves(seed, n, x0, x1, y0, y1, s0=0.6, s1=1.1):
    r = random.Random(seed)
    return "".join(leaf_pro(r.uniform(x0, x1), r.uniform(y0, y1), r.uniform(s0, s1), r.choice(LEAF_COLORS), r.uniform(0, 360)) for _ in range(n))


def autumn_forest(seed=7, snow=False):
    sky = linear([(0, "#ffb86b", 1), (0.55, "#ffd9a1", 1), (1, "#fff1d6", 1)]) if not snow else linear([(0, "#9fb3e0", 1), (1, "#e7eefb", 1)])
    out = rect_fill(sky)
    bid, bdef = blur_filter(5)
    far = "".join(tree(x, 820, 900, 70, "#a2785a") for x in (180, 520, 860, 1240, 1620, 1880))
    out += bdef + f'<g filter="url(#{bid})" opacity="0.55">{far}</g>'
    out += tree(90, 860, 1000, 150) + tree(1830, 860, 1000, 160) + tree(1480, 840, 950, 110, "#6b4628")
    gg, gdef = linear([(0, "#9a6a3c", 1), (1, "#5e3c1e", 1)])
    out += gdef + f'<path d="M-20 780 C 400 750, 900 790, 1300 770 S 1800 760, 1940 780 V1100 H-20 Z" fill="url(#{gg})"/>'
    out += leaves(seed, 60, 0, 1920, 790, 1060)
    if snow:
        out += snowfield(840, seed)
    return out


def spotlight_bg(c1="#4b3fa8", c2="#1d1752", seed=1):
    out = rect_fill(radial([(0, c1, 1), (1, c2, 1)], cx=0.5, cy=0.42, r=0.75))
    out += "".join(f'<path d="M{960 + dx} -40 L{960 + dx * 3.2:.0f} 1100 L{960 + dx * 4.6:.0f} 1100 Z" fill="#ffffff" opacity="0.06"/>' for dx in (-300, -120, 60, 240))
    out += glow_stars(40, seed, 1000)
    out += f'<ellipse cx="960" cy="880" rx="640" ry="110" fill="#ffffff" opacity="0.12"/><ellipse cx="960" cy="880" rx="420" ry="70" fill="#ffffff" opacity="0.12"/>'
    return out


# silhouettes inside the snow globes (globe coordinates, mound top ~ +70)
SIL_IN = {
    "fox": lambda: arctic_fox_pro(-10, 92, 0.4, "silhouette"),
    "owl": lambda: snowy_owl_pro(0, 92, 0.48, "silhouette"),
    "penguin": lambda: emperor_penguin_pro(-10, 92, 0.4, "silhouette"),
    "bear": lambda: polar_bear_pro(-40, 92, 0.3, "silhouette"),
    "frog": lambda: wood_frog_pro(-20, 92, 0.5, "silhouette"),
}
ORDER = ["fox", "owl", "penguin", "bear", "frog"]
GLOBE_BASE = ["#d94a5a", "#3a7bd5", "#2bb673", "#8a5cf0", "#f08a24"]

# ================================================================ s01 hook: five mystery animals in snow globes
GX = [250, 605, 960, 1315, 1670]
s01_bg = tundra(1, "twilight", True, 760)
for k, a in enumerate(ORDER):
    s01_bg += snow_globe_pro(GX[k], 560, 150, SIL_IN[a](), GLOBE_BASE[k], seed=k + 1)
save("s01.svg", scene(s01_bg))
for k in range(5):
    lay("s01", f"s01_q{k + 1}.svg", question(GX[k], 375, 110), pop=0.2 + 0.18 * k, bob=8, period=2.8, phase=k * 0.4,
        anchor=[GX[k] / 1920, 0.34])
lay("s01", "s01_freeze.svg", pro_bubble(1630, 175, "FREEZES?!", 50), on_word="freezes", bob=5)
lay("s01", "s01_clues.svg", badge(420, 175, "3 CLUES", 56, "#ffd23f"), on_word="clues", bob=5, phase=1)
lay("s01", "s01_timer.svg", badge(960, 175, "BEAT THE TIMER!", 50, "#ffffff", w=520), on_word="timer", bob=5, phase=2)
ambient("s01", "snow", "sparkles")


# ================================================================ s02 how to play: three clues and a timer
def clue_card(x, y, n, color):
    return (f'<rect x="{x - 150}" y="{y - 190 + 10}" width="300" height="380" rx="34" fill="#000000" opacity="0.25"/>'
            f'<rect x="{x - 150}" y="{y - 190}" width="300" height="380" rx="34" fill="#ffffff" stroke="{INK}" stroke-width="8"/>'
            f'<path d="M{x - 150} {y - 100} V{y - 156} Q {x - 150} {y - 190} {x - 116} {y - 190} H{x + 116} Q {x + 150} {y - 190} {x + 150} {y - 156} V{y - 100} Z" fill="{color}" stroke="{INK}" stroke-width="8"/>'
            f'<text x="{x}" y="{y - 128}" font-family="Luckiest Guy" font-size="54" fill="{INK}" text-anchor="middle">CLUE {n}</text>'
            + question(x, y + 120, 200))


def stopwatch(x, y, r=110):
    return (f'<rect x="{x - 24}" y="{y - r - 48}" width="48" height="36" rx="8" fill="#ff5a6e" stroke="{INK}" stroke-width="7"/>'
            f'<circle cx="{x}" cy="{y + 8}" r="{r}" fill="#000000" opacity="0.2"/>'
            f'<circle cx="{x}" cy="{y}" r="{r}" fill="#ffffff" stroke="{INK}" stroke-width="10"/>'
            f'<path d="M{x} {y} L{x} {y - r * 0.7:.0f} A {r * 0.7:.0f} {r * 0.7:.0f} 0 1 1 {x - r * 0.7:.0f} {y}" fill="#ffd23f" opacity="0.8"/>'
            f'<text x="{x}" y="{y + r * 0.32:.0f}" font-family="Luckiest Guy" font-size="{r * 0.95:.0f}" fill="{INK}" text-anchor="middle">5</text>')


save("s02.svg", scene(spotlight_bg("#5b4fd0", "#1d1752", 2)))
char("s02", "s02_zoomy.svg", lambda f: zoomy_pro(330, 470, 1.05, rot=-14, face=f, look=(4, 0)), "happy",
     anchor=[330 / 1920, 470 / 1080], bob=14, period=3.0, sway=2)
for k, x in enumerate((780, 1130, 1480)):
    lay("s02", f"s02_card{k + 1}.svg", clue_card(x, 440, k + 1, CLUE_COLORS[k]), on_word="three", delay=0.3 * k, bob=5,
        phase=k * 0.6, period=3.2)
lay("s02", "s02_hard.svg", badge(780, 690, "HARDEST", 46, "#ff8a8a", w=300), on_word="hardest", bob=4)
lay("s02", "s02_easy.svg", badge(1480, 690, "EASIEST", 46, "#9af0b4", w=300), on_word="easiest", bob=4, phase=1)
lay("s02", "s02_timer.svg", stopwatch(1130, 800, 80), on_word="timer", pulse=0.05, pulse_period=1.0, anchor=[1130 / 1920, 800 / 1080])
lay("s02", "s02_shout.svg", pro_bubble(470, 170, "SHOUT IT OUT!", 52), on_word="shout", bob=5, phase=1.5)
ambient("s02", "sparkles")


# ================================================================ card icons: each mystery animal in its own snow globe
def card_icon(k, a, bg1, bg2):
    return scene(rect_fill(radial([(0, bg1, 1), (1, bg2, 1)], cx=0.5, cy=0.4, r=0.75)), glow_stars(30, 60 + k, 1000),
                 snow_globe_pro(960, 470, 330, f'<g transform="translate(0 20) scale(1.75)">{SIL_IN[a]()}</g>' + question(200, -130, 150),
                                GLOBE_BASE[k], seed=k + 11),
                 sparkle(420, 260, 40), sparkle(1500, 300, 34), sparkle(1560, 760, 26))


for k, (a, b1, b2) in enumerate([("fox", "#ff9fb3", "#7a2a5a"), ("owl", "#9fd6ff", "#1f3f8a"), ("penguin", "#a8f0c8", "#1c5a4a"),
                                  ("bear", "#d6c4ff", "#3a2a8a"), ("frog", "#ffd29e", "#8a3d12")]):
    save(f"c{k + 1}.svg", card_icon(k, a, b1, b2))


# ================================================================ clue scenes: a silhouette in its home + three clues
def clue_scene(sid, bg, sil_build, anchor, clues, qpos):
    save(f"{sid}.svg", scene(bg))
    lay(sid, f"{sid}_sil.svg", sil_build(), bob=6, period=3.4, anchor=anchor)
    lay(sid, f"{sid}_q.svg", question(*qpos, 200), pulse=0.06, pulse_period=1.6, anchor=[qpos[0] / 1920, (qpos[1] - 70) / 1080])
    for k, (word, text, w, icon) in enumerate(clues):
        lay(sid, f"{sid}_c{k + 1}.svg", clue(300, 230 + 175 * k, k + 1, text, w, 40, icon), on_word=word, bob=4, phase=k * 0.7)


clue_scene("s04", tundra(4, "twilight", True, 740),
           lambda: arctic_fox_pro(1380, 860, 0.95, "silhouette"), [1380 / 1920, 0.6],
           [("coat", "WHITE IN WINTER, BROWN IN SUMMER", 0, ""),
            ("feet", "SNOW-BOOT FEET", 400, ""),
            ("tail", "A TAIL LIKE A BLANKET", 520, "")], (1440, 230))
ambient("s04", "snow")


def fence(x, y):
    return (f'<rect x="{x - 22}" y="{y}" width="44" height="{900 - y}" rx="8" fill="#8a5a35" stroke="#4a2a14" stroke-width="6"/>'
            f'<path d="M{x - 30} {y + 4} H{x + 30}" stroke="#ffffff" stroke-width="16" stroke-linecap="round"/>')


owl_day = (arctic_sky("day") + sun_pro(1700, 150, 70) + cloud_pro(700, 200, 500, 9, "day", shadow=False)
           + snow_hills(760, far="#c2d8f5", near="#f3f7ff") + snowfield(860, 9)
           + "".join(fence(x, 760 + (x % 3) * 6) for x in range(120, 1900, 260))
           + '<path d="M0 800 H1920" stroke="#8a5a35" stroke-width="10" opacity="0.8"/>')
clue_scene("s09", owl_day,
           lambda: snowy_owl_pro(1330, 600, 0.72, "silhouette", wings="open"), [1330 / 1920, 0.42],
           [("feathers", "FEATHERS ON MY FEET", 520, ""),
            ("summers", "SUMMERS IN THE ARCTIC", 560, ""),
            ("daytime", "I HUNT IN THE DAYTIME", 560, "")], (1330, 230))
LAYERS["s09"]["layers"][0]["move"] = [-60, -20]
ambient("s09", "sparkles")

clue_scene("s14", antarctic(14, "night"),
           lambda: emperor_penguin_pro(1380, 880, 1.0, "silhouette")
           + f'<path d="M1600 880 V300" stroke="#ffd23f" stroke-width="10"/>'
           + "".join(f'<path d="M1600 {880 - k * 58} h{30 if k % 2 == 0 else 18}" stroke="#ffd23f" stroke-width="8"/>' for k in range(11)),
           [1380 / 1920, 0.62],
           [("fly", "A BIRD THAT CAN'T FLY", 540, ""),
            ("tall", "AS TALL AS A 6-YEAR-OLD", 600, ""),
            ("egg", "DAD KEEPS MY EGG WARM", 560, "")], (1360, 220))
ambient("s14", "snow")

clue_scene("s19", arctic_sea(19) + big_floe(1300, 830, 520, 19),
           lambda: polar_bear_pro(1240, 830, 0.85, "silhouette"), [1300 / 1920, 0.62],
           [("black", "BLACK SKIN UNDER MY FUR", 600, ""),
            ("dinner", "PAWS AS WIDE AS A PLATE", 600, ""),
            ("swimmer", "A GREAT SWIMMER", 440, "")], (1400, 230))
ambient("s19", "sparkles")

clue_scene("s24", autumn_forest(24, snow=False),
           lambda: wood_frog_pro(1330, 860, 1.25, "silhouette"), [1330 / 1920, 0.7],
           [("small", "SMALL ENOUGH FOR YOUR HAND", 640, ""),
            ("mask", "A DARK MASK", 360, ""),
            ("freeze", "I FREEZE IN WINTER", 480, "")], (1360, 330))
ambient("s24", "motes")


# ================================================================ quiz pictures: a peekaboo look at the real animal (5 different ways)
def quiz_pic(bg1, bg2, seed, *parts):
    return scene(spotlight_bg(bg1, bg2, seed), *parts, question(1640, 330, 230), question(290, 300, 170))


def drift(y, color_top="#ffffff", color_bot="#d6e4f8", seed=1):
    gid, gdef = linear([(0, color_top, 1), (1, color_bot, 1)])
    return (gdef + f'<path d="M-40 {y + 60} C 300 {y - 40}, 640 {y - 30}, 960 {y} C 1280 {y - 50}, 1600 {y - 20}, 1960 {y + 50} V1100 H-40 Z" '
            f'fill="url(#{gid})" stroke="#c3d4ef" stroke-width="8"/>' + sparkle(500, y + 60, 18) + sparkle(1400, y + 70, 16))


# q1-q4: a magnifying glass on ONE clue detail, so the answer stays hidden until the ding


def lens_pic(bg1, bg2, seed, inside_bg, animal, extra=""):
    inside = (f'<rect x="-400" y="-400" width="800" height="800" fill="{inside_bg}"/>' + animal)
    return quiz_pic(bg1, bg2, seed, extra, magnifier_pro(900, 480, 320, inside, handle_angle=40), sparkle(1250, 250, 30))


# fox: the fluffy white tip of a tail on the snow
save("q1.svg", lens_pic("#ff9fb3", "#5a1f45", 31, "#eef4ff",
                        '<rect x="-400" y="60" width="800" height="400" fill="#dbe7f8"/>' + arctic_fox_pro(-400, 70, 2.3, "winter", "happy", shadow=False),
                        drift(840, seed=31)))
# owl: two feathery "slipper" feet on a snowy branch
save("q2.svg", lens_pic("#8fd0ff", "#16306e", 32, "#bfe0ff",
                        snowy_owl_pro(0, 70, 2.5, "male", "happy", shadow=False)
                        + '<rect x="-400" y="78" width="800" height="70" rx="30" fill="#7a5232" stroke="#3a2414" stroke-width="8"/>'
                        + '<path d="M-400 84 H400" stroke="#ffffff" stroke-width="16" stroke-linecap="round"/>'))
# penguin: an egg resting on two dark feet under a warm fold
save("q3.svg", lens_pic("#a8f0c8", "#123f36", 33, "#dbe7f8",
                        '<rect x="-400" y="150" width="800" height="300" fill="#f4f8ff"/>' + emperor_penguin_pro(-90, 165, 2.7, egg=True, shadow=False),
                        snowfield(930, 33)))
# polar bear: one huge paw on the ice
save("q4.svg", lens_pic("#d6c4ff", "#2a1f6e", 34, "#9fd0ff",
                        '<rect x="-400" y="20" width="800" height="400" fill="#f4f8ff"/>' + polar_bear_pro(-560, 10, 2.05, face="happy", shadow=False)
                        + "".join(f'<ellipse cx="{150 + dx}" cy="{150 + dy}" rx="{rx}" ry="{ry}" fill="#9cb3d8"/>' for dx, dy, rx, ry in
                                  [(0, 0, 62, 48), (-62, -62, 20, 24), (-22, -84, 20, 25), (22, -84, 20, 25), (62, -62, 20, 24)]),
                        big_floe(960, 900, 760, 34)))
# wood frog: masked eyes peeking out of a pile of autumn leaves
pile = ('<path d="M-40 1100 C 100 760, 500 640, 960 660 C 1420 640, 1820 760, 1960 1100 Z" fill="#8a5a2e"/>'
        + leaves(35, 70, 140, 1780, 660, 1060, 1.0, 1.6))
save("q5.svg", quiz_pic("#ffd29e", "#6e2f0e", 35, wood_frog_pro(900, 1100, 2.4, "wood", "happy", look=(4, 0), shadow=False), pile))

# ================================================================ s06 the Arctic fox: white coat = hard to spot
save("s06.svg", scene(tundra(6, "day", False, 700), sun_pro(1720, 150, 70), cloud_pro(600, 200, 520, 6, "day", shadow=False)))
char("s06", "s06_fox.svg", lambda f: arctic_fox_pro(700, 880, 1.05, "winter", f, look=(4, 2)), "happy",
     anchor=[700 / 1920, 0.6], bob=6, period=3.4)
DRIFT = linear([(0, "#ffffff", 1), (1, "#dbe7f8", 1)], units="userSpaceOnUse", x1=0, y1=780, x2=0, y2=1080)
peek = (arctic_fox_pro(1560, 1010, 0.62, "winter", "happy", look=(-6, 0), shadow=False)
        + DRIFT[1] + f'<path d="M1120 1080 C 1220 930, 1330 770, 1560 790 C 1790 770, 1900 930, 2000 1080 Z" fill="url(#{DRIFT[0]})"/>'
        + '<path d="M1250 900 C 1330 790, 1440 770, 1560 790 C 1680 770, 1790 790, 1870 900" stroke="#ffffff" stroke-width="10" fill="none" stroke-linecap="round"/>'
        + sparkle(1400, 820, 14) + sparkle(1720, 830, 12))
lay("s06", "s06_peek.svg", peek, on_word="spot", bob=4, period=3.0)
lay("s06", "s06_spot.svg", pro_bubble(1560, 560, "CAN YOU SPOT ME?", 44), on_word="spot", delay=0.4, bob=5)
lay("s06", "s06_north.svg", badge(560, 175, "THE FAR NORTH", 52, "#ffffff", w=440), on_word="north", bob=4)
lay("s06", "s06_cold.svg", thermometer_pro(1160, 600, 360, 0.06, "#2f7bff") + badge(1160, 330, "-58°F", 56, "#bfe9ff", w=240),
    on_word="fifty", bob=4, phase=1, anchor=[1160 / 1920, 0.45])
ambient("s06", "snow", "sparkles")

# ================================================================ s07 superpower: super hearing and a snow dive
cut = ('<path d="M-20 640 C 400 620, 900 650, 1300 630 S 1800 620, 1940 640 V940 H-20 Z" fill="#c4d6f2"/>'
       '<path d="M-20 640 C 400 620, 900 650, 1300 630 S 1800 620, 1940 640" stroke="#ffffff" stroke-width="18" fill="none"/>'
       '<path d="M-20 650 C 400 630, 900 660, 1300 640 S 1800 630, 1940 650" stroke="#b9cdee" stroke-width="5" fill="none"/>')
tunnels = ('<path d="M120 820 C 400 800, 600 850, 900 800 S 1300 760, 1500 820 S 1800 860, 1960 820" stroke="#7f9bd6" stroke-width="70" fill="none" stroke-linecap="round"/>'
           '<path d="M120 820 C 400 800, 600 850, 900 800 S 1300 760, 1500 820 S 1800 860, 1960 820" stroke="#5f7cc0" stroke-width="44" fill="none" stroke-linecap="round"/>'
           '<path d="M1240 790 C 1260 730, 1240 700, 1260 680" stroke="#7f9bd6" stroke-width="44" fill="none" stroke-linecap="round"/>'
           + "".join(f'<ellipse cx="{x}" cy="{y}" rx="10" ry="6" fill="#4a64a8"/>' for x, y in [(400, 812), (470, 818), (900, 800), (970, 795)]))
save("s07.svg", scene(arctic_sky("day"), cloud_pro(400, 220, 600, 7, "day", shadow=False), cloud_pro(1500, 150, 420, 8, "day", shadow=False),
                      snow_hills(560, far="#c2d8f5", near="#f3f7ff"), cut, tunnels,
                      '<rect x="0" y="940" width="1920" height="140" fill="#dfeafb"/>'))
waves = "".join(f'<path d="M{1250 - r_} {760 - r_ * 0.2:.0f} Q 1250 {760 - r_ * 1.1:.0f} {1250 + r_} {760 - r_ * 0.2:.0f}" stroke="#ff8fd8" stroke-width="10" '
                f'fill="none" stroke-linecap="round" opacity="{0.95 - r_ / 300:.2f}"/>' for r_ in (40, 80, 120))
lay("s07", "s07_waves.svg", waves, on_word="hear", twinkle=0.4, twinkle_period=1.2)
char("s07", "s07_fox.svg", lambda f: arctic_fox_pro(640, 600, 0.85, "winter", f, "dive"), "joy",
     move=[380, 190], sway=3, period=2.4, anchor=[820 / 1920, 420 / 1080])
lay("s07", "s07_hear.svg", badge(470, 175, "SUPER HEARING!", 54, "#ffd23f", w=500), on_word="hearing", bob=4)
lay("s07", "s07_dive.svg", pro_bubble(1540, 260, "SNOW DIVE!", 60), on_word="dives", bob=5)
lay("s07", "s07_under.svg", badge(560, 880, "UNDER THE SNOW", 40, "#ffffff", w=420), on_word="under", bob=3)
ambient("s07", "sparkles")

# ================================================================ s11 snowy owls: boys get whiter, girls keep speckles
save("s11.svg", scene(arctic_sky("day"), sun_pro(1700, 150, 70), cloud_pro(500, 190, 520, 11, "day", shadow=False),
                      snow_hills(760, far="#c2d8f5", near="#f3f7ff"), snowfield(860, 11), fence(640, 800), fence(1280, 800),
                      '<path d="M0 840 H1920" stroke="#8a5a35" stroke-width="10" opacity="0.7"/>'))
char("s11", "s11_boy.svg", lambda f: snowy_owl_pro(640, 806, 0.95, "male", f, look=(6, 0), shadow=False), "happy",
     anchor=[640 / 1920, 0.55], bob=5, period=3.4)
char("s11", "s11_girl.svg", lambda f: snowy_owl_pro(1280, 806, 0.95, "female", f, look=(-6, 0), shadow=False), "happy",
     anchor=[1280 / 1920, 0.55], bob=5, period=3.4, phase=1.3)
lay("s11", "s11_heavy.svg", badge(960, 175, "HEAVIEST OWL IN NORTH AMERICA", 46, "#ffd23f", w=860), on_word="heaviest", bob=4)
lay("s11", "s11_boyl.svg", pro_label(640, 300, "BOY", 70, "#bfe9ff"), on_word="boy", bob=4)
lay("s11", "s11_girll.svg", pro_label(1280, 300, "GIRL", 70, "#ffc6dd"), on_word="girls", bob=4, phase=1)
lay("s11", "s11_whiter.svg", pro_bubble(300, 600, "WHITER WITH AGE!", 40, tail="right", w=440), on_word="whiter", bob=4)
lay("s11", "s11_speck.svg", pro_bubble(1640, 600, "SPECKLES!", 44, tail="left"), on_word="speckles", bob=4, phase=1)
lay("s11", "s11_fly.svg", snowy_owl_pro(1760, 360, 0.3, "male", "joy", "open", shadow=False), on_word="south", move=[-160, -60],
    bob=8, period=2.2)
ambient("s11", "sparkles")

# ================================================================ s16 the dad keeps the egg warm on his feet
far_pengs = "".join(emperor_penguin_pro(x, 810, s_, face="happy", flip=fl, shadow=False) for x, s_, fl in
                    [(220, 0.28, False), (330, 0.24, True), (1720, 0.3, True), (1820, 0.24, False)])
save("s16.svg", scene(antarctic(16, "twilight"), f'<g opacity="0.85">{far_pengs}</g>'))
char("s16", "s16_dad.svg", lambda f: emperor_penguin_pro(900, 880, 1.12, face=f, egg=True, look=(4, 6)), "happy",
     anchor=[900 / 1920, 0.6], bob=4, period=3.6, sway=1)
lay("s16", "s16_ant.svg", badge(470, 175, "ANTARCTICA", 54, "#ffffff", w=400), on_word="antarctica", bob=4)
lay("s16", "s16_feet.svg", badge(1440, 700, "EGG ON HIS FEET!", 44, "#ffd23f", w=480) + arrow(1210, 720, 1010, 800, "#ffd23f", 12),
    on_word="feet", bob=4)
lay("s16", "s16_fold.svg", badge(420, 560, "WARM SKIN FOLD", 42, "#ffffff", w=440) + arrow(560, 600, 820, 760, "#ffffff", 12),
    on_word="fold", bob=4, phase=1)
lay("s16", "s16_months.svg", badge(1440, 330, "ABOUT 2 MONTHS", 46, "#bfe9ff", w=460), on_word="months", bob=4, phase=2)
lay("s16", "s16_snow.svg", pro_bubble(1440, 480, "NO FOOD, JUST SNOW!", 38, tail="none", w=520), on_word="nothing", bob=4, phase=0.5)
ambient("s16", "snow")

# ================================================================ s17 the huddle: everybody takes a turn in the middle
wind = "".join(f'<path d="M{x} {y} q 120 -20 240 0 t 240 0" stroke="#ffffff" stroke-width="7" fill="none" opacity="0.35" stroke-linecap="round"/>'
               for x, y in [(80, 260), (500, 180), (1200, 240), (1500, 380), (200, 480), (1600, 560)])
save("s17.svg", scene(antarctic(17, "twilight"), wind))
wg_id, wg_def = radial([(0, "#ffcf6b", 0.75), (0.6, "#ff9f5a", 0.25), (1, "#ff9f5a", 0)], cx=0.5, cy=0.5, r=0.5)
lay("s17", "s17_warm.svg", wg_def + f'<ellipse cx="960" cy="640" rx="380" ry="220" fill="url(#{wg_id})"/>', on_word="warm",
    pulse=0.06, pulse_period=1.4, anchor=[0.5, 640 / 1080])
huddle = ""
rh = random.Random(17)
for row, (yy, s_, xs) in enumerate([(640, 0.36, range(620, 1330, 95)), (720, 0.42, range(580, 1380, 112)), (820, 0.5, range(560, 1400, 135))]):
    for x in xs:
        huddle += emperor_penguin_pro(x + rh.uniform(-10, 10), yy, s_, face=rh.choice(["happy", "joy", "happy"]),
                                      flip=rh.random() < 0.5, shadow=row == 2)
lay("s17", "s17_huddle.svg", huddle, on_word="huddle", bob=3, period=2.6)
ring = ""
for a0 in (200, 20):
    a1 = a0 + 120
    p0 = (960 + 520 * math.cos(math.radians(a0)), 640 + 260 * math.sin(math.radians(a0)))
    p1 = (960 + 520 * math.cos(math.radians(a1)), 640 + 260 * math.sin(math.radians(a1)))
    ring += f'<path d="M{p0[0]:.0f} {p0[1]:.0f} A 520 260 0 0 1 {p1[0]:.0f} {p1[1]:.0f}" stroke="#ffd23f" stroke-width="14" fill="none" stroke-linecap="round"/>'
    ah = math.radians(a1)
    tx, ty = -math.sin(ah) * 520, math.cos(ah) * 260
    L = math.hypot(tx, ty)
    tx, ty = tx / L, ty / L
    ring += (f'<path d="M{p1[0] + tx * 34:.0f} {p1[1] + ty * 34:.0f} L{p1[0] - ty * 26 - tx * 4:.0f} {p1[1] + tx * 26 - ty * 4:.0f} '
             f'L{p1[0] + ty * 26 - tx * 4:.0f} {p1[1] - tx * 26 - ty * 4:.0f} Z" fill="#ffd23f"/>')
lay("s17", "s17_ring.svg", ring, on_word="turn", sway=3, period=3.0, anchor=[0.5, 640 / 1080])
lay("s17", "s17_count.svg", badge(960, 175, "HUNDREDS OR THOUSANDS!", 50, "#ffffff", w=720), on_word="hundreds", bob=4)
lay("s17", "s17_turns.svg", pro_bubble(330, 380, "TAKE TURNS!", 46), on_word="turn", bob=4, phase=1)
lay("s17", "s17_edge.svg", badge(1620, 400, "COLD EDGE", 42, "#bfe9ff", w=330), on_word="edge", bob=4, phase=2)
ambient("s17", "snow")

# ================================================================ s21 see-through hair and black skin
hair_in = ('<rect x="-400" y="-400" width="800" height="800" fill="#eaf4ff"/>'
           '<rect x="-400" y="140" width="800" height="300" fill="#1d1b26"/>'
           '<path d="M-400 140 C -200 120, 0 160, 400 130" stroke="#3a3648" stroke-width="10" fill="none"/>')
for k, hx in enumerate((-150, 0, 150)):
    tilt = (-12, 4, 14)[k]
    hair_in += (f'<g transform="translate({hx} 0) rotate({tilt})">'
                f'<rect x="-34" y="-300" width="68" height="460" rx="34" fill="#ffffff" fill-opacity="0.35" stroke="#7fb2e6" stroke-width="7"/>'
                f'<rect x="-11" y="-260" width="22" height="390" rx="11" fill="#cfe6ff" stroke="#9cc4ec" stroke-width="4"/>'
                f'<path d="M-20 -270 V120" stroke="#ffffff" stroke-width="8" opacity="0.8" stroke-linecap="round"/></g>')
save("s21.svg", scene(arctic_sea(21, "day", sun=False), sun_pro(250, 170, 80), big_floe(700, 860, 560, 21)))
char("s21", "s21_bear.svg", lambda f: polar_bear_pro(640, 860, 0.95, face=f, look=(6, 0)), "happy", anchor=[700 / 1920, 0.65],
     bob=4, period=3.8)
lay("s21", "s21_lens.svg", magnifier_pro(1440, 470, 250, hair_in, handle_angle=140), on_word="hair", bob=4, period=3.6,
    anchor=[1440 / 1920, 470 / 1080])
lay("s21", "s21_clear.svg", badge(1440, 140, "SEE-THROUGH HAIR", 44, "#ffffff", w=500), on_word="through", bob=4)
lay("s21", "s21_hollow.svg", badge(1780, 330, "HOLLOW!", 40, "#bfe9ff", w=230), on_word="hollow", bob=4, phase=1)
lay("s21", "s21_skin.svg", badge(1440, 790, "BLACK SKIN", 44, "#ffd23f", w=340), on_word="skin", bob=4, phase=2)
lay("s21", "s21_sun.svg", pro_bubble(560, 330, "SOAKS UP WARMTH?", 40, tail="none", w=520), on_word="warmth", bob=4)
ambient("s21", "sparkles")

# ================================================================ s22 top and bottom of the world: they never meet
save("s22.svg", scene(rect_fill(radial([(0, "#3a4fb0", 1), (0.6, "#1c2470", 1), (1, "#0b1040", 1)], cx=0.5, cy=0.45, r=0.8)),
                      glow_stars(90, 22, 1080), earth_poles(960, 490, 260)))
lay("s22", "s22_bear.svg", polar_bear_pro(940, 246, 0.26, face="joy", shadow=False), on_word="polar", bob=6, period=3.0,
    anchor=[0.5, 0.2])
lay("s22", "s22_peng.svg", emperor_penguin_pro(960, 880, 0.3, face="joy"), on_word="emperor", bob=6, period=3.0, phase=1,
    anchor=[0.5, 0.76])
lay("s22", "s22_arctic.svg", badge(1480, 240, "ARCTIC", 54, "#bfe9ff", w=300) + arrow(1330, 250, 1150, 280, "#bfe9ff", 12),
    on_word="arctic", bob=4)
lay("s22", "s22_ant.svg", badge(1480, 780, "ANTARCTICA", 50, "#ffffff", w=400) + arrow(1280, 780, 1120, 730, "#ffffff", 12),
    on_word="antarctica", bob=4, phase=1)
lay("s22", "s22_none.svg", pro_bubble(450, 250, "NO PENGUINS UP HERE!", 40, tail="right", w=560), on_word="all", bob=4)
lay("s22", "s22_never.svg", badge(420, 620, "THEY NEVER MEET!", 46, "#ffd23f", w=500), on_word="never", bob=4, phase=1)
ambient("s22", "sparkles")

# ================================================================ s26 the wood frog: only frog north of the Arctic Circle
pond = ('<ellipse cx="1500" cy="880" rx="520" ry="90" fill="#3f7fb8" stroke="#2a5a8a" stroke-width="8"/>'
        '<ellipse cx="1500" cy="870" rx="440" ry="60" fill="#5fa0d8" opacity="0.6"/>'
        + "".join(f'<path d="M{x} 860 l -6 -90 M{x + 14} 860 l 8 -110" stroke="#6b7a2e" stroke-width="8" stroke-linecap="round"/>'
                  f'<ellipse cx="{x + 18}" cy="{756}" rx="9" ry="24" fill="#7a4a24"/>' for x in (1100, 1820)))
save("s26.svg", scene(autumn_forest(26), pond))
char("s26", "s26_frog.svg", lambda f: wood_frog_pro(720, 880, 1.45, "wood", f, look=(4, 2)), "happy",
     anchor=[720 / 1920, 0.7], bob=6, period=3.0)
circle_map = (earth_poles(1500, 380, 170, 9)
              + '<ellipse cx="1500" cy="290" rx="150" ry="34" fill="none" stroke="#ffd23f" stroke-width="8" stroke-dasharray="18 12"/>'
              + wood_frog_pro(1500, 262, 0.22, "wood", "joy", shadow=False))
lay("s26", "s26_map.svg", circle_map, on_word="circle", bob=5, period=3.2)
lay("s26", "s26_only.svg", badge(1500, 140, "NO FROG LIVES FARTHER NORTH!", 40, "#ffd23f", w=720), on_word="north", bob=4)
lay("s26", "s26_q.svg", pro_bubble(560, 230, "A SUPERPOWER?", 50), on_word="superpower", bob=5)
ambient("s26", "motes")

# ================================================================ s27 frozen like a frog ice pop under the leaves
under = linear([(0, "#6b4428", 1), (1, "#3a2414", 1)])
s27_bg = (arctic_sky("night") + glow_stars(60, 27, 300) + moon_pro(1700, 120, 50)
          + "".join(tree(x, 400, 420, 60, "#5a3a22") for x in (160, 640, 1300, 1760))
          + rect_fill(under).replace('<rect width="1920" height="1080"', '<rect y="430" width="1920" height="650"')
          + '<rect y="300" width="1920" height="140" fill="#f4f8ff"/><path d="M0 300 C 400 280, 900 320, 1300 296 S 1800 290, 1920 300" stroke="#ffffff" stroke-width="16" fill="none"/>'
          + '<rect y="436" width="1920" height="10" fill="#c7d7f2" opacity="0.6"/>'
          + leaves(27, 110, -40, 1960, 450, 640, 0.7, 1.2)
          + '<ellipse cx="960" cy="660" rx="300" ry="150" fill="#2a1a0e" opacity="0.55"/>'
          + leaves(28, 40, 600, 1320, 470, 520, 0.8, 1.1))
save("s27.svg", scene(s27_bg))
lay("s27", "s27_frog.svg", wood_frog_pro(960, 760, 0.95, "frozen", "blink", shadow=False), breathe=0.0, bob=2, period=4.0)
lay("s27", "s27_ice.svg", "".join(sparkle(x, y, r_, "#ffffff") for x, y, r_ in
                                  [(780, 560, 22), (1150, 540, 26), (1220, 700, 18), (720, 720, 16), (960, 500, 14)]),
    twinkle=0.5, twinkle_period=1.4)
lay("s27", "s27_leaves.svg", badge(430, 380, "UNDER THE LEAVES", 40, "#ffffff", w=440), on_word="leaves", bob=4)
lay("s27", "s27_pop.svg", pro_bubble(1500, 520, "FROG ICE POP!", 46, tail="left"), on_word="pop", bob=4)
lay("s27", "s27_sugar.svg", badge(420, 820, "SUGAR PROTECTS IT", 40, "#ffd23f", w=470), on_word="sugar", bob=4, phase=1)
lay("s27", "s27_months.svg", badge(1500, 820, "UP TO 8 MONTHS!", 44, "#bfe9ff", w=440), on_word="eight", bob=4, phase=2)
lay("s27", "s27_zzz.svg", pro_label(1110, 560, "z", 50, "#bfe9ff") + pro_label(1150, 515, "z", 62, "#bfe9ff") + pro_label(1200, 465, "Z", 76, "#bfe9ff"),
    on_word="rest", bob=6, period=2.6)
ambient("s27", "snow")

# ================================================================ s28 spring: thaw from the inside out, then hop!
spring = (arctic_sky("summer") + sun_pro(1650, 170, 90) + cloud_pro(500, 200, 560, 28, "day", shadow=False)
          + '<path d="M-20 700 C 400 640, 900 700, 1300 660 S 1800 650, 1940 680 V1100 H-20 Z" fill="#7fd36a"/>'
          + '<path d="M-20 760 C 400 720, 900 780, 1300 740 S 1800 730, 1940 760 V1100 H-20 Z" fill="#5fbf55"/>'
          + '<ellipse cx="1450" cy="870" rx="440" ry="90" fill="#3f8fd0" stroke="#2a6aa8" stroke-width="8"/>'
          + '<ellipse cx="1450" cy="860" rx="360" ry="60" fill="#6fb6ee" opacity="0.6"/>'
          + "".join(f'<ellipse cx="{x}" cy="{y}" rx="52" ry="18" fill="#3fae5a" stroke="#2a7a3e" stroke-width="5"/>'
                    f'<path d="M{x} {y} L{x + 40} {y - 8}" stroke="#2a7a3e" stroke-width="5"/>' for x, y in [(1280, 870), (1560, 900), (1660, 850)])
          + "".join(f'<circle cx="{x}" cy="{y}" r="12" fill="{c}"/><circle cx="{x}" cy="{y}" r="5" fill="#ffd23f"/>'
                    for x, y, c in [(200, 800, "#ff8fb0"), (330, 840, "#ffffff"), (520, 790, "#ff8fb0"), (900, 820, "#ffffff"), (1000, 780, "#c79bff")]))
save("s28.svg", scene(spring))
char("s28", "s28_frog.svg", lambda f: wood_frog_pro(620, 760, 1.0, "wood", f, "hop", look=(6, -2), shadow=False), "happy",
     move=[480, 60], bob=40, period=1.4, anchor=[620 / 1920, 0.6])
lay("s28", "s28_heart.svg", glossy_heart(430, 300, 1.2) + badge(430, 450, "HEART FIRST!", 44, "#ffffff", w=380), on_word="heart",
    pulse=0.06, pulse_period=0.9, anchor=[430 / 1920, 300 / 1080])
lay("s28", "s28_inside.svg", badge(1000, 175, "THAWS FROM THE INSIDE OUT", 42, "#ffd23f", w=760), on_word="inside", bob=4)
lay("s28", "s28_hop.svg", pro_bubble(1380, 360, "HOP! HOP!", 56, tail="none"), on_word="hops", bob=6, period=1.4)
ambient("s28", "motes", "sparkles")

# ================================================================ q6 would you rather: slipper feet or a blanket tail
save("q6.svg", scene('<clipPath id="L"><rect width="960" height="1080"/></clipPath><clipPath id="R"><rect x="960" width="960" height="1080"/></clipPath>'
                     f'<g clip-path="url(#L)">{rect_fill(radial([(0, "#bfe9ff", 1), (1, "#3a6bd0", 1)], cx=0.25, cy=0.5, r=0.6))}'
                     f'{snowy_owl_pro(480, 930, 1.5, "male", "joy")}</g>'
                     f'<g clip-path="url(#R)">{rect_fill(radial([(0, "#ffd6e6", 1), (1, "#b04a8a", 1)], cx=0.75, cy=0.5, r=0.6))}'
                     f'{arctic_fox_pro(1440, 920, 1.25, "winter", "joy")}</g>',
                     '<rect x="952" y="0" width="16" height="1080" fill="#ffffff"/>',
                     pro_label(480, 150, "SLIPPER FEET", 84), pro_label(1440, 150, "BLANKET TAIL", 84)))

# ================================================================ s30 recap: all five, in a row
stage = (spotlight_bg("#4f7be0", "#1a2a6e", 30) + aurora_pro(200, seed=30, opacity=0.6)
         + '<path d="M-20 790 C 400 760, 900 800, 1300 776 S 1800 770, 1940 790 V1100 H-20 Z" fill="#eef4ff"/>'
         + '<path d="M-20 790 C 400 760, 900 800, 1300 776 S 1800 770, 1940 790" stroke="#ffffff" stroke-width="16" fill="none"/>')
save("s30.svg", scene(stage))
rec = [("one", lambda: arctic_fox_pro(250, 800, 0.62, "winter", "joy"), 250, 360),
       ("two", lambda: snowy_owl_pro(610, 800, 0.72, "male", "joy"), 610, 400),
       ("three", lambda: emperor_penguin_pro(960, 800, 0.66, face="joy"), 960, 360),
       ("four", lambda: polar_bear_pro(1290, 800, 0.42, face="joy"), 1330, 520),
       ("five", lambda: wood_frog_pro(1690, 800, 0.75, "wood", "happy"), 1700, 520)]
for k, (w, fn, bx, by) in enumerate(rec):
    lay("s30", f"s30_a{k + 1}.svg", fn() + num_badge(bx, by, k + 1, ["#ffd23f", "#7fd8ff", "#ffb3d1", "#b9f6ca", "#ffcc80"][k], 44),
        on_word=w, bob=6, period=3.0, phase=k * 0.5)
lay("s30", "s30_expert.svg", badge(960, 175, "WINTER ANIMAL EXPERT!", 58, "#ffd23f", w=820), on_word="expert", bob=5)
char("s30", "s30_zoomy.svg", lambda f: zoomy_pro(1600, 230, 0.6, rot=-10, face=f), "happy", bob=10, period=3.0, sway=2,
     anchor=[1600 / 1920, 230 / 1080])
ambient("s30", "sparkles", "snow")

# ================================================================ thumbnail: the picture sits right; "WHO AM I?" goes left
# the engine pushes the picture 24 % to the right (text on the left), so the subject sits near x = 900 here
tb = rect_fill(radial([(0, "#9fd8ff", 1), (0.45, "#4a6fe0", 1), (1, "#22125e", 1)], cx=0.46, cy=0.48, r=0.75))
burst = "".join(f'<path d="M880 520 L{880 + math.cos(a) * 1700:.0f} {520 + math.sin(a) * 1700:.0f} L{880 + math.cos(a + 0.12) * 1700:.0f} '
                f'{520 + math.sin(a + 0.12) * 1700:.0f} Z" fill="#ffffff" opacity="0.08"/>' for a in [k * 0.4 for k in range(16)])
save("thumb.svg", scene(tb, burst, glow_stars(40, 51, 1080),
                        snow_globe_pro(860, 440, 360, arctic_fox_pro(-30, 215, 0.68, "silhouette") + question(190, -80, 200), "#8a5cf0", seed=5),
                        snowy_owl_pro(1260, 900, 0.6, "male", "surprised"), sparkle(420, 200, 40), sparkle(1330, 200, 34)))

with open(os.path.join(HERE, "layers.json"), "w") as f:
    json.dump(LAYERS, f, indent=1)
print("art written:", len(os.listdir(OUT)), "files")
