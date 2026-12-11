"""Artwork for 2026-12-11 (would_you_rather: five rounds of animal super senses), pro style with animated layers.
Run from the repo root:  python3 plans/2026-12-11/build_art.py
Writes scenes/*.svg and layers.json (the moving parts of each scene, merged into plan.json by make_plan.py).
New reusable svgkit pieces used here (ANIMAL SENSES section): eagle_pro (perch / soar), chameleon_pro (turret eyes that
look two ways, sticky tongue, curly tail), branch_pro, bat_pro, elephant_pro (lifts a foot, glowing touch spots),
dog_pro (stand / sniff), snake_pro (forked tongue, scent dots), butterfly_pro (glowing taste-feet, drumming),
catfish_pro (whiskers, glowing taste buds), star_mole_pro (22-ray star, hidden-nose quiz version, sniff bubble),
rabbit_pro, moth_pro, sense_icon_pro (eye, ear, nose, tongue, hand), and places: savanna_pro + acacia_pro,
meadow_pro, rainforest_pro, mountains_pro, soil_section, murky_river.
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
GOLD = "#ffd23f"
ICE = "#9fe0ff"
PINK = "#ff9ac8"
LIME = "#b8ff8a"

KIDA = dict(skin="brown", hair="black", hair_style="puffs", suit="#38c8ff", accent="#ffd23f")
KIDB = dict(skin="light", hair="red", hair_style="short", suit="#ff8a3d", accent="#4dff88")


def kid(x, y, s, pose="stand", face="happy", who=None, look=(0, 0), flip=False, shadow=True):
    return astronaut_pro(x, y, s, pose, face, flip=flip, look=look, shadow=shadow, helmet=False, **(who or KIDA))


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


def question(x, y, size=220, fill=GOLD):
    return pro_label(x, y, "?", size, fill)


def card_icon(bg1, bg2, *parts):
    return scene(rect_fill(radial([(0, bg1, 1), (1, bg2, 1)], cx=0.5, cy=0.42, r=0.75)), *parts,
                 sparkle(330, 240, 40), sparkle(1600, 280, 34), sparkle(1560, 820, 26), sparkle(300, 820, 22))


def disc(x, y, r, inner, bg="#1d1f4a", ring=GOLD):
    cid = f"dc{x}{y}{r}"
    return (f'<circle cx="{x}" cy="{y + 8}" r="{r}" fill="#000000" opacity="0.25"/>'
            f'<clipPath id="{cid}"><circle cx="{x}" cy="{y}" r="{r}"/></clipPath>'
            f'<circle cx="{x}" cy="{y}" r="{r}" fill="{bg}"/><g clip-path="url(#{cid})">{inner}</g>'
            f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{ring}" stroke-width="10"/>'
            f'<circle cx="{x}" cy="{y}" r="{r + 6}" fill="none" stroke="{INK}" stroke-width="5"/>')


def window(x, y, r, bg_svg, inner, ring=GOLD):
    """A round window onto another place: bg_svg is a full 1920x1080 background, scaled into the circle."""
    k = (2 * r) / 1080
    bgk = f'<g transform="translate({x - 960 * k:.1f} {y - r}) scale({k:.4f})">{bg_svg}</g>'
    return disc(x, y, r, bgk + inner, ring=ring)


def wyr(name, left_bg, left, right_bg, right, lab_l, lab_r, col_l=GOLD, col_r=ICE):
    """A would-you-rather picture: two halves, a white divider and an OR badge."""
    cl, cr = f"L{name}", f"R{name}"
    out = (f'<clipPath id="{cl}"><rect width="960" height="1080"/></clipPath><clipPath id="{cr}"><rect x="960" width="960" height="1080"/></clipPath>'
           f'<g clip-path="url(#{cl})">{left_bg}{left}</g><g clip-path="url(#{cr})">{right_bg}{right}</g>'
           f'<rect x="950" y="0" width="20" height="1080" fill="#ffffff"/>')
    out += badge(480, 150, lab_l, 64, col_l, w=max(420, len(lab_l) * 42 + 80)) + badge(1440, 150, lab_r, 64, col_r, w=max(420, len(lab_r) * 42 + 80))
    out += (f'<circle cx="960" cy="560" r="96" fill="#ff5a6e" stroke="{INK}" stroke-width="8"/>'
            f'<text x="960" y="590" font-family="Luckiest Guy" font-size="84" fill="#ffffff" text-anchor="middle">OR</text>')
    save(name, scene(out))


def shift(frag, dx, dy=0, s=1.0):
    return f'<g transform="translate({dx} {dy}) scale({s})">{frag}</g>'


def dashed(x1, y1, x2, y2, color="#ffffff", w=7, op=0.85):
    return f'<path d="M{x1} {y1} L{x2} {y2}" stroke="{color}" stroke-width="{w}" stroke-dasharray="4 18" stroke-linecap="round" opacity="{op}"/>'


def rock_ledge(x, y, w=700, h=260, color="#8a7a6a"):
    g, gdef = linear([(0, _shade(color, 0.25), 1), (1, _shade(color, -0.35), 1)])
    d = smooth_d([(x - w / 2, y + h), (x - w / 2 + 20, y + 30), (x - w / 4, y - 10), (x + w / 6, y - 16), (x + w / 2, y + 10), (x + w / 2 - 30, y + h)])
    return gdef + (f'<path d="{d}" fill="url(#{g})" stroke="{_shade(color, -0.6)}" stroke-width="8"/>'
                   f'<path d="M{x - w / 3} {y + 40} q 60 -16 120 4 M{x + 20} {y + 70} q 70 -10 130 10" stroke="{_shade(color, -0.4)}" stroke-width="6" fill="none" opacity="0.6"/>'
                   f'<path d="M{x - w / 3} {y + 2} C {x - w / 8} {y - 18}, {x + w / 8} {y - 20}, {x + w / 3} {y - 6}" stroke="#ffffff" stroke-width="8" fill="none" opacity="0.3" stroke-linecap="round"/>')


def pool(x, y, w=360, h=150):
    wg, wdef = linear([(0, "#8ae8ff", 1), (1, "#1f8ad0", 1)])
    return wdef + (f'<rect x="{x - w / 2 - 14}" y="{y - h / 2 - 14}" width="{w + 28}" height="{h + 28}" rx="22" fill="#e8eef8" stroke="{INK}" stroke-width="6"/>'
                   f'<rect x="{x - w / 2}" y="{y - h / 2}" width="{w}" height="{h}" rx="12" fill="url(#{wg})"/>'
                   + "".join(f'<path d="M{x - w / 2 + 20 + k * 70} {y - h / 2 + 30 + (k % 2) * 40} q 15 -10 30 0 q 15 10 30 0" stroke="#ffffff" stroke-width="5" fill="none" opacity="0.6"/>' for k in range(5))
                   + "".join(f'<path d="M{x - w / 2 + k * w / 4} {y - h / 2} L{x - w / 2 + k * w / 4} {y + h / 2}" stroke="#ffffff" stroke-width="3" opacity="0.35"/>' for k in range(1, 4)))


def spoon(x, y, s=1.0):
    return (f'<g transform="translate({x} {y}) scale({s}) rotate(-20)">'
            f'<rect x="-8" y="0" width="16" height="130" rx="8" fill="#c9d2e8" stroke="{INK}" stroke-width="5"/>'
            f'<ellipse cx="0" cy="-20" rx="38" ry="28" fill="#dfe6f6" stroke="{INK}" stroke-width="5"/>'
            + "".join(f'<rect x="{-26 + k * 9}" y="{-34 - (k % 3) * 4}" width="8" height="8" fill="#ffffff" stroke="#b8c2da" stroke-width="1.5" transform="rotate({k * 17} {-22 + k * 9} {-30})"/>' for k in range(6))
            + '</g>')


def shrimp(x, y, s=1.0, color="#ff9a7a"):
    line = _shade(color, -0.55)
    pts = [(60, -10), (40, -36), (0, -44), (-40, -30), (-60, 0), (-50, 24), (-30, 10), (0, 0), (40, 4)]
    return (f'<g transform="translate({x} {y}) scale({s})">'
            f'<path d="{smooth_d(pts)}" fill="{color}" stroke="{line}" stroke-width="5"/>'
            + "".join(f'<path d="M{-30 + k * 18} 0 l -4 22" stroke="{line}" stroke-width="4" stroke-linecap="round"/>' for k in range(5))
            + f'<path d="M56 -20 C 90 -60, 120 -60, 150 -50 M54 -14 C 96 -40, 120 -30, 146 -20" stroke="{line}" stroke-width="3" fill="none"/>'
            + f'<circle cx="44" cy="-24" r="6" fill="{INK}"/><circle cx="46" cy="-26" r="2" fill="#ffffff"/></g>')


def zap(x1, y1, x2, y2, color="#fff36a", amp=16, n=8):
    pts = []
    for k in range(n + 1):
        t = k / n
        px, py = x1 + (x2 - x1) * t, y1 + (y2 - y1) * t
        dx, dy = x2 - x1, y2 - y1
        L = math.hypot(dx, dy) or 1
        o = (amp if k % 2 else -amp) if 0 < k < n else 0
        pts.append((px - dy / L * o, py + dx / L * o))
    d = "M" + " L".join(f"{px:.0f} {py:.0f}" for px, py in pts)
    return neon(f'<path d="{d}" stroke="{color}" stroke-width="8" fill="none" stroke-linejoin="round" stroke-linecap="round"/>', color, 8, 0.9)


def ground_waves(x, y, n=4, color="#fff36a", step=60, spread=120):
    """Arcs travelling through the ground (seen in a cut-away), centred at (x, y), opening to the right."""
    out = ""
    for k in range(n):
        r = 60 + k * step
        out += (f'<path d="M{x + r * math.cos(math.radians(-spread / 2)):.0f} {y + r * math.sin(math.radians(-spread / 2)) * 0.35:.0f} '
                f'A {r} {r * 0.35:.0f} 0 0 1 {x + r * math.cos(math.radians(spread / 2)):.0f} {y + r * math.sin(math.radians(spread / 2)) * 0.35:.0f}" '
                f'stroke="{color}" stroke-width="10" fill="none" stroke-linecap="round" opacity="{0.95 - k * 0.15:.2f}"/>')
    return neon(out, color, 8, 0.8)


# ================================================================ backgrounds used more than once (built once, kept identical)
MEADOW = meadow_pro(1, 800, 44)
SAV = savanna_pro(2, 800)
FOREST = rainforest_pro(3)
MOUNT = mountains_pro(4, 820) + f'<path d="M0 840 C 500 800, 1300 860, 1920 820 V1080 H0 Z" fill="#7cc45a"/>'
RIVER = murky_river(5, 880)
NIGHT = night_forest_pro(6, 900, "night", True, 80)

# ================================================================ s01 hook: a kid in a meadow, an elephant listening with a foot, a catfish window, five sense icons
s01_bg = meadow_pro(11, 820, 46)
save("s01.svg", scene(s01_bg))
char("s01", "s01_ele.svg", lambda f: elephant_pro(420, 900, 0.5, lift=1, spots=True, face=f), "happy", bob=3, period=3.8)
lay("s01", "s01_elel.svg", badge(420, 520, "HEAR WITH YOUR FEET?", 40, GOLD, w=520), on_word="feet", bob=3, period=3.8)
lay("s01", "s01_cat.svg", window(1500, 640, 200, RIVER, catfish_pro(1500, 640, 0.42, buds=True)), bob=4, period=4.2, phase=1)
lay("s01", "s01_catl.svg", badge(1500, 395, "TASTE WITH YOUR BODY?", 40, ICE, w=540), on_word="body", bob=4, period=4.2, phase=1)
char("s01", "s01_kid.svg", lambda f: kid(960, 900, 0.78, "stand", f, KIDA, look=(0, -6)), "happy", bob=3, period=3.4)
for k, (kind, word, lab) in enumerate((("eye", "seeing", "SEE"), ("ear", "hearing", "HEAR"), ("nose", "smelling", "SMELL"),
                                        ("tongue", "tasting", "TASTE"), ("hand", "touching", "TOUCH"))):
    x_ = 560 + k * 200
    lay("s01", f"s01_i{k + 1}.svg", sense_icon_pro(x_, 205, kind, 78) + badge(x_, 318, lab, 30, "#ffffff", w=150),
        on_word=word, bob=4, phase=0.4 * k)
ambient("s01", "sparkles")

# ================================================================ card icons: one sense each, with a question mark (no answers shown)
save("c1.svg", card_icon("#3a6ad0", "#101a4a", sense_icon_pro(960, 540, "eye", 300), question(1430, 420, 170), question(500, 430, 130)))
save("c2.svg", card_icon("#7a3ad0", "#1a0e4a", sense_icon_pro(960, 540, "ear", 300), question(1430, 420, 170), question(500, 430, 130)))
save("c3.svg", card_icon("#2a9a7a", "#0a2a2a", sense_icon_pro(960, 540, "nose", 300), question(1430, 420, 170), question(500, 430, 130)))
save("c4.svg", card_icon("#d04a7a", "#3a0e2a", sense_icon_pro(960, 540, "tongue", 300), question(1430, 420, 170), question(500, 430, 130)))
save("c5.svg", card_icon("#d08a2a", "#3a1a0a", sense_icon_pro(960, 540, "hand", 300), question(1430, 420, 170), question(500, 430, 130)))

# ================================================================ q1 would you rather: eagle eyes or chameleon eyes
wyr("q1.svg", MOUNT, rock_ledge(480, 820, 640, 300) + eagle_pro(480, 830, 0.95, look=(5, 0)),
    FOREST, branch_pro(1000, 720, 1900, 700, 40, seed=2) + chameleon_pro(1460, 710, 1.05, look_front=-10, look_back=200),
    "EAGLE EYES", "CHAMELEON EYES")

# ================================================================ s02 eagle: 4-5 times farther; a rabbit more than a mile away; 5 feet vs 20 feet
s02_bg = mountains_pro(21, 820) + f'<path d="M0 820 C 500 780, 1300 850, 1920 800 V1080 H0 Z" fill="#8fd06a"/>'
rr = random.Random(21)
for k in range(30):
    s02_bg += f'<circle cx="{rr.uniform(700, 1900):.0f}" cy="{rr.uniform(840, 1060):.0f}" r="5" fill="{rr.choice(("#ffffff", "#ffd23f", "#ff9ac8"))}"/>'
s02_bg += rabbit_pro(1560, 880, 0.14, shadow=False)
s02_bg += rock_ledge(330, 760, 760, 360)
save("s02.svg", scene(s02_bg))
char("s02", "s02_eagle.svg", lambda f: eagle_pro(360, 770, 0.95, face=f, look=(6, 2)), "happy", bob=3, period=3.6)
lay("s02", "s02_far.svg", badge(900, 200, "4 TO 5 TIMES FARTHER!", 52, GOLD, w=680), on_word="farther", bob=4)
lay("s02", "s02_line.svg", dashed(560, 360, 1540, 850, "#ffffff", 7), on_word="spot")
lay("s02", "s02_rabbit.svg", magnifier_pro(1420, 520, 150, rabbit_pro(0, 70, 0.62, shadow=False) + '<rect x="-160" y="70" width="320" height="100" fill="#8fd06a"/>', 135)
    + badge(1420, 320, "MORE THAN 1 MILE AWAY!", 40, "#ffffff", w=560), on_word="rabbit", bob=4)
lay("s02", "s02_ft.svg", badge(1000, 720, "YOU: CLEAR AT 5 FEET", 38, "#ffffff", w=480) + badge(1000, 810, "EAGLE: CLEAR AT 20 FEET!", 38, GOLD, w=560),
    on_word="20", bob=3, phase=1)
ambient("s02", "sparkles")

# ================================================================ s03 chameleon: each eye moves by itself; forward and back; both eyes on the bug; zap!
s03_bg = rainforest_pro(31) + branch_pro(-40, 760, 1960, 730, 46, seed=4, leaves=5)
save("s03.svg", scene(s03_bg))
CX, CY, CS = 820, 748, 1.25
char("s03", "s03_cham.svg", lambda f: chameleon_pro(CX, CY, CS, face=f, look_front=-15, look_back=200), "happy", bob=2, period=4.0)
lay("s03", "s03_fwd.svg", badge(1330, 300, "ONE EYE LOOKS FORWARD", 38, GOLD, w=560), on_word="forward", bob=3)
lay("s03", "s03_back.svg", badge(470, 300, "ONE EYE LOOKS BACK!", 38, ICE, w=500), on_word="back", bob=3, phase=1)
bug = firefly_pro(1560, 470, 0.6, glow=False, face="happy", rot=-10)
lay("s03", "s03_bug.svg", bug, on_word="spots", bob=10, period=2.6, sway=4)
# both eyes on the bug: the bug sits up and right of the front eye
ang = math.degrees(math.atan2(470 - (CY - 186 * CS), 1560 - (CX + 236 * CS)))
lay("s03", "s03_both.svg", chameleon_pro(CX, CY, CS, look_front=ang, look_back=ang + 4), on_word="together")
lay("s03", "s03_zap.svg", chameleon_pro(CX, CY, CS, face="joy", look_front=ang, look_back=ang, tongue=0.62,
                                        tongue_angle=math.degrees(math.atan2(470 - (CY - 132 * CS), 1560 - (CX + 296 * CS))))
    + pro_label(1400, 690, "ZAP!", 110, PINK), on_word="zap")
ambient("s03", "motes")

# ================================================================ q2 quiz picture: a bat silhouette under the Moon (no hint either way)
mg = radial([(0, "#fffbe6", 1), (0.55, "#fff2c0", 1), (0.62, "#fff2c0", 0.35), (1, "#fff2c0", 0)])
q2 = (night_forest_pro(12, 920, "night", False, 90) + mg[1] + f'<circle cx="960" cy="500" r="430" fill="url(#{mg[0]})"/>'
      + bat_pro(960, 520, 0.9, "silhouette") + question(960, 560, 200, "#ffffff"))
save("q2.svg", scene(q2))

# ================================================================ q3 would you rather: bat ears or elephant feet
wyr("q3.svg", NIGHT, bat_pro(420, 580, 0.62, face="happy") + sound_waves(680, 560, 3, 40, 44, 0, 60, "#7fd8ff", 10),
    SAV, elephant_pro(1460, 900, 0.62, lift=1, spots=True, trunk="down"), "BAT EARS", "ELEPHANT FEET", "#c9a6ff", GOLD)

# ================================================================ s04 bat: calls too high for people; echoes; a bug in the dark; as thin as a hair
s04_bg = night_forest_pro(41, 900, "night", True, 90)
save("s04.svg", scene(s04_bg))
char("s04", "s04_bat.svg", lambda f: bat_pro(560, 470, 0.68, face=f, look=(6, 0)), "happy", bob=12, period=2.4)
lay("s04", "s04_calls.svg", sound_waves(840, 470, 4, 50, 70, -4, 60, "#7fd8ff", 11), on_word="calls", move=[60, 0], period=2.0)
lay("s04", "s04_high.svg", badge(700, 180, "TOO HIGH FOR PEOPLE TO HEAR", 40, "#7fd8ff", w=680), on_word="high", bob=3)
char("s04", "s04_moth.svg", lambda f: moth_pro(1490, 440, 0.7, face=f, rot=8), "happy", bob=10, period=2.2, sway=4)
lay("s04", "s04_echo.svg", sound_waves(1380, 450, 3, 50, 60, 180, 60, GOLD, 10), on_word="echo", move=[-60, 0])
lay("s04", "s04_find.svg", badge(1380, 650, "FOUND IT IN THE DARK!", 38, GOLD, w=520), on_word="find", bob=3)
lay("s04", "s04_hair.svg", badge(960, 790, "IT CAN FIND SOMETHING AS THIN AS A HAIR!", 38, "#ffffff", w=900), on_word="hair", bob=3, phase=1)
ambient("s04", "sparkles")

# ================================================================ s05 elephants talk in deep rumbles (too low for most people); rumbles travel through the ground
s05_bg = SAV
save("s05.svg", scene(s05_bg))
char("s05", "s05_ea.svg", lambda f: elephant_pro(470, 880, 0.58, face=f, trunk="up", look=(4, 0)), "happy", bob=2, period=4.0)
lay("s05", "s05_rumble.svg", sound_waves(800, 560, 4, 40, 46, -10, 70, "#ffffff", 11), on_word="rumbly", move=[40, 0], period=2.4)
lay("s05", "s05_low.svg", badge(760, 230, "TOO LOW FOR MOST PEOPLE TO HEAR", 40, "#ffffff", w=760), on_word="low", bob=3)
char("s05", "s05_eb.svg", lambda f: elephant_pro(1400, 860, 0.5, face=f, flip=True, look=(-4, 0)), "happy", bob=2, period=4.4, phase=1)
lay("s05", "s05_ground.svg", ground_waves(680, 845, 5, GOLD, 70, 70), on_word="ground", move=[140, 0], period=3.0)
lay("s05", "s05_feet.svg", elephant_pro(1400, 860, 0.5, flip=True, spots=True, look=(-4, 0))
    + badge(1400, 470, "FEELS IT WITH ITS FEET!", 38, GOLD, w=540), on_word="feet", bob=2, period=4.4, phase=1)
ambient("s05", "motes")

# ================================================================ s06 touch spots around the edge of each foot; lifts a foot to listen; friends' rumbles
s06_bg = savanna_pro(6, 820, "sunset", trees=((300, 0.7), (1700, 0.9)))
save("s06.svg", scene(s06_bg))
char("s06", "s06_ele.svg", lambda f: elephant_pro(880, 920, 0.82, face=f, lift=1, spots=False, look=(4, 2)), "happy", bob=2, period=4.0)
lay("s06", "s06_spots.svg", elephant_pro(880, 920, 0.82, lift=1, spots=True, look=(4, 2)) + badge(500, 300, "TOUCH SPOTS!", 46, GOLD, w=420),
    on_word="spots", bob=2, period=4.0)
lay("s06", "s06_lift.svg", badge(1400, 300, "LIFTS A FOOT TO LISTEN", 40, "#ffffff", w=600), on_word="lift", bob=3)
lay("s06", "s06_far.svg", elephant_pro(1560, 800, 0.2, trunk="up") + elephant_pro(1670, 800, 0.16, trunk="down")
    + pro_bubble(1570, 560, "A FRIEND?", 40), on_word="know", bob=3)
ambient("s06", "motes")

# ================================================================ q4 would you rather: a dog's nose or a snake's tongue
wyr("q4.svg", meadow_pro(14, 800, 30), dog_pro(470, 900, 0.82, pose="sniff", sniff_lines=True),
    savanna_pro(15, 800, trees=((1200, 0.7), (1800, 0.9))), snake_pro(1440, 860, 1.0, scent=True), "DOG NOSE", "SNAKE TONGUE", GOLD, LIME)

# ================================================================ s07 dog: 6 million vs 300 million smell sensors (50 times); a teaspoon of sugar in two pools; wiggly nostrils
s07_bg = meadow_pro(17, 820, 30)
save("s07.svg", scene(s07_bg))
char("s07", "s07_dog.svg", lambda f: dog_pro(560, 930, 0.95, pose="sniff", sniff_lines=True, wag=0.5), "happy", bob=2, period=3.0, sway=1)
lay("s07", "s07_you.svg", sense_icon_pro(1110, 300, "nose", 66) + badge(1380, 300, "YOU: ABOUT 6 MILLION", 36, "#ffffff", w=460),
    on_word="inside", bob=3)
lay("s07", "s07_dogn.svg", badge(1380, 400, "DOG: UP TO 300 MILLION!", 40, GOLD, w=580), on_word="300", bob=3, phase=1)
lay("s07", "s07_50.svg", pro_label(1380, 520, "UP TO 50 TIMES MORE!", 64, LIME), on_word="50", bob=4)
lay("s07", "s07_pools.svg", pool(1230, 690, 300, 120) + pool(1580, 690, 300, 120) + spoon(1405, 590, 0.55)
    + badge(1405, 820, "1 TEASPOON IN 2 POOLS!", 36, ICE, w=520), on_word="teaspoon", bob=3)
lay("s07", "s07_nost.svg", pro_bubble(720, 330, "LEFT? RIGHT?", 44), on_word="wiggle", bob=4)
ambient("s07", "sparkles")

# ================================================================ s08 snake: catches smells with its tongue; the smelling spot in the roof of its mouth; two tips = left or right
s08_bg = savanna_pro(18, 820, trees=((240, 0.8), (1650, 0.7)))
save("s08.svg", scene(s08_bg))
SX, SY, SS = 760, 900, 1.15
char("s08", "s08_snake.svg", lambda f: snake_pro(SX, SY, SS, face=f, tongue=True, look=(6, 0)), "happy", bob=3, period=3.2)
tx, ty = SX + (262 + 104) * SS, SY + (-250 + 14) * SS
sc = ""
rr = random.Random(8)
for k in range(16):
    side = -1 if k % 2 else 1
    px = tx + 130 + rr.uniform(0, 300)
    py = ty + side * (20 + rr.uniform(0, 90))
    sc += f'<circle cx="{px:.0f}" cy="{py:.0f}" r="{rr.uniform(8, 13):.0f}" fill="{"#c58aff" if side < 0 else "#7fe0ff"}" opacity="0.9"/>'
lay("s08", "s08_scent.svg", sc, on_word="catching", move=[-70, 0], period=2.6)
lay("s08", "s08_smell.svg", badge(1240, 190, "IT SMELLS WITH ITS TONGUE!", 40, LIME, w=640), on_word="smells", bob=3)
MX, MY = SX + 330 * SS, SY - 224 * SS   # the snake's mouth: its smelling spot is in the roof of the mouth
lay("s08", "s08_roof.svg", badge(MX - 40, SY - 520, "SMELLING SPOT IN ITS MOUTH", 34, "#ffffff", w=560)
    + f'<path d="M{MX - 40:.0f} {SY - 488:.0f} C {MX - 40:.0f} {SY - 420:.0f}, {MX + 60:.0f} {MY - 90:.0f}, {MX + 6:.0f} {MY - 6:.0f}" stroke="#ffffff" stroke-width="8" fill="none" stroke-linecap="round"/>'
    + f'<circle cx="{MX:.0f}" cy="{MY:.0f}" r="11" fill="{GOLD}" stroke="{INK}" stroke-width="4"/>', on_word="roof", bob=2)
lay("s08", "s08_side.svg", badge(tx + 250, ty + 170, "2 TIPS: WHICH SIDE SMELLS MORE?", 34, LIME, w=660), on_word="tips", bob=3)
lay("s08", "s08_flick.svg", pro_label(560, 360, "FLICK, FLICK!", 84, PINK), on_word="way", bob=4)
ambient("s08", "motes")

# ================================================================ q5 would you rather: butterfly feet or a catfish body
wyr("q5.svg", meadow_pro(19, 760, 30), leaf_pro(480, 860, 4.2, "#4fb84a", 0) + butterfly_pro(480, 840, 0.95, feet_glow=True),
    RIVER, catfish_pro(1450, 600, 0.8, buds=True), "BUTTERFLY FEET", "CATFISH BODY", GOLD, ICE)

# ================================================================ s09 butterfly: taste sensors on its feet; tastes a leaf by standing on it; a mother drums on leaves
s09_bg = meadow_pro(29, 820, 50, sky=("#a98cff", "#ffe0f0"))
s09_bg += leaf_pro(1000, 820, 7.2, "#4fb84a", -4)
save("s09.svg", scene(s09_bg))
char("s09", "s09_fly.svg", lambda f: butterfly_pro(1000, 800, 1.1, "orange", f), "happy", bob=4, period=3.0)
lay("s09", "s09_feet.svg", butterfly_pro(1000, 800, 1.1, "orange", feet_glow=True) + badge(1000, 250, "TASTE SENSORS ON ITS FEET!", 44, GOLD, w=760),
    on_word="sensors", bob=4, period=3.0)
lay("s09", "s09_yum.svg", pro_bubble(1500, 420, "TASTES THE LEAF!", 40), on_word="standing", bob=4)
lay("s09", "s09_drum.svg", butterfly_pro(420, 840, 0.55, "pink", drum=True, rot=-4) + pro_label(420, 520, "TAP, TAP!", 64, PINK),
    on_word="drums", bob=3)
ambient("s09", "sparkles")

# ================================================================ q6 quiz picture: a mother butterfly drumming on a leaf, with question marks (no eggs shown)
q6 = meadow_pro(16, 820, 36) + leaf_pro(960, 800, 7.0, "#5ac04a", 6) + butterfly_pro(960, 780, 1.0, "pink", drum=True)
q6 += question(500, 420, 180) + question(1420, 400, 150, "#ffffff")
save("q6.svg", scene(q6))

# ================================================================ s10 catfish: taste buds all over; 100,000+ (up to 175,000); you: about 10,000; swimming tongues
s10_bg = murky_river(10, 880)
save("s10.svg", scene(s10_bg))
char("s10", "s10_fish.svg", lambda f: catfish_pro(900, 560, 1.05, face=f, look=(4, 0)), "happy", bob=8, period=3.4)
lay("s10", "s10_buds.svg", catfish_pro(900, 560, 1.05, buds=True, look=(4, 0)) + badge(900, 170, "TASTE BUDS ALL OVER!", 46, GOLD, w=600),
    on_word="buds", bob=8, period=3.4)
lay("s10", "s10_most.svg", badge(430, 840, "MOST: OVER 100,000!", 40, "#ffffff", w=480), on_word="most", bob=3)
lay("s10", "s10_big.svg", badge(1010, 840, "BIG ONES: UP TO 175,000!", 40, GOLD, w=580), on_word="big", bob=3, phase=1)
lay("s10", "s10_you.svg", sense_icon_pro(1460, 330, "tongue", 70) + badge(1460, 450, "YOU: ABOUT 10,000", 34, "#ffffff", w=400),
    on_word="born", bob=3)
lay("s10", "s10_swim.svg", pro_label(1340, 720, "SWIMMING TONGUE!", 70, PINK), on_word="swimming", bob=4)
ambient("s10", "bubbles", "rays")

# ================================================================ q7 quiz picture: the mole's star nose hidden behind a "?"
q7 = soil_section(27, 330, 800) + star_mole_pro(900, 790, 1.35, nose_hidden=True)
save("q7.svg", scene(q7))

# ================================================================ q8 would you rather: a star nose or a platypus bill
wyr("q8.svg", soil_section(28, 330, 820), star_mole_pro(430, 810, 1.0, look=(4, 0)),
    ocean("#7fe0ff", "#2a9ad0", "#0b4a7a") + seabed(900, "#e8cfa0", "#b8945a", 8), platypus_pro(1400, 640, 0.95, pose="swim", face="joy"),
    "STAR NOSE", "PLATYPUS BILL", PINK, ICE)

# ================================================================ s11 star nose: wet ground; 25,000 touch bumps; up to 10 touches a second; one-eighth of a second
s11_bg = soil_section(31, 330, 820)
save("s11.svg", scene(s11_bg))
char("s11", "s11_mole.svg", lambda f: star_mole_pro(760, 810, 1.45, face=f, look=(4, 0)), "happy", bob=2, period=3.2)
lay("s11", "s11_wet.svg", badge(560, 160, "WET, MUDDY GROUND", 40, "#ffffff", w=460), on_word="wet", bob=3)
lay("s11", "s11_glow.svg", star_mole_pro(760, 810, 1.45, glow=True, look=(4, 0)) + badge(1380, 420, "25,000 TOUCH BUMPS!", 42, PINK, w=540),
    on_word="bumps", bob=2, period=3.2)
lay("s11", "s11_ten.svg", badge(1380, 540, "UP TO 10 TOUCHES A SECOND", 36, GOLD, w=600), on_word="every", bob=3)
lay("s11", "s11_clock.svg", clock_pro(1520, 230, 90, 12, 0, wedge=(0, 7.5, GOLD), color="#ff8a3d", face="happy")
    + badge(1260, 250, "1/8 OF A SECOND!", 36, "#ffffff", w=400), on_word="fastest", bob=3)
lay("s11", "s11_gulp.svg", pro_label(1560, 760, "GULP!", 90, LIME), on_word="gulp", bob=4)
ambient("s11", "motes")

# ================================================================ s12 the mole sniffs underwater by blowing bubbles
s12_bg = ocean("#8ae0d8", "#2f9aa8", "#0f4a5a") + far_reef(760, "#2a7a7a", 12, 6, 0.6) + seabed(880, "#c8a878", "#8a6a42", 12)
s12_bg += "".join(seaweed(x_, 900, h_, 0.9, c_) for x_, h_, c_ in ((160, 420, "#3cc47c"), (1760, 380, "#2fae6a"), (1600, 300, "#4fd08a")))
save("s12.svg", scene(s12_bg))
char("s12", "s12_mole.svg", lambda f: star_mole_pro(860, 880, 1.3, face=f, bubble=True, look=(4, -2)), "happy", bob=6, period=3.0)
lay("s12", "s12_fun.svg", badge(960, 170, "HERE'S THE FUN PART!", 44, GOLD, w=560), on_word="fun", bob=3)
lay("s12", "s12_sniff.svg", pro_bubble(1480, 420, "SNIFF BUBBLES!", 46), on_word="bubbles", bob=4)
ambient("s12", "bubbles", "rays")

# ================================================================ s13 platypus: eyes, ears and nose shut; the bill feels touches; about 40,000 electric sensors; a sixth sense
s13_bg = ocean("#6fd8ff", "#1f8ad0", "#0a3a72") + far_reef(780, "#2a6aa8", 13, 6, 0.6) + seabed(900, "#e8cfa0", "#b8945a", 13)
s13_bg += "".join(seaweed(x_, 920, h_, 0.9, c_) for x_, h_, c_ in ((120, 380, "#3cc47c"), (1820, 420, "#2fae6a")))
save("s13.svg", scene(s13_bg))
lay("s13", "s13_platy.svg", platypus_pro(760, 600, 1.15, pose="swim", face="joy"), bob=8, period=3.2)
lay("s13", "s13_shut.svg", badge(700, 170, "EYES, EARS AND NOSE: SHUT!", 42, "#ffffff", w=700), on_word="closes", bob=3)
lay("s13", "s13_shrimp.svg", shrimp(1500, 640, 1.1), on_word="food", bob=6, period=2.4, sway=3)
lay("s13", "s13_zap.svg", zap(1380, 620, 1250, 560, GOLD, 16, 6) + zap(1400, 660, 1260, 640, GOLD, 12, 6), on_word="electric", twinkle=0.25)
lay("s13", "s13_spots.svg", badge(1250, 830, "ABOUT 40,000 ELECTRIC SENSORS!", 38, GOLD, w=760), on_word="special", bob=3)
lay("s13", "s13_sixth.svg", pro_label(1420, 380, "SIXTH SENSE!", 80, ICE), on_word="sixth", bob=4)
ambient("s13", "bubbles", "rays")

# ================================================================ s14 recap: five senses, ten animals
s14_bg = rect_fill(radial([(0, "#3a5ad0", 1), (1, "#0e1240", 1)], cx=0.5, cy=0.45, r=0.8)) + glow_stars(60, 14, 1000)
save("s14.svg", scene(s14_bg))
cols = [
    ("eye", "eagle", MOUNT, lambda x_, y_: eagle_pro(x_ - 12, y_ + 88, 0.36), FOREST, lambda x_, y_: chameleon_pro(x_ - 8, y_ + 34, 0.36, look_front=-10, look_back=200)),
    ("ear", "bat", NIGHT, lambda x_, y_: bat_pro(x_, y_ + 22, 0.24), SAV, lambda x_, y_: elephant_pro(x_ - 20, y_ + 72, 0.22, lift=1, spots=True)),
    ("nose", "dog", MEADOW, lambda x_, y_: dog_pro(x_ - 26, y_ + 72, 0.28), SAV, lambda x_, y_: snake_pro(x_ - 12, y_ + 44, 0.26)),
    ("tongue", "butterfly", MEADOW, lambda x_, y_: butterfly_pro(x_, y_ + 80, 0.36, feet_glow=True), RIVER, lambda x_, y_: catfish_pro(x_, y_ - 6, 0.26, buds=True)),
    ("hand", "star", soil_section(9, 330, 820), lambda x_, y_: star_mole_pro(x_ - 6, y_ + 42, 0.32), RIVER, lambda x_, y_: platypus_pro(x_ - 14, y_ + 34, 0.3, pose="swim", face="joy")),
]
for k, (kind, word, bga, fa, bgb, fb) in enumerate(cols):
    x_ = 260 + k * 350
    col = sense_icon_pro(x_, 230, kind, 90)
    col += window(x_, 470, 110, bga, fa(x_, 470), ring="#ffffff")
    col += window(x_, 730, 110, bgb, fb(x_, 730), ring="#ffffff")
    lay("s14", f"s14_{k + 1}.svg", col, on_word=word, bob=3, phase=0.4 * k)
ambient("s14", "sparkles")

# ================================================================ s15 payoff: no wrong answer; your five senses are super too
s15_bg = meadow_pro(25, 820, 50, sky=("#ffb27a", "#fff0c8"), rainbow=True)
save("s15.svg", scene(s15_bg))
lay("s15", "s15_ele.svg", window(330, 470, 170, SAV, elephant_pro(330, 560, 0.36, lift=1, spots=True)) + badge(330, 690, "ELEPHANT FEET?", 36, GOLD, w=380),
    on_word="elephant", bob=4)
lay("s15", "s15_cat.svg", window(1590, 470, 170, RIVER, catfish_pro(1590, 470, 0.36, buds=True)) + badge(1590, 690, "CATFISH BODY?", 36, ICE, w=380),
    on_word="catfish", bob=4, phase=1)
char("s15", "s15_ka.svg", lambda f: kid(820, 900, 0.72, "wave", f, KIDA, look=(2, -4)), "happy", bob=3, period=3.4)
char("s15", "s15_kb.svg", lambda f: kid(1090, 900, 0.7, "stand", f, KIDB, look=(-2, -4)), "joy", bob=3, period=3.8, phase=1)
lay("s15", "s15_wrong.svg", badge(960, 150, "NO WRONG ANSWER!", 52, GOLD, w=560), on_word="wrong", bob=3)
lay("s15", "s15_super.svg", "".join(sense_icon_pro(560 + k * 200, 300, kd, 62) for k, kd in enumerate(("eye", "ear", "nose", "tongue", "hand")))
    + badge(960, 410, "YOUR 5 SENSES ARE SUPER TOO!", 40, "#ffffff", w=720), on_word="super", bob=3)
char("s15", "s15_zoomy.svg", lambda f: zoomy_pro(1500, 150, 0.4, -14, f, look=(-6, 2)), "happy", bob=8, period=2.6)
ambient("s15", "sparkles")

# ================================================================ thumbnail: a big elephant lifting a glowing foot, ground waves, on the right (the text goes left)
th = savanna_pro(99, 800, trees=((240, 0.6), (700, 0.5)))
th += ground_waves(260, 990, 5, GOLD, 90, 70)
th += elephant_pro(820, 1010, 1.0, lift=1, spots=True, trunk="up", face="surprised", look=(-4, -2))
save("thumb.svg", scene(th))

json.dump(LAYERS, open(os.path.join(HERE, "layers.json"), "w"), indent=1)
print("scenes:", len([f for f in os.listdir(OUT) if not f.endswith("_blink.svg")]), "files,", len(LAYERS), "scenes with layers")
