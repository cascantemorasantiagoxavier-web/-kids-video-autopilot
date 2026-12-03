"""svgkit - small library of original, flat cartoon pieces for the channel's artwork.

Claude (the brain) can use it to build scene SVGs quickly and in a consistent style, or draw any
SVG by hand. Every function returns an SVG fragment string; `scene()` wraps fragments into a
1920x1080 document. Fonts available to rsvg-convert: "Luckiest Guy", "Poppins" (installed from
assets/fonts by the workflows and by BRAIN.md's setup step).

    from tools.svgkit import *
    s = scene(night_sky() + stars(80, seed=1) + aurora() + snow_ground(820) +
              reindeer(900, 700, 1.2, eye="blue"))
    open("plans/2026-12-03/scenes/s01.svg", "w").write(s)
"""
from __future__ import annotations

import math
import random

W, H = 1920, 1080
_uid = [0]


def _id(prefix):
    _uid[0] += 1
    return f"{prefix}{_uid[0]}"


def scene(*parts, bg="#ffffff"):
    _uid[0] = 0
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
            f'<rect width="{W}" height="{H}" fill="{bg}"/>' + "".join(parts) + "</svg>")


def grad_rect(top, bottom, y0=0, y1=H):
    gid = _id("g")
    return (f'<defs><linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/>'
            f'<stop offset="1" stop-color="{bottom}"/></linearGradient></defs>'
            f'<rect y="{y0}" width="{W}" height="{y1 - y0}" fill="url(#{gid})"/>')


def night_sky():
    return grad_rect("#0b1442", "#2a3b8f")


def twilight_sky():
    return grad_rect("#1b2a6b", "#7f6fd1")


def day_sky():
    return grad_rect("#4cc9f0", "#cdefff")


def stars(n=70, seed=1, y_max=640):
    r = random.Random(seed)
    out = []
    for _ in range(n):
        x, y, s = r.uniform(0, W), r.uniform(0, y_max), r.uniform(1.5, 4.5)
        out.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{s:.1f}" fill="#ffffff" opacity="{r.uniform(0.5, 1):.2f}"/>')
    return "".join(out)


def aurora(y=260, colors=("#38f9d7", "#43e97b", "#a18cd1")):
    out = []
    for k, c in enumerate(colors):
        gid = _id("a")
        yy = y + k * 55
        out.append(
            f'<defs><linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c}" stop-opacity="0"/>'
            f'<stop offset="0.6" stop-color="{c}" stop-opacity="0.55"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></linearGradient></defs>'
            f'<path d="M-50 {yy} C 300 {yy - 160}, 600 {yy + 120}, 960 {yy - 40} S 1600 {yy - 170}, 1980 {yy - 10} '
            f'L 1980 {yy + 140} C 1600 {yy - 20}, 1300 {yy + 230}, 960 {yy + 110} S 300 {yy + 20}, -50 {yy + 160} Z" fill="url(#{gid})"/>')
    return "".join(out)


def moon(x=1620, y=170, r=70):
    return (f'<circle cx="{x}" cy="{y}" r="{r * 1.6}" fill="#fffbe6" opacity="0.12"/>'
            f'<circle cx="{x}" cy="{y}" r="{r}" fill="#fff6cc"/>'
            f'<circle cx="{x - r * 0.3}" cy="{y - r * 0.2}" r="{r * 0.15}" fill="#f1e3a0"/>'
            f'<circle cx="{x + r * 0.25}" cy="{y + r * 0.3}" r="{r * 0.1}" fill="#f1e3a0"/>')


def sun(x=1600, y=200, r=110):
    rays = "".join(
        f'<line x1="{x + math.cos(a) * r * 1.25:.0f}" y1="{y + math.sin(a) * r * 1.25:.0f}" '
        f'x2="{x + math.cos(a) * r * 1.6:.0f}" y2="{y + math.sin(a) * r * 1.6:.0f}" stroke="#ffd23f" stroke-width="14" stroke-linecap="round"/>'
        for a in [i * math.pi / 6 for i in range(12)])
    return rays + f'<circle cx="{x}" cy="{y}" r="{r}" fill="#ffd23f"/>'


def cloud(x, y, s=1.0, color="#ffffff", opacity=1.0):
    return (f'<g transform="translate({x} {y}) scale({s})" fill="{color}" opacity="{opacity}">'
            '<ellipse cx="0" cy="0" rx="120" ry="55"/><ellipse cx="-70" cy="15" rx="80" ry="45"/>'
            '<ellipse cx="80" cy="12" rx="90" ry="48"/><ellipse cx="10" cy="-40" rx="75" ry="55"/></g>')


def snow_ground(y=820, color="#f4f8ff", shade="#d8e6fb"):
    return (f'<path d="M0 {y} C 400 {y - 60}, 700 {y + 40}, 1000 {y - 10} S 1600 {y - 50}, 1920 {y} V 1080 H 0 Z" fill="{shade}"/>'
            f'<path d="M0 {y + 40} C 500 {y - 10}, 900 {y + 80}, 1300 {y + 30} S 1700 {y + 10}, 1920 {y + 50} V 1080 H 0 Z" fill="{color}"/>')


def hills(y=760, color="#9db4e6"):
    return f'<path d="M0 {y} Q 300 {y - 160} 620 {y} T 1240 {y} T 1920 {y - 40} V 1080 H 0 Z" fill="{color}"/>'


def snowflakes(n=60, seed=2):
    r = random.Random(seed)
    return "".join(f'<circle cx="{r.uniform(0, W):.0f}" cy="{r.uniform(0, H):.0f}" r="{r.uniform(3, 8):.1f}" '
                   f'fill="#ffffff" opacity="{r.uniform(0.5, 0.95):.2f}"/>' for _ in range(n))


def pine(x, y, s=1.0, color="#1f6f5c", snow=True):
    snowcap = ('<path d="M0 -300 L-55 -205 Q0 -225 55 -205 Z" fill="#ffffff"/>'
               '<path d="M-80 -150 Q0 -175 80 -150 L60 -130 Q0 -150 -60 -130Z" fill="#ffffff" opacity="0.9"/>') if snow else ""
    return (f'<g transform="translate({x} {y}) scale({s})">'
            f'<rect x="-16" y="-30" width="32" height="50" fill="#6b4226"/>'
            f'<path d="M0 -300 L-120 -30 H120 Z" fill="{color}"/>'
            f'<path d="M0 -300 L-90 -120 H90 Z" fill="{color}" opacity="0.85"/>{snowcap}</g>')


def fog(y, opacity=0.55, color="#e9eef7"):
    return (f'<path d="M-50 {y} C 300 {y - 50}, 700 {y + 40}, 1000 {y - 20} S 1600 {y - 60}, 1980 {y} V {y + 220} H -50 Z" '
            f'fill="{color}" opacity="{opacity}"/>')


def lichen(x, y, s=1.0):
    blobs = "".join(f'<circle cx="{dx}" cy="{dy}" r="{r}" fill="{c}"/>' for dx, dy, r, c in
                    [(-30, 0, 26, "#cbd5a3"), (0, -14, 30, "#dfe7b5"), (32, 2, 24, "#b9c78c"), (8, 14, 22, "#e9efc8")])
    return f'<g transform="translate({x} {y}) scale({s})">{blobs}</g>'


def bubble(x, y, text, w=None, size=64, fill="#ffffff", ink="#1b1d3a", tail="down"):
    w = w or int(len(text) * size * 0.62 + 80)
    h = int(size * 1.7)
    t = (f'<path d="M{-20} {h / 2 - 4} L0 {h / 2 + 40} L30 {h / 2 - 4} Z" fill="{fill}"/>' if tail == "down" else "")
    return (f'<g transform="translate({x} {y})"><rect x="{-w / 2}" y="{-h / 2}" width="{w}" height="{h}" rx="{h / 2}" '
            f'fill="{fill}" stroke="{ink}" stroke-width="6"/>{t}'
            f'<text x="0" y="{size * 0.36}" text-anchor="middle" font-family="Luckiest Guy" font-size="{size}" fill="{ink}">{text}</text></g>')


def label(x, y, text, size=56, fill="#ffffff", stroke="#1b1d3a"):
    return (f'<text x="{x}" y="{y}" text-anchor="middle" font-family="Luckiest Guy" font-size="{size}" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="{size * 0.12:.0f}" paint-order="stroke">{text}</text>')


def arrow(x1, y1, x2, y2, color="#ffffff", width=12):
    a = math.atan2(y2 - y1, x2 - x1)
    hx1, hy1 = x2 - 34 * math.cos(a - 0.5), y2 - 34 * math.sin(a - 0.5)
    hx2, hy2 = x2 - 34 * math.cos(a + 0.5), y2 - 34 * math.sin(a + 0.5)
    return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{width}" stroke-linecap="round"/>'
            f'<path d="M{x2} {y2} L{hx1:.0f} {hy1:.0f} L{hx2:.0f} {hy2:.0f} Z" fill="{color}"/>')


EYES = {"gold": "#f4b400", "blue": "#2f7bff", "brown": "#5a3a1e"}


def eye(cx, cy, r, color="gold", glow=False):
    c = EYES.get(color, color)
    g = f'<circle cx="{cx}" cy="{cy}" r="{r * 1.9}" fill="{c}" opacity="0.28"/>' if glow else ""
    return (g + f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#ffffff" stroke="#2b1a10" stroke-width="{r * 0.12:.1f}"/>'
            f'<circle cx="{cx + r * 0.12}" cy="{cy}" r="{r * 0.66}" fill="{c}"/>'
            f'<circle cx="{cx + r * 0.16}" cy="{cy}" r="{r * 0.34}" fill="#14110f"/>'
            f'<circle cx="{cx + r * 0.32}" cy="{cy - r * 0.28}" r="{r * 0.16}" fill="#ffffff"/>')


def antlers(scale=1.0, color="#d8b98f"):
    sw = 13
    p = ("M0 0 C -10 -60, -40 -110, -30 -170 M-14 -70 C -50 -80, -80 -100, -95 -135 "
         "M-24 -125 C -55 -135, -70 -160, -70 -190 M-30 -170 C -20 -200, 0 -215, 10 -240 "
         "M30 5 C 50 -50, 80 -95, 75 -160 M55 -60 C 90 -70, 115 -95, 125 -130 M72 -120 C 100 -135, 112 -160, 112 -190 "
         "M75 -160 C 90 -190, 110 -205, 125 -225")
    return (f'<g transform="scale({scale})"><path d="{p}" stroke="{color}" stroke-width="{sw}" fill="none" '
            f'stroke-linecap="round" stroke-linejoin="round"/></g>')


def reindeer(x, y, s=1.0, eye_color="gold", flip=False, antler=1.0, walk=0, coat="#8a5a35", glow=False,
             swim=False):
    """An original cartoon reindeer standing on the point (x, y) = between its front and back hooves."""
    sx = -s if flip else s
    belly, mane, hoof, dark = "#e2c3a0", "#f3ebe0", "#3b2a20", "#6b4428"
    leg_off = [(-95, 0), (-55, 0), (70, 0), (110, 0)]
    legs = ""
    if not swim:
        for k, (lx, _) in enumerate(leg_off):
            sw = (walk * (1 if k % 2 else -1)) * 18
            legs += (f'<g transform="translate({lx} -60) rotate({sw})"><rect x="-13" y="0" width="26" height="120" rx="12" fill="{dark if k in (0, 2) else coat}"/>'
                     f'<rect x="-16" y="104" width="32" height="22" rx="8" fill="{hoof}"/></g>')
    body = (f'<ellipse cx="0" cy="-125" rx="160" ry="88" fill="{coat}"/>'
            f'<ellipse cx="10" cy="-92" rx="120" ry="46" fill="{belly}"/>'
            f'<ellipse cx="-158" cy="-160" rx="22" ry="16" fill="{mane}"/>')
    neck = (f'<path d="M95 -170 C 120 -230, 150 -260, 185 -275 L 230 -230 C 200 -210, 170 -170, 150 -120 Z" fill="{coat}"/>'
            f'<path d="M110 -140 C 130 -175, 150 -200, 175 -215 C 190 -190, 180 -150, 150 -110 Z" fill="{mane}"/>')
    head = (f'<g transform="translate(215 -285)">'
            f'<g transform="translate(-25 -40)">{antlers(antler)}</g>'
            f'<ellipse cx="-38" cy="-18" rx="18" ry="34" transform="rotate(-50 -38 -18)" fill="{dark}"/>'
            f'<ellipse cx="0" cy="0" rx="62" ry="50" fill="{coat}"/>'
            f'<ellipse cx="55" cy="22" rx="42" ry="30" fill="{belly}"/>'
            f'<ellipse cx="88" cy="14" rx="16" ry="13" fill="#2b1d16"/>'
            f'<path d="M50 40 Q 65 50 80 40" stroke="#2b1d16" stroke-width="5" fill="none" stroke-linecap="round"/>'
            f'{eye(12, -10, 22, eye_color, glow)}</g>')
    water = ""
    if swim:
        water = '<path d="M-260 -95 C -150 -120, -60 -70, 40 -100 S 220 -120, 300 -95 V 40 H -260 Z" fill="#3aa0ff" opacity="0.85"/>'
    tail = f'<ellipse cx="-165" cy="-150" rx="16" ry="22" fill="#ffffff"/>'
    return (f'<g transform="translate({x} {y}) scale({sx} {s})">{legs}{tail}{body}{neck}{head}{water}</g>')


def calf(x, y, s=0.6, flip=False):
    return reindeer(x, y, s, flip=flip, antler=0.0, coat="#a26c42")


# ---------------------------------------------------------------- underwater pieces (octopus video)
def _bez(p0, p1, p2, p3, t):
    u = 1 - t
    return (u ** 3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t ** 3 * p3[0],
            u ** 3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t ** 3 * p3[1])


def water_bg(top="#1593d6", bottom="#06306b"):
    return grad_rect(top, bottom)


def light_rays(n=6, seed=3, opacity=0.10):
    r = random.Random(seed)
    out = []
    for _ in range(n):
        x = r.uniform(100, 1800)
        w = r.uniform(60, 140)
        out.append(f'<path d="M{x:.0f} 0 L{x + w:.0f} 0 L{x + w * 2.4 - 160:.0f} 1080 L{x - 140:.0f} 1080 Z" '
                   f'fill="#ffffff" opacity="{opacity}"/>')
    return "".join(out)


def sand(y=900, color="#f2d8a0", shade="#d9b878"):
    return (f'<path d="M0 {y} C 400 {y - 50} 800 {y + 30} 1200 {y - 20} S 1700 {y - 30} 1920 {y} V1080 H0Z" fill="{color}"/>'
            f'<path d="M0 {y + 70} C 500 {y + 30} 900 {y + 100} 1400 {y + 50} S 1800 {y + 60} 1920 {y + 70} V1080 H0Z" fill="{shade}"/>')


def bubbles(n=30, seed=5, y_min=0, y_max=1000):
    r = random.Random(seed)
    return "".join(f'<circle cx="{r.uniform(20, 1900):.0f}" cy="{r.uniform(y_min, y_max):.0f}" r="{r.uniform(5, 22):.0f}" '
                   f'fill="#ffffff" opacity="0.18" stroke="#ffffff" stroke-opacity="0.5" stroke-width="2"/>' for _ in range(n))


def kelp(x, y, h=420, color="#2e9e5b", s=1.0):
    pts = f"M{x} {y} " + " ".join(f"Q {x + (60 if i % 2 else -60) * s:.0f} {y - h * (i + 0.5) / 4:.0f} {x} {y - h * (i + 1) / 4:.0f}" for i in range(4))
    return (f'<path d="{pts}" stroke="#14452b" stroke-width="{30 * s + 8:.0f}" fill="none" stroke-linecap="round"/>'
            f'<path d="{pts}" stroke="{color}" stroke-width="{30 * s:.0f}" fill="none" stroke-linecap="round"/>')


def coral(x, y, s=1.0, color="#ff7a5c"):
    arms = [(-70, -150), (0, -210), (70, -160), (-35, -100), (40, -105)]
    out = ""
    for dx, dy in arms:
        out += f'<path d="M0 0 L{dx} {dy}" stroke="#7a2b1a" stroke-width="{44 * s + 8:.0f}" stroke-linecap="round" fill="none"/>'
    for dx, dy in arms:
        out += (f'<path d="M0 0 L{dx} {dy}" stroke="{color}" stroke-width="{44 * s:.0f}" stroke-linecap="round" fill="none"/>'
                f'<circle cx="{dx}" cy="{dy}" r="{26 * s:.0f}" fill="{color}" stroke="#7a2b1a" stroke-width="7"/>')
    return f'<g transform="translate({x} {y}) scale({s})">{out}</g>'


def rock(x, y, w=300, h=180, color="#6c7a92"):
    return (f'<path d="M{x - w / 2} {y} C {x - w / 2} {y - h * 0.9}, {x - w * 0.15} {y - h * 1.1}, {x + w * 0.1} {y - h} '
            f'S {x + w / 2} {y - h * 0.5}, {x + w / 2} {y} Z" fill="{color}" stroke="#2b3550" stroke-width="8" stroke-linejoin="round"/>'
            f'<path d="M{x - w * 0.25} {y - h * 0.55} q 40 -30 90 -10" stroke="#ffffff" stroke-opacity="0.3" stroke-width="8" fill="none" stroke-linecap="round"/>')


def heart(x, y, s=1.0, color="#ff4d6d", beat=False):
    return (f'<g transform="translate({x} {y}) scale({s})"><path d="M0 60 C -110 -10, -70 -90, 0 -45 C 70 -90, 110 -10, 0 60 Z" '
            f'fill="{color}" stroke="#4a0d1d" stroke-width="9" stroke-linejoin="round"/>'
            f'<ellipse cx="-34" cy="-22" rx="14" ry="9" fill="#ffffff" opacity="0.55" transform="rotate(-30 -34 -22)"/></g>')


def drop(x, y, s=1.0, color="#d62839"):
    return (f'<g transform="translate({x} {y}) scale({s})"><path d="M0 -90 C 55 -20, 70 20, 70 40 A 70 70 0 0 1 -70 40 C -70 20, -55 -20, 0 -90 Z" '
            f'fill="{color}" stroke="#1b1d3a" stroke-width="9" stroke-linejoin="round"/>'
            f'<ellipse cx="-26" cy="30" rx="12" ry="20" fill="#ffffff" opacity="0.5"/></g>')


def crab(x, y, s=1.0, color="#ff6b3d"):
    legs = "".join(f'<path d="M{sx * 40} 10 q {sx * 60} -10 {sx * 85} {20 + k * 12}" stroke="#7a2b12" stroke-width="12" fill="none" stroke-linecap="round"/>'
                   for sx in (-1, 1) for k in range(3))
    claws = "".join(f'<path d="M{sx * 70} -20 q {sx * 50} -40 {sx * 40} -85" stroke="#7a2b12" stroke-width="12" fill="none" stroke-linecap="round"/>'
                    f'<circle cx="{sx * 105}" cy="-110" r="30" fill="{color}" stroke="#7a2b12" stroke-width="8"/>' for sx in (-1, 1))
    return (f'<g transform="translate({x} {y}) scale({s})">{legs}{claws}<ellipse cx="0" cy="0" rx="85" ry="55" fill="{color}" stroke="#7a2b12" stroke-width="9"/>'
            f'<circle cx="-28" cy="-48" r="13" fill="#fff" stroke="#7a2b12" stroke-width="5"/><circle cx="28" cy="-48" r="13" fill="#fff" stroke="#7a2b12" stroke-width="5"/>'
            f'<circle cx="-28" cy="-48" r="6" fill="#14110f"/><circle cx="28" cy="-48" r="6" fill="#14110f"/></g>')


def octopus(x, y, s=1.0, color="#e8517a", belly="#fbb4c8", flip=False, smile=True, curl=1.0, spots=True,
            pupil=(0, 0), squint=False, arm_len=1.0, outline="#4a1630", eye_r=40, arms_to=None):
    """Original cartoon octopus. (x, y) is the middle of its head. Arms hang below (~330 px * s)."""
    sx = -s if flip else s
    outl, fill, suck = [], [], []
    for k in range(8):
        bx = -135 + k * 38.6
        side = -1 if bx < 0 else 1
        w = (k % 4) / 3.0
        p0 = (bx, 110)
        p1 = (bx * 1.2, 220 * arm_len)
        p2 = (bx * 1.9 + side * 40 * curl * (1 + (k % 2)), 270 * arm_len)
        p3 = (bx * 2.05 + side * (110 + 40 * w) * curl, (330 + (k % 2) * 40 - 60 * w * curl) * arm_len)
        if arms_to and k in arms_to:
            p3 = arms_to[k]
            p2 = ((p0[0] + p3[0]) / 2, (p0[1] + p3[1]) / 2 + 60)
        n = 26
        for i in range(n + 1):
            t = i / n
            px, py = _bez(p0, p1, p2, p3, t)
            r = 30 - 21 * t
            outl.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{r + 7:.1f}"/>')
            fill.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{r:.1f}"/>')
            if i % 4 == 2 and 4 < i < n:
                suck.append(f'<circle cx="{px:.1f}" cy="{py + 4:.1f}" r="{max(r * 0.42, 3):.1f}" fill="{belly}" opacity="0.95"/>')
    mantle = (f'<ellipse cx="0" cy="-60" rx="175" ry="205" fill="{color}" stroke="{outline}" stroke-width="12"/>'
              f'<ellipse cx="0" cy="-20" rx="150" ry="160" fill="{color}"/>')
    dots = ""
    if spots:
        dots = "".join(f'<circle cx="{dx}" cy="{dy}" r="{r}" fill="{belly}" opacity="0.5"/>'
                       for dx, dy, r in [(-70, -190, 18), (40, -215, 14), (95, -150, 20), (-120, -120, 14), (10, -140, 11), (-30, -95, 9)])
    eyes = ""
    for ex in (-72, 72):
        if squint:
            eyes += f'<path d="M{ex - eye_r} 40 Q {ex} {40 - eye_r} {ex + eye_r} 40" stroke="{outline}" stroke-width="10" fill="none" stroke-linecap="round"/>'
        else:
            eyes += (f'<circle cx="{ex}" cy="40" r="{eye_r}" fill="#ffffff" stroke="{outline}" stroke-width="8"/>'
                     f'<circle cx="{ex + pupil[0]}" cy="{40 + pupil[1]}" r="{eye_r * 0.52:.1f}" fill="#14110f"/>'
                     f'<circle cx="{ex + pupil[0] + eye_r * 0.2:.1f}" cy="{40 + pupil[1] - eye_r * 0.22:.1f}" r="{eye_r * 0.16:.1f}" fill="#ffffff"/>')
    mouth = (f'<path d="M-34 100 Q 0 135 34 100" stroke="{outline}" stroke-width="9" fill="none" stroke-linecap="round"/>' if smile else
             f'<ellipse cx="0" cy="108" rx="16" ry="20" fill="{outline}"/>')
    cheeks = f'<ellipse cx="-118" cy="85" rx="24" ry="14" fill="#ff8fb0" opacity="0.7"/><ellipse cx="118" cy="85" rx="24" ry="14" fill="#ff8fb0" opacity="0.7"/>'
    return (f'<g transform="translate({x} {y}) scale({sx} {s})"><g fill="{outline}">{"".join(outl)}</g>'
            f'<g fill="{color}">{"".join(fill)}</g>{"".join(suck)}{mantle}{dots}{cheeks}{eyes}{mouth}</g>')


# ================================================================ PRO STYLE (Dec 2026)
# Storybook look: soft gradients, rim light, glossy highlights, depth haze and blur.
# Pieces return fragments; most define their own gradients/filters with unique ids via _id().

def blur_filter(std):
    fid = _id("bl")
    return fid, (f'<defs><filter id="{fid}" x="-30%" y="-30%" width="160%" height="160%">'
                 f'<feGaussianBlur stdDeviation="{std}"/></filter></defs>')


def glow_filter(std=12, color="#ffffff", opacity=0.9):
    fid = _id("gl")
    return fid, (f'<defs><filter id="{fid}" x="-50%" y="-50%" width="200%" height="200%">'
                 f'<feGaussianBlur in="SourceAlpha" stdDeviation="{std}" result="b"/>'
                 f'<feFlood flood-color="{color}" flood-opacity="{opacity}"/><feComposite in2="b" operator="in" result="g"/>'
                 f'<feMerge><feMergeNode in="g"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>')


def shadow_filter(dx=0, dy=14, std=12, opacity=0.35, color="#06203f"):
    fid = _id("sh")
    return fid, (f'<defs><filter id="{fid}" x="-30%" y="-30%" width="160%" height="170%">'
                 f'<feDropShadow dx="{dx}" dy="{dy}" stdDeviation="{std}" flood-color="{color}" flood-opacity="{opacity}"/>'
                 f'</filter></defs>')


def radial(stops, cx=0.5, cy=0.5, r=0.5, fx=None, fy=None, units=None):
    gid = _id("rg")
    f = f' fx="{fx}" fy="{fy}"' if fx is not None else ""
    u = f' gradientUnits="{units}"' if units else ""
    st = "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in stops)
    return gid, f'<defs><radialGradient id="{gid}" cx="{cx}" cy="{cy}" r="{r}"{f}{u}>{st}</radialGradient></defs>'


def linear(stops, x1=0, y1=0, x2=0, y2=1, units=None):
    gid = _id("lg")
    u = f' gradientUnits="{units}"' if units else ""
    st = "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in stops)
    return gid, f'<defs><linearGradient id="{gid}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"{u}>{st}</linearGradient></defs>'


def uniq_ids(frag, prefix):
    """Prefix every id (and its url(#..)/href references) so fragments from separate documents can be merged."""
    import re as _re
    ids = set(_re.findall(r'id="([^"]+)"', frag))
    for i in sorted(ids, key=len, reverse=True):
        frag = frag.replace(f'id="{i}"', f'id="{prefix}{i}"').replace(f"url(#{i})", f"url(#{prefix}{i})").replace(f'href="#{i}"', f'href="#{prefix}{i}"')
    return frag


def layer_doc(*parts):
    """A transparent 1920x1080 layer for engine/anim.py (no background rect)."""
    _uid[0] = 0
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
            + "".join(parts) + "</svg>")


def layer_scene(*parts):
    """Like scene() but keeps ids counting, for a layer built in the same run as a background."""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
            + "".join(parts) + "</svg>")


# ---------------------------------------------------------------- ocean world

def ocean(top="#5ee0ff", mid="#1a9be0", bottom="#0b4a93", glow_x=960):
    gid, gdef = linear([(0, top, 1), (0.45, mid, 1), (1, bottom, 1)])
    rid, rdef = radial([(0, "#ffffff", 0.55), (0.5, "#bff4ff", 0.18), (1, "#bff4ff", 0)], cx=0.5, cy=0.0, r=0.75)
    rays = ""
    lid, ldef = linear([(0, "#ffffff", 0.32), (0.7, "#ffffff", 0.0)])
    r = random.Random(glow_x)
    for _ in range(7):
        x = glow_x + r.uniform(-900, 900)
        w = r.uniform(50, 130)
        sk = (x - glow_x) * 0.35
        rays += f'<path d="M{x:.0f} -10 L{x + w:.0f} -10 L{x + w + sk + 120:.0f} 1000 L{x + sk - 60:.0f} 1000 Z" fill="url(#{lid})"/>'
    return (gdef + rdef + ldef + f'<rect width="{W}" height="{H}" fill="url(#{gid})"/>'
            f'<rect width="{W}" height="{H}" fill="url(#{rid})" transform="translate({glow_x - 960} 0)"/>' + rays)


def surface_ripples(opacity=0.35):
    out = ""
    for k in range(3):
        y = 18 + k * 26
        d = f"M-20 {y} " + " ".join(f"q 60 {12 - k * 3} 120 0 t 120 0" for _ in range(1)) 
        d = f"M-20 {y}" + "".join(f" q 60 {14 - k * 4} 120 0" if i % 2 == 0 else f" q 60 {-(14 - k * 4)} 120 0" for i in range(18))
        out += f'<path d="{d}" stroke="#ffffff" stroke-width="{6 - k * 1.5}" fill="none" opacity="{opacity - k * 0.08}"/>'
    return out


def far_reef(y=760, color="#2e86c4", seed=1, blur=5, opacity=0.9):
    """Hazy silhouettes of distant reef - gives depth."""
    r = random.Random(seed)
    bid, bdef = blur_filter(blur)
    d = f"M-50 {H}"
    x = -50
    while x < W + 100:
        w = r.uniform(80, 220)
        h = r.uniform(60, 210)
        d += f" L{x:.0f} {y:.0f} C {x + w * 0.1:.0f} {y - h:.0f}, {x + w * 0.9:.0f} {y - h:.0f}, {x + w:.0f} {y:.0f}"
        if r.random() < 0.35:  # branchy coral silhouette
            bx = x + w * 0.5
            d += f" M{bx:.0f} {y:.0f} l -8 {-h * 1.1:.0f} l 16 0 Z M{x + w:.0f} {y:.0f}"
        x += w
    d += f" L{W + 100} {H} Z"
    return bdef + f'<path d="{d}" fill="{color}" opacity="{opacity}" filter="url(#{bid})"/>'


def seabed(y=880, top="#ffe7b3", bottom="#e2b46a", seed=4, ripples=True):
    gid, gdef = linear([(0, top, 1), (1, bottom, 1)], y1=0, y2=1)
    r = random.Random(seed)
    shape = (f'<path d="M-20 {y} C 380 {y - 46}, 760 {y + 26}, 1150 {y - 14} S 1700 {y - 40}, 1940 {y + 6} V1100 H-20Z" '
             f'fill="url(#{gid})"/>')
    rip = ""
    if ripples:
        for k in range(9):
            yy = y + 40 + k * 22 + r.uniform(-6, 6)
            x0 = r.uniform(-100, 1500)
            rip += (f'<path d="M{x0:.0f} {yy:.0f} q 70 -12 140 0 t 140 0 t 140 0" stroke="#c99752" stroke-width="5" '
                    f'fill="none" opacity="0.35" stroke-linecap="round"/>')
    caustic = ""
    for k in range(22):
        cx, cy = r.uniform(0, W), y + r.uniform(30, 190)
        rx, ry = r.uniform(40, 90), r.uniform(10, 20)
        pts = []
        for j in range(9):
            a = j / 9 * 2 * math.pi
            m = r.uniform(0.7, 1.2)
            pts.append(f"{cx + math.cos(a) * rx * m:.0f},{cy + math.sin(a) * ry * m:.0f}")
        caustic += f'<polygon points="{" ".join(pts)}" fill="none" stroke="#fffbe6" stroke-width="5" stroke-linejoin="round" opacity="0.32"/>'
    pebbles = ""
    for k in range(14):
        px, py = r.uniform(0, W), y + r.uniform(40, 200)
        pr = r.uniform(6, 16)
        pebbles += (f'<ellipse cx="{px:.0f}" cy="{py:.0f}" rx="{pr * 1.4:.0f}" ry="{pr:.0f}" fill="#c9a26a"/>'
                    f'<ellipse cx="{px - pr * 0.4:.0f}" cy="{py - pr * 0.35:.0f}" rx="{pr * 0.5:.0f}" ry="{pr * 0.3:.0f}" fill="#fff3d6" opacity="0.7"/>')
    return gdef + shape + rip + caustic + pebbles


def ground_shadow(x, y, w, h=40, opacity=0.35, color="#6b4a1a"):
    bid, bdef = blur_filter(h * 0.35)
    return bdef + f'<ellipse cx="{x}" cy="{y}" rx="{w / 2}" ry="{h / 2}" fill="{color}" opacity="{opacity}" filter="url(#{bid})"/>'


def _shade(hexc, k):
    """k > 0 lighter, k < 0 darker."""
    hexc = hexc.lstrip("#")
    r, g, b = (int(hexc[i:i + 2], 16) for i in (0, 2, 4))
    if k >= 0:
        r, g, b = (int(c + (255 - c) * k) for c in (r, g, b))
    else:
        r, g, b = (int(c * (1 + k)) for c in (r, g, b))
    return f"#{r:02x}{g:02x}{b:02x}"


def coral_tree(x, y, s=1.0, color="#ff7a8a", seed=1, spread=1.0):
    """Branching coral with rounded glossy tips."""
    r = random.Random(seed)
    dark, light, line = _shade(color, -0.25), _shade(color, 0.35), _shade(color, -0.55)
    branches = []

    def grow(px, py, ang, ln, wd, depth):
        ex, ey = px + math.cos(ang) * ln, py + math.sin(ang) * ln
        branches.append((px, py, ex, ey, wd))
        if depth > 0:
            for da in (-0.45 * spread, 0.42 * spread) if depth > 1 or r.random() < 0.8 else (0.1,):
                grow(ex, ey, ang + da + r.uniform(-0.15, 0.15), ln * r.uniform(0.62, 0.78), wd * 0.72, depth - 1)

    grow(0, 0, -math.pi / 2, 120, 46, 3)
    out = ""
    for px, py, ex, ey, wd in branches:
        out += f'<path d="M{px:.0f} {py:.0f} L{ex:.0f} {ey:.0f}" stroke="{line}" stroke-width="{wd + 10:.0f}" stroke-linecap="round"/>'
    for px, py, ex, ey, wd in branches:
        out += f'<path d="M{px:.0f} {py:.0f} L{ex:.0f} {ey:.0f}" stroke="{color}" stroke-width="{wd:.0f}" stroke-linecap="round"/>'
        out += f'<path d="M{px - wd * 0.18:.0f} {py:.0f} L{ex - wd * 0.18:.0f} {ey:.0f}" stroke="{light}" stroke-width="{wd * 0.25:.0f}" stroke-linecap="round" opacity="0.6"/>'
    for px, py, ex, ey, wd in branches[-8:]:
        out += (f'<circle cx="{ex:.0f}" cy="{ey:.0f}" r="{wd * 0.62:.0f}" fill="{light}"/>'
                f'<circle cx="{ex - wd * 0.15:.0f}" cy="{ey - wd * 0.2:.0f}" r="{wd * 0.2:.0f}" fill="#ffffff" opacity="0.8"/>')
    return f'<g transform="translate({x} {y}) scale({s})">{out}</g>'


def brain_coral(x, y, s=1.0, color="#ffb347"):
    gid, gdef = radial([(0, _shade(color, 0.45), 1), (0.6, color, 1), (1, _shade(color, -0.3), 1)], cx=0.38, cy=0.3, r=0.8)
    line = _shade(color, -0.5)
    grooves = ""
    for k in range(5):
        yy = -150 + k * 34
        grooves += (f'<path d="M{-170 + abs(k - 2) * 20} {yy + 40}' +
                    "".join(f" q 17 {(-1) ** i * 18} 34 0" for i in range(10 - abs(k - 2) * 1)) +
                    f'" stroke="{_shade(color, -0.25)}" stroke-width="7" fill="none" stroke-linecap="round"/>')
    return (gdef + f'<g transform="translate({x} {y}) scale({s})">'
            f'<path d="M-200 0 C -200 -150, -110 -210, 0 -210 C 110 -210, 200 -150, 200 0 Z" fill="url(#{gid})" stroke="{line}" stroke-width="9"/>'
            f'<clipPath id="bc{_uid[0]}"><path d="M-200 0 C -200 -150, -110 -210, 0 -210 C 110 -210, 200 -150, 200 0 Z"/></clipPath>'
            f'<g clip-path="url(#bc{_uid[0]})">{grooves}</g>'
            f'<ellipse cx="-70" cy="-150" rx="50" ry="22" fill="#ffffff" opacity="0.35" transform="rotate(-20 -70 -150)"/></g>')


def sea_fan(x, y, s=1.0, color="#c77dff", seed=3):
    r = random.Random(seed)
    line = _shade(color, -0.45)
    out = (f'<path d="M0 0 L-230 -230 Q -120 -330 0 -320 Q 120 -330 230 -230 Z" fill="{color}" opacity="0.28"/>')
    for k in range(9):
        a = -math.pi / 2 + (k - 4) * 0.2
        ln = r.uniform(250, 310)
        mx, my = math.cos(a) * ln * 0.5 + r.uniform(-20, 20), math.sin(a) * ln * 0.5
        ex, ey = math.cos(a) * ln, math.sin(a) * ln
        out += (f'<path d="M0 0 Q {mx:.0f} {my:.0f} {ex:.0f} {ey:.0f}" stroke="{line}" stroke-width="17" fill="none" stroke-linecap="round"/>'
                f'<path d="M0 0 Q {mx:.0f} {my:.0f} {ex:.0f} {ey:.0f}" stroke="{color}" stroke-width="10" fill="none" stroke-linecap="round"/>')
    for k in range(6):
        rr = 70 + k * 42
        out += (f'<path d="M{-rr * 0.72:.0f} {-rr * 0.72:.0f} Q 0 {-rr * 1.12:.0f} {rr * 0.72:.0f} {-rr * 0.72:.0f}" stroke="{_shade(color, 0.3)}" '
                f'stroke-width="7" fill="none" opacity="0.9"/>')
    return f'<g transform="translate({x} {y}) scale({s})">{out}</g>'


def anemone(x, y, s=1.0, color="#ff6fb5", tip="#fff0a8"):
    line = _shade(color, -0.5)
    out = (f'<ellipse cx="0" cy="-20" rx="70" ry="40" fill="{_shade(color, -0.2)}" stroke="{line}" stroke-width="7"/>')
    for k in range(13):
        a = -math.pi / 2 + (k - 6) * 0.2
        ln = 120 + 25 * math.cos(k * 1.7)
        ex, ey = math.cos(a) * ln, -30 + math.sin(a) * ln
        cx_, cy_ = math.cos(a) * ln * 0.5 + (k - 6) * 8, -30 + math.sin(a) * ln * 0.6
        out += (f'<path d="M{(k - 6) * 9} -30 Q {cx_:.0f} {cy_:.0f} {ex:.0f} {ey:.0f}" stroke="{line}" stroke-width="22" fill="none" stroke-linecap="round"/>'
                f'<path d="M{(k - 6) * 9} -30 Q {cx_:.0f} {cy_:.0f} {ex:.0f} {ey:.0f}" stroke="{color}" stroke-width="14" fill="none" stroke-linecap="round"/>'
                f'<circle cx="{ex:.0f}" cy="{ey:.0f}" r="9" fill="{tip}"/>')
    return f'<g transform="translate({x} {y}) scale({s})">{out}</g>'


def seaweed(x, y, h=460, s=1.0, color="#3cc47c", sway=1.0):
    line = _shade(color, -0.55)
    light = _shade(color, 0.35)
    pts = [(0, 0)]
    for i in range(1, 7):
        pts.append(((40 if i % 2 else -40) * sway, -h * i / 6))
    d = f"M0 0" + "".join(f" Q {pts[i][0] * 1.6:.0f} {(pts[i - 1][1] + pts[i][1]) / 2:.0f} {pts[i][0] * 0.4:.0f} {pts[i][1]:.0f}" for i in range(1, 7))
    leaves = ""
    for i in range(1, 6):
        lx, ly = pts[i][0] * 0.4, pts[i][1]
        side = 1 if i % 2 else -1
        leaves += (f'<path d="M{lx:.0f} {ly:.0f} q {side * 60} {-20} {side * 95} {-70} q {side * -50} 10 {side * -95} 70 Z" '
                   f'fill="{color}" stroke="{line}" stroke-width="6" stroke-linejoin="round"/>')
    return (f'<g transform="translate({x} {y}) scale({s})">{leaves}'
            f'<path d="{d}" stroke="{line}" stroke-width="30" fill="none" stroke-linecap="round"/>'
            f'<path d="{d}" stroke="{color}" stroke-width="20" fill="none" stroke-linecap="round"/>'
            f'<path d="{d}" stroke="{light}" stroke-width="6" fill="none" stroke-linecap="round" opacity="0.7" transform="translate(-5 0)"/></g>')


def starfish(x, y, s=1.0, color="#ff8c42", rot=0):
    line = _shade(color, -0.5)
    pts = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5
        rr = 60 if k % 2 == 0 else 26
        pts.append(f"{math.cos(a) * rr:.0f},{math.sin(a) * rr:.0f}")
    dots = "".join(f'<circle cx="{math.cos(-math.pi / 2 + k * 2 * math.pi / 5) * 30:.0f}" cy="{math.sin(-math.pi / 2 + k * 2 * math.pi / 5) * 30:.0f}" r="5" fill="{_shade(color, 0.5)}"/>' for k in range(5))
    return (f'<g transform="translate({x} {y}) rotate({rot}) scale({s})"><polygon points="{" ".join(pts)}" fill="{color}" '
            f'stroke="{line}" stroke-width="7" stroke-linejoin="round"/>{dots}</g>')


def shell(x, y, s=1.0, color="#ffd1dc"):
    line = _shade(color, -0.5)
    ribs = "".join(f'<path d="M0 0 L{math.cos(math.pi + k * math.pi / 6) * 60:.0f} {math.sin(math.pi + k * math.pi / 6) * 60:.0f}" stroke="{line}" stroke-width="4" opacity="0.6"/>' for k in range(1, 6))
    return (f'<g transform="translate({x} {y}) scale({s})"><path d="M-62 0 A 62 62 0 0 1 62 0 Z" fill="{color}" stroke="{line}" stroke-width="6"/>'
            f'{ribs}<rect x="-16" y="-4" width="32" height="14" rx="5" fill="{_shade(color, -0.15)}" stroke="{line}" stroke-width="5"/></g>')


def fish(x, y, s=1.0, color="#ffd23f", stripe="#ffffff", flip=False, line=None):
    line = line or _shade(color, -0.55)
    gid, gdef = linear([(0, _shade(color, 0.35), 1), (1, _shade(color, -0.15), 1)])
    sx = -s if flip else s
    return (gdef + f'<g transform="translate({x} {y}) scale({sx} {s})">'
            f'<path d="M-70 0 L-118 -36 L-110 0 L-118 36 Z" fill="{color}" stroke="{line}" stroke-width="6" stroke-linejoin="round"/>'
            f'<path d="M-10 -40 Q 10 -70 40 -42 Z" fill="{_shade(color, -0.1)}" stroke="{line}" stroke-width="5"/>'
            f'<ellipse cx="0" cy="0" rx="78" ry="46" fill="url(#{gid})" stroke="{line}" stroke-width="7"/>'
            f'<path d="M-20 -42 Q -34 0 -20 42" stroke="{stripe}" stroke-width="12" fill="none"/>'
            f'<path d="M14 -44 Q 2 0 14 44" stroke="{stripe}" stroke-width="10" fill="none" opacity="0.9"/>'
            f'<circle cx="42" cy="-8" r="13" fill="#ffffff" stroke="{line}" stroke-width="4"/>'
            f'<circle cx="45" cy="-8" r="7" fill="#14110f"/><circle cx="48" cy="-11" r="2.6" fill="#ffffff"/>'
            f'<path d="M62 14 q 8 4 14 0" stroke="{line}" stroke-width="4" fill="none" stroke-linecap="round"/></g>')


def fish_school(x, y, n=7, s=0.45, color="#ffd23f", stripe="#ffffff", seed=2, flip=False, spread=1.0):
    r = random.Random(seed)
    return "".join(fish(x + r.uniform(-260, 260) * spread, y + r.uniform(-110, 110) * spread, s * r.uniform(0.8, 1.15),
                        color, stripe, flip) for _ in range(n))


def glossy_drop(x, y, s=1.0, color="#2f7bff", line="#0b2a6b"):
    gid, gdef = radial([(0, _shade(color, 0.55), 1), (0.55, color, 1), (1, _shade(color, -0.35), 1)], cx=0.38, cy=0.55, r=0.7)
    return (gdef + f'<g transform="translate({x} {y}) scale({s})">'
            f'<path d="M0 -100 C 60 -25, 78 18, 78 42 A 78 78 0 0 1 -78 42 C -78 18, -60 -25, 0 -100 Z" fill="url(#{gid})" '
            f'stroke="{line}" stroke-width="8" stroke-linejoin="round"/>'
            f'<ellipse cx="-30" cy="30" rx="14" ry="28" fill="#ffffff" opacity="0.75" transform="rotate(15 -30 30)"/>'
            f'<circle cx="-14" cy="-28" r="7" fill="#ffffff" opacity="0.8"/>'
            f'<path d="M40 70 q 20 -15 22 -40" stroke="#ffffff" stroke-width="6" fill="none" opacity="0.35" stroke-linecap="round"/></g>')


def glossy_heart(x, y, s=1.0, color="#ff3b6b", line="#6b0f2c"):
    gid, gdef = radial([(0, _shade(color, 0.55), 1), (0.6, color, 1), (1, _shade(color, -0.3), 1)], cx=0.35, cy=0.3, r=0.8)
    return (gdef + f'<g transform="translate({x} {y}) scale({s})">'
            f'<path d="M0 70 C -130 -10, -85 -105, 0 -52 C 85 -105, 130 -10, 0 70 Z" fill="url(#{gid})" stroke="{line}" '
            f'stroke-width="9" stroke-linejoin="round"/>'
            f'<ellipse cx="-42" cy="-30" rx="20" ry="12" fill="#ffffff" opacity="0.8" transform="rotate(-35 -42 -30)"/>'
            f'<circle cx="-18" cy="-44" r="5" fill="#ffffff" opacity="0.8"/></g>')


def sparkle(x, y, r=26, color="#fff6c2"):
    return (f'<path d="M{x} {y - r} Q {x + r * 0.15} {y - r * 0.15} {x + r} {y} Q {x + r * 0.15} {y + r * 0.15} {x} {y + r} '
            f'Q {x - r * 0.15} {y + r * 0.15} {x - r} {y} Q {x - r * 0.15} {y - r * 0.15} {x} {y - r} Z" fill="{color}"/>')


def pro_bubble(x, y, text, size=60, fill="#ffffff", ink="#1b1d3a", tail="down", w=None, accent="#ffd23f"):
    """Speech bubble with soft drop shadow."""
    w = w or max(200, int(len(text) * size * 0.62) + 70)
    h = int(size * 1.6)
    sid, sdef = shadow_filter(0, 8, 8, 0.3)
    tl = {"down": f"M{x - 26} {y + h / 2 - 4} L{x - 4} {y + h / 2 + 40} L{x + 22} {y + h / 2 - 4} Z",
          "left": f"M{x - w / 2 + 4} {y - 18} L{x - w / 2 - 40} {y + 8} L{x - w / 2 + 4} {y + 22} Z",
          "right": f"M{x + w / 2 - 4} {y - 18} L{x + w / 2 + 40} {y + 8} L{x + w / 2 - 4} {y + 22} Z"}.get(tail, "")
    return (sdef + f'<g filter="url(#{sid})"><rect x="{x - w / 2}" y="{y - h / 2}" width="{w}" height="{h}" rx="{h / 2}" fill="{fill}" stroke="{ink}" stroke-width="7"/>'
            f'<path d="{tl}" fill="{fill}" stroke="{ink}" stroke-width="7" stroke-linejoin="round"/>'
            f'<rect x="{x - w / 2 + 6}" y="{y - h / 2 + 6}" width="{w - 12}" height="{h - 12}" rx="{h / 2 - 6}" fill="{fill}"/>'
            f'<text x="{x}" y="{y + size * 0.36}" font-family="Luckiest Guy" font-size="{size}" fill="{ink}" text-anchor="middle">{text}</text></g>')


def pro_label(x, y, text, size=60, fill="#ffffff", stroke="#1b1d3a", sw=None):
    sw = sw or max(6, size * 0.16)
    sid, sdef = shadow_filter(0, 6, 4, 0.35)
    return (sdef + f'<text x="{x}" y="{y}" font-family="Luckiest Guy" font-size="{size}" text-anchor="middle" '
            f'stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round" fill="{fill}" paint-order="stroke" filter="url(#{sid})">{text}</text>')


def badge(x, y, text, size=44, fill="#ffd23f", ink="#1b1d3a", w=None):
    w = w or max(160, int(len(text) * size * 0.6) + 60)
    h = int(size * 1.55)
    sid, sdef = shadow_filter(0, 6, 6, 0.3)
    return (sdef + f'<g filter="url(#{sid})"><rect x="{x - w / 2}" y="{y - h / 2}" width="{w}" height="{h}" rx="{h / 2}" '
            f'fill="{fill}" stroke="{ink}" stroke-width="6"/>'
            f'<rect x="{x - w / 2 + 12}" y="{y - h / 2 + 8}" width="{w - 24}" height="{h * 0.3}" rx="{h * 0.15}" fill="#ffffff" opacity="0.35"/>'
            f'<text x="{x}" y="{y + size * 0.36}" font-family="Luckiest Guy" font-size="{size}" fill="{ink}" text-anchor="middle">{text}</text></g>')


# ---------------------------------------------------------------- the octopus (pro)

OCTO = {
    "pink": dict(base="#ff6f9c", light="#ffc2d4", dark="#d9437a", line="#7a1c45", spot="#ffd6e3", sucker="#ffe3ec", iris="#4a3aff"),
    "orange": dict(base="#ff9a3c", light="#ffd29e", dark="#e06b17", line="#7a3205", spot="#ffe1bd", sucker="#fff0dc", iris="#1f8a5a"),
    "purple": dict(base="#9a6bff", light="#d6c4ff", dark="#6d3fe0", line="#2e1773", spot="#e2d6ff", sucker="#efe8ff", iris="#ff8a00"),
    "teal": dict(base="#2fd6b0", light="#b5f5e4", dark="#14a585", line="#0b4f40", spot="#d2fff3", sucker="#e8fff9", iris="#7a3cff"),
    "red": dict(base="#ff5a5f", light="#ffb4b6", dark="#d63a3f", line="#6e1216", spot="#ffd0d1", sucker="#ffe5e5", iris="#2f7bff"),
    "xray": dict(base="#8fd3ff", light="#e6f7ff", dark="#4aa8e8", line="#e6f7ff", spot="#c9ecff", sucker="#e6f7ff", iris="#0b2a6b"),
    "camo": dict(base="#8d8a80", light="#b9b5aa", dark="#6b675d", line="#4a463d", spot="#a39f93", sucker="#b0ac9f", iris="#3b3a33"),
}


def _arm_points(rx, ry, a0, length, bend, curl, n=60):
    pts, hd = [], []
    x, y = rx, ry
    for i in range(n + 1):
        t = i / n
        h = a0 + bend * t + curl * max(0.0, (t - 0.55) / 0.45) ** 2
        pts.append((x, y))
        hd.append(h)
        x += math.cos(h) * length / n
        y += math.sin(h) * length / n
    return pts, hd


def _arm_poly(pts, hd, w0, w1):
    left, right, widths = [], [], []
    n = len(pts) - 1
    for i, ((x, y), h) in enumerate(zip(pts, hd)):
        t = i / n
        w = w0 * (1 - t) ** 0.9 + w1
        nx, ny = -math.sin(h), math.cos(h)
        left.append((x + nx * w / 2, y + ny * w / 2))
        right.append((x - nx * w / 2, y - ny * w / 2))
        widths.append(w)
    tip = pts[-1]
    d = "M" + " L".join(f"{px:.1f} {py:.1f}" for px, py in left)
    d += f" A {widths[-1] / 2:.1f} {widths[-1] / 2:.1f} 0 0 1 {right[-1][0]:.1f} {right[-1][1]:.1f}"
    d += " L" + " L".join(f"{px:.1f} {py:.1f}" for px, py in reversed(right)) + " Z"
    return d, left, right, widths


# default resting pose, left side (mirrored for the right). (root_x, a0, length, bend, curl, behind)
_POSE = {
    "rest": [(-118, math.pi * 0.86, 330, 0.25, 2.6, False), (-88, math.pi * 0.70, 340, 0.40, 2.8, True),
             (-52, math.pi * 0.58, 330, 0.35, 2.4, False), (-18, math.pi * 0.52, 300, 0.30, 2.2, True)],
    "float": [(-118, math.pi * 0.78, 330, 0.55, 2.4, False), (-88, math.pi * 0.66, 350, 0.50, 2.9, True),
              (-52, math.pi * 0.57, 340, 0.40, 2.6, False), (-18, math.pi * 0.52, 320, 0.25, 2.3, True)],
    "spread": [(-118, math.pi * 0.95, 360, 0.10, 2.4, False), (-88, math.pi * 0.80, 370, 0.20, 2.6, True),
               (-52, math.pi * 0.64, 350, 0.30, 2.4, False), (-18, math.pi * 0.54, 320, 0.25, 2.2, True)],
    "jet": [(-90, math.pi * 0.62, 380, -0.10, 0.6, False), (-60, math.pi * 0.56, 390, -0.05, 0.5, True),
            (-30, math.pi * 0.52, 380, 0.0, 0.4, False), (-10, math.pi * 0.50, 370, 0.0, 0.3, True)],
}


def octo(x, y, s=1.0, palette="pink", face="happy", pose="rest", look=(0, 0), reach=None, xray=False,
         spots=True, shadow=False, brain=False, opacity=1.0, rotate=0, neurons_only=False, bumps=False, flip=False):
    """The channel's pro octopus. (x, y) = centre of the head. ~360 px wide head, arms reach ~380 px below.
    face: happy, joy, surprised, curious, wink, blink, calm. reach: {arm_index: (tx, ty) in local px}."""
    P = OCTO[palette] if isinstance(palette, str) else palette
    base, light, dark, line = P["base"], P["light"], P["dark"], P["line"]
    body_g, body_def = radial([(0, light, 1), (0.45, base, 1), (1, dark, 1)], cx=0.36, cy=0.28, r=0.85)
    arm_g, arm_def = linear([(0, base, 1), (1, dark, 1)], x1=0, y1=0, x2=0, y2=1)
    back_g, back_def = linear([(0, dark, 1), (1, _shade(dark, -0.2), 1)], x1=0, y1=0, x2=0, y2=1)
    fill_op = 0.55 if xray else 1.0
    arms_back, arms_front, neurons = [], [], []
    specs = _POSE[pose]
    arms = []
    for k, (rx, a0, ln, bend, curl, behind) in enumerate(specs):
        arms.append((rx, 118, a0, ln, bend, curl, behind, 1))
    for k, (rx, a0, ln, bend, curl, behind) in enumerate(reversed(specs)):
        arms.append((-rx, 118, math.pi - a0, ln, -bend, -curl, behind, -1))
    for idx, (rx, ry, a0, ln, bend, curl, behind, side) in enumerate(arms):
        if reach and idx in reach:
            tx, ty = reach[idx]
            a0 = math.atan2(ty - ry, tx - rx) - 0.25 * side
            ln = math.hypot(tx - rx, ty - ry) * 1.05
            bend, curl = 0.5 * side * 0.5, 1.2 * side * 0.5
        pts, hd = _arm_points(rx, ry, a0, ln, bend, curl)
        d, left, right, widths = _arm_poly(pts, hd, 70, 8)
        for i in (14, 27, 40, 50):
            nx_, ny_ = pts[i]
            neurons.append(f'<circle cx="{nx_:.0f}" cy="{ny_:.0f}" r="{widths[i] * 0.42:.0f}" fill="#fff3a0" opacity="0.45"/>'
                           f'<circle cx="{nx_:.0f}" cy="{ny_:.0f}" r="{max(5, widths[i] * 0.16):.0f}" fill="#fffbe0"/>')
        g = back_g if behind else arm_g
        svg = (f'<path d="{d}" fill="url(#{g})" fill-opacity="{fill_op}" stroke="{line}" stroke-width="7" stroke-linejoin="round"/>')
        if not behind:
            # suckers along the inner (curl) edge
            edge = right if side == 1 else left
            for i in range(10, len(pts) - 4, 5):
                ex, ey = edge[i]
                cx, cy = pts[i]
                f = 0.72
                sxp, syp = cx + (ex - cx) * f, cy + (ey - cy) * f
                rr = max(3.5, widths[i] * 0.2)
                svg += (f'<circle cx="{sxp:.1f}" cy="{syp:.1f}" r="{rr:.1f}" fill="{P["sucker"]}" stroke="{_shade(dark, -0.1)}" stroke-width="2.5"/>'
                        f'<circle cx="{sxp:.1f}" cy="{syp:.1f}" r="{rr * 0.4:.1f}" fill="{_shade(base, -0.1)}"/>')
            # soft highlight along the outer edge
            hl = left if side == 1 else right
            hp = " L".join(f"{(px + qx) / 2:.1f} {(py + qy) / 2:.1f}" for (px, py), (qx, qy) in list(zip(hl, pts))[6:32])
            svg += f'<path d="M{hp}" stroke="{light}" stroke-width="7" fill="none" opacity="0.55" stroke-linecap="round"/>'
        (arms_back if behind else arms_front).append(svg)
    tf = f"translate({x} {y}) rotate({rotate}) scale({-s if flip else s} {s})"
    if neurons_only:
        gid, gdef = glow_filter(10, "#fff176", 1.0)
        return gdef + f'<g transform="{tf}"><g filter="url(#{gid})">{"".join(neurons)}</g></g>'
    head_d = "M-170 40 C -190 -120, -110 -235, 0 -235 C 110 -235, 190 -120, 170 40 C 150 130, 80 150, 0 150 C -80 150, -150 130, -170 40 Z"
    head = (f'<path d="{head_d}" fill="url(#{body_g})" fill-opacity="{fill_op}" stroke="{line}" stroke-width="9"/>')
    dots = ""
    if spots and not xray:
        for dx, dy, rr in [(-80, -170, 20), (30, -195, 15), (100, -130, 22), (-130, -90, 14), (0, -140, 11),
                           (-40, -105, 9), (130, -50, 10), (60, -170, 8)]:
            dots += f'<circle cx="{dx}" cy="{dy}" r="{rr}" fill="{P["spot"]}" opacity="0.65"/>'
    if bumps:
        rb = random.Random(7)
        for _ in range(40):
            bx, by = rb.uniform(-150, 150), rb.uniform(-215, 120)
            if (bx / 165) ** 2 + ((by + 45) / 190) ** 2 < 0.9:
                rr = rb.uniform(6, 16)
                dots += (f'<circle cx="{bx:.0f}" cy="{by:.0f}" r="{rr:.0f}" fill="{rb.choice([P["dark"], P["light"], P["spot"]])}" '
                         f'opacity="0.8" stroke="{P["line"]}" stroke-width="2" stroke-opacity="0.4"/>')
    gloss = (f'<ellipse cx="-78" cy="-160" rx="46" ry="26" fill="#ffffff" opacity="0.55" transform="rotate(-32 -78 -160)"/>'
             f'<circle cx="-30" cy="-196" r="9" fill="#ffffff" opacity="0.7"/>'
             f'<path d="M150 -40 C 160 10, 150 60, 120 100" stroke="{light}" stroke-width="10" fill="none" opacity="0.5" stroke-linecap="round"/>')
    brain_svg = ""
    if brain:
        gid, gdef = glow_filter(16, "#ffd6f0", 0.95)
        brain_svg = (gdef + f'<g filter="url(#{gid})"><path d="M-75 -110 C -120 -150, -80 -205, -25 -190 C 0 -225, 65 -215, 72 -170 '
                     f'C 120 -160, 112 -95, 62 -85 C 45 -55, -35 -55, -75 -110 Z" fill="#ffa8d6" stroke="#a0306a" stroke-width="7"/>'
                     f'<path d="M-15 -180 C -32 -150, 0 -140, -10 -105 M30 -178 C 15 -150, 50 -130, 38 -95 M-50 -150 C -30 -140 -40 -120 -55 -112" '
                     f'stroke="#a0306a" stroke-width="6" fill="none" stroke-linecap="round"/></g>')
    face_svg = _octo_face(P, face, look)
    blush = (f'<ellipse cx="-118" cy="70" rx="28" ry="16" fill="#ff6f9c" opacity="0.45"/>'
             f'<ellipse cx="118" cy="70" rx="28" ry="16" fill="#ff6f9c" opacity="0.45"/>') if not xray else ""
    shadow_svg = ground_shadow(0, 470, 520, 60, 0.3) if shadow else ""
    return (body_def + arm_def + back_def +
            f'<g transform="{tf}" opacity="{opacity}">{shadow_svg}{"".join(arms_back)}'
            f'{"".join(arms_front)}{head}{dots}{brain_svg}{gloss}{blush}{face_svg}</g>')


def _octo_face(P, face, look):
    lx, ly = look
    line = P["line"]
    out = ""
    for ex in (-68, 68):
        cx, cy = ex, 20
        if face in ("joy", "blink"):
            if face == "joy":
                out += f'<path d="M{cx - 34} {cy + 8} Q {cx} {cy - 34} {cx + 34} {cy + 8}" stroke="{line}" stroke-width="10" fill="none" stroke-linecap="round"/>'
            else:
                out += f'<path d="M{cx - 34} {cy + 2} Q {cx} {cy + 22} {cx + 34} {cy + 2}" stroke="{line}" stroke-width="10" fill="none" stroke-linecap="round"/>'
                out += f'<path d="M{cx + 30} {cy + 2} l 14 -8 M{cx - 30} {cy + 2} l -14 -8" stroke="{line}" stroke-width="6" stroke-linecap="round"/>'
            continue
        if face == "wink" and ex > 0:
            out += f'<path d="M{cx - 30} {cy} Q {cx} {cy - 26} {cx + 30} {cy}" stroke="{line}" stroke-width="10" fill="none" stroke-linecap="round"/>'
            continue
        rr = 46 if face != "surprised" else 50
        ig, idef = radial([(0, _shade(P["iris"], 0.5), 1), (0.7, P["iris"], 1), (1, _shade(P["iris"], -0.4), 1)], cx=0.5, cy=0.6, r=0.6)
        pr = 0.62 if face != "surprised" else 0.5
        out += (idef + f'<ellipse cx="{cx}" cy="{cy}" rx="{rr * 0.9:.0f}" ry="{rr:.0f}" fill="#ffffff" stroke="{line}" stroke-width="7"/>'
                f'<ellipse cx="{cx}" cy="{cy + rr * 0.45:.0f}" rx="{rr * 0.75:.0f}" ry="{rr * 0.4:.0f}" fill="#dfe8ff" opacity="0.6"/>'
                f'<circle cx="{cx + lx:.0f}" cy="{cy + 4 + ly:.0f}" r="{rr * pr:.0f}" fill="url(#{ig})"/>'
                f'<circle cx="{cx + lx:.0f}" cy="{cy + 4 + ly:.0f}" r="{rr * pr * 0.55:.0f}" fill="#120f1f"/>'
                f'<circle cx="{cx + lx + rr * 0.22:.0f}" cy="{cy + ly - rr * 0.22:.0f}" r="{rr * 0.2:.0f}" fill="#ffffff"/>'
                f'<circle cx="{cx + lx - rr * 0.2:.0f}" cy="{cy + ly + rr * 0.25:.0f}" r="{rr * 0.09:.0f}" fill="#ffffff"/>')
        # top lashes
        out += f'<path d="M{cx - rr * 0.6:.0f} {cy - rr * 0.95:.0f} l -8 -14 M{cx + rr * 0.6:.0f} {cy - rr * 0.95:.0f} l 8 -14" stroke="{line}" stroke-width="6" stroke-linecap="round"/>'
        if face == "surprised":
            out += f'<path d="M{cx - 30} {cy - 74} q 30 -22 60 0" stroke="{line}" stroke-width="8" fill="none" stroke-linecap="round"/>'
    mouths = {
        "happy": f'<path d="M-40 92 Q 0 132 40 92" stroke="{line}" stroke-width="9" fill="#9b1d45" stroke-linecap="round"/>'
                 f'<path d="M-18 108 Q 0 120 18 108" fill="#ff8fab"/>',
        "joy": f'<path d="M-46 88 Q 0 146 46 88 Z" fill="#9b1d45" stroke="{line}" stroke-width="8" stroke-linejoin="round"/>'
               f'<path d="M-22 114 Q 0 132 22 114" fill="#ff8fab"/>',
        "surprised": f'<ellipse cx="0" cy="104" rx="20" ry="26" fill="#9b1d45" stroke="{line}" stroke-width="7"/>',
        "curious": f'<path d="M-26 100 Q 0 116 30 96" stroke="{line}" stroke-width="9" fill="none" stroke-linecap="round"/>',
        "wink": f'<path d="M-40 92 Q 0 132 40 92" stroke="{line}" stroke-width="9" fill="#9b1d45" stroke-linecap="round"/>',
        "calm": f'<path d="M-30 98 Q 0 118 30 98" stroke="{line}" stroke-width="9" fill="none" stroke-linecap="round"/>',
    }
    mouths["blink"] = mouths["happy"]
    return out + mouths.get(face, mouths["happy"])


# ---------------------------------------------------------------- arctic world (pro)

def arctic_sky(kind="night"):
    stops = {"night": [(0, "#070d33", 1), (0.55, "#18287a", 1), (1, "#3f57b0", 1)],
             "twilight": [(0, "#141f5c", 1), (0.5, "#4b3f9e", 1), (0.85, "#c27bc0", 1), (1, "#ffb3a7", 1)],
             "day": [(0, "#45b8ff", 1), (0.7, "#a9e2ff", 1), (1, "#e6f7ff", 1)],
             "fog": [(0, "#9fb3cf", 1), (1, "#e3ebf5", 1)],
             "summer": [(0, "#3ab0ff", 1), (0.7, "#9fe0ff", 1), (1, "#e8fbff", 1)]}[kind]
    gid, gdef = linear(stops)
    return gdef + f'<rect width="{W}" height="{H}" fill="url(#{gid})"/>'


def glow_stars(n=90, seed=1, y_max=620):
    r = random.Random(seed)
    out = ""
    for _ in range(n):
        x, y, s = r.uniform(0, W), r.uniform(0, y_max), r.uniform(1.4, 3.8)
        out += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{s * 3:.1f}" fill="#bcd6ff" opacity="0.12"/><circle cx="{x:.0f}" cy="{y:.0f}" r="{s:.1f}" fill="#ffffff" opacity="{r.uniform(0.6, 1):.2f}"/>'
    for _ in range(6):
        out += sparkle(r.uniform(80, W - 80), r.uniform(40, y_max - 80), r.uniform(10, 18), "#ffffff")
    return out


def aurora_pro(y=230, colors=("#3dffb4", "#38c8ff", "#b98cff"), seed=2, opacity=0.85):
    r = random.Random(seed)
    bid, bdef = blur_filter(16)
    out = bdef
    for k, col in enumerate(colors):
        gid, gdef = linear([(0, col, 0.0), (0.35, col, 0.9), (1, col, 0.0)])
        yy = y + k * 60
        d = f"M-50 {yy}"
        for i in range(8):
            d += f" C {i * 280 + 90:.0f} {yy - r.uniform(40, 120):.0f}, {i * 280 + 190:.0f} {yy + r.uniform(20, 100):.0f}, {i * 280 + 280:.0f} {yy + r.uniform(-30, 30):.0f}"
        d2 = d + f" L 2000 {yy + 260} L -50 {yy + 260} Z"
        out += gdef + f'<path d="{d2}" fill="url(#{gid})" opacity="{opacity - k * 0.15:.2f}" filter="url(#{bid})" transform="translate(0 -120)"/>'
        out += f'<path d="{d}" stroke="{col}" stroke-width="10" fill="none" opacity="0.5" filter="url(#{bid})" transform="translate(0 -120)"/>'
    return out


def moon_pro(x=1620, y=170, r=70):
    gid, gdef = radial([(0, "#fffbe6", 0.6), (1, "#fffbe6", 0)])
    return (gdef + f'<circle cx="{x}" cy="{y}" r="{r * 3}" fill="url(#{gid})"/>'
            f'<circle cx="{x}" cy="{y}" r="{r}" fill="#fff6d0"/><circle cx="{x - r * 0.3}" cy="{y - r * 0.2}" r="{r * 0.18}" fill="#ecdca6"/>'
            f'<circle cx="{x + r * 0.25}" cy="{y + r * 0.3}" r="{r * 0.12}" fill="#ecdca6"/>')


def sun_pro(x=1600, y=200, r=100):
    gid, gdef = radial([(0, "#fff7c2", 0.9), (0.4, "#ffe680", 0.4), (1, "#ffe680", 0)])
    sg, sdef = radial([(0, "#fff9d6", 1), (1, "#ffc93c", 1)], cx=0.4, cy=0.4)
    rays = "".join(f'<path d="M{x + math.cos(a) * r * 1.25:.0f} {y + math.sin(a) * r * 1.25:.0f} L{x + math.cos(a + 0.09) * r * 1.75:.0f} {y + math.sin(a + 0.09) * r * 1.75:.0f} L{x + math.cos(a - 0.09) * r * 1.75:.0f} {y + math.sin(a - 0.09) * r * 1.75:.0f} Z" fill="#ffd23f"/>'
                   for a in [k * math.pi / 6 for k in range(12)])
    return (gdef + sdef + f'<circle cx="{x}" cy="{y}" r="{r * 3}" fill="url(#{gid})"/>{rays}'
            f'<circle cx="{x}" cy="{y}" r="{r}" fill="url(#{sg})" stroke="#f0a500" stroke-width="7"/>')


def snow_hills(y=760, far="#b9c8ef", near="#e9f0ff", shade="#c4d3f2", blur=True):
    bid, bdef = blur_filter(4)
    g1, d1 = linear([(0, _shade(far, 0.25), 1), (1, far, 1)])
    g2, d2 = linear([(0, "#ffffff", 1), (1, near, 1)])
    return (bdef + d1 + d2 +
            f'<path d="M-50 {y} C 250 {y - 170}, 520 {y - 190}, 820 {y - 40} C 1050 {y - 170}, 1400 {y - 220}, 1980 {y - 30} V1100 H-50Z" fill="url(#{g1})" {"filter=" + chr(34) + "url(#" + bid + ")" + chr(34) if blur else ""}/>'
            f'<path d="M-50 {y + 60} C 300 {y - 40}, 700 {y + 10}, 1000 {y + 50} S 1600 {y - 30}, 1980 {y + 40} V1100 H-50Z" fill="url(#{g2})"/>'
            f'<path d="M1000 {y + 50} C 1300 {y + 80}, 1600 {y + 40}, 1980 {y + 40} V{y + 110} C 1600 {y + 120}, 1300 {y + 110}, 1000 {y + 50}Z" fill="{shade}" opacity="0.6"/>')


def snowfield(y=850, seed=3, color="#f7fbff", shade="#d3e1f7"):
    r = random.Random(seed)
    gid, gdef = linear([(0, color, 1), (1, shade, 1)])
    drifts = "".join(f'<ellipse cx="{r.uniform(0, W):.0f}" cy="{y + r.uniform(40, 200):.0f}" rx="{r.uniform(80, 200):.0f}" ry="{r.uniform(10, 22):.0f}" fill="#c7d7f2" opacity="0.5"/>' for _ in range(10))
    glints = "".join(sparkle(r.uniform(0, W), y + r.uniform(30, 210), r.uniform(5, 10), "#ffffff") for _ in range(14))
    return gdef + (f'<path d="M-20 {y} C 400 {y - 30}, 900 {y + 20}, 1300 {y - 10} S 1800 {y - 20}, 1940 {y} V1100 H-20Z" fill="url(#{gid})"/>' + drifts + glints)


def pine_pro(x, y, s=1.0, color="#1f7a5c", snow=True):
    dark, light = _shade(color, -0.35), _shade(color, 0.25)
    out = f'<rect x="-14" y="-40" width="28" height="60" rx="6" fill="#6b4428"/>'
    for k, (w, h, yy) in enumerate([(230, 170, -40), (190, 160, -150), (140, 150, -250), (90, 130, -340)]):
        out += (f'<path d="M0 {yy - h} L{w / 2} {yy} L{-w / 2} {yy} Z" fill="{color}" stroke="{_shade(color, -0.55)}" stroke-width="6" stroke-linejoin="round"/>'
                f'<path d="M0 {yy - h} L{w / 2} {yy} L0 {yy} Z" fill="{dark}" opacity="0.45"/>')
        if snow:
            out += (f'<path d="M{-w * 0.42:.0f} {yy - 6} q {w * 0.1:.0f} -26 {w * 0.2:.0f} -8 q {w * 0.12:.0f} -24 {w * 0.24:.0f} -6 q {w * 0.12:.0f} -22 {w * 0.22:.0f} -4 q {w * 0.1:.0f} -16 {w * 0.18:.0f} 2 Z" fill="#ffffff"/>'
                    f'<path d="M-{h * 0.18:.0f} {yy - h + h * 0.3:.0f} L0 {yy - h} L{h * 0.18:.0f} {yy - h + h * 0.3:.0f} Z" fill="#ffffff"/>')
    return f'<g transform="translate({x} {y}) scale({s})">{out}</g>'


def lichen_pro(x, y, s=1.0):
    r = random.Random(int(x + y))
    out = ""
    for _ in range(9):
        dx, dy, rr = r.uniform(-60, 60), r.uniform(-30, 5), r.uniform(14, 28)
        col = r.choice(["#c8e6a0", "#a8d08d", "#e3f2c1", "#9cc98a"])
        out += f'<circle cx="{dx:.0f}" cy="{dy:.0f}" r="{rr:.0f}" fill="{col}" stroke="#5e7d4a" stroke-width="4"/>'
        out += f'<circle cx="{dx - rr * 0.3:.0f}" cy="{dy - rr * 0.3:.0f}" r="{rr * 0.3:.0f}" fill="#ffffff" opacity="0.5"/>'
    return f'<g transform="translate({x} {y}) scale({s})">{out}</g>'


def tundra_summer(y=820):
    g, gd = linear([(0, "#8fe07a", 1), (1, "#4fb05a", 1)])
    r = random.Random(5)
    flowers = "".join(f'<circle cx="{r.uniform(0, W):.0f}" cy="{y + r.uniform(30, 230):.0f}" r="{r.uniform(6, 11):.0f}" fill="{r.choice(["#ffffff", "#ffd23f", "#ff8fb0", "#c39bff"])}"/>' for _ in range(60))
    return gd + (f'<path d="M-20 {y} C 400 {y - 40}, 900 {y + 20}, 1300 {y - 20} S 1800 {y - 20}, 1940 {y} V1100 H-20Z" fill="url(#{g})"/>' + flowers)


# ---------------------------------------------------------------- the reindeer (pro)

DEER = {
    "brown": dict(coat="#9a6438", light="#c98f5c", dark="#6e4322", line="#3b2414", belly="#f1dcc2", mane="#fbf5ec", antler="#e3c79c"),
    "light": dict(coat="#b5814f", light="#dcae7c", dark="#8a5a33", line="#45291a", belly="#f6e6cf", mane="#ffffff", antler="#ecd3ae"),
    "dark": dict(coat="#7a4e2e", light="#a57048", dark="#54331c", line="#2c1a0e", belly="#e8d0b2", mane="#f6efe4", antler="#d9bb8e"),
    "calf": dict(coat="#c08a58", light="#e2b585", dark="#93653d", line="#4a2e1a", belly="#fbebd6", mane="#ffffff", antler="#ecd3ae"),
}
DEER_EYES = {"gold": "#f4b400", "blue": "#2f7bff", "brown": "#6a3f1f"}


def _antler_pro(P, s=1.0, far=False):
    col = _shade(P["antler"], -0.18) if far else P["antler"]
    line = P["line"]
    main = "M0 0 C -6 -60, -36 -110, -28 -175 C -24 -210, -6 -232, 14 -250"
    tines = ["M-14 -70 C -48 -80, -78 -104, -92 -140", "M-26 -128 C -56 -140, -70 -166, -68 -198",
             "M-30 -175 C -48 -200, -50 -226, -40 -250", "M-6 -40 C 20 -60, 40 -64, 58 -60"]
    out = ""
    for d, w in [(main, 20)] + [(t, 14) for t in tines]:
        out += f'<path d="{d}" stroke="{line}" stroke-width="{w + 9}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
    for d, w in [(main, 20)] + [(t, 14) for t in tines]:
        out += f'<path d="{d}" stroke="{col}" stroke-width="{w}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
    if not far:
        out += f'<path d="M-6 -20 C -10 -70, -30 -110, -26 -160" stroke="#ffffff" stroke-width="5" fill="none" opacity="0.45" stroke-linecap="round"/>'
    return f'<g transform="scale({s})">{out}</g>'


def deer(x, y, s=1.0, coat="brown", eye="gold", glow=False, antlers=1.0, face="happy", pose="stand", flip=False,
         shadow=True, look=(0, 0)):
    """Original cute reindeer standing on (x, y), facing right. ~620 px long, ~700 px tall with antlers at s=1.
    face: happy, blink, joy, surprised. pose: stand, walk, swim."""
    P = DEER[coat] if isinstance(coat, str) else coat
    line = P["line"]
    bg_, bdef = radial([(0, P["light"], 1), (0.55, P["coat"], 1), (1, P["dark"], 1)], cx=0.4, cy=0.25, r=0.8)
    hg, hdef = radial([(0, P["light"], 1), (0.6, P["coat"], 1), (1, P["dark"], 1)], cx=0.35, cy=0.3, r=0.8)
    lg, ldef = linear([(0, P["coat"], 1), (1, P["dark"], 1)])
    out = bdef + hdef + ldef
    sx = -s if flip else s
    g = ""
    if shadow and pose != "swim":
        g += ground_shadow(10, 8, 470, 46, 0.32, "#5a6f99")
    legs_far, legs_near = "", ""
    swing = {"stand": (0, 0, 0, 0), "walk": (14, -12, -14, 12), "swim": (0, 0, 0, 0)}[pose]
    for k, (lx, far) in enumerate([(-120, True), (-82, False), (96, True), (132, False)]):
        if pose == "swim":
            break
        rot = swing[k]
        fill = f"url(#{lg})" if not far else _shade(P["dark"], -0.1)
        leg = (f'<g transform="translate({lx} -205) rotate({rot})">'
               f'<path d="M-30 0 C -32 60, -14 100, -15 150 C -15 168, -16 180, -16 186 L 15 186 C 15 176, 14 165, 14 150 C 14 100, 30 60, 28 0 Z" '
               f'fill="{fill}" stroke="{line}" stroke-width="6" stroke-linejoin="round"/>'
               f'<path d="M-15 112 C -6 106, 6 106, 14 112" stroke="{P["mane"]}" stroke-width="9" fill="none" stroke-linecap="round" opacity="0.85"/>'
               f'<path d="M-19 180 L-1 180 L-1 212 C -10 216, -18 214, -24 208 Z M1 180 L19 180 L24 208 C 18 214, 10 216, 1 212 Z" '
               f'fill="#3b2a22" stroke="{line}" stroke-width="5" stroke-linejoin="round"/>'
               f'<path d="M-14 188 L-12 204" stroke="#8a7464" stroke-width="4" stroke-linecap="round"/></g>')
        if far:
            legs_far += leg
        else:
            legs_near += leg
    body_d = "M-190 -250 C -200 -330, -110 -350, 0 -340 C 110 -335, 170 -320, 180 -250 C 190 -180, 120 -150, 0 -150 C -110 -150, -185 -170, -190 -250 Z"
    neck_d = "M70 -318 C 110 -400, 160 -455, 212 -472 L 302 -400 C 268 -362, 236 -292, 205 -222 Z"
    body = (f'<path d="{body_d}" fill="{line}" stroke="{line}" stroke-width="16" stroke-linejoin="round"/>'
            f'<path d="{neck_d}" fill="{line}" stroke="{line}" stroke-width="16" stroke-linejoin="round"/>'
            f'<path d="{body_d}" fill="url(#{bg_})"/><path d="{neck_d}" fill="url(#{bg_})"/>'
            f'<path d="M-130 -170 C -60 -150, 60 -150, 130 -175 C 100 -205, -100 -205, -130 -170 Z" fill="{P["belly"]}" opacity="0.9"/>'
            f'<path d="M-140 -320 C -60 -345, 60 -342, 130 -322" stroke="{P["light"]}" stroke-width="10" fill="none" opacity="0.6" stroke-linecap="round"/>')
    tail = (f'<path d="M-188 -280 C -230 -300, -235 -250, -200 -238 Z" fill="{P["mane"]}" stroke="{line}" stroke-width="6" stroke-linejoin="round"/>')
    neck = ""
    mane = ""
    for mx, my, mr in [(266, -352, 30), (248, -322, 34), (230, -290, 35), (212, -256, 33), (228, -236, 26), (196, -228, 28), (250, -270, 26)]:
        mane += f'<circle cx="{mx}" cy="{my}" r="{mr}" fill="{P["mane"]}"/>'
    mane = (f'<g>{mane.replace("/>", " stroke=" + chr(34) + line + chr(34) + " stroke-width=" + chr(34) + "6" + chr(34) + "/>")}</g>'
            f'<g>{mane}</g>')
    # head
    ex, ey = 252 + look[0], -452 + look[1]
    eye_svg = ""
    ec = DEER_EYES.get(eye, eye)
    if face in ("blink", "joy"):
        if face == "blink":
            eye_svg = f'<path d="M{ex - 24} {ey + 2} Q {ex} {ey + 18} {ex + 24} {ey + 2}" stroke="{line}" stroke-width="7" fill="none" stroke-linecap="round"/>'
        else:
            eye_svg = f'<path d="M{ex - 24} {ey + 6} Q {ex} {ey - 22} {ex + 24} {ey + 6}" stroke="{line}" stroke-width="7" fill="none" stroke-linecap="round"/>'
    else:
        ig, idef = radial([(0, _shade(ec, 0.55), 1), (0.65, ec, 1), (1, _shade(ec, -0.45), 1)], cx=0.5, cy=0.6, r=0.6)
        rr = 30 if face != "surprised" else 33
        gl = ""
        if glow:
            gg, ggdef = radial([(0, ec, 0.55), (0.5, ec, 0.18), (1, ec, 0)])
            gl = ggdef + f'<circle cx="{ex}" cy="{ey}" r="{rr * 2.3}" fill="url(#{gg})"/>'
        eye_svg = (gl + idef + f'<ellipse cx="{ex}" cy="{ey}" rx="{rr * 0.88:.0f}" ry="{rr}" fill="#ffffff" stroke="{line}" stroke-width="5"/>'
                   f'<circle cx="{ex + 3}" cy="{ey + 3}" r="{rr * 0.68:.0f}" fill="url(#{ig})"/>'
                   f'<circle cx="{ex + 4}" cy="{ey + 4}" r="{rr * 0.34:.0f}" fill="#120f1f"/>'
                   f'<circle cx="{ex + 10}" cy="{ey - 6}" r="{rr * 0.2:.0f}" fill="#ffffff"/>'
                   f'<circle cx="{ex - 5}" cy="{ey + 11}" r="{rr * 0.09:.0f}" fill="#ffffff"/>'
                   f'<path d="M{ex - 18} {ey - 28} l -6 -12 M{ex - 4} {ey - 31} l -2 -13 M{ex + 10} {ey - 29} l 3 -12" stroke="{line}" stroke-width="4" stroke-linecap="round"/>')
    mouth = {"happy": f'<path d="M318 -398 Q 335 -380 352 -396" stroke="{line}" stroke-width="6" fill="none" stroke-linecap="round"/>',
             "joy": f'<path d="M312 -400 Q 335 -366 356 -398 Z" fill="#9b3a2a" stroke="{line}" stroke-width="5"/>',
             "surprised": f'<ellipse cx="336" cy="-392" rx="10" ry="13" fill="#9b3a2a" stroke="{line}" stroke-width="5"/>'}
    mouth["blink"] = mouth["happy"]
    ant = ""
    if antlers > 0:
        ant = (f'<g transform="translate(205 -500) rotate(-8)">{_antler_pro(P, antlers, far=True)}</g>'
               f'<g transform="translate(232 -505) rotate(14) scale(-1 1)">{_antler_pro(P, antlers)}</g>')
    head = (ant +
            f'<path d="M190 -500 C 150 -540, 140 -560, 150 -575 C 180 -560, 205 -535, 215 -505 Z" fill="{P["coat"]}" stroke="{line}" stroke-width="6" stroke-linejoin="round"/>'
            f'<path d="M192 -508 C 168 -535, 160 -548, 163 -557 C 182 -545, 198 -528, 205 -510 Z" fill="#f3b9a9"/>'
            f'<path d="M185 -470 C 180 -520, 225 -540, 270 -525 C 320 -510, 365 -470, 372 -420 C 378 -380, 345 -360, 300 -365 C 250 -368, 192 -400, 185 -470 Z" fill="url(#{hg})" stroke="{line}" stroke-width="8"/>'
            f'<path d="M295 -455 C 340 -455, 378 -430, 374 -400 C 370 -372, 340 -362, 305 -368 C 280 -372, 268 -395, 272 -420 C 276 -442, 282 -455, 295 -455 Z" fill="{P["belly"]}"/>'
            f'<ellipse cx="356" cy="-428" rx="20" ry="15" fill="#3b2418"/><ellipse cx="350" cy="-433" rx="7" ry="4" fill="#ffffff" opacity="0.7"/>'
            f'<ellipse cx="300" cy="-405" rx="18" ry="10" fill="#ff8f8f" opacity="0.5"/>'
            f'<path d="M215 -505 C 240 -520, 270 -522, 295 -515" stroke="{P["light"]}" stroke-width="8" fill="none" opacity="0.6" stroke-linecap="round"/>'
            + eye_svg + mouth.get(face, mouth["happy"]))
    g += legs_far + legs_near + tail + body + neck + mane + head
    if pose == "swim":
        g = f'<g transform="translate(0 150)">{tail + body + neck + mane + head}</g>'
    return out + f'<g transform="translate({x} {y}) scale({sx} {s})">{g}</g>'
