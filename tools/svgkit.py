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
