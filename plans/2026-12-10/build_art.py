"""Artwork for 2026-12-10 (riddles: five shooting-star riddles about the Geminid meteor shower), pro style with animated layers.
Run from the repo root:  python3 plans/2026-12-10/build_art.py
Writes scenes/*.svg and layers.json (the moving parts of each scene, merged into plan.json by make_plan.py).
New reusable svgkit pieces used here (NIGHT SKY & METEORS section): meteor_pro (6 colours, optional face), meteor_shower,
asteroid_pro (craters, trail of rocky bits, faint tail, "?" silhouette), comet_pro, constellation_pro + gemini_pro / gemini_xy
(Gemini from real star positions, Castor white and Pollux golden), crescent_moon_pro (sleepy face, nightcap), clock_pro
(minutes wedge), telescope_pro, airplane_pro, firework_pro, spacecraft_pro (space telescope or probe), blanket_pro, and winter
clothes for astronaut_pro(helmet=False): hat, scarf, mittens.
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
PINK = "#ff7ab0"

KIDA = dict(skin="tan", hair="brown", hair_style="short", suit="#ff8a3d", accent="#ffd23f", hat="#4d9dff", scarf="#ff5a6e", mittens="#ffd23f")
KIDB = dict(skin="brown", hair="black", hair_style="puffs", suit="#38c8ff", accent="#ff5a6e", hat="#ff5a6e", scarf="#ffd23f", mittens="#ff5a6e")
ADULT = dict(skin="light", hair="auburn", hair_style="bob", suit="#7a5cd0", accent="#4dff88", hat="#4dff88", scarf="#ffffff", mittens="#4d9dff")


def kid(x, y, s, pose="stand", face="happy", who=None, look=(0, 0), flip=False, shadow=True, adult=False):
    """A kid (or a grown-up) in winter clothes. A sitting figure is drawn lower so its hips rest on the ground at y."""
    if pose == "sit":
        y += s * (125 if adult else 100)
        shadow = False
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


def icon_disc(x, y, r, inner, fill="#1d1f4a", ring=GOLD):
    cid = f"ic{x}{y}{r}"
    return (f'<circle cx="{x}" cy="{y + 8}" r="{r}" fill="#000000" opacity="0.25"/>'
            f'<clipPath id="{cid}"><circle cx="{x}" cy="{y}" r="{r}"/></clipPath>'
            f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"/><g clip-path="url(#{cid})">{inner}</g>'
            f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{ring}" stroke-width="10"/>'
            f'<circle cx="{x}" cy="{y}" r="{r + 6}" fill="none" stroke="{INK}" stroke-width="5"/>')


def card_icon(bg1, bg2, *parts):
    return scene(rect_fill(radial([(0, bg1, 1), (1, bg2, 1)], cx=0.5, cy=0.42, r=0.75)), *parts,
                 sparkle(330, 240, 40), sparkle(1600, 280, 34), sparkle(1560, 820, 26), sparkle(300, 820, 22))


def night_sky(seed=1, n=110, kind="night"):
    return arctic_sky(kind) + glow_stars(n, seed, 760)


def winter_ground(seed=1, hills=760, field=850, house=None, pines=()):
    out = snow_hills(hills, far="#5a6aa8", near="#c8d4f2", shade="#9aaad8") + snowfield(field, seed, "#dde6fa", "#aab9e0")
    for (px, py, ps) in pines:
        out += pine_pro(px, py, ps, "#1d5a4a")
    if house:
        out += cozy_house(*house)
    return out


def panel(x, y, w, h, inner, ring="#ffffff", r=40):
    cid = f"pn{x}{y}"
    return (f'<rect x="{x - w / 2 + 8}" y="{y - h / 2 + 14}" width="{w}" height="{h}" rx="{r}" fill="#000000" opacity="0.3"/>'
            f'<clipPath id="{cid}"><rect x="{x - w / 2}" y="{y - h / 2}" width="{w}" height="{h}" rx="{r}"/></clipPath>'
            f'<g clip-path="url(#{cid})">{inner}</g>'
            f'<rect x="{x - w / 2}" y="{y - h / 2}" width="{w}" height="{h}" rx="{r}" fill="none" stroke="{ring}" stroke-width="10"/>'
            f'<rect x="{x - w / 2 - 6}" y="{y - h / 2 - 6}" width="{w + 12}" height="{h + 12}" rx="{r + 6}" fill="none" stroke="{INK}" stroke-width="5"/>')


def pea(x, y, r=60):
    g, gdef = radial([(0, "#d8ff9a", 1), (0.55, "#6fd04a", 1), (1, "#2f8a2a", 1)], cx=0.36, cy=0.3, r=0.8)
    return (gdef + f'<circle cx="{x}" cy="{y}" r="{r}" fill="url(#{g})" stroke="#1f5a1a" stroke-width="{r * 0.08:.1f}"/>'
            f'<ellipse cx="{x - r * 0.35:.1f}" cy="{y - r * 0.4:.1f}" rx="{r * 0.28:.1f}" ry="{r * 0.15:.1f}" fill="#ffffff" opacity="0.7" transform="rotate(-30 {x - r * 0.35:.1f} {y - r * 0.4:.1f})"/>')


def eye_icon(x, y, s=1.0, iris="#5a3a22"):
    """A big cute cartoon eye with lashes and two highlights."""
    g = (f'<path d="M-150 0 C -90 -100, 90 -100, 150 0 C 90 100, -90 100, -150 0 Z" fill="#ffffff" stroke="{INK}" stroke-width="12"/>'
         f'<circle cx="0" cy="0" r="66" fill="{iris}"/><circle cx="0" cy="0" r="34" fill="#140a06"/>'
         f'<circle cx="-22" cy="-24" r="16" fill="#ffffff"/><circle cx="20" cy="20" r="8" fill="#ffffff"/>'
         + "".join(f'<path d="M{x_} {y_} l {dx} {dy}" stroke="{INK}" stroke-width="12" stroke-linecap="round"/>'
                   for x_, y_, dx, dy in ((-110, -52, -24, -34), (-50, -74, -8, -40), (16, -78, 6, -40), (80, -64, 22, -34))))
    return f'<g transform="translate({x} {y}) scale({s})">{g}</g>'


def tablet(x, y, s=1.0, rot=-8):
    g, gdef = radial([(0, "#ffffff", 1), (0.5, "#bfe8ff", 1), (1, "#5aa8ff", 1)], cx=0.5, cy=0.45, r=0.7)
    gl, gldef = radial([(0, "#dff4ff", 0.6), (1, "#dff4ff", 0)])
    return (gdef + gldef + f'<g transform="translate({x} {y}) rotate({rot}) scale({s})">'
            f'<circle r="260" fill="url(#{gl})"/>'
            f'<rect x="-130" y="-180" width="260" height="360" rx="30" fill="#2a2e48" stroke="{INK}" stroke-width="10"/>'
            f'<rect x="-108" y="-150" width="216" height="290" rx="12" fill="url(#{g})"/>'
            f'<circle cx="0" cy="160" r="10" fill="#5a6090"/></g>')


def no_sign(x, y, r=110):
    return (f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="#ff3b5c" stroke-width="{r * 0.16:.0f}"/>'
            f'<path d="M{x - r * 0.7:.0f} {y - r * 0.7:.0f} L{x + r * 0.7:.0f} {y + r * 0.7:.0f}" stroke="#ff3b5c" stroke-width="{r * 0.16:.0f}" stroke-linecap="round"/>')


def ellipse_pts(cx, cy, rx, ry, rot, n=120, t0=0.0, t1=2 * math.pi):
    a = math.radians(rot)
    out = []
    for k in range(n + 1):
        t = t0 + (t1 - t0) * k / n
        px, py = rx * math.cos(t), ry * math.sin(t)
        out.append((cx + px * math.cos(a) - py * math.sin(a), cy + px * math.sin(a) + py * math.cos(a)))
    return out


def dashed_ring(cx, cy, r, color="#8fa8ff", w=5, op=0.55):
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{color}" stroke-width="{w}" stroke-dasharray="14 14" opacity="{op}"/>'


# ================================================================ s01 hook: a winter night, shooting stars fly out of Gemini
CAS = gemini_xy("Castor", 470, 330, 0.5, 90)
s01_bg = night_sky(1, 120) + gemini_pro(470, 330, 0.5, 90, size=0.75)
s01_bg += winter_ground(1, 770, 860, house=(1660, 865, 0.85, "#e8774a", "#5a3a8c", True), pines=((150, 870, 0.9), (1880, 880, 0.75), (1380, 830, 0.55)))
s01_bg += blanket_pro(1040, 905, 520, 120, "#ff5a6e", GOLD)
save("s01.svg", scene(s01_bg))
for k, (word, ang, dist, col, L_) in enumerate((("seen", 22, 470, "white", 360), ("december", 40, 330, "yellow", 290),
                                                  ("50", 10, 760, "green", 460), ("shooting", 28, 620, "white", 440),
                                                  ("wish", 14, 1000, "yellow", 520))):
    hx, hy = CAS[0] + math.cos(math.radians(ang)) * dist, CAS[1] + math.sin(math.radians(ang)) * dist
    lay("s01", f"s01_m{k + 1}.svg", meteor_pro(hx, hy, L_, ang, col, 13), on_word=word, twinkle=0.15, phase=0.3 * k,
        move=[math.cos(math.radians(ang)) * 60, math.sin(math.radians(ang)) * 60])
char("s01", "s01_kb.svg", lambda f: kid(800, 905, 0.72, "wave", f, KIDB, look=(4, -8)), "happy", bob=3, period=3.6)
char("s01", "s01_ka.svg", lambda f: kid(1080, 890, 0.64, "sit", f, KIDA, look=(2, -9)), "happy", bob=2, period=4.0, phase=1.1)
lay("s01", "s01_50.svg", badge(1180, 130, "50 IN 1 HOUR?", 56, GOLD, w=470), on_word="50", delay=0.4, bob=4)
char("s01", "s01_zoomy.svg", lambda f: zoomy_pro(1560, 400, 0.58, -12, f, look=(-6, -2)), "happy", bob=10, period=2.8, sway=2)
lay("s01", "s01_riddle.svg", pro_bubble(1580, 250, "RIDDLE #1!", 52), on_word="riddle", bob=5)
ambient("s01", "sparkles")

# ================================================================ q1 quiz picture: one streak and a question (what is it, really?)
q1 = (night_sky(11, 90) + winter_ground(11, 820, 900, pines=((260, 920, 0.8), (1700, 930, 0.9)))
      + meteor_pro(1180, 470, 900, 28, "white", 30) + question(700, 520, 300) + question(1500, 330, 160, "#ffffff"))
save("q1.svg", scene(q1, zoomy_pro(380, 760, 0.55, -10, "curious", look=(6, -6))))

# ================================================================ s02 meteoroids: little bits of rock and dust around the Sun; a pea; a grain of sand
s02_bg = space_sky("deep", 2, 90) + sun_pro(-60, 560, 190)
rr = random.Random(22)
bits = ""
for k in range(26):
    bx, by = rr.uniform(260, 1100), rr.uniform(120, 840)
    bits += asteroid_pro(bx, by, rr.uniform(7, 22), seed=k, tone=rr.choice(("gray", "warm", "gray")), craters=1)
s02_bg += bits
save("s02.svg", scene(s02_bg))
lay("s02", "s02_drift.svg", "".join(asteroid_pro(x_, y_, r_, seed=40 + i, tone="warm", craters=2) for i, (x_, y_, r_) in
                                    enumerate(((420, 300, 34), (760, 640, 28), (980, 260, 24)))), move=[140, 30], bob=6, period=4.5)
lay("s02", "s02_name.svg", pro_label(700, 170, "METEOROIDS", 110, GOLD), on_word="meteoroids", bob=4)
lay("s02", "s02_pea.svg", pea(1330, 420, 70) + asteroid_pro(1530, 420, 62, 7, "warm", face="happy", craters=2)
    + badge(1430, 560, "NO BIGGER THAN A PEA", 42, "#b8ff8a", w=520), on_word="pea", bob=4)
grain = dust_speck(0, 0, 26, 5, "#d9b27a")
lay("s02", "s02_sand.svg", magnifier_pro(1440, 720, 120, f'<rect x="-130" y="-130" width="260" height="260" fill="#fff3d6"/>{grain}', 40)
    + badge(1130, 780, "OR A GRAIN OF SAND!", 40, "#ffe0a8", w=460), on_word="sand", bob=4, phase=1)
ambient("s02", "motes")

# ================================================================ s03 22 miles every second; it squishes the air, the air glows: a meteor
s03_bg = space_sky("deep", 3, 80)
eg, edef = radial([(0, "#bfe8ff", 0.0), (0.86, "#8fd0ff", 0.0), (0.9, "#8fd0ff", 0.55), (0.95, "#5aa8ff", 0.25), (1, "#5aa8ff", 0)], cx=0.5, cy=0.5, r=0.5)
s03_bg += edef + f'<circle cx="760" cy="2700" r="2080" fill="url(#{eg})"/>'
s03_bg += earth_pro(760, 2700, 1880, seed=3, glow=False)
save("s03.svg", scene(s03_bg))
lay("s03", "s03_rock.svg", asteroid_pro(260, 250, 44, 9, "warm", face="curious", craters=2), move=[260, 120], bob=4)
lay("s03", "s03_fast.svg", badge(1300, 150, "22 MILES EVERY SECOND!", 52, GOLD, w=720), on_word="22", bob=4)
road = (f'<rect x="1240" y="310" width="520" height="250" fill="#1d2a5a"/><rect x="1240" y="470" width="520" height="90" fill="#4a5270"/>'
        + "".join(f'<rect x="{1260 + k * 110}" y="510" width="60" height="10" rx="5" fill="#ffd23f"/>' for k in range(5))
        + car_pro(1490, 500, 0.55, "#ff5a6e"))
lay("s03", "s03_car.svg", panel(1500, 435, 520, 250, road, ring=GOLD) + badge(1500, 610, "CAR: ABOUT 20 MINUTES", 36, "#ffffff", w=480),
    on_word="car", bob=3)
hot = radial([(0, "#ffffff", 0.95), (0.3, "#fff0a0", 0.8), (0.6, "#ff9a3d", 0.45), (1, "#ff5a3d", 0)])
lay("s03", "s03_streak.svg", hot[1] + f'<circle cx="980" cy="600" r="130" fill="url(#{hot[0]})"/>' + meteor_pro(980, 600, 820, 28, "yellow", 30),
    on_word="squishes", bob=3)
lay("s03", "s03_hot.svg", badge(860, 800, "SUPER HOT AIR GLOWS!", 44, "#ffb27a", w=560), on_word="hot", bob=4, phase=1)
lay("s03", "s03_whoosh.svg", pro_label(560, 450, "WHOOSH!", 110, "#ffffff"), on_word="whoosh", bob=5)
ambient("s03", "sparkles")

# ================================================================ s04 more than 30 miles up (above the airplanes); white, yellow, green, red, blue; like fireworks
s04_bg = rect_fill(linear([(0, "#060a2a", 1), (0.45, "#14206a", 1), (0.8, "#2f4aa8", 1), (1, "#5a7ad0", 1)])) + glow_stars(70, 4, 420)
s04_bg += winter_ground(4, 840, 900, house=(300, 905, 0.55, "#e8774a", "#5a3a8c", True), pines=((110, 915, 0.5), (1840, 915, 0.55)))
s04_bg += '<path d="M60 470 H1860" stroke="#ffd23f" stroke-width="6" stroke-dasharray="22 16" opacity="0.7"/>'
save("s04.svg", scene(s04_bg))
lay("s04", "s04_up.svg", badge(360, 530, "30+ MILES UP", 44, GOLD, w=380), on_word="30", bob=3)
lay("s04", "s04_plane.svg", airplane_pro(760, 700, 0.5) + badge(760, 800, "AIRPLANES: WAY LOWER", 36, "#ffffff", w=470), on_word="airplanes", bob=6, period=3.0)
for k, (word, col, x_, y_) in enumerate((("white", "white", 760, 320), ("yellow", "yellow", 1010, 390), ("green", "green", 1250, 300),
                                          ("red", "red", 1480, 400), ("blue", "blue", 1700, 320))):
    lay("s04", f"s04_c{k + 1}.svg", meteor_pro(x_, y_, 360, 32, col, 15), on_word=word, twinkle=0.12, phase=0.4 * k)
lay("s04", "s04_fw.svg", firework_pro(1480, 620, 130) + badge(1480, 800, "SAME TRICK AS FIREWORKS!", 36, "#ffffff", w=560),
    on_word="fireworks", bob=3)
ambient("s04", "sparkles")

# ================================================================ s05 bonus riddle: meteoroid, meteor, meteorite
p1 = space_sky("black", 51, 40, 700) + asteroid_pro(330, 520, 95, 12, "gray", face="happy", craters=3)
p2 = rect_fill(linear([(0, "#0d1440", 1), (1, "#3a4aa8", 1)])) + glow_stars(30, 52, 700) + meteor_pro(1080, 560, 520, 32, "white", 26, face="joy")
p3 = (rect_fill(linear([(0, "#1d2a6a", 1), (1, "#6a7ad0", 1)])) + glow_stars(20, 53, 400)
      + '<path d="M1300 700 C 1450 660, 1650 690, 1800 670 V1080 H1300 Z" fill="#5cae6a"/><path d="M1300 760 C 1450 740, 1650 760, 1800 750 V1080 H1300 Z" fill="#3f8f55"/>')
s05_bg = rect_fill(linear([(0, "#2a1458", 1), (1, "#120a2e", 1)]))
s05_bg += panel(330, 540, 520, 700, p1, ring="#c9a6ff") + panel(960, 540, 520, 700, p2, ring=ICE) + panel(1590, 540, 520, 700, p3, ring=GOLD)
save("s05.svg", scene(s05_bg))
lay("s05", "s05_t1.svg", badge(330, 280, "IN SPACE", 40, "#e8dcff", w=300) + pro_label(330, 780, "METEOROID", 66, "#e8dcff"), on_word="space", bob=3)
lay("s05", "s05_t2.svg", badge(960, 280, "IN THE SKY", 40, ICE, w=320) + pro_label(960, 780, "METEOR", 72, ICE), on_word="sky", bob=3, phase=1)
lay("s05", "s05_q.svg", question(1590, 520, 200), on_word="name", bob=5, fade=[1, 0, 0.66, 0.72])
lay("s05", "s05_t3.svg", badge(1590, 280, "ON THE GROUND", 40, GOLD, w=380) + asteroid_pro(1590, 640, 80, 14, "dark", face="joy", craters=3)
    + pro_label(1590, 800, "METEORITE!", 70, GOLD), on_word="meteorite", bob=3)
ambient("s05", "sparkles")

# ================================================================ card icons (no quiz answer is shown before its quiz)
save("c2.svg", card_icon("#3a2a8a", "#0e0626", sun_pro(260, 540, 120), dashed_ring(260, 540, 520, GOLD, 6, 0.4),
                         asteroid_pro(1150, 520, 190, 21, "silhouette", trail=9, trail_angle=200), question(1150, 600, 220)))
save("c3.svg", card_icon("#2a3a8a", "#070d33", gemini_pro(960, 560, 0.7, 90, size=0.9), question(1450, 420, 200), question(470, 420, 150)))
moonglow = radial([(0, "#fffbe6", 1), (0.25, "#fff6d0", 0.7), (1, "#fff6d0", 0)])
save("c4.svg", card_icon("#1d2a6a", "#070d33", moonglow[1] + f'<circle cx="960" cy="560" r="380" fill="url(#{moonglow[0]})"/>',
                         meteor_shower(960, 560, 8, 41, 380, 700, ("white",), (120, 220), (6, 8)), question(960, 640, 260)))
save("c5.svg", card_icon("#2a2a7a", "#070d33", glow_stars(60, 55, 1080), question(960, 640, 300)))

# ================================================================ s06 riddle 2: a rock more than 3 miles wide, closer to the Sun than Mercury, a trail Earth crosses
# (a diagram, not to scale: Phaethon's orbit dips inside Mercury's and reaches out past Earth's)
SUNX, SUNY, RM, RE = 700, 560, 230, 430
PERI, APH = 150, 1180
A_ = (PERI + APH) / 2
C_ = A_ - PERI
B_ = math.sqrt(A_ * A_ - C_ * C_)
ell = ellipse_pts(SUNX + C_, SUNY, A_, B_, 0, 160)
s06_bg = space_sky("deep", 6, 90) + sun_pro(SUNX, SUNY, 52)
s06_bg += dashed_ring(SUNX, SUNY, RM, "#ffb27a", 5, 0.6) + dashed_ring(SUNX, SUNY, RE, "#7fd8ff", 5, 0.6)
s06_bg += f'<path d="{smooth_d(ell[:-1])}" fill="none" stroke="#c9a6ff" stroke-width="5" stroke-dasharray="6 18" opacity="0.75"/>'
rr = random.Random(6)
s06_bg += "".join(f'<circle cx="{px + rr.uniform(-9, 9):.0f}" cy="{py + rr.uniform(-9, 9):.0f}" r="{rr.uniform(3, 7):.1f}" fill="#d9c2a0" opacity="0.85"/>'
                  for px, py in ell[::2])
merc = (SUNX + RM * math.cos(math.radians(235)), SUNY + RM * math.sin(math.radians(235)))
s06_bg += f'<circle cx="{merc[0]:.0f}" cy="{merc[1]:.0f}" r="20" fill="#b8a89a" stroke="#5a4a3a" stroke-width="4"/>'
save("s06.svg", scene(s06_bg))
# where Earth's orbit crosses Phaethon's path (upper crossing)
cross = min(((SUNX + RE * math.cos(t), SUNY + RE * math.sin(t)) for t in [math.radians(-90 + k * 0.25) for k in range(360)]),
            key=lambda q: min(math.hypot(q[0] - ex_, q[1] - ey_) for ex_, ey_ in ell))
px_, py_ = SUNX - PERI, SUNY
lay("s06", "s06_mys.svg", asteroid_pro(px_, py_, 48, 21, "silhouette") + question(px_, py_ + 26, 70), bob=4, period=3.4)
lay("s06", "s06_wide.svg", badge(460, 700, "MORE THAN 3 MILES WIDE", 38, "#ffffff", w=540), on_word="wide", bob=4)
lay("s06", "s06_merc.svg", badge(merc[0] - 10, merc[1] - 62, "MERCURY", 32, "#ffd8b8", w=230), on_word="mercury", bob=3)
lay("s06", "s06_closer.svg", badge(460, 795, "CLOSER THAN MERCURY!", 38, GOLD, w=500), on_word="closer", delay=0.3, bob=3, phase=1)
lay("s06", "s06_trail.svg", badge(1500, 230, "A TRAIL OF ROCKY BITS", 38, "#e0cba8", w=500), on_word="trail", bob=4, phase=0.5)
char("s06", "s06_earth.svg", lambda f: earth_pro(cross[0], cross[1], 62, face=f), "happy", on_word="december", bob=4)
lay("s06", "s06_dec.svg", badge(cross[0] + 250, cross[1] + 90, "EVERY DECEMBER!", 36, ICE, w=360), on_word="december", delay=0.3, bob=3)
ambient("s06", "sparkles")

# ================================================================ q2 quiz picture: the mystery rock and its trail (comet? asteroid? Moon?)
q2 = space_sky("deep", 12, 90) + sun_pro(-40, 980, 220)
q2 += asteroid_pro(1100, 470, 230, 21, "silhouette", trail=11, trail_angle=200) + question(1100, 560, 260)
save("q2.svg", scene(q2))

# ================================================================ s07 Phaethon, a rocky asteroid (most showers come from icy comets); 1 hour to walk across
s07_bg = space_sky("deep", 7, 90)
s07_bg += '<rect x="955" y="60" width="10" height="960" rx="5" fill="#ffffff" opacity="0.2"/>'
s07_bg += comet_pro(520, 400, 80, 205, 460, face="happy")
save("s07.svg", scene(s07_bg))
lay("s07", "s07_most.svg", badge(520, 700, "MOST SHOWERS: COMETS", 42, ICE, w=520) + badge(520, 800, "ICE + DUST", 40, "#ffffff", w=300),
    on_word="comets", bob=3)
char("s07", "s07_ph.svg", lambda f: asteroid_pro(1400, 560, 230, 3, "warm", face=f, look=(-6, 0)), "happy", on_word="rock", bob=6, period=3.6)
lay("s07", "s07_name.svg", badge(1400, 180, "GEMINIDS: FROM A ROCK!", 44, GOLD, w=580), on_word="rock", delay=0.3, bob=3)
lay("s07", "s07_walk.svg", astronaut_pro(1310, 352, 0.22, "walk", "happy", shadow=False)
    + '<path d="M1180 360 C 1300 300, 1450 300, 1580 370" stroke="#ffffff" stroke-width="6" fill="none" stroke-dasharray="10 14" opacity="0.8"/>',
    on_word="walking", move=[120, -10])
lay("s07", "s07_hour.svg", clock_pro(1700, 640, 95, 1, 0, wedge=(0, 59.5, GOLD), color="#ff8a3d", face="happy") + badge(1690, 800, "ABOUT 1 HOUR!", 38, "#ffffff", w=330),
    on_word="hour", bob=4)
ambient("s07", "sparkles")

# ================================================================ s08 Earth passes through Phaethon's rocky bits every December; found in 1983 by a space telescope
s08_bg = space_sky("deep", 8, 80)
rr = random.Random(8)
band = ""
for k in range(160):
    t = rr.uniform(0, 1)
    bx = -100 + t * 2200
    by = 120 + t * 620 + rr.gauss(0, 70)
    band += f'<circle cx="{bx:.0f}" cy="{by:.0f}" r="{rr.uniform(2.5, 8):.1f}" fill="#d9c2a0" opacity="{rr.uniform(0.5, 0.95):.2f}"/>'
bgid, bgdef = linear([(0, "#c9a6ff", 0), (0.5, "#c9a6ff", 0.18), (1, "#c9a6ff", 0)], x1=0, y1=0, x2=0, y2=1)
s08_bg += bgdef + f'<path d="M-100 0 L2100 620 L2100 880 L-100 260 Z" fill="url(#{bgid})"/>' + band
save("s08.svg", scene(s08_bg))
char("s08", "s08_earth.svg", lambda f: earth_pro(1240, 520, 190, 4, face=f, look=(-6, -2)), "happy", move=[-90, 20], bob=3)
lay("s08", "s08_dec.svg", badge(1240, 820, "EVERY DECEMBER", 42, ICE, w=420), on_word="december", bob=3)
lay("s08", "s08_meteors.svg", meteor_shower(1150, 500, 8, 81, 200, 330, ("white", "yellow"), (60, 130), (5, 8), (150, 260)),
    on_word="geminids", twinkle=0.2)
lay("s08", "s08_scope.svg", spacecraft_pro(390, 650, 0.62, "telescope", -14) + badge(390, 820, "A TELESCOPE IN SPACE", 38, "#ffffff", w=470),
    on_word="telescope", bob=6, period=3.8)
lay("s08", "s08_1983.svg", calendar_pro(700, 330, 0.62, "1983", "FOUND!", "#ff8a3d"), on_word="1983", bob=4)
ambient("s08", "sparkles")

# ================================================================ s09 a puzzle: near the Sun it brightens and grows a tiny tail (a "rock comet"); Japan, 2028
s09_bg = space_sky("deep", 9, 70) + sun_pro(-120, 560, 300)
save("s09.svg", scene(s09_bg))
char("s09", "s09_ph.svg", lambda f: asteroid_pro(720, 560, 150, 3, "warm", face=f, look=(-4, 0)), "curious", bob=5)
lay("s09", "s09_glow.svg", asteroid_pro(720, 560, 150, 3, "warm", face="surprised", tail=True, trail_angle=0, glow="#fff3b0"),
    on_word="brighter", bob=5)
lay("s09", "s09_tail.svg", badge(1000, 820, "A TINY TAIL!", 44, "#cfe8ff", w=380), on_word="tail", bob=3)
lay("s09", "s09_rc.svg", pro_label(720, 230, "A ROCK COMET?", 96, GOLD), on_word="rock", bob=4)
lay("s09", "s09_probe.svg", spacecraft_pro(1520, 420, 0.75, "probe", -12), on_word="japan", move=[-90, 20], bob=6, period=3.4)
lay("s09", "s09_2028.svg", calendar_pro(1560, 720, 0.5, "2028", "LAUNCH", "#ff5a6e") + badge(1560, 560 + 300, "JAPAN", 38, "#ffffff", w=220),
    on_word="2028", bob=3)
ambient("s09", "sparkles")

# ================================================================ s10 riddle 3: a group of stars named after twins, one white, one golden; the Geminids fly out of it
G10 = (600, 470, 0.62)
s10_bg = night_sky(10, 130, "night")
s10_bg += gemini_pro(*G10, 90, lines=False, size=0.8)
s10_bg += ('<path d="M-20 900 C 200 860, 400 880, 600 870 S 1000 850, 1300 880 S 1700 860, 1940 870 V1100 H-20 Z" fill="#0a1030"/>'
           + "".join(pine_pro(x_, 905, s_, "#0d1a3a", snow=False) for x_, s_ in ((80, 0.6), (300, 0.45), (1500, 0.5), (1700, 0.65), (1860, 0.5))))
save("s10.svg", scene(s10_bg))
lay("s10", "s10_lines.svg", gemini_pro(*G10, 90, size=0.8), on_word="group", bob=2)
lay("s10", "s10_twins.svg", badge(1420, 200, "NAMED AFTER TWINS", 46, "#ffffff", w=520), on_word="twins", bob=4)
c10, p10 = gemini_xy("Castor", *G10, 90), gemini_xy("Pollux", *G10, 90)
wg = radial([(0, "#ffffff", 0.9), (1, "#ffffff", 0)])
gg = radial([(0, "#ffd27a", 0.95), (1, "#ffd27a", 0)])
lay("s10", "s10_white.svg", wg[1] + f'<circle cx="{c10[0]:.0f}" cy="{c10[1]:.0f}" r="70" fill="url(#{wg[0]})"/>' + sparkle(c10[0], c10[1], 46, "#ffffff")
    + badge(c10[0] + 60, c10[1] - 110, "WHITE", 36, "#ffffff", w=200), on_word="white", pulse=0.08, pulse_period=1.6)
lay("s10", "s10_gold.svg", gg[1] + f'<circle cx="{p10[0]:.0f}" cy="{p10[1]:.0f}" r="80" fill="url(#{gg[0]})"/>' + sparkle(p10[0], p10[1], 52, "#ffd27a")
    + badge(p10[0] - 90, p10[1] - 110, "GOLDEN", 36, "#ffd27a", w=220), on_word="golden", pulse=0.08, pulse_period=1.6, phase=0.5)
lay("s10", "s10_fly.svg", meteor_shower(c10[0], c10[1], 9, 101, 220, 700, ("white", "yellow", "white"), (140, 300), (7, 11), (-30, 120)),
    on_word="fly", twinkle=0.15)
lay("s10", "s10_q.svg", question(1460, 560, 200), on_word="riddle", bob=5)
ambient("s10", "sparkles")

# ================================================================ q3 quiz picture: two bright stars, white and golden, in a sky window (no names)
q3 = night_sky(13, 100) + gg[1] + wg[1]
q3 += f'<circle cx="760" cy="430" r="120" fill="url(#{gg[0]})"/>' + sparkle(760, 430, 80, "#ffd27a")
q3 += f'<circle cx="1160" cy="360" r="110" fill="url(#{wg[0]})"/>' + sparkle(1160, 360, 72, "#ffffff")
q3 += question(960, 780, 220)
save("q3.svg", scene(q3))

# ================================================================ s11 Gemini, the Twins: Castor (white) and Pollux (golden); the meteors seem to start near Castor
G11 = (700, 480, 0.95)
s11_bg = rect_fill(radial([(0, "#2a3a9a", 1), (1, "#070d33", 1)], cx=0.4, cy=0.4, r=0.8)) + glow_stars(90, 111, 1000)
save("s11.svg", scene(s11_bg))
char("s11", "s11_gem.svg", lambda f: gemini_pro(*G11, 90, faces={"Castor": f, "Pollux": f}, names=True, size=1.45), "happy", bob=3, period=3.8)
c11 = gemini_xy("Castor", *G11, 90)
lay("s11", "s11_title.svg", pro_label(1500, 200, "GEMINI", 120, GOLD) + badge(1500, 290, "THE TWINS", 44, "#ffffff", w=320), on_word="gemini's", bob=4)
lay("s11", "s11_story.svg", badge(1500, 460, "TWIN BROTHERS", 40, "#ffd27a", w=380) + badge(1500, 550, "IN AN OLD STORY", 40, "#ffd27a", w=420),
    on_word="story", bob=3)
lay("s11", "s11_fly.svg", meteor_shower(c11[0], c11[1], 10, 112, 160, 760, ("white", "yellow", "green", "white"), (140, 320), (7, 12), (-10, 200)),
    on_word="start", twinkle=0.15)
ambient("s11", "sparkles")

# ================================================================ s12 the radiant: like driving through falling snow; Earth zooms through the trail the same way
VX, VY = 480, 470
left = rect_fill(linear([(0, "#0a1030", 1), (1, "#1d2a6a", 1)]))
left += f'<path d="M{VX} {VY} L-200 1080 L1160 1080 Z" fill="#2a2e48"/>'
left += f'<path d="M{VX} {VY} L380 1080 M{VX} {VY} L580 1080" stroke="#ffd23f" stroke-width="10" stroke-dasharray="40 40" opacity="0.8"/>'
hb = radial([(0, "#fff6c2", 0.5), (1, "#fff6c2", 0)])
left += hb[1] + f'<ellipse cx="{VX}" cy="{VY + 200}" rx="420" ry="300" fill="url(#{hb[0]})"/>'
rr = random.Random(12)
for k in range(70):
    a = rr.uniform(0, 2 * math.pi)
    d0 = rr.uniform(30, 420)
    L_ = d0 * rr.uniform(0.15, 0.35)
    x0, y0 = VX + math.cos(a) * d0, VY + math.sin(a) * d0
    left += f'<path d="M{x0:.0f} {y0:.0f} l {math.cos(a) * L_:.0f} {math.sin(a) * L_:.0f}" stroke="#ffffff" stroke-width="{2 + d0 / 90:.1f}" stroke-linecap="round" opacity="0.85"/>'
left += ('<path d="M-20 1080 V860 C 200 800, 760 800, 980 860 V1080 Z" fill="#111633"/>'
         '<path d="M-20 0 H980 V60 C 700 110, 260 110, -20 60 Z" fill="#111633"/>')
right = space_sky("deep", 121, 60)
right += meteor_shower(1450, 380, 10, 122, 90, 420, ("white", "yellow"), (60, 170), (5, 9))
right += earth_pro(1450, 780, 170, 5, face="happy", look=(0, -8))
s12_bg = ('<clipPath id="L12"><rect width="960" height="1080"/></clipPath><clipPath id="R12"><rect x="960" width="960" height="1080"/></clipPath>'
          f'<g clip-path="url(#L12)">{left}</g><g clip-path="url(#R12)">{right}</g><rect x="952" y="0" width="16" height="1080" fill="#ffffff"/>')
save("s12.svg", scene(s12_bg))
lay("s12", "s12_far.svg", badge(960, 150, "THE STARS ARE MUCH FARTHER AWAY", 40, "#ffffff", w=800), on_word="farther", bob=3)
lay("s12", "s12_snow.svg", badge(480, 300, "LIKE DRIVING IN SNOW!", 40, ICE, w=520), on_word="snow", bob=4)
lay("s12", "s12_one.svg", pro_label(VX, VY + 30, "ONE SPOT!", 64, GOLD), on_word="spot", bob=4)
lay("s12", "s12_earth.svg", badge(1440, 300 - 40, "EARTH IN THE TRAIL", 38, GOLD, w=440), on_word="earth", bob=4)

# ================================================================ s13 riddle 4: often the brightest thing at night; my light hides faint meteors; a thin sliver that goes to bed early
s13_bg = night_sky(13, 120) + moonglow[1] + f'<circle cx="300" cy="860" r="520" fill="url(#{moonglow[0]})"/>'
s13_bg += winter_ground(13, 800, 880, house=(1450, 885, 0.7, "#e8774a", "#5a3a8c", True), pines=((1080, 895, 0.65), (1800, 900, 0.8)))
save("s13.svg", scene(s13_bg))
lay("s13", "s13_bright.svg", badge(470, 470, "I SHINE AT NIGHT", 44, "#fff6d0", w=440), on_word="shine", bob=4)
lay("s13", "s13_faint.svg", meteor_shower(1350, 220, 7, 131, 80, 420, ("white",), (120, 220), (5, 8), (0, 160)),
    on_word="night", fade=[1, 0.15, 0.35, 0.6])
lay("s13", "s13_hide.svg", badge(1300, 140, "IT CAN HIDE FAINT METEORS", 40, "#ffffff", w=620), on_word="hide", bob=3)
lay("s13", "s13_sliver.svg", badge(470, 570, "A THIN SLIVER", 44, GOLD, w=400), on_word="sliver", bob=4, phase=1)
lay("s13", "s13_bed.svg", pro_bubble(700, 680, "ZZZ... BED EARLY!", 44, tail="left"), on_word="bed", bob=5)
lay("s13", "s13_q.svg", question(380, 340, 200), on_word="riddle", bob=5)
ambient("s13", "sparkles")

# ================================================================ q4 quiz picture: a bright glow behind the hill (no Moon shown)
q4 = night_sky(14, 100) + moonglow[1] + f'<circle cx="960" cy="820" r="560" fill="url(#{moonglow[0]})"/>'
q4 += winter_ground(14, 760, 860, pines=((300, 880, 0.8), (1600, 880, 0.9))) + question(960, 470, 280)
save("q4.svg", scene(q4))

# ================================================================ s14 2026: Sunday Dec 13 into Monday; the thin Moon sets in the evening, then extra dark; south of the equator: fewer
s14_bg = rect_fill(linear([(0, "#070d33", 1), (0.6, "#1d2a6a", 1), (0.9, "#4a3a8a", 1), (1, "#8a5a9a", 1)])) + glow_stars(110, 14, 640)
s14_bg += winter_ground(14, 790, 880, pines=((1150, 880, 0.6), (1300, 890, 0.75), (1880, 900, 0.7)))
save("s14.svg", scene(s14_bg))
lay("s14", "s14_cal.svg", calendar_pro(1560, 400, 0.85, "13", "SUN, DEC", "#ff5a6e") + badge(1560, 640, "2026", 48, GOLD, w=220),
    on_word="sunday", bob=4)
char("s14", "s14_moon.svg", lambda f: crescent_moon_pro(520, 420, 120, 0.17, -30, face=f, nightcap=True), "blink", on_word="moon",
     move=[-30, 150], bob=3)
lay("s14", "s14_dark.svg", badge(960, 170, "THEN: EXTRA DARK SKY!", 46, "#ffffff", w=600), on_word="dark", bob=4)
lay("s14", "s14_stars.svg", glow_stars(90, 141, 700), on_word="dark", fade=[0, 1, 0.45, 0.7])
lay("s14", "s14_south.svg", badge(1000, 290, "SOUTH OF THE EQUATOR: FEWER", 36, ICE, w=640), on_word="equator", bob=3)
ambient("s14", "sparkles")

# ================================================================ s15 about 50 an hour (almost one a minute); 160+ years ago 10 to 20; now 100+ in perfect skies
old = (rect_fill(linear([(0, "#3a2a1a", 1), (1, "#8a6a3a", 1)])) + glow_stars(40, 151, 700)
       + meteor_pro(700, 380, 220, 30, "orange", 9) + meteor_pro(520, 520, 200, 40, "yellow", 8)
       + '<path d="M0 860 C 200 820, 500 840, 960 830 V1080 H0 Z" fill="#2a1a0a"/>')
new = (space_sky("deep", 152, 80) + meteor_shower(1440, 250, 16, 153, 120, 520, ("white", "yellow", "green", "white"), (90, 200), (5, 9), (-60, 240))
       + '<path d="M960 860 C 1200 820, 1500 840, 1920 830 V1080 H960 Z" fill="#0a1030"/>')
s15_bg = ('<clipPath id="L15"><rect width="960" height="1080"/></clipPath><clipPath id="R15"><rect x="960" width="960" height="1080"/></clipPath>'
          f'<g clip-path="url(#L15)">{old}</g><g clip-path="url(#R15)">{new}</g><rect x="952" y="0" width="16" height="1080" fill="#ffffff"/>')
save("s15.svg", scene(s15_bg))
lay("s15", "s15_clock.svg", clock_pro(1440, 470, 115, 10, 1, wedge=(0, 1.2, GOLD), color="#38c8ff", face="happy")
    + badge(1440, 665, "DARK NIGHT: ABOUT 50", 40, "#ffffff", w=500), on_word="50", bob=4)
lay("s15", "s15_min.svg", badge(1440, 760, "ALMOST 1 A MINUTE!", 42, GOLD, w=480), on_word="minute", bob=3)
lay("s15", "s15_old.svg", badge(460, 160, "160+ YEARS AGO", 40, "#ffe0a8", w=380) + badge(460, 250, "10 TO 20 AN HOUR", 38, "#ffffff", w=420),
    on_word="ago", bob=3)
lay("s15", "s15_new.svg", badge(1440, 170, "PERFECT SKIES: 100+", 40, GOLD, w=480), on_word="perfect", bob=3)
ambient("s15", "sparkles")

# ================================================================ s16 riddle 5: you have two of me; I need 20 to 30 minutes in the dark to get ready
# (a different place: a dark backyard - lights off, a wooden fence, frosty grass)
s16_bg = rect_fill(linear([(0, "#03051a", 1), (1, "#0d1440", 1)])) + glow_stars(25, 16, 640)
rr = random.Random(16)
s16_bg += "".join(f'<ellipse cx="{x_}" cy="{690 - rr.uniform(0, 60):.0f}" rx="{rr.uniform(90, 150):.0f}" ry="{rr.uniform(110, 170):.0f}" fill="#0b1230"/>' for x_ in range(80, 1900, 170))
s16_bg += '<rect x="0" y="690" width="1920" height="200" fill="#4a2e1e"/>'
s16_bg += "".join(f'<path d="M{x_} 892 V700 L{x_ + 40} 668 L{x_ + 80} 700 V892 Z" fill="#6b4428" stroke="#2a1a10" stroke-width="5"/>'
                  f'<path d="M{x_ + 14} 712 V880" stroke="#8a5a35" stroke-width="6" opacity="0.6"/>' for x_ in range(-20, 1940, 92))
s16_bg += '<rect x="0" y="740" width="1920" height="18" fill="#5a3a22" opacity="0.9"/><rect x="0" y="830" width="1920" height="18" fill="#5a3a22" opacity="0.9"/>'
s16_bg += rect_fill(linear([(0, "#000000", 0), (0.8, "#000000", 0), (1, "#000000", 0)]))
s16_bg += '<path d="M-20 880 C 400 860, 1200 890, 1940 870 V1100 H-20 Z" fill="#1f3a3a"/>'
s16_bg += "".join(f'<path d="M{rr.uniform(0, 1920):.0f} {rr.uniform(890, 1060):.0f} l 6 -22 l 6 22" stroke="#cfe6ff" stroke-width="3" fill="none" opacity="0.5"/>' for _ in range(70))
s16_bg += blanket_pro(700, 920, 560, 130, "#ff5a6e", GOLD)
save("s16.svg", scene(s16_bg))
char("s16", "s16_kid.svg", lambda f: kid(700, 880, 0.7, "sit", f, KIDA, look=(4, -8)), "happy", bob=2, period=4.2)
lay("s16", "s16_more.svg", glow_stars(80, 161, 700), fade=[0, 1, 0.2, 1.0])
lay("s16", "s16_two.svg", badge(700, 180, "YOU HAVE 2 OF ME", 46, "#ffffff", w=480), on_word="two", bob=4)
lay("s16", "s16_clock.svg", clock_pro(1400, 470, 140, 10, 30, wedge=(0, 30, GOLD), color="#7a5cd0", face="calm")
    + badge(1400, 700, "20 TO 30 MINUTES", 44, GOLD, w=460), on_word="minutes", bob=4)
lay("s16", "s16_q.svg", question(1000, 460, 180), on_word="riddle", bob=5)
ambient("s16", "sparkles")

# ================================================================ q5 quiz picture: a kid in the dark under the stars (mittens and ears in view: no hint)
q5 = rect_fill(linear([(0, "#03051a", 1), (1, "#141e55", 1)])) + glow_stars(70, 17, 700)
q5 += snow_hills(820, far="#1d2550", near="#3a4680", shade="#2a3466") + kid(820, 1000, 0.78, "wave", "happy", KIDB, look=(4, -8))
q5 += question(1350, 420, 260)
save("q5.svg", scene(q5))

# ================================================================ s17 give your eyes time; screens away (they spoil night vision); no telescope: just your eyes, a big part of the sky
s17_bg = night_sky(17, 140) + meteor_shower(1300, 120, 6, 171, 100, 500, ("white", "yellow"), (120, 220), (5, 8), (20, 160))
save("s17.svg", scene(s17_bg))
char("s17", "s17_kid.svg", lambda f: kid(560, 1380, 1.55, "stand", f, KIDB, look=(4, -9), shadow=False), "happy", bob=3, period=4)
lay("s17", "s17_tab.svg", tablet(1040, 500, 0.7) + no_sign(1040, 500, 170) + badge(1040, 760, "SCREENS AWAY!", 40, "#ffffff", w=380),
    on_word="screens", bob=4)
lay("s17", "s17_scope.svg", telescope_pro(1500, 660, 0.7) + badge(1490, 790, "NO TELESCOPE NEEDED", 34, GOLD, w=420), on_word="telescope", bob=3)
lay("s17", "s17_eyes.svg", pro_label(1180, 230, "JUST YOUR EYES!", 100, GOLD), on_word="eyes", bob=4)
ambient("s17", "sparkles")

# ================================================================ s18 how to watch with a grown-up: dark place, dress warm, lie back, big patch of sky; before midnight, from 9 or 10 pm
s18_bg = night_sky(18, 150)
s18_bg += winter_ground(18, 780, 870, pines=((1840, 880, 0.7),))
s18_bg += "".join(cozy_house(x_, 790, 0.22, "#e8774a", "#5a3a8c", True) for x_ in (120, 200, 290))
s18_bg += blanket_pro(1160, 905, 760, 140, "#4d9dff", "#ffffff")
save("s18.svg", scene(s18_bg))
char("s18", "s18_adult.svg", lambda f: kid(1310, 880, 0.82, "sit", f, ADULT, look=(-3, -9), adult=True), "happy", bob=2, period=4.4)
char("s18", "s18_kid.svg", lambda f: kid(1030, 880, 0.64, "sit", f, KIDB, look=(3, -9)), "joy", bob=2, period=4.0, phase=1)
lay("s18", "s18_dark.svg", badge(450, 640, "FAR FROM LIGHTS", 38, "#ffffff", w=400), on_word="dark", bob=3)
lay("s18", "s18_warm.svg", mitten_pro(720, 640, 0.42, "#ff5a6e", rot=-12) + badge(720, 790, "DRESS WARM!", 40, "#ff9ab0", w=340), on_word="warm", bob=4)
lay("s18", "s18_look.svg", meteor_shower(1150, 110, 6, 181, 60, 300, ("white", "yellow", "green"), (140, 240), (6, 10), (10, 120))
    + badge(760, 330, "LOOK AT A BIG PATCH OF SKY", 38, GOLD, w=600), on_word="patch", bob=3)
lay("s18", "s18_time.svg", clock_pro(1640, 300, 110, 9, 0, color="#ff8a3d", face="happy") + badge(1640, 470, "FROM 9 OR 10 PM", 38, "#ffffff", w=400),
    on_word="midnight", bob=4)
ambient("s18", "sparkles")

# ================================================================ q6 would you rather: ride Phaethon around the Sun (almost 1.5 years) or zoom 22 miles a second
q6l = space_sky("deep", 61, 60) + sun_pro(260, 540, 90) + dashed_ring(260, 540, 300, GOLD, 6, 0.6)
q6l += asteroid_pro(560, 420, 120, 3, "warm", face="joy") + astronaut_pro(560, 330, 0.3, "wave", "joy", shadow=False)
q6r = space_sky("deep", 62, 60) + meteor_pro(1500, 560, 700, 25, "yellow", 70, face="joy")
q6 = ('<clipPath id="L6"><rect width="960" height="1080"/></clipPath><clipPath id="R6"><rect x="960" width="960" height="1080"/></clipPath>'
      f'<g clip-path="url(#L6)">{q6l}</g><g clip-path="url(#R6)">{q6r}</g><rect x="952" y="0" width="16" height="1080" fill="#ffffff"/>')
q6 += badge(480, 880 - 60, "RIDE PHAETHON", 44, GOLD, w=380) + badge(1440, 880 - 60, "ZOOM LIKE A METEOR", 44, ICE, w=480)
save("q6.svg", scene(q6))

# ================================================================ s19 recap: five riddles solved (space rock, Phaethon, Gemini, the thin Moon, your eyes)
s19_bg = rect_fill(radial([(0, "#3a2a8a", 1), (1, "#0e0626", 1)], cx=0.5, cy=0.45, r=0.8)) + glow_stars(100, 19, 1000)
save("s19.svg", scene(s19_bg))
REC = [("rock", 310, 520, meteor_pro(360, 560, 180, 30, "yellow", 14) + asteroid_pro(290, 470, 44, 30, "warm", face="happy", craters=1), "SPACE ROCK"),
       ("phaethon", 635, 380, asteroid_pro(635, 390, 110, 3, "warm", face="happy"), "PHAETHON"),
       ("twins", 960, 520, gemini_pro(960, 520, 0.36, 90, size=0.6), "GEMINI"),
       ("moon", 1285, 380, crescent_moon_pro(1275, 400, 100, 0.18, -30, face="blink", nightcap=True, earthshine=False), "THIN MOON"),
       ("eyes", 1610, 520, eye_icon(1610, 520, 0.62), "YOUR EYES")]
for k, (word, x_, y_, inner, lab) in enumerate(REC):
    disc = icon_disc(x_, y_, 150, f'<rect x="{x_ - 160}" y="{y_ - 160}" width="320" height="320" fill="#1d1f4a"/>' + inner)
    lay("s19", f"s19_{k + 1}.svg", disc + badge(x_, y_ + 205, lab, 38, GOLD, w=320) + pro_label(x_ - 110, y_ - 105, str(k + 1), 70, "#ffffff"),
        on_word=word, bob=4, phase=0.5 * k)
ambient("s19", "sparkles")

# ================================================================ s20 payoff: "Look, a shooting star!" - a tiny piece of space rock, glowing high above; riddle solved
s20_bg = night_sky(20, 130) + gemini_pro(1500, 330, 0.42, 90, size=0.7)
s20_bg += snow_hills(820, far="#5a6aa8", near="#c8d4f2", shade="#9aaad8") + snowfield(900, 20, "#dde6fa", "#aab9e0")
s20_bg += "".join(pine_pro(x_, 910, s_, "#1d5a4a") for x_, s_ in ((1760, 0.85), (1880, 0.6)))
save("s20.svg", scene(s20_bg))
char("s20", "s20_met.svg", lambda f: meteor_pro(1150, 440, 560, 160, "yellow", 66, face=f, look=(-4, 4)), "happy", move=[-110, 40], bob=6)
char("s20", "s20_kb.svg", lambda f: kid(420, 960, 0.88, "wave", f, KIDB, look=(6, -8)), "joy", bob=3)
char("s20", "s20_ka.svg", lambda f: kid(700, 960, 0.78, "stand", f, KIDA, look=(6, -9)), "happy", bob=2, phase=1)
lay("s20", "s20_look.svg", pro_bubble(560, 240, "LOOK, A SHOOTING STAR!", 44, tail="down"), on_word="look", bob=4)
lay("s20", "s20_rock.svg", badge(1200, 620, "A TINY SPACE ROCK!", 44, GOLD, w=480), on_word="piece", bob=4)
char("s20", "s20_zoomy.svg", lambda f: zoomy_pro(1520, 760, 0.55, -20, f, look=(-6, -4)), "joy", bob=10, period=2.6)
lay("s20", "s20_solved.svg", pro_label(1130, 200, "RIDDLE SOLVED!", 92, GOLD), on_word="solved", bob=4)
ambient("s20", "sparkles")

# ================================================================ thumbnail: a big friendly meteor zooming out of Gemini over a winter hill, a kid looking up
th = night_sky(99, 140) + gemini_pro(330, 260, 0.42, 90, size=0.7)
th += meteor_shower(gemini_xy("Castor", 330, 260, 0.42, 90)[0], gemini_xy("Castor", 330, 260, 0.42, 90)[1], 9, 991, 140, 900,
                    ("white", "yellow", "green", "white"), (160, 380), (7, 12), (0, 80))
th += winter_ground(99, 860, 940, pines=((1650, 960, 0.8),))
th += meteor_pro(860, 480, 900, 30, "yellow", 115, face="joy")
th += kid(1260, 1180, 0.95, "wave", "surprised", KIDB, look=(-6, -8), shadow=False)
save("thumb.svg", scene(th))

json.dump(LAYERS, open(os.path.join(HERE, "layers.json"), "w"), indent=1)
print("scenes:", len([f for f in os.listdir(OUT) if not f.endswith("_blink.svg")]), "files,", len(LAYERS), "scenes with layers")
