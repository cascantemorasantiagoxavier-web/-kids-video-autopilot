"""Artwork for 2026-12-08 (countdown: the water bear's 5 toughest tricks), pro style with animated layers.
Run from the repo root:  python3 plans/2026-12-08/build_art.py
Writes scenes/*.svg and layers.json (the moving parts of each scene, merged into plan.json by make_plan.py).
New reusable svgkit pieces used here (MICRO WORLD section): tardigrade_pro (a cute water bear: walk / stand / wave /
float / curl / tun, palettes moss, amber, rose, mint, frozen, dry, silhouette), tardigrade_egg (also hatching),
moss_pro, moss_stem, moss_jungle, microscope_pro, petri_dish_pro, freezer_pro, test_box_pro, mars_globe, and a "mars"
tone for moon_ground / crater_pro / space_sky.
"""
import json
import math
import os
import random
import sys

sys.path.insert(0, os.getcwd())
from tools.svgkit import *  # noqa: E402,F403
from tools.svgkit import _shade, _micro_drop  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "scenes")
os.makedirs(OUT, exist_ok=True)
for f in os.listdir(OUT):
    os.remove(os.path.join(OUT, f))
LAYERS = {}
INK = "#1b1d3a"
NUMC = ["#ffd23f", "#7fd8ff", "#ffb3d1", "#b9f6ca", "#ffcc80"]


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


def dotted(d, color="#ffffff", w=10, op=0.75):
    return f'<path d="{d}" stroke="{color}" stroke-width="{w}" fill="none" stroke-dasharray="2 26" stroke-linecap="round" opacity="{op}"/>'


def icon_disc(x, y, r, inner, fill="#1d1f4a", ring="#ffd23f"):
    cid = f"ic{x}{y}{r}"
    return (f'<circle cx="{x}" cy="{y + 8}" r="{r}" fill="#000000" opacity="0.25"/>'
            f'<clipPath id="{cid}"><circle cx="{x}" cy="{y}" r="{r}"/></clipPath>'
            f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"/><g clip-path="url(#{cid})">{inner}</g>'
            f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{ring}" stroke-width="10"/>'
            f'<circle cx="{x}" cy="{y}" r="{r + 6}" fill="none" stroke="{INK}" stroke-width="5"/>')


def arrow_r(x1, y, x2, color="#ffffff"):
    """A fat soft arrow pointing right."""
    return (f'<path d="M{x1} {y - 16} H{x2 - 40} V{y - 40} L{x2} {y} L{x2 - 40} {y + 40} V{y + 16} H{x1} Z" fill="{color}" '
            f'stroke="{INK}" stroke-width="7" stroke-linejoin="round" opacity="0.95"/>')


def down_arrows(x, y, n=1, h=90, w=70, color="#7fd8ff", gap=16):
    """A column of n fat arrows pointing down; (x, y) = tip of the lowest arrow."""
    out = ""
    for k in range(n):
        ty = y - k * (h + gap)
        out += (f'<path d="M{x - w * 0.28:.0f} {ty - h:.0f} H{x + w * 0.28:.0f} V{ty - h * 0.45:.0f} H{x + w / 2:.0f} L{x} {ty} '
                f'L{x - w / 2:.0f} {ty - h * 0.45:.0f} H{x - w * 0.28:.0f} Z" fill="{color}" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/>')
    return out


def bear(x, y, s=1.0, pal="moss", pose="walk", **kw):
    return lambda f: tardigrade_pro(x, y, s, pal, f, pose, **kw)


def table(y=860, top="#e8b27a", front="#b8743a"):
    """A wooden table top across the whole picture from y down."""
    g1, d1 = linear([(0, _shade(top, 0.2), 1), (1, top, 1)])
    g2, d2 = linear([(0, front, 1), (1, _shade(front, -0.35), 1)])
    return (d1 + d2 + f'<rect x="0" y="{y}" width="1920" height="70" fill="url(#{g1})"/>'
            f'<rect x="0" y="{y + 70}" width="1920" height="{1080 - y - 70}" fill="url(#{g2})"/>'
            f'<path d="M0 {y} H1920" stroke="#ffffff" stroke-width="5" opacity="0.5"/>'
            + "".join(f'<path d="M{x0} {y + 25} q 120 -8 240 0" stroke="{_shade(top, -0.2)}" stroke-width="4" fill="none" opacity="0.6"/>'
                      for x0 in (120, 700, 1350)))


def room(c1="#fff6e6", c2="#ffd9b8", spot=(0.75, 0.2)):
    return rect_fill(radial([(0, c1, 1), (1, c2, 1)], cx=spot[0], cy=spot[1], r=0.95))


def ice_block(x, y, w, h, inner=""):
    """A clear block of ice with something frozen inside. (x, y) = bottom centre."""
    gid, gdef = linear([(0, "#ffffff", 0.7), (0.5, "#cfeeff", 0.35), (1, "#8fcaf0", 0.55)], x1=0, y1=0, x2=1, y2=1)
    return (gdef + ground_shadow(x, y + 6, w * 1.05, 40, 0.3, "#3a6fb0") + inner
            + f'<rect x="{x - w / 2:.0f}" y="{y - h:.0f}" width="{w:.0f}" height="{h:.0f}" rx="40" fill="url(#{gid})" stroke="#4f8fd6" stroke-width="9"/>'
            f'<path d="M{x - w / 2 + 40:.0f} {y - h + 50:.0f} L{x - w / 2 + 120:.0f} {y - h + 30:.0f} M{x - w / 2 + 40:.0f} {y - h + 95:.0f} L{x - w / 2 + 70:.0f} {y - h + 88:.0f}" '
            f'stroke="#ffffff" stroke-width="14" stroke-linecap="round" opacity="0.9"/>'
            f'<path d="M{x + w / 2 - 60:.0f} {y - 60:.0f} L{x + w / 2 - 140:.0f} {y - 40:.0f}" stroke="#ffffff" stroke-width="10" stroke-linecap="round" opacity="0.7"/>'
            + sparkle(x + w / 2 - 50, y - h + 50, 26, "#ffffff") + sparkle(x - w / 2 + 50, y - 60, 18, "#ffffff"))


def sample_jar(x, y, s=1.0, inner="", label="MOSS"):
    """A little glass sample jar with a lid. (x, y) = bottom centre."""
    gid, gdef = linear([(0, "#ffffff", 0.7), (0.4, "#e6f6ff", 0.2), (1, "#bfe4ff", 0.5)], x1=0, y1=0, x2=1, y2=0)
    cid = f"jar{x}{y}"
    g = (f'<ellipse cx="0" cy="6" rx="110" ry="16" fill="#000000" opacity="0.2"/>'
         f'<clipPath id="{cid}"><rect x="-95" y="-230" width="190" height="230" rx="34"/></clipPath>'
         f'<g clip-path="url(#{cid})">{inner}</g>'
         f'<rect x="-95" y="-230" width="190" height="230" rx="34" fill="url(#{gid})" stroke="#4f6f9a" stroke-width="8"/>'
         f'<rect x="-105" y="-270" width="210" height="52" rx="14" fill="#ff7a3d" stroke="{INK}" stroke-width="7"/>'
         f'<rect x="-70" y="-150" width="140" height="56" rx="10" fill="#ffffff" stroke="{INK}" stroke-width="5"/>'
         f'<text x="0" y="-110" font-family="Luckiest Guy" font-size="34" fill="{INK}" text-anchor="middle">{label}</text>'
         f'<path d="M-70 -210 V-170" stroke="#ffffff" stroke-width="12" stroke-linecap="round" opacity="0.8"/>')
    return gdef + f'<g transform="translate({x} {y}) scale({s})">{g}</g>'


def dropper(x, y, s=1.0):
    """A lab dropper squeezing out a drop. (x, y) = the tip."""
    g = (f'<rect x="-22" y="-260" width="44" height="200" rx="16" fill="#e6f6ff" stroke="#4f6f9a" stroke-width="7"/>'
         f'<rect x="-14" y="-150" width="28" height="80" rx="10" fill="#8fd8ff" opacity="0.8"/>'
         f'<path d="M-22 -70 L-6 0 H6 L22 -70 Z" fill="#e6f6ff" stroke="#4f6f9a" stroke-width="7" stroke-linejoin="round"/>'
         f'<rect x="-34" y="-350" width="68" height="100" rx="34" fill="#ff5a6e" stroke="{INK}" stroke-width="7"/>'
         f'<path d="M-14 -330 V-280" stroke="#ffffff" stroke-width="10" stroke-linecap="round" opacity="0.5"/>')
    return f'<g transform="translate({x} {y}) scale({s})">{g}</g>' + glossy_drop(x, y + 60 * s, 0.35 * s, "#5ec8ff", "#1f6fb0")


def sun_rays(x, y, n=8, r0=120, r1=200, color="#fff3a0", w=12):
    out = ""
    for k in range(n):
        a = k / n * 2 * math.pi
        out += (f'<path d="M{x + math.cos(a) * r0:.0f} {y + math.sin(a) * r0:.0f} L{x + math.cos(a) * r1:.0f} {y + math.sin(a) * r1:.0f}" '
                f'stroke="{color}" stroke-width="{w}" stroke-linecap="round" opacity="0.85"/>')
    return out


def wavy_up(x, y, h=120, color="#ffffff", w=8, op=0.7):
    return (f'<path d="M{x} {y} q 18 -{h / 4:.0f} 0 -{h / 2:.0f} q -18 -{h / 4:.0f} 0 -{h / 2:.0f}" stroke="{color}" stroke-width="{w}" '
            f'fill="none" stroke-linecap="round" opacity="{op}"/>')


def micro_view(x, y, r, inner, ring="#38c8ff"):
    """What you see in the microscope: a round window onto a sunny moss world."""
    gid, gdef = linear([(0, "#fffbe0", 1), (0.6, "#dff5c8", 1), (1, "#a8dca0", 1)])
    world = (gdef + f'<rect x="{x - r}" y="{y - r}" width="{2 * r}" height="{2 * r}" fill="url(#{gid})"/>'
             + f'<g opacity="0.5">{moss_stem(x - r * 0.6, y + r, r * 1.6, 0.6, 3)}{moss_stem(x + r * 0.65, y + r, r * 1.4, 0.6, 4, sway=-20)}</g>'
             + f'<ellipse cx="{x}" cy="{y + r * 0.95:.0f}" rx="{r * 1.2:.0f}" ry="{r * 0.42:.0f}" fill="#4fae4a"/>'
             + f'<ellipse cx="{x}" cy="{y + r * 0.62:.0f}" rx="{r * 1.1:.0f}" ry="{r * 0.1:.0f}" fill="#9fe06a" opacity="0.6"/>' + inner)
    return icon_disc(x, y, r, world, fill="#dff5c8", ring=ring)


def tray(x, y, w=260):
    """The little open experiment tray on the outside of the spacecraft, with dried water bears (tuns) inside."""
    g = (f'<path d="M{-w / 2} -40 H{w / 2} L{w / 2 - 20} 30 H{-w / 2 + 20} Z" fill="#c9d2e8" stroke="#3d4670" stroke-width="7" stroke-linejoin="round"/>'
         f'<path d="M{-w / 2} -40 L{-w / 2 - 30} -150 M{w / 2} -40 L{w / 2 + 30} -150" stroke="#8f98b8" stroke-width="10" stroke-linecap="round"/>'
         f'<rect x="{-w / 2 - 50}" y="-170" width="{w * 0.48:.0f}" height="26" rx="8" fill="#e9edf8" stroke="#3d4670" stroke-width="6" transform="rotate(-24 {-w / 2 - 30} -150)"/>'
         f'<rect x="{w / 2 - w * 0.48 + 50:.0f}" y="-170" width="{w * 0.48:.0f}" height="26" rx="8" fill="#e9edf8" stroke="#3d4670" stroke-width="6" transform="rotate(24 {w / 2 + 30} -150)"/>')
    for k, tx in enumerate((-80, -20, 40, 95)):
        g += tardigrade_pro(tx, -28 + (k % 2) * 6, 0.16, "moss", "blink", "tun", shadow=False)
    return f'<g transform="translate({x} {y})">{g}</g>'


# ================================================================ s01 hook: one tiny animal, ten days in space AND thirty years frozen
s01_bg = ('<clipPath id="L"><rect width="960" height="1080"/></clipPath><clipPath id="R"><rect x="960" width="960" height="1080"/></clipPath>'
          f'<g clip-path="url(#L)">{space_sky("deep", 1, 80)}{earth_pro(260, 1250, 520, 4, glow=True)}{capsule_pro(760, 300, 0.42, -12)}</g>'
          f'<g clip-path="url(#R)">{rect_fill(linear([(0, "#e6f7ff", 1), (1, "#9fd0f0", 1)]))}{snow_hills(800)}{snowfield(900, 3)}'
          + "".join(snowflake_pro(x_, y_, r_, k_, sd, "ice") for x_, y_, r_, k_, sd in
                    [(1080, 140, 40, "stellar", 1), (1800, 260, 34, "fern", 2), (1760, 600, 26, "plate", 3), (1060, 520, 22, "simple", 4)])
          + '</g><rect x="952" y="0" width="16" height="1080" fill="#ffffff"/>')
save("s01.svg", scene(s01_bg))
char("s01", "s01_space.svg", bear(470, 700, 0.8, "moss", "float"), "happy", bob=16, period=3.6, anchor=[470 / 1920, 0.55])
lay("s01", "s01_ice.svg", ice_block(1440, 880, 560, 430, tardigrade_pro(1440, 800, 0.72, "moss", "blink", "stand", shadow=False, gut=False)),
    bob=3, period=4.0)
lay("s01", "s01_days.svg", badge(470, 190, "10 DAYS IN SPACE", 46, "#ffd23f", w=520), on_word="space", bob=4)
lay("s01", "s01_years.svg", badge(1440, 190, "30 YEARS FROZEN", 46, "#7fd8ff", w=500), on_word="frozen", bob=4, phase=1)
lay("s01", "s01_q.svg", question(960, 560, 210), on_word="what", pulse=0.06, pulse_period=1.4, anchor=[0.5, 0.48])
ambient("s01", "sparkles")

# ================================================================ s02 meet the water bear: smaller than a period; see it with a microscope
note = ('<g transform="rotate(-4 520 470)">'
        '<rect x="200" y="300" width="640" height="340" rx="28" fill="#000000" opacity="0.15" transform="translate(0 14)"/>'
        f'<rect x="200" y="300" width="640" height="340" rx="28" fill="#fffdf6" stroke="{INK}" stroke-width="8"/>'
        + "".join(f'<path d="M240 {y_} H800" stroke="#bfe0ff" stroke-width="4"/>' for y_ in (390, 470, 550))
        + f'<text x="250" y="458" font-family="Poppins" font-weight="800" font-size="72" fill="{INK}">Hi, water bear.</text></g>')
s02_bg = room() + table(860) + note + microscope_pro(1140, 900, 0.92, "#38c8ff")
s02_bg += dotted("M1010 330 Q 1150 200 1330 230", "#5a6790", 9, 0.7)
save("s02.svg", scene(s02_bg))
view = lambda f: micro_view(1560, 360, 230, tardigrade_pro(1560, 520, 0.62, "moss", f, "walk", shadow=True))
char("s02", "s02_view.svg", view, "happy", bob=6, period=3.4)
dot = ('<g transform="rotate(-4 520 470)"><circle cx="793" cy="450" r="26" fill="none" stroke="#ff3b5c" stroke-width="7"/>'
       '<path d="M810 476 Q 836 560 794 640" stroke="#ff3b5c" stroke-width="10" fill="none" stroke-linecap="round"/>'
       '<path d="M766 620 L790 650 L814 622" stroke="#ff3b5c" stroke-width="10" fill="none" stroke-linecap="round" stroke-linejoin="round"/></g>'
       + badge(600, 730, "MOST ARE SMALLER THAN THIS DOT!", 38, "#ffd23f", w=760))
lay("s02", "s02_dot.svg", dot, on_word="dot", bob=3)
lay("s02", "s02_name.svg", pro_label(1560, 120 + 40, "WATER BEAR!", 84, "#ffd23f"), pop=0.4, bob=4)
lay("s02", "s02_tardi.svg", badge(1560, 650, "TARDIGRADE", 44, "#b9f6ca", w=360), on_word="tardigrade", bob=4, phase=1)
lay("s02", "s02_micro.svg", badge(1500, 790, "MICROSCOPE", 38, "#7fd8ff", w=330), on_word="microscope", bob=4, phase=0.5)
ambient("s02", "motes")

# ================================================================ q1 quiz picture: the water bear peeks over a moss cushion - legs hidden
save("q1.svg", scene(moss_jungle(11, drops=False), tardigrade_pro(960, 650, 0.95, "moss", "curious", "stand", shadow=False),
                     moss_pro(960, 1090, 1300, 12, "green", 0), question(1560, 430, 260),
                     pro_label(560, 220, "LEGS?", 150, "#ffd23f")))

# ================================================================ s04 the name: 'little water bear', slow stepper, moss piglet
s04_bg = rect_fill(radial([(0, "#fff3d6", 1), (1, "#e9c58e", 1)], cx=0.3, cy=0.3, r=0.9))
s04_bg += table(880, "#c98a4e", "#8a5426") + microscope_pro(330, 920, 0.85, "#d9a441")
s04_bg += calendar_pro(330, 250, 0.62, "1773", "LONG AGO", "#c0703a")
s04_bg += moss_pro(1300, 885, 1100, 21, "green", 4)
for k in range(4):
    s04_bg += f'<ellipse cx="{760 + k * 90}" cy="{848 - k * 6}" rx="16" ry="8" fill="#2a7a3a" opacity="0.5"/>'
save("s04.svg", scene(s04_bg))
char("s04", "s04_bear.svg", bear(1180, 720, 0.95, "moss", "walk"), "happy", move=[160, 0], bob=6, period=2.6)
lay("s04", "s04_name.svg", pro_bubble(1240, 300, "LITTLE WATER BEAR!", 58), on_word="named", bob=6)
lay("s04", "s04_slow.svg", badge(860, 470, "SLOW STEPPER", 44, "#ffd23f", w=400), on_word="slow", bob=4, phase=1)
lay("s04", "s04_piglet.svg", badge(1620, 470, "MOSS PIGLET", 44, "#ffb3d1", w=380), on_word="piglet", bob=4, phase=0.5)
ambient("s04", "motes")


# ================================================================ s05 where they live: almost everywhere, even in moss near you
def disc_mountain(x, y, r):
    return icon_disc(x, y, r, rect_fill(linear([(0, "#5ab8ff", 1), (1, "#d9f1ff", 1)])).replace('width="1920" height="1080"', f'x="{x - r}" y="{y - r}" width="{2 * r}" height="{2 * r}"')
                     + f'<path d="M{x - r} {y + r * 0.6:.0f} L{x - r * 0.3:.0f} {y - r * 0.45:.0f} L{x + r * 0.1:.0f} {y + r * 0.1:.0f} L{x + r * 0.45:.0f} {y - r * 0.6:.0f} L{x + r} {y + r * 0.6:.0f} Z" fill="#7a86b8" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/>'
                     f'<path d="M{x - r * 0.43:.0f} {y - r * 0.25:.0f} L{x - r * 0.3:.0f} {y - r * 0.45:.0f} L{x - r * 0.15:.0f} {y - r * 0.22:.0f} Z M{x + r * 0.3:.0f} {y - r * 0.38:.0f} L{x + r * 0.45:.0f} {y - r * 0.6:.0f} L{x + r * 0.6:.0f} {y - r * 0.36:.0f} Z" fill="#ffffff"/>'
                     f'<rect x="{x - r}" y="{y + r * 0.55:.0f}" width="{2 * r}" height="{r}" fill="#5cc46a"/>', fill="#5ab8ff")


def disc_ocean(x, y, r):
    gid, gdef = linear([(0, "#2a8fe0", 1), (1, "#0b2a6b", 1)])
    return icon_disc(x, y, r, gdef + f'<rect x="{x - r}" y="{y - r}" width="{2 * r}" height="{2 * r}" fill="url(#{gid})"/>'
                     + fish(x - r * 0.25, y - r * 0.2, 0.35, "#ffd23f") + fish(x + r * 0.3, y + r * 0.25, 0.28, "#ff8fab", flip=True)
                     + "".join(f'<circle cx="{x + dx}" cy="{y + dy}" r="{rr}" fill="none" stroke="#bfefff" stroke-width="4" opacity="0.7"/>'
                               for dx, dy, rr in ((-60, 60, 10), (50, -60, 8), (70, -20, 6))), fill="#2a8fe0")


def disc_poles(x, y, r):
    return icon_disc(x, y, r, rect_fill(linear([(0, "#bfe6ff", 1), (1, "#ffffff", 1)])).replace('width="1920" height="1080"', f'x="{x - r}" y="{y - r}" width="{2 * r}" height="{2 * r}"')
                     + f'<path d="M{x - r} {y + r * 0.25:.0f} Q {x} {y - r * 0.05:.0f} {x + r} {y + r * 0.25:.0f} V{y + r} H{x - r} Z" fill="#ffffff" stroke="#9fc6ea" stroke-width="5"/>'
                     + snowflake_pro(x, y - r * 0.35, r * 0.38, "stellar", 7, "ice"), fill="#bfe6ff")


def disc_forest(x, y, r):
    leaves = "".join(f'<ellipse cx="{x + dx:.0f}" cy="{y + dy:.0f}" rx="{r * 0.34:.0f}" ry="{r * 0.15:.0f}" fill="{c}" stroke="#1c5a2c" stroke-width="4" transform="rotate({a} {x + dx:.0f} {y + dy:.0f})"/>'
                     for dx, dy, a, c in ((-r * 0.5, -r * 0.4, 30, "#4fae4a"), (r * 0.4, -r * 0.5, -25, "#7fd06a"), (-r * 0.3, r * 0.2, -35, "#3a9a5a"),
                                          (r * 0.45, r * 0.1, 20, "#4fae4a"), (0, -r * 0.1, 80, "#9fe06a"), (-r * 0.6, r * 0.6, 15, "#2f8a45")))
    return icon_disc(x, y, r, f'<rect x="{x - r}" y="{y - r}" width="{2 * r}" height="{2 * r}" fill="#bff0b0"/>'
                     f'<rect x="{x - r * 0.08:.0f}" y="{y - r * 0.2:.0f}" width="{r * 0.16:.0f}" height="{r * 1.3:.0f}" fill="#8a5a35"/>' + leaves
                     + glossy_drop(x + r * 0.55, y + r * 0.5, 0.22, "#5ec8ff", "#1f6fb0"), fill="#bff0b0")


def disc_moss(x, y, r):
    return icon_disc(x, y, r, f'<rect x="{x - r}" y="{y - r}" width="{2 * r}" height="{2 * r}" fill="#e8f7d8"/>'
                     + moss_pro(x, y + r * 0.75, r * 2.3, 31, "green", 3, 1) + tardigrade_pro(x + r * 0.05, y - r * 0.12, r / 900, "moss", "joy", "walk", shadow=False),
                     fill="#e8f7d8", ring="#9af0b4")


s05_bg = space_sky("deep", 5, 120) + earth_pro(900, 560, 220, 7, face=None) + dotted("M1060 690 Q 1150 760 1190 760", "#ffd23f", 9, 0.9)
save("s05.svg", scene(s05_bg))
lay("s05", "s05_every.svg", pro_label(960, 175, "ALMOST EVERYWHERE!", 92, "#ffd23f"), on_word="everywhere", bob=4)
char("s05", "s05_bear.svg", bear(900, 352, 0.4, "moss", "wave"), "joy", bob=6, period=2.8)
lay("s05", "s05_mtn.svg", disc_mountain(290, 300, 125) + badge(290, 460, "MOUNTAINS", 34, "#ffffff", w=250), on_word="mountains", bob=5)
lay("s05", "s05_ocean.svg", disc_ocean(290, 680, 125) + badge(290, 840, "DEEP OCEAN", 34, "#7fd8ff", w=260), on_word="ocean", bob=5, phase=0.5)
lay("s05", "s05_poles.svg", disc_poles(1650, 300, 125) + badge(1650, 460, "ICY POLES", 34, "#ffffff", w=240), on_word="poles", bob=5, phase=1)
lay("s05", "s05_forest.svg", disc_forest(1650, 680, 125) + badge(1650, 840, "RAINFORESTS", 34, "#b9f6ca", w=280), on_word="rainforests", bob=5, phase=1.5)
lay("s05", "s05_moss.svg", disc_moss(1290, 720, 120) + badge(1290, 545, "MOSS NEAR YOU!", 36, "#ffd23f", w=360), on_word="home", bob=4,
    pulse=0.03, pulse_period=1.6, anchor=[1290 / 1920, 720 / 1080])
ambient("s05", "sparkles")


# ================================================================ card icons (no quiz answer shown before its quiz)
def card_icon(bg1, bg2, *parts, seed=1):
    return scene(rect_fill(radial([(0, bg1, 1), (1, bg2, 1)], cx=0.5, cy=0.42, r=0.75)), *parts,
                 sparkle(330, 240, 40), sparkle(1600, 280, 34), sparkle(1560, 820, 26), sparkle(300, 820, 22))


cd = "".join(num_badge(360 + k * 300, 300 + abs(k - 2) * 60, 5 - k, NUMC[k], 95) for k in range(5))
save("c0.svg", card_icon("#fff1c2", "#ff9a5a", cd, tardigrade_pro(960, 960, 1.05, "moss", "joy", "wave", shadow=True)))
save("c5.svg", card_icon("#fff6c2", "#f2a64a", sun_pro(1420, 330, 150), sun_rays(1420, 330, 10, 200, 280, "#fff6c2", 16),
                         moss_pro(820, 980, 1100, 41, "dry", 3), wavy_up(620, 640, 160) + wavy_up(820, 600, 180) + wavy_up(1020, 640, 160)))
save("c4.svg", card_icon("#e6f7ff", "#4f8fd6", ice_block(960, 1000, 760, 640, moss_pro(960, 940, 560, 42, "frost", 2)),
                         snowflake_pro(380, 330, 120, "stellar", 4, "ice"), snowflake_pro(1560, 420, 90, "fern", 5, "frost")))
save("c3.svg", card_icon("#7fd8ff", "#0b2a6b", down_arrows(700, 640, 3, 120, 130), down_arrows(960, 600, 3, 120, 130),
                         down_arrows(1220, 640, 3, 120, 130), tardigrade_pro(960, 960, 1.2, "moss", "blink", "tun", shadow=True)))
save("c2.svg", card_icon("#3a4fb0", "#070a24", glow_stars(80, 61, 1080), earth_pro(960, 1260, 640, 62),
                         capsule_pro(960, 430, 1.0, -8), question(1500, 360, 220)))
save("c1.svg", card_icon("#ffd1a8", "#8a2e18", mars_globe(960, 560, 360, 7, face="happy"), badge(1450, 230, "NEW!", 90, "#ffd23f", w=330)))

# ================================================================ q2 quiz picture: the sun dries the moss - what will the water bear do?
q2_bg = moss_jungle(13, "dry", 880, drops=False) + sun_pro(1560, 200, 120) + sun_rays(1560, 200, 10, 160, 230, "#fff6c2", 14)
q2_bg += "".join(wavy_up(x_, 820, 150, "#ffffff", 9, 0.8) for x_ in (520, 760, 1240, 1480))
save("q2.svg", scene(q2_bg, tardigrade_pro(960, 880, 1.0, "moss", "surprised", "stand", look=(6, -8)), question(500, 380, 230)))

# ================================================================ s07 the dry-out trick: walk -> pull in -> tun
s07_bg = moss_jungle(17, "dry", 880, drops=False) + sun_pro(1700, 150, 90)
s07_bg += arrow_r(640, 640, 780, "#ffd23f") + arrow_r(1160, 640, 1300, "#ffd23f")
save("s07.svg", scene(s07_bg))
char("s07", "s07_a.svg", bear(360, 860, 0.62, "moss", "walk"), "happy", bob=4, period=3.0)
char("s07", "s07_b.svg", bear(960, 860, 0.7, "moss", "curl"), "calm", on_word="pulls", bob=3, period=3.2)
drops = "".join(glossy_drop(x_, y_, 0.32, "#5ec8ff", "#1f6fb0") for x_, y_ in ((860, 560), (960, 500), (1060, 560)))
lay("s07", "s07_drops.svg", drops, on_word="squeezes", move=[0, -150], fade=[1, 0, 0.35, 0.6])
lay("s07", "s07_tun.svg", tardigrade_pro(1560, 860, 0.85, "moss", "blink", "tun"), on_word="rolls", bob=2, period=4.0)
lay("s07", "s07_label.svg", pro_label(1560, 560, "TUN", 140, "#ffd23f"), on_word="tun", bob=4)
lay("s07", "s07_bean.svg", badge(1560, 380, "LIKE A DRIED BEAN", 40, "#ffcc80", w=470), on_word="bean", bob=4, phase=1)
lay("s07", "s07_nap.svg", pro_bubble(960, 300, "SUPER DEEP NAP... Zzz", 50), on_word="nap", bob=6)
ambient("s07", "motes")

# ================================================================ s08 wait for years... then rain, and in a few hours it walks away
s08_bg = moss_jungle(18, "green", 880, drops=True)
save("s08.svg", scene(s08_bg))
lay("s08", "s08_cal.svg", calendar_pro(330, 380, 0.75, "YEARS", "EVEN DECADES", "#c0703a"), on_word="years", bob=5)
lay("s08", "s08_tun.svg", tardigrade_pro(900, 870, 0.8, "moss", "blink", "tun", zz=True), fade=[1, 0, 0.72, 0.8], bob=2, period=4)
cloud = cloud_pro(1060, 300, 560, 5, "day", shadow=False)
lay("s08", "s08_cloud.svg", cloud, on_word="rain", bob=5)
rain = "".join(f'<path d="M{x_} {y_} l -10 34" stroke="#5ec8ff" stroke-width="11" stroke-linecap="round"/>'
               for x_, y_ in ((860, 380), (940, 430), (1020, 370), (1100, 420), (1180, 380), (1260, 430), (900, 500), (1060, 490), (1220, 500)))
lay("s08", "s08_rain.svg", rain, on_word="rain", delay=0.2, move=[0, 160], fade=[1, 1])
char("s08", "s08_bear.svg", bear(1000, 870, 0.8, "moss", "walk"), "joy", on_word="unrolls", move=[320, 0], bob=6, period=2.4)
lay("s08", "s08_hours.svg", badge(1550, 600, "A FEW HOURS!", 46, "#ffd23f", w=380), on_word="hours", bob=4)
ambient("s08", "motes")

# ================================================================ s10 deep freeze: Antarctica 1983, a moss sample goes into a freezer
s10_bg = arctic_sky("day") + snow_hills(700) + snowfield(860, 10)
tent = (f'<path d="M260 760 Q 380 520 520 760 Z" fill="#ff7a3d" stroke="{INK}" stroke-width="8" stroke-linejoin="round"/>'
        f'<path d="M390 600 L360 760 H420 Z" fill="#c0441a"/><path d="M300 700 Q 360 620 390 600" stroke="#ffffff" stroke-width="10" opacity="0.4" fill="none"/>')
s10_bg += ground_shadow(390, 765, 300, 30, 0.3, "#3a6fb0") + tent
s10_bg += f'<rect x="604" y="560" width="10" height="210" fill="{INK}"/><path d="M614 566 L700 590 L614 616 Z" fill="#ff5a6e" stroke="{INK}" stroke-width="5"/>'
s10_bg += ground_shadow(760, 900, 260, 34, 0.25, "#3a6fb0") + moss_pro(760, 905, 300, 51, "frost", 2)
save("s10.svg", scene(s10_bg))
lay("s10", "s10_cal.svg", calendar_pro(960, 280, 0.66, "1983", "ANTARCTICA", "#38a0ff"), on_word="1983", bob=5)
lay("s10", "s10_jar.svg", sample_jar(1080, 900, 0.9, moss_pro(0, 0, 200, 52, "frost", 1), "MOSS"), on_word="scooped", bob=3)
lay("s10", "s10_freezer.svg", freezer_pro(1560, 920, 0.95, face="happy"), on_word="freezer", bob=3, period=3.6)
lay("s10", "s10_solid.svg", badge(1560, 300, "FROZEN SOLID!", 46, "#7fd8ff", w=400), on_word="solid", bob=4)
lay("s10", "s10_wait.svg", pro_bubble(1200, 560, "WAITING...", 54), on_word="waited", bob=6)
ambient("s10", "snow")

# ================================================================ q3 quiz picture: a frosty freezer and a calendar full of "?"
save("q3.svg", scene(arctic_sky("day"), snowfield(880, 33), freezer_pro(1300, 980, 1.25, face="calm"),
                     calendar_pro(560, 520, 1.3, "?", "HOW LONG?", "#38a0ff"), sparkle(900, 200, 40, "#ffffff")))

# ================================================================ s11 2014: thawed, two woke up, eggs, babies
s11_bg = room("#f2fbff", "#cfe6f5", (0.3, 0.2)) + table(840, "#dfe7f2", "#9aa8c0")
moss_bits = "".join(moss_pro(dx, dy, 150, 60 + k, "green", 0) for k, (dx, dy) in enumerate(((-260, 60), (250, 40), (-60, 90))))
s11_bg += petri_dish_pro(560, 820, 430, moss_bits) + petri_dish_pro(1450, 830, 300, moss_pro(150, 50, 120, 69, "green", 0))
save("s11.svg", scene(s11_bg))
lay("s11", "s11_cal.svg", calendar_pro(1150, 260, 0.6, "2014", "THAWED!", "#ff5a6e"), on_word="2014", bob=5)
char("s11", "s11_bear1.svg", bear(470, 830, 0.52, "moss", "stand"), "surprised", on_word="woke", bob=4, period=2.8)
char("s11", "s11_bear2.svg", bear(760, 790, 0.4, "rose", "stand", flip=True), "happy", on_word="two", bob=4, period=3.2, phase=1)
lay("s11", "s11_woke.svg", pro_bubble(600, 470, "WE'RE AWAKE!", 54), on_word="woke", delay=0.3, bob=6)
lay("s11", "s11_weeks.svg", badge(1560, 300, "ABOUT 2 WEEKS", 44, "#ffd23f", w=420), on_word="weeks", bob=4, phase=1)
eggs = "".join(tardigrade_egg(x_, y_, 36) for x_, y_ in ((1330, 815), (1410, 795), (1490, 820)))
lay("s11", "s11_eggs.svg", eggs, on_word="eggs", bob=3)
babies = tardigrade_egg(1580, 800, 46, hatch=True) + tardigrade_pro(1480, 900, 0.2, "moss", "joy", "walk") + tardigrade_pro(1340, 892, 0.18, "moss", "joy", "walk", flip=True)
lay("s11", "s11_babies.svg", babies + pro_label(1450, 650, "BABIES!", 68, "#ffb3d1"), on_word="hatched", bob=5)
ambient("s11", "sparkles")

# ================================================================ s13 the big squeeze: deep ocean pressure, and six times more
s13_bg = rect_fill(linear([(0, "#2a8fe0", 1), (0.45, "#0f4a9a", 1), (1, "#051640", 1)]))
s13_bg += light_rays(6, 13, 0.08) + fish_school(560, 200, 7, 0.32, "#ffd23f", seed=3)
s13_bg += (f'<path d="M-20 760 C 200 740, 360 780, 520 900 L600 1100 H-20 Z" fill="#0a2457"/>'
           f'<path d="M1940 700 C 1700 690, 1500 760, 1380 920 L1300 1100 H1940 Z" fill="#0a2457"/>'
           f'<path d="M520 900 Q 960 1010 1380 920 L1400 1100 H500 Z" fill="#071a44"/>')
s13_bg += test_box_pro(1450, 900, 330, 280, rect_fill(linear([(0, "#2a6fc0", 1), (1, "#0f3a7a", 1)])), "#8a93b3")
save("s13.svg", scene(s13_bg))
lay("s13", "s13_one.svg", down_arrows(520, 760, 1, 130, 120, "#7fd8ff") + badge(520, 820 - 20, "DEEPEST OCEAN", 34, "#7fd8ff", w=330),
    on_word="pushes", bob=6)
lay("s13", "s13_six.svg", "".join(down_arrows(x_, 600, 1, 110, 90, "#ffd23f") for x_ in (1350, 1450, 1550)) +
    "".join(down_arrows(x_, 470, 1, 110, 90, "#ffd23f") for x_ in (1350, 1450, 1550)) + badge(1450, 230, "ABOUT 6 TIMES MORE!", 42, "#ffd23f", w=520),
    on_word="harder", bob=8, period=1.6)
lay("s13", "s13_tun.svg", tardigrade_pro(1450, 870, 0.4, "moss", "blink", "tun", shadow=False), on_word="squeezed", bob=2)
lay("s13", "s13_label.svg", pro_label(960, 200, "PRESSURE", 110, "#ffffff"), on_word="pressure", bob=4)
char("s13", "s13_bear.svg", bear(960, 900, 0.62, "moss", "wave"), "joy", on_word="through", bob=6, period=2.4)
lay("s13", "s13_made.svg", pro_bubble(960, 560, "MADE IT!", 60), on_word="through", delay=0.3, bob=6)
ambient("s13", "bubbles")

# ================================================================ s15 2007: dried water bears ride outside a spacecraft for ten days
s15_bg = space_sky("deep", 15, 110) + earth_pro(960, 1500, 760, 16) + sun_pro(240, 200, 90)
s15_bg += "".join(f'<path d="M{330 + k * 40} {250 + k * 30} L{760 + k * 30} {440 + k * 30}" stroke="#fff6a6" stroke-width="7" stroke-dasharray="20 16" opacity="0.55"/>' for k in range(3))
save("s15.svg", scene(s15_bg))
lay("s15", "s15_ship.svg", capsule_pro(1100, 420, 0.95, -6) + tray(1080, 620, 280), bob=8, period=3.6)
lay("s15", "s15_year.svg", calendar_pro(330, 560, 0.62, "2007", "SPACE TRIP", "#8a5cf0"), on_word="2007", bob=5)
lay("s15", "s15_count.svg", badge(1100, 860 - 20, "ABOUT 3,000 WATER BEARS", 42, "#ffd23f", w=640), on_word="thousand", bob=4)
lay("s15", "s15_air.svg", badge(1620, 230, "NO AIR!", 50, "#ffffff", w=260), on_word="air", bob=4, phase=1)
lay("s15", "s15_rays.svg", badge(620, 160, "STRONG RAYS", 42, "#fff6a6", w=360), on_word="rays", bob=4, phase=0.5)
lay("s15", "s15_days.svg", calendar_pro(1640, 560, 0.62, "10", "DAYS", "#ff5a6e"), on_word="ten", bob=5, phase=1)
ambient("s15", "sparkles")

# ================================================================ s16 back on Earth: add water, the shaded ones wake up, eggs hatch - a first!
s16_bg = room("#f2fbff", "#cfe6f5", (0.7, 0.2)) + table(840, "#dfe7f2", "#9aa8c0")
s16_bg += petri_dish_pro(760, 820, 430, moss_pro(-180, 70, 160, 71, "green", 0) + moss_pro(220, 50, 140, 72, "green", 0))
save("s16.svg", scene(s16_bg))
lay("s16", "s16_drop.svg", dropper(760, 520, 0.8), on_word="water", move=[0, 40], bob=3)
char("s16", "s16_bear.svg", bear(700, 830, 0.55, "moss", "wave"), "joy", on_word="woke", bob=6, period=2.4)
char("s16", "s16_bear2.svg", bear(960, 800, 0.4, "moss", "stand", flip=True), "happy", on_word="woke", delay=0.3, bob=4, period=3.0, phase=1)
lay("s16", "s16_shade.svg", badge(760, 240, "SHADED FROM THE SUN = AWAKE!", 40, "#ffd23f", w=740), on_word="shaded", bob=4)
lay("s16", "s16_eggs.svg", tardigrade_egg(1260, 800, 48) + tardigrade_egg(1360, 815, 48, hatch=True), on_word="eggs", bob=3)
lay("s16", "s16_first.svg", badge(1530, 430, "FIRST TO SURVIVE", 46, "#b9f6ca", w=480) + badge(1530, 530, "OPEN SPACE!", 46, "#b9f6ca", w=380),
    on_word="first", bob=4, phase=1)
lay("s16", "s16_zoomy.svg", zoomy_pro(1620, 220, 0.6, rot=-20, face="joy"), on_word="first", bob=10, period=2.2)
ambient("s16", "sparkles")

# ================================================================ q4 would you rather: a space trip, or a moss jungle at water-bear size
q4_left = (space_sky("deep", 81, 90) + earth_pro(300, 1100, 380, 82) + capsule_pro(620, 300, 0.55, -10)
           + astronaut_pro(420, 700, 0.75, "jump", "joy") + tardigrade_pro(700, 640, 0.3, "moss", "joy", "float"))
q4_right = (moss_jungle(83, "green", 880, drops=True) + moss_stem(1100, 900, 700, 1.0, 84, capsule=True, sway=20)
            + moss_stem(1800, 900, 760, 1.0, 85, sway=-30)
            + astronaut_pro(1380, 880, 0.62, "wave", "joy", skin="deep", hair="black", hair_style="puffs", suit="#ffd23f", accent="#38c8ff", helmet=False)
            + tardigrade_pro(1600, 880, 0.6, "moss", "joy", "wave"))
save("q4.svg", scene('<clipPath id="L"><rect width="960" height="1080"/></clipPath><clipPath id="R"><rect x="960" width="960" height="1080"/></clipPath>'
                     f'<g clip-path="url(#L)">{q4_left}</g><g clip-path="url(#R)">{q4_right}</g>'
                     '<rect x="952" y="0" width="16" height="1080" fill="#ffffff"/>',
                     pro_label(480, 170, "SPACE TRIP", 96, "#ffd23f"), pro_label(1440, 170, "MOSS JUNGLE", 96, "#9af0b4")))


# ================================================================ s18 the Mars test: boxes that copy Mars (air, dirt, sunlight)
def mars_dirt(w=360, h=260, seed=1):
    r = random.Random(seed)
    g, d = linear([(0, "#e8935e", 1), (1, "#a8482a", 1)])
    out = d + f'<rect x="{-w / 2}" y="{-h * 0.42:.0f}" width="{w}" height="{h * 0.42:.0f}" fill="url(#{g})"/>'
    out += "".join(f'<ellipse cx="{r.uniform(-w / 2, w / 2):.0f}" cy="{r.uniform(-h * 0.38, -6):.0f}" rx="{r.uniform(6, 16):.0f}" ry="{r.uniform(4, 9):.0f}" fill="#7a2e18" opacity="0.5"/>' for _ in range(16))
    return out


box_air = (f'<rect x="-180" y="-260" width="360" height="260" fill="#ffd9b8"/>' + mars_dirt(360, 260, 1)
           + "".join(f'<circle cx="{x_}" cy="{y_}" r="{r_}" fill="none" stroke="#c0703a" stroke-width="5" opacity="0.6"/>'
                     for x_, y_, r_ in ((-100, -200, 18), (-20, -170, 12), (60, -210, 16), (120, -150, 10))))
box_dirt = f'<rect x="-180" y="-260" width="360" height="260" fill="#f2f6ff"/>' + mars_dirt(360, 260, 2) + mars_dirt(360, 200, 3)
tuns = lambda: "".join(tardigrade_pro(x_, -70, 0.13, "moss", "blink", "tun", shadow=False) for x_ in (-110, -30, 50, 120))
box_sun = (f'<rect x="-180" y="-260" width="360" height="260" fill="#efe6ff"/>' + mars_dirt(360, 260, 4)
           + "".join(f'<path d="M{x_} -260 L{x_ - 20} -120" stroke="#b98cff" stroke-width="10" stroke-dasharray="18 14" opacity="0.8"/>' for x_ in (-100, 0, 100)))
s18_bg = room("#eef4ff", "#c9d6ee", (0.5, 0.1)) + table(820, "#dfe7f2", "#9aa8c0")
s18_bg += mars_globe(1680, 200, 110, 9, glow=False)
s18_bg += test_box_pro(440, 830, 360, 260, box_air + tuns()) + test_box_pro(960, 830, 360, 260, box_dirt + tuns()) + test_box_pro(1480, 830, 360, 260, box_sun + tuns())
s18_bg += f'<rect x="1360" y="430" width="240" height="40" rx="14" fill="#5a4fd0" stroke="{INK}" stroke-width="6"/>'
save("s18.svg", scene(s18_bg))
lay("s18", "s18_air.svg", badge(440, 470, "MARS AIR", 40, "#ffcc80", w=260), on_word="air", bob=4)
lay("s18", "s18_dirt.svg", badge(960, 470, "MARS DIRT", 40, "#ff9a7a", w=270), on_word="dirt", bob=4, phase=0.5)
lay("s18", "s18_sun.svg", badge(1480, 360, "STRONG SUNLIGHT", 38, "#d6c2ff", w=410), on_word="sunlight", bob=4, phase=1)
lay("s18", "s18_count.svg", badge(820, 150, "ALMOST 6,000 WATER BEARS", 44, "#ffd23f", w=680), on_word="thousand", bob=4)
lay("s18", "s18_weeks.svg", calendar_pro(260, 250, 0.55, "4", "WEEKS", "#ff5a6e"), on_word="four", bob=5)
lay("s18", "s18_drop.svg", dropper(1205, 470, 0.55), on_word="added", move=[0, 30], bob=3)
char("s18", "s18_bear.svg", bear(1720, 850, 0.36, "moss", "stand", flip=True), "curious", bob=3, period=3.4)
ambient("s18", "motes")

# ================================================================ s19 results: air was fine; hidden from the Sun's rays, 1,000+ years
s19_bg = space_sky("mars", 19, 0) + sun_pro(1680, 160, 80)
s19_bg += "".join(f'<path d="M{1640 - k * 60} {230 + k * 10} L{1240 - k * 90} {560}" stroke="#b98cff" stroke-width="9" stroke-dasharray="18 14" opacity="0.8"/>' for k in range(4))
s19_bg += moon_ground(560, 20, "mars", 3, far=True)
s19_bg += (f'<path d="M-20 700 C 400 680, 1200 720, 1940 690 V1100 H-20 Z" fill="#7a2e18" opacity="0.55"/>'
           f'<path d="M-20 700 C 400 680, 1200 720, 1940 690" stroke="#ffd9b8" stroke-width="6" fill="none" opacity="0.6" stroke-dasharray="20 14"/>'
           f'<ellipse cx="760" cy="820" rx="200" ry="90" fill="#4a1a0e" opacity="0.75"/>'
           f'<path d="M560 650 C 550 560, 680 500, 790 505 C 900 510, 990 570, 970 650 Z" fill="#b0532e" stroke="#4a1a0e" stroke-width="9"/>'
           f'<path d="M620 590 C 660 545, 730 530, 790 532" stroke="#ffc09a" stroke-width="12" fill="none" opacity="0.5" stroke-linecap="round"/>')
save("s19.svg", scene(s19_bg))
lay("s19", "s19_air.svg", badge(380, 200, "MARS AIR: OK!", 46, "#b9f6ca", w=400), on_word="air", bob=4)
lay("s19", "s19_hard.svg", badge(1140, 300, "DIRT + STRONG SUN: HARDER", 38, "#ffcc80", w=620), on_word="harder", bob=4, phase=0.5)
lay("s19", "s19_tun.svg", tardigrade_pro(760, 860, 0.5, "moss", "blink", "tun", shadow=False), on_word="hidden", bob=2, period=4)
lay("s19", "s19_hidden.svg", badge(760, 688, "HIDDEN FROM THE SUN", 34, "#ffffff", w=440), on_word="hidden", delay=0.3, bob=3)
lay("s19", "s19_years.svg", badge(1440, 690, "SCIENTISTS THINK:", 38, "#ffffff", w=420) + pro_label(1440, 830, "1,000+ YEARS!", 100, "#ffd23f"), on_word="thousand", bob=5)
ambient("s19", "motes")

# ================================================================ s20 only waiting: Mars is a cold, dry desert - waking up needs water
s20_bg = space_sky("mars", 20, 0) + moon_ground(640, 21, "mars", 5, far=True)
s20_bg += (f'<path d="M1180 900 C 1180 760, 1320 700, 1460 720 C 1600 740, 1660 820, 1660 900 Z" fill="#a8482a" stroke="#5e2010" stroke-width="9"/>'
           f'<path d="M1240 820 C 1270 770, 1340 750, 1400 752" stroke="#ffc09a" stroke-width="10" fill="none" opacity="0.5" stroke-linecap="round"/>')
save("s20.svg", scene(s20_bg))
lay("s20", "s20_tun.svg", tardigrade_pro(960, 880, 0.75, "moss", "blink", "tun", zz=True), bob=2, period=4.2)
think = (f'<circle cx="1040" cy="640" r="16" fill="#ffffff" stroke="{INK}" stroke-width="6"/>'
         f'<circle cx="1090" cy="560" r="26" fill="#ffffff" stroke="{INK}" stroke-width="6"/>'
         f'<ellipse cx="1260" cy="390" rx="190" ry="130" fill="#ffffff" stroke="{INK}" stroke-width="8"/>'
         + glossy_drop(1260, 400, 0.85, "#5ec8ff", "#1f6fb0"))
lay("s20", "s20_think.svg", think, on_word="needs", bob=5)
lay("s20", "s20_desert.svg", badge(700, 260, "COLD, DRY DESERT", 50, "#ffcc80", w=520), on_word="desert", bob=4)
lay("s20", "s20_wait.svg", pro_bubble(560, 560, "JUST WAITING...", 50), on_word="wait", bob=5)
ambient("s20", "motes")

# ================================================================ s21 not unbeatable: tough as a tun, much less tough awake; heat is the weak spot
s21_bg = rect_fill(linear([(0, "#ffd58a", 1), (1, "#ff9a5a", 1)])) + sun_pro(1680, 170, 110) + sun_rays(1680, 170, 12, 150, 230, "#fff6c2", 14)
s21_bg += moss_pro(480, 900, 760, 91, "dry", 2) + moss_pro(1400, 900, 820, 92, "green", 2, 1)
s21_bg += "".join(wavy_up(x_, 760, 130, "#ffffff", 8, 0.6) for x_ in (900, 1040))
save("s21.svg", scene(s21_bg))
lay("s21", "s21_tun.svg", tardigrade_pro(480, 640, 0.6, "moss", "blink", "tun", shadow=False), on_word="tuns", bob=2)
lay("s21", "s21_tough.svg", badge(480, 430, "TUN: SUPER TOUGH", 42, "#b9f6ca", w=470), on_word="tuns", delay=0.2, bob=4)
char("s21", "s21_bear.svg", bear(1400, 650, 0.62, "moss", "stand", flip=True), "surprised", on_word="awake", bob=4, period=3)
lay("s21", "s21_awake.svg", badge(1400, 380, "AWAKE: LESS TOUGH", 42, "#ffcc80", w=480), on_word="awake", delay=0.2, bob=4, phase=1)
lay("s21", "s21_heat.svg", thermometer_pro(960, 640, 420, 0.85, "#ff3b3b"), on_word="heat", bob=3)
lay("s21", "s21_weak.svg", pro_label(960, 200, "WEAK SPOT: HEAT", 100, "#ffffff"), on_word="weak", bob=4)
ambient("s21", "motes")

# ================================================================ s22 find one yourself: soak, squeeze, look (with a grown-up)
s22_bg = room("#fff6e6", "#ffd9b8", (0.4, 0.15)) + table(830)
win = (f'<rect x="780" y="110" width="340" height="260" rx="24" fill="#18287a"/>'
       + "".join(sparkle(x_, y_, r_, "#fff6c2") for x_, y_, r_ in ((830, 160, 10), (900, 310, 8), (1070, 320, 9), (860, 230, 6))) + moon_pro(1040, 190, 44)
       + f'<path d="M950 110 V370 M780 240 H1120" stroke="#ffffff" stroke-width="12"/>')
s22_bg += f'<clipPath id="win"><rect x="780" y="110" width="340" height="260" rx="24"/></clipPath><g clip-path="url(#win)">{win}</g>'
s22_bg += f'<rect x="780" y="110" width="340" height="260" rx="24" fill="none" stroke="{INK}" stroke-width="10"/>'
s22_bg += petri_dish_pro(470, 840, 270, moss_pro(0, 60, 260, 101, "green", 0))
s22_bg += microscope_pro(1450, 860, 0.8, "#ff7a9a")
s22_bg += petri_dish_pro(980, 850, 150, "")
save("s22.svg", scene(s22_bg))
lay("s22", "s22_grown.svg", badge(420, 190, "WITH A GROWN-UP", 46, "#ffd23f", w=480), on_word="grown", bob=4)
lay("s22", "s22_soak.svg", num_badge(360, 560, 1, NUMC[1], 46) + badge(500, 560, "SOAK", 44, "#7fd8ff", w=200), on_word="soak", bob=4)
lay("s22", "s22_night.svg", badge(950, 420, "OVERNIGHT", 38, "#c9d2ff", w=290), on_word="overnight", bob=4, phase=1)
squeeze = (moss_pro(980, 740, 220, 104, "deep", 0)
           + "".join(glossy_drop(x_, y_, 0.2, "#5ec8ff", "#1f6fb0") for x_, y_ in ((940, 790), (990, 815), (1030, 785))))
lay("s22", "s22_squeeze.svg", squeeze + num_badge(830, 560, 2, NUMC[2], 46) + badge(990, 560, "SQUEEZE", 44, "#ffb3d1", w=260), on_word="squeeze", bob=4, phase=0.5)
lay("s22", "s22_look.svg", num_badge(1620, 470, 3, NUMC[3], 46) + badge(1740, 470, "LOOK", 44, "#b9f6ca", w=180), on_word="look", bob=4, phase=1)
view22 = lambda f: micro_view(1650, 260, 140, tardigrade_pro(1650, 355, 0.4, "moss", f, "walk"), ring="#ff7a9a")
char("s22", "s22_view.svg", view22, "happy", on_word="chubby", bob=5)
ambient("s22", "motes")

# ================================================================ s23 recap: count the five tricks again (5 -> 1)
s23_bg = moss_jungle(23, "green", 900, drops=False)
save("s23.svg", scene(s23_bg))
ICONS = [
    ("five", "#f6e2a8", tardigrade_pro(0, 60, 0.42, "moss", "blink", "tun", shadow=False)),
    ("four", "#dff2ff", snowflake_pro(0, 0, 110, "stellar", 9, "ice")),
    ("three", "#123a7a", down_arrows(-55, 60, 1, 120, 90, "#ffd23f") + down_arrows(55, 60, 1, 120, 90, "#ffd23f")),
    ("two", "#141a4a", "".join(sparkle(dx, dy, rr, "#fff6c2") for dx, dy, rr in ((-90, -80, 12), (80, -95, 9), (100, 70, 11), (-100, 80, 8)))
     + capsule_pro(0, 0, 0.48, -8)),
    ("one", "#ffd1a8", mars_globe(0, 0, 105, 11, glow=False)),
]
for k, (word, fillc, inner) in enumerate(ICONS):
    x = 300 + k * 330
    lay("s23", f"s23_i{k + 1}.svg", icon_disc(x, 480, 135, f'<rect x="{x - 140}" y="340" width="280" height="280" fill="{fillc}"/><g transform="translate({x} 480)">{inner}</g>', fill=fillc)
        + num_badge(x - 100, 360, 5 - k, NUMC[k], 44), on_word=word, bob=5, period=3.0, phase=k * 0.4)
char("s23", "s23_bear.svg", bear(960, 900, 0.5, "moss", "walk"), "joy", move=[120, 0], bob=5, period=2.4)
ambient("s23", "motes")

# ================================================================ s24 goodbye: a kid looks at moss with a magnifier; tiny water bears inside
s24_bg = arctic_sky("summer") + cloud_pro(420, 260, 460, 3, "day", shadow=False) + cloud_pro(1500, 200, 380, 4, "day", shadow=False)
s24_bg += (f'<path d="M-20 760 C 400 700, 900 740, 1300 710 S 1800 720, 1940 740 V1100 H-20 Z" fill="#7fd06a"/>'
           f'<path d="M-20 820 C 500 790, 1100 820, 1940 800 V1100 H-20 Z" fill="#4fae4a"/>')
s24_bg += (f'<path d="M520 900 C 500 720, 700 640, 900 650 C 1120 660, 1260 760, 1240 900 Z" fill="#8a93b3" stroke="#3d4670" stroke-width="9"/>'
           + moss_pro(880, 760, 640, 111, "green", 4, 2))
save("s24.svg", scene(s24_bg))
lay("s24", "s24_zoomy.svg", zoomy_pro(300, 420, 0.55, rot=-10, face="joy"), move=[260, -40], bob=8, period=2.6)
char("s24", "s24_kid.svg", lambda f: astronaut_pro(1440, 930, 0.78, "point", f, skin="tan", hair="brown", hair_style="short",
                                                  suit="#9fd0ff", accent="#ffd23f", flip=True, look=(-8, 4), helmet=False), "happy", bob=4, period=3.2)
zoom24 = lambda f: (icon_disc(880, 330, 200, f'<rect x="680" y="130" width="400" height="400" fill="#dff5c8"/>'
                              + moss_stem(720, 560, 420, 0.7, 7) + moss_stem(1040, 560, 380, 0.7, 8)
                              + tardigrade_pro(830, 470, 0.36, "moss", f, "wave") + tardigrade_pro(980, 420, 0.26, "rose", f if f != "blink" else "blink", "walk", flip=True),
                              fill="#dff5c8", ring="#9af0b4")
                    + f'<path d="M800 530 L840 640" stroke="#ffffff" stroke-width="8" stroke-dasharray="6 14" stroke-linecap="round"/>')
char("s24", "s24_zoom.svg", zoom24, "happy", on_word="moss", bob=5)
lay("s24", "s24_period.svg", badge(420, 640, "LOOK IN THE MOSS!", 42, "#ffd23f", w=480), on_word="remember", bob=4)
ambient("s24", "sparkles")

# ================================================================ thumbnail: a big happy water bear floating in space (text goes on the left)
tb = space_sky("deep", 41, 110) + earth_pro(1500, 1220, 520, 42) + capsule_pro(1620, 220, 0.5, -14)
save("thumb.svg", scene(tb, tardigrade_pro(1080, 700, 1.25, "moss", "happy", "float", look=(4, 2)), sparkle(1500, 520, 40), sparkle(760, 260, 30),
                        sparkle(1750, 620, 26)))

with open(os.path.join(HERE, "layers.json"), "w") as f:
    json.dump(LAYERS, f, indent=1)
print("art written:", len(os.listdir(OUT)), "files")
