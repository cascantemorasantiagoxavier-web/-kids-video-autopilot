"""Artwork for 2026-12-12 (quiz: what color were dinosaurs? five real color clues), pro style with animated layers.
Run from the repo root:  python3 plans/2026-12-12/build_art.py
Writes scenes/*.svg and layers.json (the moving parts of each scene, merged into plan.json by make_plan.py).
New reusable svgkit pieces used here (DINOSAUR COLORS section): feathered_dino_pro (sino / anchi / micro / caihong in
their science-based colours, plus silhouette, fossil, outline and green palettes; stand or glide; folded or open
wings), sauropod_pro (a young long-necked dinosaur, speckled or plain), trex_pro (friendly, also a coloring-book
outline with question marks), melanosome_pro (sausage, meatball, pancake colour packets), feather_pro, crayon_pro,
coloring_page_pro, crow_pro, hummingbird_pro, chicken_pro (spangled), dino_track_pro, bone_pro, fossil_slab_pro,
fern_pro, cycad_pro, and places prehistoric_pro (open / forest / dusk, lake), dig_site_pro, lab_pro, kids_room_pro.
"""
import json
import math
import os
import random
import sys

sys.path.insert(0, os.getcwd())
from tools.svgkit import *  # noqa: E402,F403
from tools.svgkit import _shade, _hex_pts  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "scenes")
os.makedirs(OUT, exist_ok=True)
for f in os.listdir(OUT):
    os.remove(os.path.join(OUT, f))
LAYERS = {}
INK = "#1b1d3a"
GOLD = "#ffd23f"
ICE = "#9fe0ff"
RUST = "#ff9a5a"
PINK = "#ff9ac8"
LIME = "#b8ff8a"

KIDA = dict(skin="brown", hair="black", hair_style="puffs", suit="#38c8ff", accent="#ffd23f")
KIDB = dict(skin="light", hair="red", hair_style="short", suit="#ff8a3d", accent="#4dff88")
SCIA = dict(skin="tan", hair="brown", hair_style="bob", suit="#ffffff", accent="#38c8ff")
SCIB = dict(skin="brown", hair="black", hair_style="short", suit="#f4f6ff", accent="#ff5a6e")

_n = [0]


def fresh(bg):
    """Reuse a prebuilt background inside a new document without id clashes."""
    _n[0] += 1
    return uniq_ids(bg, f"u{_n[0]}_")


def kid(x, y, s, pose="stand", face="happy", who=None, look=(0, 0), flip=False, shadow=True, adult=False):
    return astronaut_pro(x, y, s, pose, face, flip=flip, look=look, shadow=shadow, helmet=False, adult=adult, **(who or KIDA))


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


def pointer(x1, y1, x2, y2, color="#ffffff", w=9):
    """A soft curved pointer line with a dot at the end (from a label to the thing it names)."""
    mx, my = (x1 + x2) / 2 + (y2 - y1) * 0.15, (y1 + y2) / 2 - (x2 - x1) * 0.15
    return (f'<path d="M{x1} {y1} Q {mx:.0f} {my:.0f} {x2} {y2}" stroke="{INK}" stroke-width="{w + 7}" fill="none" stroke-linecap="round"/>'
            f'<path d="M{x1} {y1} Q {mx:.0f} {my:.0f} {x2} {y2}" stroke="{color}" stroke-width="{w}" fill="none" stroke-linecap="round"/>'
            f'<circle cx="{x2}" cy="{y2}" r="14" fill="{color}" stroke="{INK}" stroke-width="6"/>')


def packets(kind, n, w, h, seed=1, color=None, s=0.35):
    """A field of colour packets in a w x h box centred on (0, 0)."""
    rr = random.Random(seed)
    out = ""
    for k in range(n):
        out += melanosome_pro(rr.uniform(-w / 2, w / 2), rr.uniform(-h / 2, h / 2), kind, s * rr.uniform(0.85, 1.1),
                              rr.uniform(-40, 40) if kind != "meatball" else 0, color)
    return out


def barbs(color="#e9dcc0", line="#b8a888", n=9):
    """Feather barbs filling a big circle view (drawn around 0, 0)."""
    out = f'<rect x="-600" y="-600" width="1200" height="1200" fill="{color}"/>'
    out += '<path d="M-600 40 L600 -40" stroke="#a89878" stroke-width="22"/>'
    for k in range(-n, n + 1):
        out += f'<path d="M{k * 70} 0 L{k * 70 - 160} -420" stroke="{line}" stroke-width="10" opacity="0.6"/>'
        out += f'<path d="M{k * 70} 0 L{k * 70 - 160} 420" stroke="{line}" stroke-width="10" opacity="0.6"/>'
    return out


# ---------------------------------------------------------------- shared backgrounds
OPEN = prehistoric_pro(3, 820, "open")
OPEN += fern_pro(140, 860, 0.9, "#4aa04a", 7, 3) + cycad_pro(1790, 860, 0.9) + fern_pro(1640, 880, 0.6, "#3f8a3f", 6, 4)
FOREST = prehistoric_pro(5, 830, "forest")
FOREST += fern_pro(260, 880, 1.0, "#3f9a4a", 8, 5) + fern_pro(1700, 880, 0.9, "#4aa04a", 7, 6) + cycad_pro(1450, 860, 0.7)
LAKE = prehistoric_pro(7, 820, "open", lake=True)
LAKE += cycad_pro(170, 860, 0.85) + fern_pro(1760, 870, 0.8, "#4aa04a", 7, 8)
DUSK = prehistoric_pro(9, 830, "dusk")
DUSK += fern_pro(200, 880, 0.9, "#4a8a3a", 7, 9) + cycad_pro(1720, 860, 0.8, "#4a8a3a")
LAB = lab_pro(1, desk_y=800)
ROOM = kids_room_pro(1, table_y=800)
DIG = dig_site_pro(2)

# ================================================================ s01 hook: before you color your next dinosaur, stop!
s01_bg = fresh(ROOM)
s01_bg += coloring_page_pro(700, 420, 820, 540, trex_pro(-30, 250, 0.6, "green"), rot=-3)
s01_bg += crayon_pro(520, 880, 0.55, "#4dc96a", -6) + crayon_pro(880, 900, 0.5, "#9aa0aa", 10) + crayon_pro(1180, 870, 0.5, "#ff5a6e", -18)
save("s01.svg", scene(s01_bg))
char("s01", "s01_kid.svg", lambda f: kid(1470, 1010, 0.82, "point", f, KIDA, look=(-5, -2), flip=True), "surprised", bob=3, period=3.4)
lay("s01", "s01_stop.svg", badge(1470, 300, "STOP!", 80, "#ff5a6e", ink="#ffffff", w=330), on_word="stop", bob=3)
lay("s01", "s01_green.svg", pro_label(430, 230, "GREEN?", 84, "#7dff6a"), on_word="green", bob=4)
lay("s01", "s01_gray.svg", pro_label(1000, 290, "GRAY?", 84, "#d9dde6"), on_word="gray", bob=4, phase=1)
lay("s01", "s01_q.svg", question(1180, 470, 200), on_word="really", bob=8, period=2.6, sway=3)
lay("s01", "s01_five.svg", badge(960, 120, "5 MYSTERY DINOS!", 60, GOLD, w=620), on_word="five", bob=3)
char("s01", "s01_zoomy.svg", lambda f: zoomy_pro(1720, 150, 0.36, -14, f, look=(-6, 2)), "happy", bob=8, period=2.6, phase=1)
ambient("s01", "sparkles")

# ================================================================ s02 the problem: bones don't show colour; people guessed
s02_bg = fresh(DIG)
s02_bg += bone_pro(470, 620, 0.9, rot=-8) + bone_pro(770, 690, 0.6, rot=28) + bone_pro(280, 700, 0.55, kind="claw", rot=15)
s02_bg += cloud_pro(1020, 420, 860, seed=4, tone="day")
save("s02.svg", scene(s02_bg))
char("s02", "s02_kid.svg", lambda f: kid(560, 1010, 0.78, "point", f, KIDB, look=(-4, -3), flip=True), "curious", bob=3, period=3.6)
lay("s02", "s02_g.svg", trex_pro(800, 360, 0.3, "green", shadow=False) + pro_label(800, 410, "GREEN?", 54, "#7dff6a"), on_word="green", bob=4)
lay("s02", "s02_b.svg", trex_pro(1040, 360, 0.3, "fossil", shadow=False) + pro_label(1040, 410, "BROWN?", 54, RUST), on_word="brown", bob=4, phase=0.6)
lay("s02", "s02_s.svg", trex_pro(1280, 360, 0.3, "crayon", shadow=False) + pro_label(1280, 410, "SPOTTY?", 54, PINK), on_word="spotty", bob=4, phase=1.2)
rept = (f'<ellipse cx="1540" cy="830" rx="250" ry="60" fill="#c8804a" stroke="#6a3a1a" stroke-width="7"/>'
        + snake_pro(1500, 830, 0.42, "green", look=(3, 0)) + branch_pro(1380, 690, 1760, 650, 26, leaves=2, seed=3)
        + chameleon_pro(1580, 670, 0.42, "green"))
lay("s02", "s02_rept.svg", rept + badge(1560, 470, "LIZARDS? SNAKES?", 44, GOLD, w=480), on_word="lizards", bob=3)
ambient("s02", "motes")

# ================================================================ s03 feathered fossils; birds are dinosaurs
s03_bg = fresh(FOREST)
save("s03.svg", scene(s03_bg))
lay("s03", "s03_slab.svg", fossil_slab_pro(600, 540, 860, 520, feathered_dino_pro(30, 210, 0.5, "anchi", "fossil", shadow=False), rot=-4),
    on_word="fossils", bob=2)
lay("s03", "s03_feath.svg", pro_label(600, 230, "FEATHERS!", 90, GOLD), on_word="feathers", bob=4)
lay("s03", "s03_branch.svg", branch_pro(1220, 640, 1780, 606, 34, leaves=3, seed=4), on_word="birds")
char("s03", "s03_crow.svg", lambda f: crow_pro(1460, 636, 0.75, face=f, look=(-4, 0), shadow=False), "happy", on_word="birds", bob=3, period=3.2)
char("s03", "s03_hum.svg", lambda f: hummingbird_pro(1630, 330, 0.75, face=f, flip=True, look=(-3, 0)), "happy", on_word="birds", delay=0.3, bob=10, period=1.6)
lay("s03", "s03_birds.svg", badge(1450, 790, "BIRDS ARE DINOSAURS!", 48, ICE, w=600), on_word="too", bob=3)
ambient("s03", "motes")

# ================================================================ s04 microscopes find colour packets (melanosomes)
s04_bg = fresh(LAB) + microscope_pro(360, 900, 0.85, "#38c8ff")
save("s04.svg", scene(s04_bg))
view = barbs() + packets("sausage", 22, 900, 700, 3, s=0.32) + packets("meatball", 18, 900, 700, 4, s=0.3)
lay("s04", "s04_view.svg", f'<path d="M420 360 Q 800 200 1030 400" stroke="#ffffff" stroke-width="8" stroke-dasharray="4 18" fill="none" stroke-linecap="round"/>'
    + disc(1300, 430, 290, f'<g transform="translate(1300 430)">{view}</g>', bg="#e9dcc0"), on_word="microscopes", bob=2)
lay("s04", "s04_mel.svg", badge(1300, 800, "MELANOSOMES", 58, GOLD, w=520), on_word="melanosomes", bob=3)
hair = (f'<rect x="150" y="110" width="620" height="150" rx="30" fill="#ffffff" stroke="{INK}" stroke-width="6" opacity="0.95"/>'
        f'<rect x="170" y="150" width="580" height="64" rx="32" fill="#7a4a2a" stroke="#3a1a0a" stroke-width="5"/>'
        + "".join(f'<circle cx="{182 + k * 5.6:.1f}" cy="182" r="2.5" fill="#ffd23f"/>' for k in range(100))
        + pro_label(460, 128, "100 PACKETS = 1 HAIR WIDE", 36, GOLD))
lay("s04", "s04_hair.svg", hair, on_word="hair", bob=3)
lay("s04", "s04_melanin.svg", badge(800, 330, "FULL OF MELANIN", 44, PINK, w=440) + pointer(1000, 360, 1110, 420, PINK), on_word="melanin", bob=3, phase=1)
ambient("s04", "motes")

# ================================================================ s05 the shape trick
s05_bg = rect_fill(radial([(0, "#fff4e0", 1), (0.7, "#f6d6b8", 1), (1, "#d8a888", 1)], cx=0.5, cy=0.45, r=0.75))
s05_bg += "".join(f'<path d="M{k * 160 - 200} 1080 L{k * 160 + 200} 0" stroke="#e8c4a0" stroke-width="18" opacity="0.5"/>' for k in range(14))
s05_bg += f'<g opacity="0.18">{feather_pro(960, 1180, 2.6, 30, "#c8673a")}</g>'
s05_bg += sparkle(250, 230, 30) + sparkle(1700, 200, 26) + sparkle(1180, 820, 22)
save("s05.svg", scene(s05_bg))
lay("s05", "s05_clue.svg", badge(960, 130, "THE SHAPE IS A CLUE!", 58, GOLD, w=680), on_word="clue", bob=3)
lay("s05", "s05_saus.svg", melanosome_pro(450, 390, "sausage", 1.7, face="happy") + pro_label(450, 600, "LONG = BLACK", 64, "#ffffff"),
    on_word="sausages", bob=6, period=2.8)
lay("s05", "s05_meat.svg", melanosome_pro(1000, 390, "meatball", 1.65, face="happy") + pro_label(1000, 600, "ROUND = RUSTY", 64, RUST),
    on_word="meatballs", bob=6, period=2.8, phase=0.8)
mix = (melanosome_pro(620, 740, "sausage", 0.85, face="joy") + melanosome_pro(850, 740, "meatball", 0.9, face="joy")
       + pro_label(735, 860, "MIX = GRAYS + BROWNS", 50, "#d9dde6"))
lay("s05", "s05_mix.svg", mix, on_word="mix", bob=4, phase=0.4)
lay("s05", "s05_white.svg", feather_pro(1500, 660, 1.1, 18, "#f6f7fa", line="#7a8094") + pro_label(1500, 820, "NO PACKETS = WHITE", 52, "#ffffff"),
    on_word="white", bob=5, sway=3, anchor=[0.78, 0.6])
ambient("s05", "sparkles")

# ================================================================ s06 checking against birds alive today
s06_bg = meadow_pro(6, 820, 30)
save("s06.svg", scene(s06_bg))
char("s06", "s06_crow.svg", lambda f: crow_pro(430, 860, 1.0, face=f, look=(4, 0)), "happy", bob=3, period=3.4)
lay("s06", "s06_birds.svg", badge(450, 420, "A BIRD TODAY", 44, ICE, w=380), on_word="birds", bob=3)
lay("s06", "s06_cf.svg", feather_pro(700, 800, 0.7, -12, "#1c2030", line="#04050a", sheen=("#1c2030", "#3d5aa8", "#1c2030"))
    + disc(800, 300, 150, f'<g transform="translate(800 300)">{barbs("#3a3a48", "#22222c", 6)}{packets("sausage", 14, 300, 300, 5, s=0.3)}</g>', bg="#3a3a48"),
    on_word="crow's", bob=3)
lay("s06", "s06_ff.svg", fossil_slab_pro(1480, 720, 440, 330, feather_pro(0, 140, 0.55, -8, "#b5a07c", line="#6e5c42"))
    + disc(1420, 300, 150, f'<g transform="translate(1420 300)">{barbs()}{packets("sausage", 14, 300, 300, 6, s=0.3)}</g>', bg="#e9dcc0"),
    on_word="fossil", bob=3, phase=1)
lay("s06", "s06_eq.svg", '<g><rect x="1050" y="262" width="110" height="26" rx="13" fill="#ffd23f" stroke="#1b1d3a" stroke-width="6"/><rect x="1050" y="312" width="110" height="26" rx="13" fill="#ffd23f" stroke="#1b1d3a" stroke-width="6"/></g>' + badge(1105, 490, "SAME SHAPE!", 46, GOLD, w=360), on_word="just", bob=4)
lay("s06", "s06_match.svg", badge(1060, 590, "PROBABLY BLACK!", 46, "#ffffff", w=420), on_word="probably", bob=3)
ambient("s06", "sparkles")

# ================================================================ q1 quiz: round packets -> what colour? (packets drawn grey: shape only)
q1 = fresh(LAB) + '<rect width="1920" height="1080" fill="#1d1f4a" opacity="0.35"/>'
q1 += magnifier_pro(900, 500, 340, barbs("#f0ece4", "#c8c2b4") + packets("meatball", 26, 640, 640, 9, color="plain", s=0.42), 40)
q1 += question(1500, 300, 220) + question(330, 330, 150)
save("q1.svg", scene(q1))

# ================================================================ cards: mystery dinosaurs (footprints, no colours that give anything away)
for k, (b1, b2) in enumerate((("#e0782c", "#4a1a08"), ("#6a7aa0", "#151a2e"), ("#3a5ad0", "#0a1240"), ("#a04ad0", "#24083a"), ("#2a9a8a", "#062a28"))):
    kind = "round" if k == 4 else "three"
    paths = [[(520, 800, 40), (760, 680, 50), (1000, 600, 40), (1240, 470, 50)],
             [(460, 640, 80), (700, 720, 100), (940, 640, 80), (1180, 720, 100)],
             [(600, 860, 20), (720, 650, 30), (900, 480, 20), (1060, 300, 30)],
             [(480, 520, 120), (720, 600, 140), (960, 700, 120), (1200, 780, 140)],
             [(520, 800, 40), (760, 680, 50), (1000, 600, 40), (1240, 470, 50)]][k]
    tr = "".join(dino_track_pro(px, py, 0.9 if kind == "three" else 0.75, rot=rt + (6 if j % 2 else -6), color="#f6e6c8", kind=kind)
                 for j, (px, py, rt) in enumerate(paths))
    save(f"c{k + 1}.svg", card_icon(b1, b2, tr, question(1420, 560, 280), pro_label(560, 340, f"#{k + 1}", 200, GOLD)))

# ================================================================ q2 quiz: mystery dinosaur 1 (Sinosauropteryx silhouette)
q2 = fresh(OPEN) + '<rect width="1920" height="1080" fill="#ffffff" opacity="0.25"/>'
q2 += feathered_dino_pro(1120, 900, 0.95, "sino", "silhouette") + question(420, 360, 200) + question(1600, 260, 160)
save("q2.svg", scene(q2))

# ================================================================ s07 Sinosauropteryx: rusty back, striped tail
s07_bg = prehistoric_pro(17, 820, "morning") + fern_pro(150, 870, 0.9, "#6a9a3a", 7, 17) + cycad_pro(1780, 860, 0.85, "#6a9a3a")
save("s07.svg", scene(s07_bg))
char("s07", "s07_sino.svg", lambda f: feathered_dino_pro(1080, 900, 1.0, "sino", face=f, look=(3, 0)), "happy", bob=3, period=3.6)
lay("s07", "s07_2010.svg", badge(1470, 190, "2010", 80, GOLD, w=300), on_word="2010", bob=3)
lay("s07", "s07_meat.svg", disc(400, 330, 140, f'<g transform="translate(400 330)">{barbs("#f2d2b0", "#d0a070", 5)}{packets("meatball", 12, 280, 280, 7, s=0.32)}</g>', bg="#f2d2b0")
    + pointer(450, 460, 540, 600, "#ffffff"), on_word="meatball", bob=3)
lay("s07", "s07_stripes.svg", pro_label(660, 760, "RUSTY + WHITE STRIPES!", 60, RUST), on_word="stripes", bob=4)
ambient("s07", "motes")

# ================================================================ s08 bandit mask, dark back + light belly = camouflage
s08_bg = fresh(OPEN)
save("s08.svg", scene(s08_bg))
char("s08", "s08_sino.svg", lambda f: feathered_dino_pro(820, 1180, 1.6, "sino", face=f, look=(3, 1), shadow=False), "happy", bob=3, period=3.8)
lay("s08", "s08_ferns.svg", fern_pro(260, 1090, 1.3, "#3f9a4a", 8, 11) + fern_pro(1780, 1100, 1.2, "#4aa04a", 7, 12), sway=2, anchor=[0.5, 1.0], period=4.2)
lay("s08", "s08_mask.svg", pro_label(1520, 170, "BANDIT MASK!", 80, GOLD) + pointer(1450, 210, 1300, 362), on_word="mask", bob=3)
lay("s08", "s08_back.svg", pro_label(470, 520, "DARK BACK", 66, RUST) + pointer(560, 545, 770, 655), on_word="back", bob=3)
lay("s08", "s08_belly.svg", pro_label(1520, 780, "LIGHT BELLY", 66, "#fff6e0") + pointer(1330, 790, 1010, 850), on_word="belly", bob=3, phase=1)
lay("s08", "s08_camo.svg", badge(1530, 580, "CAMOUFLAGE!", 54, LIME, w=440), on_word="camouflage", bob=3)
ambient("s08", "motes")

# ================================================================ q3 quiz: mystery dinosaur 2 (Anchiornis silhouette, four wings)
q3 = fresh(FOREST) + '<rect width="1920" height="1080" fill="#ffffff" opacity="0.25"/>'
q3 += feathered_dino_pro(1040, 900, 0.95, "anchi", "silhouette", wings="open") + question(1600, 300, 190) + question(330, 300, 150)
save("q3.svg", scene(q3))

# ================================================================ s09 Anchiornis: grey body, black-tipped white wings, rusty crest, speckles
s09_bg = fresh(FOREST)
save("s09.svg", scene(s09_bg))
char("s09", "s09_anchi.svg", lambda f: feathered_dino_pro(780, 900, 1.0, "anchi", face=f, look=(3, 0)), "happy", bob=3, period=3.6)
lay("s09", "s09_29.svg", badge(540, 170, "29 FEATHER SAMPLES", 46, GOLD, w=560), on_word="29", bob=3)
lay("s09", "s09_gray.svg", pro_label(480, 420, "GRAY BODY", 60, "#e6e9f0") + pointer(560, 450, 735, 590), on_word="gray", bob=3)
lay("s09", "s09_tips.svg", pro_label(380, 790, "BLACK TIPS", 60, "#ffffff") + pointer(520, 770, 706, 700), on_word="tips", bob=3)
lay("s09", "s09_crest.svg", pro_label(1350, 150, "RUSTY RED CREST", 60, RUST) + pointer(1180, 180, 1000, 290), on_word="crest", bob=3)
lay("s09", "s09_speck.svg", pro_label(1450, 450, "SPECKLES!", 58, PINK) + pointer(1290, 435, 1100, 430), on_word="speckles", bob=3, phase=1)
char("s09", "s09_hen.svg", lambda f: chicken_pro(1640, 900, 0.75, face=f, flip=True, look=(-3, 0)), "happy", on_word="chickens", bob=3, period=3.2)
ambient("s09", "motes")

# ================================================================ q4 quiz: mystery dinosaur 3 (Microraptor silhouette gliding)
q4 = fresh(DUSK) + '<rect width="1920" height="1080" fill="#ffffff" opacity="0.2"/>'
q4 += feathered_dino_pro(1080, 720, 0.95, "micro", "silhouette", pose="glide", shadow=False) + question(1620, 300, 190) + question(320, 760, 150)
save("q4.svg", scene(q4))

# ================================================================ s10 Microraptor: black with a blue shimmer, like a crow
s10_bg = fresh(DUSK)
s10_bg += branch_pro(1360, 640, 1920, 600, 40, leaves=3, seed=6)
save("s10.svg", scene(s10_bg))
char("s10", "s10_micro.svg", lambda f: feathered_dino_pro(760, 740, 0.95, "micro", face=f, pose="glide", look=(3, 0), shadow=False),
     "happy", move=[70, -20], bob=10, period=3.0)
lay("s10", "s10_130.svg", badge(1330, 150, "OVER 100 MILLION YEARS AGO", 42, GOLD, w=640), on_word="100", bob=3)
lay("s10", "s10_black.svg", pro_label(470, 790, "SHINY BLACK", 66, "#ffffff"), on_word="black", bob=3)
lay("s10", "s10_shim.svg", pro_label(980, 700, "BLUE SHIMMER!", 66, "#7fb0ff"), on_word="shimmer", bob=4)
char("s10", "s10_crow.svg", lambda f: crow_pro(1680, 630, 0.7, face=f, flip=True, look=(-4, 0), shadow=False), "happy", on_word="crow's", bob=3, period=3.4)
lay("s10", "s10_rows.svg", disc(1400, 370, 120, f'<g transform="translate(1400 370)">{barbs("#2a2c3c", "#1a1a26", 5)}'
    + "".join(melanosome_pro(-90 + (k % 4) * 60, -80 + (k // 4) * 40, "sausage", 0.24, 0) for k in range(20)) + '</g>', bg="#2a2c3c", ring="#7fb0ff")
    + pro_label(1390, 540, "LINED UP = SHINE", 44, "#7fb0ff"), on_word="lined", bob=3)
ambient("s10", "motes")

# ================================================================ q6 quiz: mystery dinosaur 4 (Caihong silhouette) - which bird has packets like it?
q6 = fresh(LAKE) + '<rect width="1920" height="1080" fill="#ffffff" opacity="0.25"/>'
q6 += feathered_dino_pro(820, 920, 0.95, "caihong", "silhouette")
q6 += (snowy_owl_pro(1450, 330, 0.32, "silhouette", shadow=False) + hummingbird_pro(1640, 230, 0.5, "silhouette")
       + emperor_penguin_pro(1790, 330, 0.3, "silhouette", shadow=False))
q6 += question(1600, 560, 180)
save("q6.svg", scene(q6))

# ================================================================ s11 Caihong: rainbow-shimmer neck like a hummingbird, bony snout crest
s11_bg = fresh(LAKE)
save("s11.svg", scene(s11_bg))
char("s11", "s11_cai.svg", lambda f: feathered_dino_pro(900, 920, 1.05, "caihong", face=f, look=(3, 0)), "happy", bob=3, period=3.6)
lay("s11", "s11_161.svg", badge(560, 140, "CHINA, 161 MILLION YEARS AGO", 40, GOLD, w=700), on_word="China", bob=3)
lay("s11", "s11_crest.svg", pro_label(1500, 200, "BONY CREST", 64, "#e8dcf0") + pointer(1400, 230, 1245, 345), on_word="bony", bob=3)
lay("s11", "s11_flat.svg", disc(420, 340, 125, f'<g transform="translate(420 340)">{barbs("#2a2438", "#1a1626", 5)}'
    + "".join(melanosome_pro(-80 + (k % 3) * 80, -70 + (k // 3) * 46, "pancake", 0.36, 0, shimmer=True) for k in range(12)) + '</g>', bg="#2a2438", ring=PINK)
    + pro_label(420, 510, "WIDE + FLAT", 48, PINK), on_word="flat", bob=3)
char("s11", "s11_hum.svg", lambda f: hummingbird_pro(1600, 470, 0.72, face=f, flip=True, look=(-3, 0)), "happy", on_word="hummingbird's", bob=10, period=1.6)
lay("s11", "s11_neck.svg", pro_label(1500, 660, "RAINBOW NECK!", 66, GOLD) + pointer(1255, 655, 1070, 560), on_word="shimmered", bob=4)
ambient("s11", "sparkles")

# ================================================================ q5 would you rather: shiny black Microraptor or rainbow-neck Caihong
wyr("q5.svg", fresh(DUSK), feathered_dino_pro(560, 930, 0.74, "micro", look=(2, 0)),
    fresh(LAKE), feathered_dino_pro(1500, 930, 0.74, "caihong", look=(2, 0)), "SHINY BLACK", "RAINBOW NECK", "#7fb0ff", PINK)

# ================================================================ q7 quiz: mystery dinosaur 5 (young Diplodocus silhouette)
q7 = fresh(LAKE) + '<rect width="1920" height="1080" fill="#ffffff" opacity="0.25"/>'
q7 += sauropod_pro(1080, 930, 0.7, "silhouette") + question(1600, 300, 200) + question(300, 330, 150)
save("q7.svg", scene(q7))

# ================================================================ s12 the young Diplodocus: clusters of packets -> spots or speckles
s12_bg = prehistoric_pro(12, 830, "open", peaks=True) + fern_pro(1800, 900, 0.75, "#4aa04a", 7, 13) + cycad_pro(140, 880, 0.7)
save("s12.svg", scene(s12_bg))
char("s12", "s12_dip.svg", lambda f: sauropod_pro(900, 930, 0.72, "speckled", face=f, look=(3, 0)), "happy", bob=2, period=4.0)
lay("s12", "s12_dec.svg", badge(560, 150, "DECEMBER 2025", 52, GOLD, w=500), on_word="December", bob=3)
lay("s12", "s12_first.svg", pro_label(560, 270, "A FIRST!", 70, "#ffffff"), on_word="first", bob=4)
scales = '<rect x="-300" y="-300" width="600" height="600" fill="#8a8577"/>'
rr = random.Random(4)
for k in range(64):
    hx, hy = -260 + (k % 8) * 70 + (35 if (k // 8) % 2 else 0), -260 + (k // 8) * 62
    scales += f'<path d="{smooth_d(_hex_pts(32, 0, hx, hy))}" fill="#a29c8c" stroke="#5e5a50" stroke-width="4"/>'
for cx_, cy_ in ((-90, -70), (80, 60), (-40, 120), (110, -110)):
    for j in range(7):
        scales += f'<circle cx="{cx_ + rr.uniform(-40, 40):.0f}" cy="{cy_ + rr.uniform(-30, 30):.0f}" r="{rr.uniform(8, 15):.0f}" fill="{"#3a2a22" if j % 3 else "#7a4a2a"}"/>'
lay("s12", "s12_scales.svg", disc(1440, 400, 200, f'<g transform="translate(1440 400)">{scales}</g>', bg="#8a8577")
    + pointer(1300, 560, 1010, 690), on_word="groups", bob=3)
lay("s12", "s12_spots.svg", badge(1500, 700, "SPOTS? SPECKLES? PATCHES?", 38, PINK, w=600), on_word="spots", bob=3)
ambient("s12", "motes")

# ================================================================ s13 T. rex: still a mystery (a museum display with no colours yet)
s13_bg = museum_hall_pro(3, 820)
s13_bg += f'<rect x="1430" y="560" width="300" height="190" rx="14" fill="#fff8e8" stroke="#6a4a1a" stroke-width="7"/>'
s13_bg += f'<text x="1580" y="640" font-family="Luckiest Guy" font-size="54" fill="#1b1d3a" text-anchor="middle">T. REX</text>'
s13_bg += f'<text x="1580" y="710" font-family="Luckiest Guy" font-size="46" fill="#b02a4a" text-anchor="middle">COLOR: ?</text>'
s13_bg += f'<path d="M1580 750 V820" stroke="#6a4a1a" stroke-width="12"/>'
save("s13.svg", scene(s13_bg))
lay("s13", "s13_trex.svg", trex_pro(980, 790, 0.8, "outline", qmarks=True, shadow=True), bob=2, period=4.2)
lay("s13", "s13_nobody.svg", badge(960, 110, "NOBODY KNOWS YET!", 62, GOLD, w=640), on_word="Nobody", bob=3)
char("s13", "s13_kid.svg", lambda f: kid(330, 1010, 0.78, "point", f, KIDB, look=(4, -4)), "curious", bob=3, period=3.6)
lay("s13", "s13_yellow.svg", crayon_pro(1560, 420, 0.6, "#ffd23f", -14) + pro_label(1560, 300, "BRIGHT YELLOW?", 56, GOLD)
    + pro_label(1560, 500, "RARE IN FOSSILS", 44, "#ffffff"), on_word="yellow", bob=3)
ambient("s13", "sparkles")

# ================================================================ s14 scientists don't all agree yet - they keep checking
s14_bg = fresh(LAB) + microscope_pro(960, 860, 0.7, "#ff8a3d")
s14_bg += fossil_slab_pro(1280, 760, 300, 160, feathered_dino_pro(0, 70, 0.2, "micro", "fossil", shadow=False), rot=6)
save("s14.svg", scene(s14_bg))
char("s14", "s14_a.svg", lambda f: kid(470, 1010, 0.86, "point", f, SCIA, look=(4, -2), adult=True), "happy", bob=3, period=3.6)
char("s14", "s14_b.svg", lambda f: kid(1530, 1010, 0.86, "stand", f, SCIB, look=(-4, -2), flip=True, adult=True), "curious", bob=3, period=3.9, phase=1)
lay("s14", "s14_qa.svg", pro_bubble(470, 230, "SHAPES = COLORS!", 44), on_word="agrees", bob=3)
lay("s14", "s14_qb.svg", pro_bubble(1470, 230, "HMM... LET'S CHECK!", 42), on_word="yet", bob=3, phase=0.5)
lay("s14", "s14_new.svg", badge(960, 345, "NEW TOOLS + NEW FOSSILS", 44, GOLD, w=620), on_word="tools", bob=3)
lay("s14", "s14_sci.svg", pro_label(960, 120, "THAT'S SCIENCE!", 70, LIME), on_word="science", bob=4)
ambient("s14", "sparkles")

# ================================================================ s15 recap: the five mystery dinosaurs (two rows)
s15_bg = prehistoric_pro(15, 560, "open") + fern_pro(150, 920, 0.8, "#4aa04a", 7, 15) + fern_pro(1780, 930, 0.8, "#3f8a3f", 7, 16)
save("s15.svg", scene(s15_bg))
back = (("sino", "Sinosauropteryx", "STRIPY TAIL", RUST, 600), ("anchi", "Anchiornis", "BLACK-TIPPED WINGS", "#e6e9f0", 1040),
        ("micro", "Microraptor", "SHINY BLACK", "#7fb0ff", 1460))
for k, (kd, word, lab, col, x_) in enumerate(back):
    char("s15", f"s15_{kd}.svg", lambda f, kd=kd, x_=x_: feathered_dino_pro(x_, 610, 0.42, kd, face=f, look=(2, 0)), "happy",
         on_word=word, bob=3, period=3.4, phase=0.3 * k)
    lay("s15", f"s15_{kd}_l.svg", badge(x_ + 30, 310, lab, 32, col, w=max(280, len(lab) * 21 + 60)), on_word=word, bob=3, phase=0.3 * k)
char("s15", "s15_caihong.svg", lambda f: feathered_dino_pro(800, 900, 0.48, "caihong", face=f, look=(2, 0)), "happy",
     on_word="Caihong", bob=3, period=3.4, phase=0.9)
lay("s15", "s15_caihong_l.svg", badge(400, 700, "RAINBOW NECK", 34, PINK, w=320), on_word="Caihong", bob=3)
char("s15", "s15_dip.svg", lambda f: sauropod_pro(1420, 900, 0.32, "speckled", face=f), "happy", on_word="Diplodocus", bob=2, period=4.0)
lay("s15", "s15_dip_l.svg", badge(1660, 760, "MAYBE SPECKLED", 30, GOLD, w=270), on_word="Diplodocus", bob=3)
ambient("s15", "sparkles")

# ================================================================ s16 payoff: colour with real dinosaur colours (outdoors, at an easel)
s16_bg = meadow_pro(16, 830, 40, rainbow=True)
page = (feathered_dino_pro(-150, 10, 0.27, "sino", shadow=False) + feathered_dino_pro(160, 10, 0.27, "anchi", shadow=False)
        + feathered_dino_pro(-150, 210, 0.27, "caihong", shadow=False) + sauropod_pro(220, 210, 0.17, "speckled", shadow=False))
s16_bg += easel_pro(930, 960, 0.92, page, w=680, h=480)
save("s16.svg", scene(s16_bg))
char("s16", "s16_kid.svg", lambda f: kid(330, 1010, 0.82, "wave", f, KIDA, look=(4, -3)), "joy", bob=3, period=3.4)
lay("s16", "s16_stripy.svg", pro_label(620, 190, "STRIPY!", 64, RUST), on_word="stripy", bob=4)
lay("s16", "s16_speck.svg", pro_label(930, 115, "SPECKLED!", 64, "#e6e9f0"), on_word="speckled", bob=4, phase=0.5)
lay("s16", "s16_rain.svg", pro_label(1240, 190, "RAINBOW!", 64, PINK), on_word="rainbow", bob=4, phase=1)
lay("s16", "s16_trex.svg", trex_pro(1620, 880, 0.42, "crayon") + crayon_pro(1440, 900, 0.42, "#b98cff", 16) + crayon_pro(1300, 930, 0.4, "#4dc96a", -10)
    + badge(1600, 470, "YOU CHOOSE!", 50, GOLD, w=380), on_word="choose", bob=4)
char("s16", "s16_zoomy.svg", lambda f: zoomy_pro(1640, 160, 0.34, -14, f, look=(-6, 2)), "happy", bob=8, period=2.6)
ambient("s16", "sparkles")

# ================================================================ thumbnail: a big Caihong with its rainbow neck (text goes left)
th = fresh(LAKE)
th += feathered_dino_pro(650, 1040, 1.42, "caihong", face="happy", look=(3, -1))
th += sparkle(1190, 250, 40) + sparkle(760, 450, 30) + sparkle(1010, 560, 26) + sparkle(700, 620, 22)
save("thumb.svg", scene(th))

json.dump(LAYERS, open(os.path.join(HERE, "layers.json"), "w"), indent=1)
print("scenes:", len([f for f in os.listdir(OUT) if not f.endswith("_blink.svg")]), "files,", len(LAYERS), "scenes with layers")
