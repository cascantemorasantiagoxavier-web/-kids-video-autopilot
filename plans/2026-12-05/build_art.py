"""Artwork for 2026-12-05 (how a snowflake is made), pro style with animated layers.
Run from the repo root:  python3 plans/2026-12-05/build_art.py
Writes scenes/*.svg and layers.json (the moving parts of each scene, merged into plan.json by make_plan.py).
New reusable svgkit pieces used here: snowflake_pro, ice_hexagon, cute_face, cloud_pro, zoomy_pro, mitten_pro,
thermometer_pro, magnifier_pro, dust_speck, pollen_grain, cozy_house, water_molecule, ice_cube.
"""
import json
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
HERO_SEED = 11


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


def hero(x, y, R=150, face="happy", rot=0, look=(0, 0)):
    return snowflake_pro(x, y, R, "stellar", HERO_SEED, "ice", rot=rot, face=face, look=look)


def rect_fill(gdef_gid):
    gid, gdef = gdef_gid
    return gdef + f'<rect width="1920" height="1080" fill="url(#{gid})"/>'


def droplets(n, seed, x0=0, x1=1920, y0=0, y1=1080, rmin=6, rmax=15, opacity=0.8):
    r = random.Random(seed)
    gid, gdef = radial([(0, "#ffffff", 1), (0.55, "#d7ecff", 1), (1, "#8fb8e8", 1)], cx=0.35, cy=0.3, r=0.8)
    out = gdef
    for _ in range(n):
        x, y, rr = r.uniform(x0, x1), r.uniform(y0, y1), r.uniform(rmin, rmax)
        out += (f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rr:.1f}" fill="url(#{gid})" stroke="#6f93c9" stroke-width="2" opacity="{opacity}"/>'
                f'<circle cx="{x - rr * 0.35:.0f}" cy="{y - rr * 0.35:.0f}" r="{rr * 0.28:.1f}" fill="#ffffff" opacity="0.9"/>')
    return out


def cloud_world(seed=1, top="#7f97cf", bottom="#e2e9f8", n_drops=40, glow=True):
    """Inside a winter cloud: soft layered puffs, depth blur and floating droplets."""
    out = rect_fill(linear([(0, top, 1), (1, bottom, 1)]))
    if glow:
        out += rect_fill(radial([(0, "#ffffff", 0.55), (1, "#ffffff", 0)], cx=0.5, cy=0.45, r=0.6))
    r = random.Random(seed)
    bid, bdef = blur_filter(9)
    far = "".join(cloud_pro(r.uniform(-100, 2000), r.uniform(150, 1050), r.uniform(500, 900), r.randint(1, 99), "snow", shadow=False)
                  for _ in range(6))
    out += bdef + f'<g filter="url(#{bid})" opacity="0.55">{far}</g>'
    bid2, bdef2 = blur_filter(3)
    mid = "".join(cloud_pro(x, y, w, r.randint(1, 99), "day", shadow=False) for x, y, w in
                  [(150, 1120, 900), (1750, 1110, 950), (980, 1180, 1100)])
    out += bdef2 + f'<g filter="url(#{bid2})" opacity="0.85">{mid}</g>'
    out += droplets(n_drops, seed + 50, rmin=5, rmax=12, opacity=0.65)
    return out


def winter_evening(seed=1, kind="twilight", house=None, pines=((120, 905, 0.95), (300, 885, 0.7), (1820, 905, 0.9)), stars_n=70):
    out = arctic_sky(kind) + glow_stars(stars_n, seed, 520)
    out += snow_hills(760, far="#9fb0e6" if kind != "day" else "#b9d4f5", near="#eef3ff")
    for px, py, ps in pines:
        out += ground_shadow(px, py + 10, 220 * ps, 30, 0.25, "#3a4c8a") + pine_pro(px, py, ps, "#1f7a5c")
    if house:
        out += cozy_house(*house, night=kind != "day")
    out += snowfield(870, seed + 3)
    return out


def num_badge(x, y, n, fill="#ffd23f", r=46):
    return (f'<circle cx="{x}" cy="{y + 5}" r="{r}" fill="#000000" opacity="0.2"/>'
            f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{INK}" stroke-width="7"/>'
            f'<ellipse cx="{x - r * 0.3:.0f}" cy="{y - r * 0.45:.0f}" rx="{r * 0.4:.0f}" ry="{r * 0.18:.0f}" fill="#ffffff" opacity="0.5"/>'
            f'<text x="{x}" y="{y + r * 0.4:.0f}" font-family="Luckiest Guy" font-size="{r * 1.2:.0f}" fill="{INK}" text-anchor="middle">{n}</text>')


def eight_arm(x, y, R=90):
    """A plain eight-armed 'paper' flake: the shape real snowflakes never have."""
    o, f = "", ""
    for k in range(8):
        a = math.radians(45 * k - 90)
        ex, ey = x + math.cos(a) * R, y + math.sin(a) * R
        o += f'<path d="M{x} {y} L{ex:.0f} {ey:.0f}" stroke="#5a6b96" stroke-width="{R * 0.16 + 10:.0f}" stroke-linecap="round"/>'
        f += f'<path d="M{x} {y} L{ex:.0f} {ey:.0f}" stroke="#eef2fb" stroke-width="{R * 0.16:.0f}" stroke-linecap="round"/>'
    return o + f + f'<circle cx="{x}" cy="{y}" r="{R * 0.2:.0f}" fill="#eef2fb" stroke="#5a6b96" stroke-width="6"/>'


def no_sign(x, y, r):
    return (f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="#ffffff" stroke-width="30"/>'
            f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="#e63946" stroke-width="18"/>'
            f'<path d="M{x - r * 0.7:.0f} {y + r * 0.7:.0f} L{x + r * 0.7:.0f} {y - r * 0.7:.0f}" stroke="#ffffff" stroke-width="30" stroke-linecap="round"/>'
            f'<path d="M{x - r * 0.7:.0f} {y + r * 0.7:.0f} L{x + r * 0.7:.0f} {y - r * 0.7:.0f}" stroke="#e63946" stroke-width="18" stroke-linecap="round"/>')


def check_badge(x, y, r=40):
    return (f'<circle cx="{x}" cy="{y}" r="{r}" fill="#2bb673" stroke="#ffffff" stroke-width="8"/>'
            f'<path d="M{x - r * 0.45:.0f} {y} L{x - r * 0.1:.0f} {y + r * 0.35:.0f} L{x + r * 0.5:.0f} {y - r * 0.35:.0f}" stroke="#ffffff" '
            f'stroke-width="{r * 0.26:.0f}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')


def dotted_path(d, color="#ffffff", width=10, opacity=0.8):
    return f'<path d="{d}" stroke="{color}" stroke-width="{width}" fill="none" stroke-linecap="round" stroke-dasharray="2 26" opacity="{opacity}"/>'


# ================================================================ s01 hook: a snowflake drifts down to your mitten
save("s01.svg", scene(winter_evening(1, "twilight", house=(560, 885, 0.6)),
                      moon_pro(1730, 150, 52),
                      cloud_pro(1180, 250, 1050, 3, "pink"),
                      cloud_pro(1820, 170, 520, 8, "pink", shadow=False)))
char("s01", "s01_flake.svg", lambda f: hero(1230, 330, 118, f, look=(6, 6)), "happy",
     anchor=[1230 / 1920, 330 / 1080], move=[230, 150], sway=6, bob=8, period=3.4)
lay("s01", "s01_mitten.svg", mitten_pro(1490, 770, 1.0, "#e63950", rot=-12), anchor=[1490 / 1920, 770 / 1080], bob=6, period=3.4,
    sway=1.5)
lay("s01", "s01_b1.svg", eight_arm(430, 230, 95) + no_sign(430, 230, 118) + pro_label(430, 420, "8 ARMS? NEVER!", 52, "#ffffff"),
    on_word="never", bob=5, phase=0.4)
lay("s01", "s01_b2.svg", snowflake_pro(800, 230, 100, "stellar", 4, "ice") + check_badge(880, 150, 38) +
    pro_label(800, 420, "6 ARMS!", 52, "#ffd23f"), on_word="star", bob=5, phase=1.2)
lay("s01", "s01_b3.svg", badge(1000, 560, "4 STEPS", 56, "#ffd23f"), on_word="four", bob=5, phase=2.0)
ambient("s01", "snow", "sparkles")

# ================================================================ s02 inside a freezing winter cloud
vapor = "".join(f'<path d="M{x} {y} c 40 -30 80 30 120 0 s 80 -30 120 0" stroke="#ffffff" stroke-width="9" fill="none" '
                f'stroke-linecap="round" opacity="0.55"/>' for x, y in [(980, 330), (1060, 420), (930, 500), (1180, 260)])
save("s02.svg", scene(cloud_world(2), vapor, droplets(9, 21, 380, 540, 330, 430, 12, 22, 0.95),
                      droplets(9, 22, 700, 860, 340, 440, 12, 22, 0.95)))
char("s02", "s02_zoomy.svg", lambda f: zoomy_pro(520, 600, 0.85, rot=-10, face=f, look=(4, -2)), "happy",
     anchor=[520 / 1920, 600 / 1080], move=[150, -40], bob=12, period=3.0, sway=2)
lay("s02", "s02_drops.svg", pro_label(560, 220, "TINY WATER DROPLETS", 52, "#ffffff") +
    arrow(560, 250, 470, 330, "#ffffff", 9) + arrow(640, 250, 760, 340, "#ffffff", 9), on_word="droplets", bob=4)
lay("s02", "s02_vapor.svg", badge(1090, 175, "WATER VAPOR", 50, "#bfe9ff", w=440) + arrow(1090, 215, 1080, 300, "#ffffff", 9),
    on_word="vapor", bob=4, phase=1)
lay("s02", "s02_thermo.svg", thermometer_pro(1640, 780, 430, 0.14, "#2f7bff"), anchor=[1640 / 1920, 0.6], bob=5, period=3.6)
lay("s02", "s02_cold.svg", badge(1450, 290, "BELOW 32°F / 0°C", 46, "#ffd23f", w=500), on_word="freezing", bob=4, phase=2)
ambient("s02", "motes")

# ================================================================ s04 a super-cold droplet freezes onto a speck of dust
lens_bg = (rect_fill(radial([(0, "#f2f8ff", 1), (0.7, "#bcd6f7", 1), (1, "#86a8e0", 1)], cx=0.5, cy=0.5, r=0.7)).replace(
    '<rect width="1920" height="1080"', '<rect x="-400" y="-400" width="800" height="800"') +
           droplets(14, 7, -330, 330, -330, 330, 10, 22, 0.5) + pollen_grain(175, 165, 52))
save("s04.svg", scene(cloud_world(4, "#6f88c4", "#d6e0f4", 30),
                      magnifier_pro(900, 470, 330, lens_bg, handle_angle=40)))
char("s04", "s04_speck.svg", lambda f: dust_speck(840, 520, 92, 3, face=f), "curious",
     anchor=[840 / 1920, 520 / 1080], bob=6, period=3.2)
drop_face = lambda f: (glossy_drop(1040, 330, 0.62, "#7fc8ff", "#1f5fae") + cute_face(1040, 360, 0.38, f, line="#123a73", iris="#2f7bff"))
char("s04", "s04_drop.svg", drop_face, "happy", fade=[1, 0, 0.55, 0.68], move=[-120, 110], bob=5, period=2.4)
lay("s04", "s04_ice.svg", f'<g opacity="0.72">{ice_hexagon(840, 525, 150, "ice")}</g>' + sparkle(720, 420, 26) +
    sparkle(980, 430, 20) + sparkle(940, 640, 18), on_word="crystal", bob=6, period=3.2, anchor=[840 / 1920, 520 / 1080])
lay("s04", "s04_dust.svg", pro_label(300, 250, "DUST", 70, "#ffd23f") + arrow(360, 280, 700, 470, "#ffd23f", 10), on_word="dust", bob=4)
lay("s04", "s04_pollen.svg", pro_label(1560, 400, "POLLEN", 70, "#ffd23f") + arrow(1480, 420, 1140, 600, "#ffd23f", 10),
    on_word="pollen", bob=4, phase=1)
lay("s04", "s04_small.svg", badge(1560, 200, "TOO SMALL TO SEE!", 44, "#ffffff", w=470), on_word="small", bob=4, phase=2)
ambient("s04", "motes")

# ================================================================ s06 water molecules link up in six-sided rings
hex_grid = ""
mols = ""
rr = 120
for row in range(-1, 8):
    for col in range(-1, 12):
        cx = col * rr * 1.732 + (rr * 0.866 if row % 2 else 0)
        cy = row * rr * 1.5
        pts = _hex_pts(rr, 0, cx, cy)
        hex_grid += f'<polygon points="{" ".join(f"{px:.0f},{py:.0f}" for px, py in pts)}" fill="none" stroke="#8fd3ff" stroke-width="4" opacity="0.22"/>'
        if (row + col) % 2 == 0:
            px, py = pts[0]
            mols += water_molecule(px, py, 0.32, rot=(row * 37 + col * 53) % 360)
save("s06.svg", scene(rect_fill(radial([(0, "#3f7cf0", 1), (0.55, "#1d3f9e", 1), (1, "#0b1a52", 1)], cx=0.5, cy=0.48, r=0.75)),
                      hex_grid, f'<g opacity="0.45">{mols}</g>',
                      rect_fill(radial([(0, "#bfe9ff", 0.35), (1, "#bfe9ff", 0)], cx=0.5, cy=0.5, r=0.35)),
                      "".join(f'<polygon points="{" ".join(f"{px:.0f},{py:.0f}" for px, py in _hex_pts(44, 0, 1600 + dx, 760 + dy))}" '
                              f'fill="#ffc83d" stroke="#a86a00" stroke-width="7"/>'
                              f'<polygon points="{" ".join(f"{px:.0f},{py:.0f}" for px, py in _hex_pts(26, 0, 1600 + dx, 760 + dy))}" fill="#ffe08a"/>'
                              for dx, dy in [(0, 0), (76, 0), (-76, 0), (38, -66), (-38, -66), (38, 66), (-38, 66)]),
                      pro_label(1600, 600, "HONEYCOMB", 40, "#ffffff")))
char("s06", "s06_hex.svg", lambda f: ice_hexagon(960, 540, 230, "ice", face=f), "happy",
     anchor=[0.5, 0.5], bob=8, period=3.4)
order = [240, 300, 0, 60, 120, 180]
words = ["one", "two", "three", "four", "five", "five"]
for k, a in enumerate(order):
    bx = 960 + 340 * math.cos(math.radians(a))
    by = 540 + 255 * math.sin(math.radians(a)) + (30 if 0 < a < 180 else 0)
    extra = {"delay": 0.55} if k == 5 else {}
    lay("s06", f"s06_n{k + 1}.svg", num_badge(round(bx), round(by), k + 1, ["#ffd23f", "#7fd8ff", "#ffb3d1", "#b9f6ca", "#ffcc80", "#d7c4ff"][k]),
        on_word=words[k], bob=4, phase=k * 0.5, **extra)
lay("s06", "s06_mol.svg", water_molecule(300, 300, 0.9, rot=-20, face="happy") + pro_label(300, 140, "WATER MOLECULE", 46, "#ffffff"),
    on_word="molecules", bob=6, phase=1.0)
lay("s06", "s06_hexlabel.svg", badge(1600, 220, "HEXAGON", 56, "#ffd23f"), on_word="hexagon", bob=4)
ambient("s06", "sparkles")

# ================================================================ s09 the corners catch more vapor and grow into arms
streams = ""
for k in range(6):
    a = math.radians(-90 + 60 * k)
    for j, d in enumerate((380, 425, 470)):
        x, y = 960 + math.cos(a) * d, 520 + math.sin(a) * d * 0.92
        streams += (f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{30 - j * 5}" fill="#bfe9ff" opacity="{0.45 - j * 0.1:.2f}"/>'
                    f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{17 - j * 3}" fill="#ffffff" stroke="#6fb2ee" stroke-width="3" opacity="{0.98 - j * 0.2:.2f}"/>')
    x1, y1 = 960 + math.cos(a) * 360, 520 + math.sin(a) * 360 * 0.92
    x0, y0 = 960 + math.cos(a) * 330, 520 + math.sin(a) * 330 * 0.92
    streams += arrow(round(x1), round(y1), round(x0), round(y0), "#ffffff", 9)
save("s09.svg", scene(cloud_world(9, "#8aa3db", "#eef3fc", 26),
                      rect_fill(radial([(0, "#ffffff", 0.7), (1, "#ffffff", 0)], cx=0.5, cy=0.48, r=0.32))))
lay("s09", "s09_arms.svg", snowflake_pro(960, 520, 320, "simple", 2, "ice", hub=60, sparkles=True),
    grow=[0.42, 1.0], anchor=[0.5, 520 / 1080], sway=1)
char("s09", "s09_plate.svg", lambda f: snowflake_pro(960, 520, 112, "hexagon", 2, "ice", face=f, glow=False, sparkles=False),
     "curious", anchor=[0.5, 520 / 1080], sway=1)
lay("s09", "s09_vapor.svg", streams, twinkle=0.35, twinkle_period=1.4)
lay("s09", "s09_l1.svg", badge(450, 170, "CORNERS STICK OUT", 44, "#ffffff", w=520), on_word="corners", bob=4)
lay("s09", "s09_l2.svg", badge(1470, 170, "THEY GROW FASTEST!", 44, "#ffd23f", w=540), on_word="fastest", bob=4, phase=1)
ambient("s09", "motes", "sparkles")

# ================================================================ s10 bumps become branches: hexagon -> arms -> star
bokeh = "".join(f'<circle cx="{x}" cy="{y}" r="{r_}" fill="#ffffff" opacity="{o}"/>' for x, y, r_, o in
                [(200, 160, 70, 0.18), (640, 120, 40, 0.2), (1180, 90, 90, 0.14), (1760, 220, 60, 0.18), (1500, 900, 110, 0.12),
                 (300, 860, 90, 0.12), (960, 980, 70, 0.12)])
tiny = "".join(snowflake_pro(x, y, r_, "stellar", s_, "frost", glow=False, sparkles=False, opacity=0.35) for x, y, r_, s_ in
               [(120, 420, 40, 31), (720, 230, 28, 32), (1140, 230, 34, 33), (1840, 520, 44, 34), (560, 960, 30, 35)])
save("s10.svg", scene(rect_fill(linear([(0, "#9fd6ff", 1), (1, "#eaf6ff", 1)])), bokeh, tiny,
                      rect_fill(radial([(0, "#ffffff", 0.5), (1, "#ffffff", 0)], cx=0.75, cy=0.5, r=0.4))))
lay("s10", "s10_a.svg", snowflake_pro(300, 500, 120, "hexagon", 3, "ice", sparkles=False) + pro_label(300, 770, "HEXAGON", 52, "#ffffff"),
    bob=6, period=3.2)
lay("s10", "s10_b.svg", arrow(450, 500, 590, 500, "#ffffff", 14) + snowflake_pro(820, 500, 190, "simple", 3, "ice") +
    pro_label(820, 770, "6 ARMS", 52, "#ffffff"), on_word="trick", bob=6, period=3.2, phase=0.8)
lay("s10", "s10_c.svg", arrow(1040, 500, 1180, 500, "#ffffff", 14) + hero(1480, 490, 270, "joy") +
    pro_label(1480, 850, "BRANCHES!", 56, "#ffd23f"), on_word="branches", bob=6, period=3.2, phase=1.6)
lay("s10", "s10_star.svg", pro_bubble(1480, 120, "A SPARKLY STAR!", 50), on_word="sparkly", bob=4)
ambient("s10", "sparkles")

# ================================================================ s11 how cold it is changes the shape
split = ('<path d="M0 0 H1010 L910 1080 H0 Z" fill="#cfeaff"/><path d="M1010 0 H1920 V1080 H910 Z" fill="#ece1ff"/>'
         '<path d="M1010 0 L910 1080" stroke="#ffffff" stroke-width="14" opacity="0.8"/>')
frost = "".join(snowflake_pro(x, y, r_, "simple", 40 + i, "frost", glow=False, sparkles=False, opacity=0.18)
                for i, (x, y, r_) in enumerate([(160, 140, 60), (760, 940, 50), (1780, 130, 60), (1200, 960, 50)]))
save("s11.svg", scene(split, frost, thermometer_pro(850, 780, 470, 0.62, "#4fb0ff"), thermometer_pro(1070, 780, 470, 0.2, "#2f4fff"),
                      pro_label(850, 250, "COLD", 48, "#ffffff"), pro_label(1070, 250, "COLDER!", 48, "#ffd23f")))
needles = "".join(snowflake_pro(x, y, r_, "needle", rot=a) for x, y, r_, a in
                  [(290, 500, 150, -18), (460, 470, 175, 6), (630, 520, 150, 26), (430, 700, 100, 82)])
lay("s11", "s11_needles.svg", needles, pop=0.4, bob=6, period=3.4)
lay("s11", "s11_stars.svg", snowflake_pro(1330, 520, 115, "plate", 41, "lilac", hub=115) +
    snowflake_pro(1630, 560, 180, "fern", 42, "frost"), pop=0.9, bob=6, period=3.4, phase=1.2)
lay("s11", "s11_l1.svg", pro_label(450, 250, "NEEDLES", 72, "#ffffff") + badge(460, 830, "23°F / -5°C", 48, "#bfe9ff", w=380),
    on_word="needles", bob=4)
lay("s11", "s11_l2.svg", pro_label(1480, 250, "PLATES &amp; STARS", 66, "#ffffff") + badge(1480, 830, "5°F / -15°C", 48, "#e2d4ff", w=380),
    on_word="plates", bob=4, phase=1)
lay("s11", "s11_wet.svg", pro_bubble(960, 100, "WET AIR CHANGES IT TOO!", 42, tail="none"), on_word="wet", bob=4)
ambient("s11", "sparkles")

# ================================================================ s13 the long, slow fall
zig = "M720 330 C 560 420, 900 470, 760 560 S 1000 690, 1000 760"
save("s13.svg", scene(winter_evening(13, "twilight", house=(1330, 890, 0.45), pines=((160, 905, 0.9), (1840, 905, 0.8), (1620, 885, 0.55))),
                      cloud_pro(560, 230, 1200, 13, "snow"), cloud_pro(1500, 150, 800, 14, "snow"),
                      dotted_path(zig, "#ffffff", 12, 0.85)))
char("s13", "s13_flake.svg", lambda f: hero(740, 330, 100, f), "happy",
     anchor=[740 / 1920, 330 / 1080], move=[260, 420], sway=8, bob=6, period=3.0)
lay("s13", "s13_mph.svg", badge(1420, 330, "ABOUT 1.5 MPH", 50, "#ffd23f", w=440), on_word="one", bob=4)
lay("s13", "s13_walk.svg", pro_bubble(1420, 470, "SLOWER THAN YOU WALK!", 40, tail="none"), on_word="slower", bob=4, phase=1)
clock = ('<circle cx="1230" cy="610" r="48" fill="#ffffff" stroke="#1b1d3a" stroke-width="8"/>'
         '<path d="M1230 610 V578 M1230 610 L1252 622" stroke="#1b1d3a" stroke-width="8" stroke-linecap="round"/>')
lay("s13", "s13_hour.svg", badge(1460, 610, "ABOUT 1 HOUR", 46, "#ffffff", w=400) + clock, on_word="ground", bob=4, phase=2)
ambient("s13", "snow")

# ================================================================ s14 six arms, same weather, spinning like a top
ring = ""
for k in range(6):
    a = math.radians(-60 + 60 * k)
    x, y = 960 + math.cos(a) * 560, 500 + math.sin(a) * 300
    ring += cloud_pro(round(x), round(y) + 30, 170, 60 + k, "day", shadow=False) + glossy_drop(round(x), round(y) + 55, 0.2, "#4fb0ff")
arrows_ring = ""
for a0 in (200, 20):
    a1 = a0 + 120
    p0 = (960 + 345 * math.cos(math.radians(a0)), 520 + 345 * math.sin(math.radians(a0)))
    p1 = (960 + 345 * math.cos(math.radians(a1)), 520 + 345 * math.sin(math.radians(a1)))
    arrows_ring += (f'<path d="M{p0[0]:.0f} {p0[1]:.0f} A 345 345 0 0 1 {p1[0]:.0f} {p1[1]:.0f}" stroke="#ffd23f" stroke-width="14" fill="none" stroke-linecap="round"/>')
    ah = math.radians(a1)
    tx, ty = -math.sin(ah), math.cos(ah)
    arrows_ring += (f'<path d="M{p1[0] + tx * 34:.0f} {p1[1] + ty * 34:.0f} L{p1[0] - ty * 26 - tx * 4:.0f} {p1[1] + tx * 26 - ty * 4:.0f} '
                    f'L{p1[0] + ty * 26 - tx * 4:.0f} {p1[1] - tx * 26 - ty * 4:.0f} Z" fill="#ffd23f"/>')
save("s14.svg", scene(rect_fill(radial([(0, "#7a6cff", 1), (0.6, "#3a3ba8", 1), (1, "#1a1c5e", 1)], cx=0.5, cy=0.45, r=0.8)),
                      glow_stars(50, 14, 1000), rect_fill(radial([(0, "#bfe9ff", 0.35), (1, "#bfe9ff", 0)], cx=0.5, cy=0.48, r=0.4))))
lay("s14", "s14_ring.svg", ring, on_word="same", bob=5, period=3.6)
lay("s14", "s14_spin.svg", arrows_ring, sway=12, period=2.6, anchor=[0.5, 520 / 1080])
char("s14", "s14_flake.svg", lambda f: hero(960, 520, 250, f), "happy", sway=10, period=2.6, anchor=[0.5, 520 / 1080], bob=4)
lay("s14", "s14_l1.svg", badge(380, 130, "SAME WEATHER!", 46, "#ffffff", w=440), on_word="same", bob=4)
lay("s14", "s14_l2.svg", badge(1540, 130, "SPIN LIKE A TOP!", 46, "#ffd23f", w=470), on_word="spins", bob=4, phase=1)
ambient("s14", "sparkles", "motes")

# ================================================================ s15 no two alike: a gallery of real snowflake kinds
frames = ""
cells = [(470, 320), (960, 320), (1450, 320), (470, 690), (960, 690), (1450, 690)]
for cx, cy in cells:
    frames += (f'<rect x="{cx - 205}" y="{cy - 150 + 8}" width="410" height="300" rx="26" fill="#000000" opacity="0.35"/>'
               f'<rect x="{cx - 205}" y="{cy - 155}" width="410" height="300" rx="26" fill="#05081a" stroke="#c9d2ff" stroke-width="7"/>'
               f'<rect x="{cx - 190}" y="{cy - 140}" width="380" height="270" rx="18" fill="none" stroke="#ffffff" stroke-width="2" opacity="0.25"/>')
save("s15.svg", scene(rect_fill(radial([(0, "#2a3576", 1), (0.7, "#141a45", 1), (1, "#070a20", 1)], cx=0.5, cy=0.5, r=0.8)), frames))
kinds = [("stellar", 21, "ice"), ("fern", 22, "frost"), ("sectored", 23, "aqua"), ("plate", 24, "lilac"), ("stellar", 26, "frost"),
         ("clump", 25, "ice")]
for k, ((cx, cy), (kind, sd, pal)) in enumerate(zip(cells, kinds)):
    extra = {"hub": 115} if kind == "plate" else {}
    if kind == "clump":
        rc = random.Random(sd)
        art = "".join(snowflake_pro(cx + rc.uniform(-95, 95), cy - 5 + rc.uniform(-60, 60), rc.uniform(38, 52),
                                    rc.choice(["simple", "stellar", "sectored"]), rc.randint(1, 99), rc.choice(["ice", "frost"]),
                                    rot=rc.uniform(0, 60), glow=False, sparkles=False) for _ in range(11))
    else:
        art = snowflake_pro(cx, cy - 5, 118 if kind != "plate" else 115, kind, sd, pal, rot=k * 7, **extra)
    lay("s15", f"s15_f{k + 1}.svg", art,
        pop=0.3 + 0.4 * k, bob=3, period=3 + k * 0.3, phase=k * 0.5)
lay("s15", "s15_l1.svg", pro_label(960, 110, "NO TWO ALIKE!", 76, "#ffd23f"), on_word="never", bob=4)
lay("s15", "s15_l2.svg", badge(1450, 505, "UP TO 200 CRYSTALS!", 40, "#ffd23f", w=520) + arrow(1450, 540, 1450, 575, INK, 8),
    on_word="hundred", bob=3)
ambient("s15", "sparkles")


# ================================================================ s16 Snowflake Bentley's camera on a snowy farm
def barn(x, y, s=1.0):
    line = "#3a1414"
    wg, wdef = linear([(0, "#d9453b", 1), (1, "#9e2a24", 1)])
    planks = "".join(f'<path d="M{px} -300 V0" stroke="#7a1f1a" stroke-width="5" opacity="0.5"/>' for px in range(-240, 260, 40))
    return (wdef + f'<g transform="translate({x} {y}) scale({s})">'
            f'<path d="M-260 0 V-300 L-200 -420 L0 -500 L200 -420 L260 -300 V0 Z" fill="url(#{wg})" stroke="{line}" stroke-width="9" stroke-linejoin="round"/>'
            f'{planks}'
            f'<path d="M-280 -296 L-210 -432 L0 -520 L210 -432 L280 -296 L250 -282 L195 -404 L0 -480 L-195 -404 L-250 -282 Z" fill="#ffffff" stroke="{line}" stroke-width="7" stroke-linejoin="round"/>'
            f'<rect x="-90" y="-200" width="180" height="200" fill="#7a1f1a" stroke="#ffffff" stroke-width="12"/>'
            f'<path d="M-90 -200 L90 0 M90 -200 L-90 0" stroke="#ffffff" stroke-width="10"/>'
            f'<rect x="-50" y="-380" width="100" height="80" fill="#ffd66b" stroke="#ffffff" stroke-width="10"/></g>')


def camera(x, y, s=1.0):
    line = "#2a1a10"
    wood, wdef = linear([(0, "#c98a4b", 1), (1, "#8a5a2b", 1)])
    brass, bdef = radial([(0, "#fff1b0", 1), (0.6, "#e0b13c", 1), (1, "#9a6f12", 1)], cx=0.38, cy=0.32, r=0.8)
    legs = "".join(f'<path d="M0 30 L{dx} 330" stroke="{line}" stroke-width="22" stroke-linecap="round"/>'
                   f'<path d="M0 30 L{dx} 330" stroke="#a8743f" stroke-width="12" stroke-linecap="round"/>' for dx in (-150, 0, 150))
    bellows = "".join(f'<path d="M{20 + i * 34} -110 L{20 + i * 34} 60" stroke="#3b3b4a" stroke-width="5"/>' for i in range(6))
    return (wdef + bdef + f'<g transform="translate({x} {y}) scale({s})">{legs}'
            f'<rect x="-190" y="-150" width="210" height="230" rx="16" fill="url(#{wood})" stroke="{line}" stroke-width="9"/>'
            f'<rect x="-170" y="-130" width="170" height="190" rx="10" fill="none" stroke="#e8c48f" stroke-width="5" opacity="0.7"/>'
            f'<path d="M20 -130 L230 -90 L230 40 L20 80 Z" fill="#23232e" stroke="{line}" stroke-width="9" stroke-linejoin="round"/>{bellows}'
            f'<rect x="225" y="-110" width="40" height="170" rx="8" fill="url(#{wood})" stroke="{line}" stroke-width="8"/>'
            f'<circle cx="300" cy="-25" r="58" fill="url(#{brass})" stroke="{line}" stroke-width="9"/>'
            f'<circle cx="300" cy="-25" r="34" fill="#1d2a4a" stroke="{line}" stroke-width="6"/>'
            f'<circle cx="288" cy="-38" r="11" fill="#ffffff" opacity="0.8"/>'
            f'<path d="M-160 -150 C -170 -230, -60 -250, -40 -160" fill="#2e2e3a" stroke="{line}" stroke-width="7"/></g>')


save("s16.svg", scene(winter_evening(16, "twilight", pines=((120, 905, 0.9), (1860, 905, 0.85), (980, 870, 0.55)), stars_n=50),
                      moon_pro(1720, 140, 48),
                      ground_shadow(1450, 860, 600, 50, 0.3, "#3a4c8a"), barn(1450, 855, 0.8),
                      ground_shadow(560, 905, 420, 40, 0.3, "#3a4c8a"), camera(520, 600, 0.95)))
for k, (cx, cy, sd) in enumerate([(1000, 300, 51), (1260, 230, 52), (1520, 300, 53)]):
    card_ = (f'<rect x="{cx - 105}" y="{cy - 105 + 8}" width="210" height="210" rx="10" fill="#000000" opacity="0.3"/>'
             f'<rect x="{cx - 110}" y="{cy - 110}" width="220" height="220" rx="10" fill="#f5efe0"/>'
             f'<rect x="{cx - 96}" y="{cy - 96}" width="192" height="192" fill="#06060c"/>'
             + snowflake_pro(cx, cy, 80, ["stellar", "fern", "sectored"][k], sd, "frost", glow=True, sparkles=False))
    lay("s16", f"s16_p{k + 1}.svg", card_, on_word="photographed", delay=0.35 * k, bob=5, phase=k * 0.7)
lay("s16", "s16_year.svg", badge(330, 160, "1885", 64, "#ffd23f", w=260), on_word="farmer", bob=4)
lay("s16", "s16_name.svg", pro_label(560, 300, "SNOWFLAKE BENTLEY", 54, "#ffffff"), on_word="called", bob=4, phase=1)
lay("s16", "s16_count.svg", badge(1010, 470, "5,000+ PHOTOS!", 50, "#ffffff", w=440), on_word="thousand", bob=4, phase=2)
ambient("s16", "snow")

# ================================================================ s17 puzzle: clear ice, white snow?
table = ('<rect x="0" y="760" width="1920" height="320" fill="#b58a63"/><rect x="0" y="750" width="1920" height="26" fill="#d9b38c"/>'
         '<path d="M0 820 H1920 M0 900 H1920 M0 990 H1920" stroke="#9a7150" stroke-width="5" opacity="0.6"/>')
window = ('<rect x="160" y="80" width="1600" height="600" rx="30" fill="#1f3c88" stroke="#f3e6d4" stroke-width="26"/>'
          '<path d="M960 80 V680 M160 380 H1760" stroke="#f3e6d4" stroke-width="20"/>')
outside = glow_stars(60, 17, 640)
save("s17.svg", scene(rect_fill(linear([(0, "#f7e7d6", 1), (1, "#e9cfb7", 1)])), window,
                      f'<clipPath id="win"><rect x="173" y="93" width="1574" height="574" rx="22"/></clipPath>'
                      f'<g clip-path="url(#win)">{arctic_sky("night")}{outside}{snow_hills(560)}</g>',
                      table))
lay("s17", "s17_cube.svg", ground_shadow(500, 790, 360, 34, 0.3, "#5a3a1e") + ice_cube(510, 790, 1.05) +
    pro_label(500, 300, "CLEAR ICE", 70, "#ffffff"), on_word="clear", bob=4, period=3.4)
bowl = ('<path d="M1120 690 H1820 C 1810 780, 1720 800, 1470 800 C 1220 800, 1130 780, 1120 690 Z" fill="#4f8fe8" stroke="#1f3f8a" stroke-width="9"/>'
        '<path d="M1170 720 C 1250 760, 1350 770, 1450 770" stroke="#ffffff" stroke-width="10" fill="none" opacity="0.5" stroke-linecap="round"/>')
pile = ('<path d="M1150 790 C 1170 640, 1290 560, 1420 590 C 1500 520, 1640 540, 1690 640 C 1760 650, 1800 720, 1790 790 Z" '
        'fill="#ffffff" stroke="#8fa8d6" stroke-width="9" stroke-linejoin="round"/>'
        '<path d="M1220 700 C 1280 640, 1350 620, 1420 640" stroke="#dbe6f7" stroke-width="16" fill="none" stroke-linecap="round"/>'
        + sparkle(1300, 680, 22, "#bfe9ff") + sparkle(1560, 620, 18, "#bfe9ff") + sparkle(1660, 730, 16, "#bfe9ff"))
lay("s17", "s17_snow.svg", ground_shadow(1470, 800, 700, 40, 0.3, "#5a3a1e") + pile.replace("M1150 790", "M1150 700").replace(
    " 1790 790 Z", " 1790 700 Z").replace("C 1170 640, 1290 560, 1420 590", "C 1170 560, 1290 470, 1420 500").replace(
    "C 1500 520, 1640 540, 1690 640", "C 1500 430, 1640 450, 1690 550").replace("C 1760 650, 1800 720, 1790 700", "C 1760 560, 1800 630, 1790 700")
    + bowl + pro_label(1470, 300, "WHITE SNOW", 70, "#ffffff"),
    on_word="white", bob=4, period=3.4, phase=1.2)
lay("s17", "s17_q.svg", pro_label(960, 560, "?", 260, "#ffd23f"), on_word="why", pulse=0.06, pulse_period=1.6, anchor=[0.5, 0.45])
ambient("s17", "sparkles")

# ================================================================ s19 landing on your mitten; fluffy snow is mostly air
rb = random.Random(19)
bid19, bdef19 = blur_filter(10)
bokeh19 = bdef19 + f'<g filter="url(#{bid19})">' + "".join(
    f'<circle cx="{rb.uniform(0, 1920):.0f}" cy="{rb.uniform(0, 800):.0f}" r="{rb.uniform(14, 46):.0f}" fill="#ffffff" opacity="{rb.uniform(0.12, 0.35):.2f}"/>'
    for _ in range(34)) + '</g>'
fluff = ('<path d="M-20 880 C 80 800, 200 830, 300 860 C 420 790, 560 820, 640 870 C 760 800, 900 830, 1000 870 C 1120 800, 1260 820, 1360 860 '
         'C 1480 790, 1640 820, 1740 860 C 1820 820, 1900 830, 1940 850 V1100 H-20 Z" fill="#ffffff" stroke="#c3d3f0" stroke-width="8"/>'
         '<path d="M60 930 C 200 900, 330 920, 460 940 M900 930 C 1050 905, 1200 915, 1320 940" stroke="#dbe6f7" stroke-width="12" fill="none" stroke-linecap="round"/>')
save("s19.svg", scene(rect_fill(radial([(0, "#3a4fb0", 1), (0.6, "#1c2470", 1), (1, "#0b1040", 1)], cx=0.4, cy=0.4, r=0.85)),
                      bokeh19, glow_stars(40, 19, 700), fluff,
                      '<circle cx="1180" cy="820" r="14" fill="#ffffff" opacity="0.9"/><circle cx="1215" cy="770" r="20" fill="#ffffff" opacity="0.9"/>'))
lay("s19", "s19_mitten.svg", mitten_pro(640, 700, 1.7, "#e63950", rot=-8), bob=4, period=3.4, anchor=[640 / 1920, 0.65])
lay("s19", "s19_flake.svg", hero(650, 260, 160, "joy"), bob=4, period=3.4, sway=2, anchor=[650 / 1920, 260 / 1080])
zoom_in_ = ('<clipPath id="zc"><circle cx="1400" cy="440" r="290"/></clipPath>'
            '<circle cx="1400" cy="452" r="300" fill="#000000" opacity="0.25"/>'
            '<circle cx="1400" cy="440" r="290" fill="#0e1850"/>'
            '<g clip-path="url(#zc)">' + "".join(
                snowflake_pro(x, y, r_, k_, sd, pal, rot=rt, glow=False, sparkles=False) for x, y, r_, k_, sd, pal, rt in
                [(1270, 320, 55, "stellar", 61, "ice", 10), (1540, 300, 50, "simple", 62, "frost", 25), (1410, 470, 58, "stellar", 63, "frost", 5),
                 (1260, 610, 50, "sectored", 64, "ice", 40), (1560, 600, 55, "stellar", 66, "ice", 30), (1420, 700, 45, "simple", 69, "frost", 35)])
            + '</g><circle cx="1400" cy="440" r="290" fill="none" stroke="#ffffff" stroke-width="16"/>'
            + "".join(f'<text x="{x}" y="{y}" font-family="Poppins" font-weight="800" font-size="34" fill="#ffd23f" text-anchor="middle">AIR</text>'
                      for x, y in [(1405, 330), (1295, 470), (1530, 460), (1410, 600)]))
lay("s19", "s19_zoom.svg", zoom_in_, on_word="fluffy", bob=4, period=3.6, phase=0.6)
lay("s19", "s19_air.svg", badge(1400, 810, "9 PARTS AIR, 1 PART ICE", 44, "#ffd23f", w=650), on_word="nine", bob=4)
lay("s19", "s19_quiet.svg", pro_bubble(1400, 100, "SHHH... SO QUIET", 48, tail="none"), on_word="quiet", bob=4, phase=1)
ambient("s19", "snow", "sparkles")

# ================================================================ s21 recap: the whole trip, cloud to ground
trip = "M330 420 C 520 470, 600 470, 760 500 S 1020 560, 1180 590 S 1440 650, 1600 690"
save("s21.svg", scene(winter_evening(21, "day", pines=((110, 905, 0.9), (1860, 905, 0.9), (1000, 880, 0.5)), stars_n=0),
                      cloud_pro(330, 360, 620, 21, "day"), cloud_pro(1250, 170, 460, 22, "day", shadow=False),
                      dotted_path(trip, "#ffffff", 14, 0.95)))
steps = [("speck", 330, 420, 95, lambda: dust_speck(330, 420, 78, 5, face="happy")),
         ("six", 760, 500, 125, lambda: ice_hexagon(760, 520, 110, face="joy")),
         ("arms", 1180, 590, 175, lambda: snowflake_pro(1180, 590, 160, "simple", 3, "ice")),
         ("fall", 1600, 650, 190, lambda: hero(1600, 650, 175, "joy"))]
for k, (w, x, y, rad, fn) in enumerate(steps):
    lay("s21", f"s21_s{k + 1}.svg", fn() + num_badge(round(x - rad * 0.75), round(y - rad - 20), k + 1,
                                                    ["#ffd23f", "#7fd8ff", "#ffb3d1", "#b9f6ca"][k]),
        on_word=w, bob=5, phase=k * 0.6)
char("s21", "s21_zoomy.svg", lambda f: zoomy_pro(1560, 210, 0.7, rot=-10, face=f), "happy", bob=10, period=3.0, sway=2,
     anchor=[1560 / 1920, 210 / 1080])
ambient("s21", "sparkles")

# ================================================================ quiz pictures (shown beside the options)
save("q1.svg", scene(cloud_world(31, "#8aa3db", "#eef3fc", 24), ice_hexagon(960, 600, 400, face="curious"),
                     pro_label(330, 330, "?", 210, "#ffd23f"), pro_label(1600, 300, "?", 180, "#ffd23f")))
save("q2.svg", scene(rect_fill(radial([(0, "#ffffff", 1), (0.6, "#dfe9ff", 1), (1, "#a9bff0", 1)], cx=0.5, cy=0.45, r=0.8)),
                     ground_shadow(560, 860, 420, 40, 0.3, "#4a5a8a"), ice_cube(570, 860, 1.25),
                     ground_shadow(1360, 870, 720, 40, 0.3, "#4a5a8a"),
                     '<path d="M1010 760 H1710 C 1700 850, 1610 870, 1360 870 C 1110 870, 1020 850, 1010 760 Z" fill="#4f8fe8" stroke="#1f3f8a" stroke-width="9"/>'
                     '<path d="M1040 770 C 1060 620, 1180 540, 1310 570 C 1390 500, 1530 520, 1580 620 C 1650 630, 1690 700, 1680 770 Z" '
                     'fill="#ffffff" stroke="#8fa8d6" stroke-width="9" stroke-linejoin="round"/>',
                     sparkle(1200, 660, 26, "#9fd8ff"), sparkle(1450, 600, 22, "#9fd8ff"),
                     pro_label(960, 360, "?", 300, "#ffd23f")))
sp = '<rect x="952" y="0" width="16" height="1080" fill="#ffffff"/>'
save("q3.svg", scene('<clipPath id="L"><rect width="960" height="1080"/></clipPath><clipPath id="R"><rect x="960" width="960" height="1080"/></clipPath>'
                     f'<g clip-path="url(#L)">{rect_fill(radial([(0, "#7fb8ff", 1), (1, "#1d3f9e", 1)], cx=0.25, cy=0.5, r=0.6))}'
                     f'{hero(480, 560, 300, "joy")}</g>'
                     f'<g clip-path="url(#R)">{rect_fill(radial([(0, "#e2d4ff", 1), (1, "#6a4fc8", 1)], cx=0.75, cy=0.5, r=0.6))}'
                     + "".join(snowflake_pro(x, y, r_, "needle", rot=a, palette="frost") for x, y, r_, a in
                               [(1440, 560, 300, 22), (1180, 620, 170, 22), (1700, 620, 170, 22)]) + '</g>',
                     sp, pro_label(480, 160, "STAR", 100), pro_label(1440, 160, "NEEDLE", 100)))

# ================================================================ step cards (small framed pictures)
save("c1.svg", scene(cloud_world(41, "#8aa3db", "#eef3fc", 20), dust_speck(960, 560, 230, 3, face="happy"),
                     pollen_grain(1450, 330, 70), sparkle(560, 300, 40), sparkle(1380, 760, 30)))
save("c2.svg", scene(rect_fill(radial([(0, "#3f7cf0", 1), (0.6, "#1d3f9e", 1), (1, "#0b1a52", 1)], cx=0.5, cy=0.5, r=0.75)),
                     ice_hexagon(960, 580, 330, face="joy"), sparkle(420, 260, 44), sparkle(1520, 300, 36)))
save("c3.svg", scene(rect_fill(linear([(0, "#9fd6ff", 1), (1, "#eaf6ff", 1)])), hero(960, 540, 430, "happy")))
save("c4.svg", scene(arctic_sky("twilight"), glow_stars(40, 44, 600), cloud_pro(960, 300, 1500, 44, "pink"),
                     dotted_path("M960 330 C 760 520, 1160 620, 960 820", "#ffffff", 14, 0.9), hero(960, 700, 220, "joy")))

# ================================================================ thumbnail: the picture sits right; "FROM DUST?!" goes left
tb = rect_fill(radial([(0, "#9fd8ff", 1), (0.45, "#4a6fe0", 1), (1, "#22125e", 1)], cx=0.5, cy=0.48, r=0.75))
burst = "".join(f'<path d="M860 520 L{860 + math.cos(a) * 1700:.0f} {520 + math.sin(a) * 1700:.0f} L{860 + math.cos(a + 0.12) * 1700:.0f} '
                f'{520 + math.sin(a + 0.12) * 1700:.0f} Z" fill="#ffffff" opacity="0.08"/>' for a in [k * 0.4 for k in range(16)])
lens_in = (rect_fill(radial([(0, "#ffffff", 1), (1, "#bcd6f7", 1)], cx=0.5, cy=0.5, r=0.6)).replace(
    '<rect width="1920" height="1080"', '<rect x="-200" y="-200" width="400" height="400"') + dust_speck(0, 5, 82, 3, face="happy"))
save("thumb.svg", scene(tb, burst, glow_stars(40, 51, 1080), hero(840, 470, 380, "surprised"),
                        magnifier_pro(1230, 790, 150, lens_in, handle_angle=40), sparkle(1350, 300, 40), sparkle(450, 860, 30)))

with open(os.path.join(HERE, "layers.json"), "w") as f:
    json.dump(LAYERS, f, indent=1)
print("art written:", len(os.listdir(OUT)), "files")
