"""Artwork for 2026-12-07 (what if you went to the Moon? five Moon surprises), pro style with animated layers.
Run from the repo root:  python3 plans/2026-12-07/build_art.py
Writes scenes/*.svg and layers.json (the moving parts of each scene, merged into plan.json by make_plan.py).
New reusable svgkit pieces used here (MOON & SPACE section): space_sky, moon_ground, crater_pro, moon_globe, earth_pro
(with phases), astronaut_pro (a kid in a spacesuit, 6 poses, 5 skin tones, 3 hair styles, gold visor), boot_print,
capsule_pro, car_pro, scale_pro, sound_waves, radio_waves, calendar_pro, kettle_pro, launch_tower, lander_base,
and zoomy_pro(level_face=True) so Zoomy can stand on its fins with its face upright.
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


def question(x, y, size=220):
    return pro_label(x, y, "?", size, "#ffd23f")


def zoomy_up(x, ground, s=1.0, face="happy", flame=False):
    """Zoomy standing on its fins (nose up), feet on the ground line."""
    return ground_shadow(x, ground, 150 * s, 26 * s, 0.35, "#000000") + zoomy_pro(x, ground - 150 * s, s, rot=-90, face=face, trail=False,
                                                                                    flame=flame, level_face=True)


def kid(x, y, s=0.85, pose="stand", skin="tan", hair="brown", hs="short", accent="#ff5a6e", flip=False, look=(0, 0), shadow=True):
    """You: the viewer's astronaut (warm tan skin, brown hair, red trim) - or a friend with other colours."""
    return lambda f: astronaut_pro(x, y, s, pose, f, skin, hair, hs, accent=accent, flip=flip, look=look, shadow=shadow)


FRIEND = dict(skin="deep", hair="black", hs="puffs", accent="#38c8ff")


def moonscape(seed=1, ground=760, earth=None, sun=None, stars=60, tone="gray", craters=6):
    out = space_sky("black", seed, stars, ground - 40)
    if sun:
        out += sun_pro(*sun)
    if earth:
        out += earth_pro(*earth)
    return out + moon_ground(ground, seed + 1, tone, craters)


def stopwatch(x, y, r=110, txt="?"):
    return (f'<rect x="{x - 24}" y="{y - r - 48}" width="48" height="36" rx="8" fill="#ff5a6e" stroke="{INK}" stroke-width="7"/>'
            f'<circle cx="{x}" cy="{y + 8}" r="{r}" fill="#000000" opacity="0.2"/>'
            f'<circle cx="{x}" cy="{y}" r="{r}" fill="#ffffff" stroke="{INK}" stroke-width="10"/>'
            f'<path d="M{x} {y} L{x} {y - r * 0.7:.0f} A {r * 0.7:.0f} {r * 0.7:.0f} 0 1 1 {x - r * 0.7:.0f} {y}" fill="#ffd23f" opacity="0.8"/>'
            f'<text x="{x}" y="{y + r * 0.36:.0f}" font-family="Luckiest Guy" font-size="{r * 1.0:.0f}" fill="{INK}" text-anchor="middle">{txt}</text>')


def dotted(d, color="#ffffff", w=10, op=0.75):
    return f'<path d="{d}" stroke="{color}" stroke-width="{w}" fill="none" stroke-dasharray="2 26" stroke-linecap="round" opacity="{op}"/>'


def icon_disc(x, y, r, inner, fill="#1d1f4a", ring="#ffd23f"):
    cid = f"ic{x}{y}"
    return (f'<circle cx="{x}" cy="{y + 8}" r="{r}" fill="#000000" opacity="0.25"/>'
            f'<clipPath id="{cid}"><circle cx="{x}" cy="{y}" r="{r}"/></clipPath>'
            f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"/><g clip-path="url(#{cid})">{inner}</g>'
            f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{ring}" stroke-width="10"/>'
            f'<circle cx="{x}" cy="{y}" r="{r + 6}" fill="none" stroke="{INK}" stroke-width="5"/>')


def earth_hills(y=860, seed=3):
    """Night-time ground back on Earth: two soft green hills."""
    g1, d1 = linear([(0, "#3f8f6a", 1), (1, "#1d4a3c", 1)])
    g2, d2 = linear([(0, "#2f7a5a", 1), (1, "#143a2e", 1)])
    return (d1 + d2 + f'<path d="M-40 {y - 40} C 300 {y - 140}, 700 {y - 120}, 1000 {y - 50} S 1600 {y - 140}, 1960 {y - 70} V1100 H-40 Z" fill="url(#{g1})"/>'
            f'<path d="M-40 {y + 30} C 500 {y - 30}, 1100 {y + 10}, 1960 {y - 20} V1100 H-40 Z" fill="url(#{g2})"/>')


# ================================================================ s01 hook: one kid bounces high, the friend's shout fades away
s01_bg = moonscape(1, 760, earth=(1010, 250, 118, 4)) + zoomy_up(1700, 790, 0.85, "happy")
s01_bg += ground_shadow(660, 905, 150, 24, 0.3, "#000000")
save("s01.svg", scene(s01_bg))
char("s01", "s01_jump.svg", kid(660, 640, 0.85, "jump"), "joy", bob=50, period=2.6, anchor=[660 / 1920, 0.42])
char("s01", "s01_friend.svg", kid(1290, 955, 0.85, "point", flip=True, **FRIEND), "shout", bob=5, period=3.4, phase=1)
lay("s01", "s01_waves.svg", sound_waves(1170, 620, 5, 40, 46, 180, 70, "#ffffff", 13), on_word="shout", fade=[1, 0.0, 0.15, 0.95])
lay("s01", "s01_hello.svg", pro_bubble(1340, 300, "HELLO!", 62), on_word="shout", bob=6, phase=0.5)
lay("s01", "s01_higher.svg", badge(300, 300, "6X HIGHER!", 46, "#ffd23f", w=330), on_word="higher", bob=5, phase=1)
lay("s01", "s01_q.svg", question(985, 505, 170), on_word="why", pulse=0.06, pulse_period=1.4, anchor=[985 / 1920, 0.42])
ambient("s01", "sparkles")

# ================================================================ s02 the plan: a dotted path from Earth to the Moon, five stops
s02_bg = space_sky("deep", 2, 90)
s02_bg += earth_pro(330, 660, 250, 5, face="happy") + moon_globe(1500, 420, 200, 6, face="happy")
s02_bg += dotted("M560 500 Q 980 120 1300 360")
save("s02.svg", scene(s02_bg))
lay("s02", "s02_zoomy.svg", zoomy_pro(690, 400, 0.5, rot=-28, face="joy"), move=[560, -90], bob=8, period=2.4)
lay("s02", "s02_title.svg", pro_label(960, 200, "MISSION PLAN", 84, "#ffd23f"), pop=0.3, bob=4)
for k, (x, y) in enumerate([(1130, 700), (1270, 780), (1430, 815), (1590, 800), (1730, 740)]):
    lay("s02", f"s02_n{k + 1}.svg", num_badge(x, y, k + 1, ["#ffd23f", "#7fd8ff", "#ffb3d1", "#b9f6ca", "#ffcc80"][k], 44),
        on_word="five", delay=0.15 * k, bob=5, phase=k * 0.4)
lay("s02", "s02_month.svg", calendar_pro(790, 735, 0.72, "DEC", "THIS MONTH", "#8a5cf0"), on_word="month", bob=5)
ambient("s02", "sparkles")

# ================================================================ s03 blast off from Earth
s03_bg = space_sky("dusk", 3, 60, 560) + moon_globe(1700, 190, 64, 7, glow=True)
s03_bg += earth_hills(900, 3) + launch_tower(1230, 920, 560)
save("s03.svg", scene(s03_bg))
lay("s03", "s03_zoomy.svg", zoomy_pro(960, 600, 1.0, rot=-90, face="joy", trail=False, flame=True, level_face=True),
    move=[0, -260], bob=6, period=1.6)
smoke = "".join(cloud_pro(x, 930, w, seed, "snow", shadow=False) for x, w, seed in [(760, 380, 1), (1160, 380, 2), (960, 460, 3)])
lay("s03", "s03_smoke.svg", smoke, breathe=0.05, period=2.0, anchor=[0.5, 0.86])
for k, (word, txt, y) in enumerate([("three", "3", 330), ("two", "2", 520), ("one", "1", 710)]):
    lay("s03", f"s03_c{k + 1}.svg", pro_label(380, y, txt, 170, ["#ffd23f", "#ff9fb3", "#7fd8ff"][k]), on_word=word, bob=4, phase=k)
lay("s03", "s03_blast.svg", pro_bubble(1420, 300, "BLAST OFF!", 64), on_word="blast", bob=6)
lay("s03", "s03_miles.svg", badge(1470, 530, "239,000 MILES", 46, "#ffffff", w=440), on_word="miles", bob=5, phase=1)
ambient("s03", "sparkles")

# ================================================================ q1 quiz picture: Zoomy heading for the Moon, a stopwatch with "?"
save("q1.svg", scene(space_sky("deep", 11, 70), earth_pro(260, 900, 300, 8), moon_globe(1560, 300, 210, 9, face="curious"),
                     dotted("M520 720 Q 900 420 1330 380"),
                     zoomy_pro(930, 540, 0.75, rot=-28, face="happy"), stopwatch(520, 330, 140)))

# ================================================================ s05 driving to the Moon on a road through space
road_d = "M-60 1000 C 400 880, 560 640, 900 560 S 1400 420, 1560 280"
s05_bg = space_sky("deep", 5, 90) + earth_pro(150, 1180, 560, 10) + moon_globe(1680, 220, 140, 11, face="happy")
s05_bg += (f'<path d="{road_d}" stroke="#2b2f4a" stroke-width="150" fill="none" stroke-linecap="round"/>'
           f'<path d="{road_d}" stroke="#5a6386" stroke-width="128" fill="none" stroke-linecap="round"/>'
           f'<path d="{road_d}" stroke="#ffd23f" stroke-width="12" fill="none" stroke-dasharray="46 40"/>')
save("s05.svg", scene(s05_bg))
lay("s05", "s05_car.svg", f'<g transform="rotate(-20 640 690)">{car_pro(640, 690, 0.8, "#ff5a6e")}</g>', move=[90, -40], bob=4, period=1.4)
sign = (f'<rect x="355" y="330" width="14" height="190" fill="#8a93b3" stroke="{INK}" stroke-width="5"/>'
        f'<rect x="270" y="220" width="184" height="150" rx="20" fill="#ffffff" stroke="{INK}" stroke-width="9"/>'
        f'<text x="362" y="300" font-family="Luckiest Guy" font-size="74" fill="{INK}" text-anchor="middle">40</text>'
        f'<text x="362" y="348" font-family="Luckiest Guy" font-size="36" fill="{INK}" text-anchor="middle">MPH</text>')
lay("s05", "s05_sign.svg", sign, on_word="forty", bob=4)
lay("s05", "s05_cal.svg", calendar_pro(1270, 700, 0.7, "8", "MONTHS"), on_word="eight", bob=5, phase=1)
lay("s05", "s05_snacks.svg", pro_bubble(820, 330, "SNACKS!", 56), on_word="snacks", bob=6, phase=0.5)
ambient("s05", "sparkles")

# ================================================================ s06 real news: four astronauts flew around the Moon (April 2026)
s06_bg = space_sky("deep", 6, 100) + earth_pro(240, 400, 115, 12) + moon_globe(1250, 560, 270, 13)
s06_bg += dotted("M330 360 C 700 160, 1350 150, 1600 420 C 1760 640, 1500 900, 1150 880 C 800 860, 600 620, 330 450", "#9fe0ff", 9, 0.8)
save("s06.svg", scene(s06_bg))
lay("s06", "s06_ship.svg", capsule_pro(760, 250, 0.62, 6), move=[260, -40], bob=6, period=3.0)
lay("s06", "s06_april.svg", calendar_pro(430, 760, 0.62, "2026", "APRIL", "#38a0ff"), on_word="april", bob=5)
lay("s06", "s06_four.svg", badge(1290, 155, "4 ASTRONAUTS", 48, "#ffffff", w=440), on_word="four", bob=5, phase=1)
lay("s06", "s06_far.svg", pro_bubble(1560, 830, "FARTHEST EVER!", 54), on_word="farther", bob=6, phase=0.5)
ambient("s06", "sparkles")

# ================================================================ card icons: one picture per Moon surprise (no quiz answers given away)
def card_icon(bg1, bg2, *parts, seed=1):
    return scene(rect_fill(radial([(0, bg1, 1), (1, bg2, 1)], cx=0.5, cy=0.42, r=0.75)), glow_stars(30, 60 + seed, 1000), *parts,
                 sparkle(330, 240, 40), sparkle(1600, 280, 34), sparkle(1560, 800, 26))


save("c1.svg", card_icon("#eef0f6", "#7a7f98", moon_globe(960, 1260, 640, 21, glow=False), zoomy_up(960, 680, 1.15, "joy"),
                         cloud_pro(700, 700, 300, 8, "snow", shadow=False, opacity=0.8), cloud_pro(1230, 705, 320, 9, "snow", shadow=False, opacity=0.8), seed=1))
save("c2.svg", card_icon("#ffd29e", "#8a3d12", scale_pro(960, 760, 2.2, "?", "#38c8ff"), question(960, 430, 260), seed=2))
save("c3.svg", card_icon("#9fd6ff", "#1f3f8a", astronaut_pro(960, 1180, 1.35, "stand", "calm", "tan", "brown", "short", shadow=False),
                         pro_bubble(1450, 300, "SHHH!", 90), seed=3))
dn = ('<clipPath id="dl"><rect x="0" y="0" width="960" height="1080"/></clipPath>'
      '<clipPath id="dr"><rect x="960" y="0" width="960" height="1080"/></clipPath>'
      f'<g clip-path="url(#dl)"><circle cx="960" cy="540" r="380" fill="#ffd23f"/>{sun_pro(960, 540, 300)}</g>'
      f'<g clip-path="url(#dr)"><circle cx="960" cy="540" r="380" fill="#17205e" stroke="{INK}" stroke-width="10"/>'
      + "".join(sparkle(960 + dx, 540 + dy, r_) for dx, dy, r_ in [(120, -180, 30), (240, 60, 22), (110, 200, 26), (290, -60, 16)])
      + '<path d="M1120 380 A 130 130 0 1 0 1240 560 A 100 100 0 1 1 1120 380 Z" fill="#fff6d0"/></g>'
      f'<circle cx="960" cy="540" r="380" fill="none" stroke="{INK}" stroke-width="12"/>')
save("c4.svg", card_icon("#ffe0a8", "#3a2a8a", dn, seed=4))
save("c5.svg", card_icon("#d6dbe8", "#3b3f5e", moon_ground(420, 55, craters=3, far=False),
                         boot_print(800, 660, 2.4, -8), boot_print(1140, 560, 2.0, 6), seed=5))

# ================================================================ s08 step outside: suit on, onto the powdery ground
s08_bg = moonscape(8, 740, earth=None, stars=50, craters=5) + zoomy_up(380, 830, 1.25, "happy")
ladder = "".join(f'<path d="M{560 + k * 4} {560 + k * 52} H{640 + k * 4}" stroke="#c9d2ff" stroke-width="12" stroke-linecap="round"/>' for k in range(5))
s08_bg += (f'<path d="M560 540 L590 830 M640 540 L670 830" stroke="#8a93b3" stroke-width="14" stroke-linecap="round"/>{ladder}')
save("s08.svg", scene(s08_bg))
char("s08", "s08_kid.svg", kid(940, 960, 0.85, "walk"), "happy", bob=8, period=2.8, anchor=[940 / 1920, 0.6])
lay("s08", "s08_air.svg", badge(1290, 300, "AIR INSIDE!", 48, "#7fd8ff", w=360), on_word="air", bob=5)
lay("s08", "s08_dust.svg", badge(1450, 830, "POWDERY DUST", 42, "#c9d2ff", w=420), on_word="powdery", bob=4, phase=0.5)
lay("s08", "s08_look.svg", pro_label(960, 200, "LOOK UP!", 110, "#ffd23f"), on_word="look", bob=5)
ambient("s08", "sparkles")

# ================================================================ q2 quiz picture: the kid looks up at a sky hidden behind a giant "?"
save("q2.svg", scene(rect_fill(radial([(0, "#f4f5f8", 1), (1, "#a9adbd", 1)], cx=0.5, cy=0.35, r=0.8)),
                     '<rect x="330" y="70" width="1260" height="560" rx="60" fill="#000000" opacity="0.18" transform="translate(0 14)"/>'
                     f'<rect x="330" y="70" width="1260" height="560" rx="60" fill="#ffffff" stroke="{INK}" stroke-width="12" stroke-dasharray="40 22"/>',
                     pro_label(960, 430, "SKY = ?", 190, "#ffd23f"),
                     '<path d="M-20 840 Q 960 760 1940 840 V1100 H-20 Z" fill="#c9ccd6"/>',
                     astronaut_pro(960, 1010, 0.8, "wave", "curious", look=(4, -10))))

# ================================================================ s10 why the sky is black: a lens shows Earth's air spreading sunlight
s10_bg = moonscape(10, 780, sun=(1560, 210, 80), stars=40, craters=4)
lg_id, lg_def = linear([(0, "#2f9bff", 1), (1, "#bfe8ff", 1)])
lens_in = (lg_def + f'<rect x="-320" y="-320" width="640" height="640" fill="url(#{lg_id})"/>' + sun_pro(-150, -170, 70)
           + "".join(f'<circle cx="{random.Random(k).uniform(-260, 260):.0f}" cy="{random.Random(k + 50).uniform(-260, 160):.0f}" r="12" fill="#ffffff" stroke="#1d5fb0" stroke-width="4"/>' for k in range(16))
           + "".join(f'<path d="M-150 -170 L{random.Random(k).uniform(-260, 260):.0f} {random.Random(k + 50).uniform(-260, 160):.0f}" stroke="#fff6a6" stroke-width="5" opacity="0.8" stroke-dasharray="14 10"/>' for k in range(0, 16, 2))
           + '<path d="M-320 230 C -100 180, 100 200, 320 220 V340 H-320 Z" fill="#4cb85a"/>')
s10_bg += magnifier_pro(560, 470, 290, lens_in, 135)
save("s10.svg", scene(s10_bg))
lay("s10", "s10_earth.svg", badge(560, 125 + 30, "EARTH: AIR", 48, "#7fd8ff", w=380), on_word="earth", bob=4)
lay("s10", "s10_moon.svg", badge(1545, 690, "MOON: ALMOST NO AIR", 40, "#ffffff", w=516), on_word="almost", bob=4, phase=1)
lay("s10", "s10_beam.svg", '<path d="M1510 260 L1275 640" stroke="#fff6a6" stroke-width="16" stroke-linecap="round" stroke-dasharray="30 18"/>',
    on_word="sunlight", fade=[0, 1, 0.3, 0.5])
char("s10", "s10_kid.svg", kid(1150, 975, 0.7, "point", look=(6, -10)), "curious", bob=6, period=3.2)
ambient("s10", "sparkles")

# ================================================================ s11 Earth hangs in the black sky, and it has phases
s11_bg = moonscape(11, 820, earth=(1290, 330, 215, 14, 1.0, True, "joy"), stars=70, craters=5)
s11_bg += ('<path d="M330 900 C 330 820, 560 800, 640 860 C 680 890, 660 930, 600 930 L360 930 C 330 930, 320 915, 330 900 Z" '
           'fill="#9aa0b2" stroke="#6b7088" stroke-width="7"/>')
save("s11.svg", scene(s11_bg))
char("s11", "s11_kid.svg", kid(490, 935, 0.72, "sit", look=(8, -10), shadow=False), "happy", bob=4, period=3.6)
phases = (f'<rect x="150" y="135" width="780" height="170" rx="85" fill="#0b0d1f" opacity="0.75" stroke="#7fd8ff" stroke-width="6"/>'
          + "".join(earth_pro(240 + k * 150, 220, 56, 20 + k, lit=l, glow=False, clouds=False) for k, l in enumerate([1.0, 0.75, 0.5, 0.25, 0.1])))
lay("s11", "s11_phases.svg", phases, on_word="phases", bob=4)
lay("s11", "s11_full.svg", badge(240, 360, "FULL", 36, "#ffd23f", w=150), on_word="full", bob=3)
lay("s11", "s11_cres.svg", badge(840, 360, "CRESCENT", 36, "#ffd23f", w=250), on_word="crescent", bob=3, phase=1)
lay("s11", "s11_spot.svg", badge(1290, 640, "SAME SPOT!", 46, "#7fd8ff", w=340), on_word="same", bob=4)
ambient("s11", "sparkles")

# ================================================================ q3 quiz picture: the kid on a scale on the Moon, display shows "?"
save("q3.svg", scene(moonscape(31, 700, earth=(1500, 230, 130, 15), stars=50, craters=3),
                     scale_pro(900, 1000, 1.4, "?", "#ffd23f"), astronaut_pro(900, 892, 0.72, "stand", "curious", look=(0, 6), shadow=False),
                     question(1380, 600, 220)))

# ================================================================ s13 the same kid on two scales: 60 on Earth, 10 on the Moon
s13_bg = ('<clipPath id="L"><rect width="960" height="1080"/></clipPath><clipPath id="R"><rect x="960" width="960" height="1080"/></clipPath>'
          f'<g clip-path="url(#L)">{rect_fill(linear([(0, "#45b8ff", 1), (1, "#d6f1ff", 1)]))}{sun_pro(170, 190, 70)}'
          f'{cloud_pro(650, 300, 380, 5, "day", shadow=False)}'
          '<path d="M-20 820 C 300 780, 700 800, 980 820 V1100 H-20 Z" fill="#5cc46a"/><path d="M-20 870 C 400 840, 700 860, 980 880 V1100 H-20 Z" fill="#3fa35a"/></g>'
          f'<g clip-path="url(#R)">{space_sky("black", 13, 50, 700)}{earth_pro(1700, 200, 90, 16)}{moon_ground(820, 14, craters=3, far=False)}</g>'
          '<rect x="952" y="0" width="16" height="1080" fill="#ffffff"/>')
save("s13.svg", scene(s13_bg, scale_pro(480, 930, 1.25, "60", "#ff9fb3"), scale_pro(1440, 930, 1.25, "10", "#7fd8ff")))
char("s13", "s13_kid_e.svg", kid(480, 860, 0.7, "stand", shadow=False), "happy", bob=3, period=3.2)
char("s13", "s13_kid_m.svg", kid(1440, 860, 0.7, "wave", shadow=False), "happy", bob=14, period=2.4, phase=0.6)
lay("s13", "s13_earth.svg", pro_label(480, 200, "EARTH", 90, "#9af0b4"), pop=0.3, bob=3)
lay("s13", "s13_moon.svg", pro_label(1440, 200, "MOON", 90, "#ffd23f"), pop=0.5, bob=3, phase=1)
lay("s13", "s13_60.svg", badge(740, 470, "60 LB", 52, "#ffb3d1", w=240), on_word="sixty", bob=4)
lay("s13", "s13_10.svg", badge(1700, 470, "10 LB", 52, "#7fd8ff", w=240), on_word="ten", bob=4, phase=1)
lay("s13", "s13_six.svg", badge(960, 620, "6X LESS!", 50, "#ffd23f", w=300), on_word="six", bob=5)
ambient("s13", "sparkles")

# ================================================================ s14 the big bounce: a little Earth hop versus a huge Moon jump
s14_bg = moonscape(14, 820, earth=(1460, 200, 105, 17), stars=60, craters=4)
s14_bg += ground_shadow(1010, 915, 140, 24, 0.3, "#000000")
s14_bg += dotted("M340 900 Q 420 760 500 900", "#9af0b4", 11, 0.9) + dotted("M640 905 Q 1000 -120 1380 905", "#ffd23f", 11, 0.9)
save("s14.svg", scene(s14_bg))
lay("s14", "s14_small.svg", badge(420, 700, "EARTH JUMP", 40, "#9af0b4", w=310), on_word="jump", bob=4)
lay("s14", "s14_big.svg", badge(1390, 500, "MOON JUMP: 6X!", 44, "#ffd23f", w=440), on_word="six", bob=4, phase=1)
char("s14", "s14_kid.svg", kid(1010, 650, 0.8, "jump"), "joy", bob=55, period=2.8, anchor=[1010 / 1920, 0.43])
for k, (x, y) in enumerate([(560, 300), (1420, 640), (760, 520)]):
    lay("s14", f"s14_boing{k + 1}.svg", pro_label(x, y, "BOING!", 72, ["#ffd23f", "#ff9fb3", "#7fd8ff"][k]), on_word="boing",
        delay=0.7 * k, bob=6, phase=k * 0.5)
ambient("s14", "sparkles")

# ================================================================ s16 the friend shouts, the sound fades before it reaches you
s16_bg = moonscape(16, 770, earth=(1150, 190, 90, 18), stars=60, craters=5)
save("s16.svg", scene(s16_bg))
char("s16", "s16_friend.svg", kid(560, 950, 0.85, "point", **FRIEND), "shout", bob=5, period=3.4)
char("s16", "s16_you.svg", kid(1390, 950, 0.85, "stand", flip=True, look=(-6, 0)), "curious", bob=5, period=3.2, phase=1)
lay("s16", "s16_waves.svg", sound_waves(690, 615, 6, 40, 48, 0, 70, "#ffffff", 13), on_word="shouts", fade=[1, 0.0, 0.1, 0.9])
lay("s16", "s16_hello.svg", pro_bubble(560, 250, "HELLO!", 64), on_word="hello", bob=6)
lay("s16", "s16_q.svg", question(1390, 250, 190), on_word="nothing", pulse=0.06, pulse_period=1.4, anchor=[1390 / 1920, 0.2])
lay("s16", "s16_rule.svg", badge(970, 400, "NO AIR = NO SOUND", 44, "#ffd23f", w=500), on_word="sound", bob=4, phase=0.5)
ambient("s16", "sparkles")

# ================================================================ s17 close-up: two helmets talking by radio
s17_bg = space_sky("black", 17, 90, 700) + earth_pro(960, 210, 120, 19) + moon_ground(880, 17, craters=2, far=False)
save("s17.svg", scene(s17_bg))
char("s17", "s17_friend.svg", kid(470, 1390, 1.6, "stand", shadow=False, **FRIEND), "happy", bob=6, period=3.4)
char("s17", "s17_you.svg", kid(1450, 1390, 1.6, "stand", flip=True, shadow=False), "joy", bob=6, period=3.2, phase=1)
lay("s17", "s17_radio.svg", radio_waves(790, 600, 1130, 600, "#7dffcf", 11, 5, 28), on_word="radios", twinkle=0.35, twinkle_period=0.9)
lay("s17", "s17_label.svg", badge(960, 470, "RADIO!", 52, "#7dffcf", w=280), on_word="radios", delay=0.3, bob=4)
lay("s17", "s17_hello.svg", pro_bubble(470, 300, "HELLO!", 60), on_word="hello", bob=6)
ambient("s17", "sparkles")

# ================================================================ s19 two weeks of day, then two weeks of night
s19_bg = space_sky("black", 19, 0) + sun_pro(420, 230, 95)
s19_bg += "".join(f'<circle cx="{random.Random(k).uniform(1100, 1900):.0f}" cy="{random.Random(k + 9).uniform(40, 600):.0f}" r="{random.Random(k + 3).uniform(2, 4):.1f}" fill="#ffffff"/>' for k in range(50))
s19_bg += earth_pro(1560, 260, 110, 22)
s19_bg += moon_ground(780, 19, craters=5)
s19_bg += rect_fill(linear([(0, "#05081c", 0), (0.5, "#05081c", 0.0), (0.75, "#05081c", 0.45), (1, "#05081c", 0.6)], x1=0, y1=0, x2=1, y2=0))
save("s19.svg", scene(s19_bg))
lay("s19", "s19_day.svg", calendar_pro(690, 430, 0.85, "2", "WEEKS OF DAY", "#ffb020"), on_word="two", bob=5)
lay("s19", "s19_night.svg", calendar_pro(1250, 430, 0.85, "2", "WEEKS OF NIGHT", "#5a4fd0"), on_word="night", bob=5, phase=1)
char("s19", "s19_kid.svg", kid(960, 970, 0.72, "stand", look=(0, -10)), "curious", bob=6, period=3.0)
ambient("s19", "sparkles")

# ================================================================ s20 super hot and super cold (a kettle shows boiling water)
s20_bg = ('<clipPath id="hl"><rect width="960" height="1080"/></clipPath><clipPath id="hr"><rect x="960" width="960" height="1080"/></clipPath>'
          f'<g clip-path="url(#hl)">{space_sky("black", 20, 20, 500)}{rect_fill(radial([(0, "#ff9a3d", 0.75), (0.6, "#ff5a2e", 0.25), (1, "#ff5a2e", 0)], cx=0.2, cy=0.2, r=0.6))}{sun_pro(250, 200, 90)}</g>'
          f'<g clip-path="url(#hr)">{space_sky("black", 21, 80, 700)}{rect_fill(radial([(0, "#3a6bff", 0.5), (1, "#3a6bff", 0)], cx=0.8, cy=0.3, r=0.6))}</g>')
s20_bg += moon_ground(860, 20, craters=3, far=False)
s20_bg += thermometer_pro(560, 790, 480, 0.92, "#ff3b3b") + thermometer_pro(1380, 790, 480, 0.08, "#2f7bff")
save("s20.svg", scene(s20_bg))
lay("s20", "s20_hot.svg", badge(560, 160, "250°F+", 60, "#ff9a7a", w=290), on_word="hotter", bob=4)
lay("s20", "s20_kettle.svg", kettle_pro(290, 880, 0.75, "#38c8ff") + badge(290, 560, "BOILING: 212°F", 34, "#ffffff", w=330),
    on_word="boiling", bob=4, phase=0.5)
lay("s20", "s20_cold.svg", badge(1380, 160, "-200°F", 60, "#9fd0ff", w=290), on_word="colder", bob=4, phase=1)
char("s20", "s20_kid.svg", kid(960, 975, 0.66, "point", flip=True), "surprised", bob=6, period=3.0)
lay("s20", "s20_suit.svg", pro_bubble(960, 520, "SPACESUIT!", 50), on_word="spacesuit", bob=6)
ambient("s20", "sparkles")

# ================================================================ q5 would you rather: a two-week day or a two-week night
save("q5.svg", scene('<clipPath id="L"><rect width="960" height="1080"/></clipPath><clipPath id="R"><rect x="960" width="960" height="1080"/></clipPath>'
                     f'<g clip-path="url(#L)">{space_sky("black", 51, 0)}{sun_pro(300, 260, 110)}{moon_ground(760, 52, craters=2, far=False)}'
                     f'{astronaut_pro(560, 700, 0.75, "jump", "joy")}</g>'
                     f'<g clip-path="url(#R)">{space_sky("deep", 53, 90, 760)}{earth_pro(1720, 400, 110, 23, lit=0.5)}'
                     f'{moon_ground(760, 54, "night", 2, far=False)}{astronaut_pro(1400, 930, 0.75, "sit", "calm", **{"skin": "deep", "hair": "black", "hair_style": "puffs", "accent": "#38c8ff"})}</g>',
                     '<rect x="952" y="0" width="16" height="1080" fill="#ffffff"/>',
                     pro_label(480, 160, "2-WEEK DAY", 84, "#ffd23f"), pro_label(1440, 160, "2-WEEK NIGHT", 84, "#9fd0ff")))

# ================================================================ s23 one step, one footprint; no wind and no rain to wipe it away
s23_bg = moonscape(23, 640, earth=(330, 230, 110, 24), stars=50, craters=4)
save("s23.svg", scene(s23_bg))
char("s23", "s23_kid.svg", kid(560, 960, 0.85, "walk"), "happy", bob=6, period=3.0)
lay("s23", "s23_print.svg", boot_print(1080, 820, 2.0, -6) + sparkle(1240, 720, 34) + sparkle(920, 760, 24),
    on_word="footprint", bob=0, pulse=0.04, pulse_period=1.6, anchor=[1080 / 1920, 820 / 1080])
nowind = (icon_disc(1300, 300, 120, '<path d="M1210 270 C 1280 250, 1330 300, 1390 270 M1210 320 C 1290 300, 1340 350, 1400 320" stroke="#c9e8ff" stroke-width="16" fill="none" stroke-linecap="round"/>')
          + '<path d="M1220 220 L1380 380" stroke="#ff3b3b" stroke-width="22" stroke-linecap="round"/>' + badge(1300, 470, "NO WIND", 36, "#ffffff", w=210))
norain = (icon_disc(1630, 300, 120, cloud_pro(1630, 300, 170, 2, "day", shadow=False)
                    + "".join(f'<path d="M{x} 330 l -8 24" stroke="#7fd8ff" stroke-width="10" stroke-linecap="round"/>' for x in (1590, 1630, 1670)))
          + '<path d="M1550 220 L1710 380" stroke="#ff3b3b" stroke-width="22" stroke-linecap="round"/>' + badge(1630, 470, "NO RAIN", 36, "#ffffff", w=210))
lay("s23", "s23_wind.svg", nowind, on_word="wind", bob=4)
lay("s23", "s23_rain.svg", norain, on_word="rain", bob=4, phase=1)
ambient("s23", "sparkles")

# ================================================================ s24 twelve astronauts long ago; their bootprints are still there
s24_bg = moonscape(24, 700, earth=(330, 220, 110, 25), stars=60, craters=4) + lander_base(1420, 790, 0.9)
trail = ""
for k in range(7):
    t = k / 6
    x = 1230 - 720 * t + (14 if k % 2 else -14)
    y = 805 + 85 * t
    trail += boot_print(x, y, 0.62 + 0.5 * t, -58)
s24_bg += trail
save("s24.svg", scene(s24_bg))
lay("s24", "s24_12.svg", badge(960, 170, "12 ASTRONAUTS", 54, "#ffd23f", w=520), on_word="twelve", bob=4)
lay("s24", "s24_years.svg", calendar_pro(830, 440, 0.6, "1969", "TO 1972", "#38a0ff"), on_word="1969", bob=5, phase=1)
lay("s24", "s24_still.svg", pro_bubble(800, 650, "STILL THERE!", 56), on_word="still", bob=6)
ambient("s24", "sparkles")

# ================================================================ s25 flying home: five recap icons
s25_bg = space_sky("deep", 25, 100) + moon_globe(230, 230, 170, 26, glow=True) + earth_pro(1690, 250, 170, 27, face="joy")
s25_bg += dotted("M420 260 Q 960 80 1500 250")
save("s25.svg", scene(s25_bg))
lay("s25", "s25_zoomy.svg", zoomy_pro(560, 230, 0.5, rot=-6, face="joy"), move=[740, 0], bob=8, period=2.4)
ICONS = [
    ("one", '<rect x="-200" y="-200" width="400" height="400" fill="#05060f"/>' + earth_pro(0, -20, 52, 30, glow=False)
     + '<path d="M-140 70 Q 0 40 140 70 V200 H-140 Z" fill="#b9bdcb"/>'),
    ("two", '<rect x="-200" y="-200" width="400" height="400" fill="#141a4a"/>'
     + dotted("M-90 80 Q 0 -170 90 80", "#ffd23f", 8, 1) + '<path d="M-140 70 Q 0 50 140 70 V200 H-140 Z" fill="#b9bdcb"/>'
     + f'<g transform="translate(0 78) scale(0.25)">{astronaut_pro(0, 0, 1.0, "jump", "joy", shadow=False)}</g>'),
    ("three", '<rect x="-200" y="-200" width="400" height="400" fill="#123a3a"/>' + radio_waves(-80, 0, 80, 0, "#7dffcf", 8, 3, 20)),
    ("four", '<rect x="-200" y="-200" width="400" height="400" fill="#17205e"/><rect x="-200" y="-200" width="200" height="400" fill="#ffb020"/>'
     + '<circle cx="-50" cy="0" r="40" fill="#fff3a6"/><path d="M60 -40 A 45 45 0 1 0 100 20 A 35 35 0 1 1 60 -40 Z" fill="#fff6d0"/>'),
    ("footprints", '<rect x="-200" y="-200" width="400" height="400" fill="#9aa0b2"/>' + boot_print(0, 10, 0.9, -6)),
]
for k, (word, inner) in enumerate(ICONS):
    x = 330 + k * 315
    lay("s25", f"s25_i{k + 1}.svg", icon_disc(x, 640, 120, f'<g transform="translate({x} 640)">{inner}</g>')
        + num_badge(x - 92, 535, k + 1, ["#ffd23f", "#7fd8ff", "#ffb3d1", "#b9f6ca", "#ffcc80"][k], 36),
        on_word=word, bob=5, period=3.0, phase=k * 0.4)
ambient("s25", "sparkles")

# ================================================================ s26 back home: the closest full Moon of 2026, just before Christmas
s26_bg = space_sky("deep", 26, 110, 700) + earth_hills(900, 26) + cozy_house(470, 880, 0.75)
save("s26.svg", scene(s26_bg))
lay("s26", "s26_moon.svg", moon_globe(1300, 380, 230, 28, face="wink", tone="gold"), breathe=0.03, period=4.0, anchor=[1300 / 1920, 380 / 1080])
lay("s26", "s26_cal.svg", calendar_pro(470, 280, 0.62, "23-24", "DECEMBER", "#ff5a6e"), on_word="december", bob=5)
lay("s26", "s26_close.svg", badge(1330, 700, "CLOSEST FULL MOON OF 2026", 40, "#ffd23f", w=700), on_word="closest", bob=4)
char("s26", "s26_kid.svg", lambda f: astronaut_pro(830, 960, 0.68, "wave", f, suit="#9fd0ff", accent="#ffd23f", look=(8, -10), helmet=False), "joy", bob=6, period=3.0)
lay("s26", "s26_wave.svg", pro_bubble(790, 470, "HELLO, FOOTPRINTS!", 46), on_word="wave", bob=6)
ambient("s26", "sparkles")

# ================================================================ thumbnail: a huge happy Moon jump; "6X HIGHER!" goes on the left
tb = space_sky("black", 41, 90, 760) + earth_pro(1330, 250, 150, 31)
tb += moon_ground(820, 41, craters=3) + ground_shadow(900, 930, 150, 24, 0.3, "#000000")
tb += dotted("M560 920 Q 900 120 1240 920", "#ffd23f", 13, 0.9)
save("thumb.svg", scene(tb, astronaut_pro(900, 640, 1.05, "jump", "joy", shadow=False), sparkle(1500, 520, 40), sparkle(620, 300, 30)))

with open(os.path.join(HERE, "layers.json"), "w") as f:
    json.dump(LAYERS, f, indent=1)
print("art written:", len(os.listdir(OUT)), "files")
