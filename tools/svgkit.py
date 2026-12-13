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


# ================================================================ SNOW & SKY (Dec 2026, snowflake video)
# Reusable pieces: cute_face() for any object, snowflake_pro() (six-fold, many kinds, optional face),
# ice_hexagon() (the baby crystal), cloud_pro(), zoomy_pro() (the channel mascot in pro style),
# mitten_pro(), thermometer_pro(), magnifier_pro(), dust_speck(), pollen_grain(), cozy_house().

def cute_face(x, y, s=1.0, mood="happy", line="#1b3a6b", iris="#2f7bff", blush="#ff8fb0", look=(0, 0),
              eye_gap=46, eye_r=24, mouth_y=40, lashes=True, mouth=True):
    """A cartoon face for any object. (x, y) is the point between the eyes.
    mood: happy, joy, blink, surprised, wink, calm, curious. mouth=False for beaks (eyes and blush only)."""
    lx, ly = look
    out = ""
    for k, ex in enumerate((-eye_gap, eye_gap)):
        closed = mood in ("joy", "blink") or (mood == "wink" and k == 1)
        if closed:
            if mood == "blink":
                out += (f'<path d="M{ex - eye_r} {2} Q {ex} {eye_r * 0.8:.1f} {ex + eye_r} {2}" stroke="{line}" '
                        f'stroke-width="{eye_r * 0.3:.1f}" fill="none" stroke-linecap="round"/>')
                if lashes:
                    out += (f'<path d="M{ex - eye_r * 0.9:.1f} 4 l {-eye_r * 0.4:.1f} {-eye_r * 0.25:.1f} M{ex + eye_r * 0.9:.1f} 4 '
                            f'l {eye_r * 0.4:.1f} {-eye_r * 0.25:.1f}" stroke="{line}" stroke-width="{eye_r * 0.18:.1f}" stroke-linecap="round"/>')
            else:
                out += (f'<path d="M{ex - eye_r} {eye_r * 0.3:.1f} Q {ex} {-eye_r * 0.9:.1f} {ex + eye_r} {eye_r * 0.3:.1f}" '
                        f'stroke="{line}" stroke-width="{eye_r * 0.3:.1f}" fill="none" stroke-linecap="round"/>')
            continue
        rr = eye_r * (1.12 if mood == "surprised" else 1.0)
        ig, idef = radial([(0, _shade(iris, 0.55), 1), (0.7, iris, 1), (1, _shade(iris, -0.45), 1)], cx=0.5, cy=0.62, r=0.6)
        pr = 0.66 if mood != "surprised" else 0.52
        out += (idef + f'<ellipse cx="{ex}" cy="0" rx="{rr * 0.88:.1f}" ry="{rr:.1f}" fill="#ffffff" stroke="{line}" stroke-width="{eye_r * 0.2:.1f}"/>'
                f'<ellipse cx="{ex}" cy="{rr * 0.45:.1f}" rx="{rr * 0.7:.1f}" ry="{rr * 0.38:.1f}" fill="#dfe8ff" opacity="0.6"/>'
                f'<circle cx="{ex + lx:.1f}" cy="{rr * 0.12 + ly:.1f}" r="{rr * pr:.1f}" fill="url(#{ig})"/>'
                f'<circle cx="{ex + lx:.1f}" cy="{rr * 0.12 + ly:.1f}" r="{rr * pr * 0.52:.1f}" fill="#120f1f"/>'
                f'<circle cx="{ex + lx + rr * 0.24:.1f}" cy="{ly - rr * 0.22:.1f}" r="{rr * 0.22:.1f}" fill="#ffffff"/>'
                f'<circle cx="{ex + lx - rr * 0.2:.1f}" cy="{ly + rr * 0.34:.1f}" r="{rr * 0.1:.1f}" fill="#ffffff"/>')
        if lashes:
            sd = -1 if ex < 0 else 1
            out += (f'<path d="M{ex + sd * rr * 0.55:.1f} {-rr * 0.82:.1f} l {sd * rr * 0.3:.1f} {-rr * 0.32:.1f} '
                    f'M{ex + sd * rr * 0.82:.1f} {-rr * 0.5:.1f} l {sd * rr * 0.36:.1f} {-rr * 0.18:.1f}" stroke="{line}" '
                    f'stroke-width="{eye_r * 0.16:.1f}" stroke-linecap="round"/>')
        if mood == "surprised":
            out += f'<path d="M{ex - rr * 0.6:.1f} {-rr * 1.5:.1f} q {rr * 0.6:.1f} {-rr * 0.45:.1f} {rr * 1.2:.1f} 0" stroke="{line}" stroke-width="{eye_r * 0.18:.1f}" fill="none" stroke-linecap="round"/>'
        if mood == "curious" and ex > 0:
            out += f'<path d="M{ex - rr * 0.6:.1f} {-rr * 1.45:.1f} q {rr * 0.6:.1f} {-rr * 0.3:.1f} {rr * 1.1:.1f} {rr * 0.1:.1f}" stroke="{line}" stroke-width="{eye_r * 0.18:.1f}" fill="none" stroke-linecap="round"/>'
    m = mouth_y
    w = eye_gap * 0.55
    mouths = {
        "happy": (f'<path d="M{-w:.1f} {m} Q 0 {m + w * 1.1:.1f} {w:.1f} {m}" stroke="{line}" stroke-width="{eye_r * 0.28:.1f}" fill="#c2335e" stroke-linejoin="round" stroke-linecap="round"/>'
                  f'<path d="M{-w * 0.45:.1f} {m + w * 0.55:.1f} Q 0 {m + w * 0.85:.1f} {w * 0.45:.1f} {m + w * 0.55:.1f}" fill="#ff8fab"/>'),
        "joy": (f'<path d="M{-w * 1.15:.1f} {m - 2} Q 0 {m + w * 1.6:.1f} {w * 1.15:.1f} {m - 2} Z" fill="#c2335e" stroke="{line}" stroke-width="{eye_r * 0.26:.1f}" stroke-linejoin="round"/>'
                f'<path d="M{-w * 0.55:.1f} {m + w * 0.75:.1f} Q 0 {m + w * 1.15:.1f} {w * 0.55:.1f} {m + w * 0.75:.1f}" fill="#ff8fab"/>'),
        "surprised": f'<ellipse cx="0" cy="{m + w * 0.35:.1f}" rx="{w * 0.42:.1f}" ry="{w * 0.55:.1f}" fill="#c2335e" stroke="{line}" stroke-width="{eye_r * 0.24:.1f}"/>',
        "calm": f'<path d="M{-w * 0.7:.1f} {m + 4} Q 0 {m + w * 0.6:.1f} {w * 0.7:.1f} {m + 4}" stroke="{line}" stroke-width="{eye_r * 0.28:.1f}" fill="none" stroke-linecap="round"/>',
        "curious": f'<path d="M{-w * 0.6:.1f} {m + 6} Q 0 {m + w * 0.5:.1f} {w * 0.75:.1f} {m}" stroke="{line}" stroke-width="{eye_r * 0.28:.1f}" fill="none" stroke-linecap="round"/>',
    }
    mouths["blink"] = mouths["wink"] = mouths["happy"]
    if mouth:
        out += mouths.get(mood, mouths["happy"])
    out += (f'<ellipse cx="{-eye_gap * 1.55:.1f}" cy="{m * 0.55:.1f}" rx="{eye_r * 0.75:.1f}" ry="{eye_r * 0.42:.1f}" fill="{blush}" opacity="0.6"/>'
            f'<ellipse cx="{eye_gap * 1.55:.1f}" cy="{m * 0.55:.1f}" rx="{eye_r * 0.75:.1f}" ry="{eye_r * 0.42:.1f}" fill="{blush}" opacity="0.6"/>')
    return f'<g transform="translate({x} {y}) scale({s})">{out}</g>'


ICE = {
    "ice": dict(light="#ffffff", base="#dff5ff", mid="#a9e2ff", dark="#5fb2f2", line="#2b6cc4", ridge="#7cc4f5"),
    "frost": dict(light="#ffffff", base="#eef4ff", mid="#c9d8ff", dark="#8aa4f0", line="#3f56b8", ridge="#a9bdf5"),
    "aqua": dict(light="#ffffff", base="#dcfffb", mid="#9ff0e8", dark="#3fcfc4", line="#137a8a", ridge="#7fe0d8"),
    "lilac": dict(light="#ffffff", base="#f4ecff", mid="#dcc8ff", dark="#a98af0", line="#5a3fb0", ridge="#c6b2f5"),
    "gold": dict(light="#ffffff", base="#fff8df", mid="#ffe9a0", dark="#f2c14e", line="#a36a00", ridge="#f5d57c"),
}


def _hex_pts(r, rot=0.0, cx=0.0, cy=0.0):
    return [(cx + r * math.cos(math.radians(rot + 30 + 60 * k)), cy + r * math.sin(math.radians(rot + 30 + 60 * k))) for k in range(6)]


def _flake_strokes(kind, R, seed, stage=1.0, hub_frac=0.2):
    """Strokes (x1, y1, x2, y2, width) for ONE arm pointing up, plus tip plates [(x, y, r)]."""
    rng = random.Random(seed)
    st, tips = [], []
    w0 = R * (0.085 if kind != "fern" else 0.07)
    hub = R * 0.2
    if kind in ("hexagon", "plate", "needle"):
        return st, tips
    reach = R * stage
    if kind == "simple":
        st.append((0, -hub * 0.8, 0, -reach, w0 * 1.2))
        tips.append((0, -reach, w0 * 1.05))
        return st, tips
    st.append((0, -hub * 0.8, 0, -reach, w0))
    tips.append((0, -reach, w0 * 1.25))
    if kind == "sectored":
        return st, tips
    if kind == "stellar":
        spots = sorted({round(rng.uniform(0.34, 0.42), 3), round(rng.uniform(0.55, 0.62), 3), round(rng.uniform(0.74, 0.8), 3)})
        lens = [rng.uniform(0.3, 0.38), rng.uniform(0.22, 0.28), rng.uniform(0.13, 0.17)]
    else:  # fern: many little branches
        spots = [0.32 + 0.085 * i for i in range(7)]
        lens = [0.27 - 0.03 * i for i in range(7)]
    if hub_frac > 0.3:  # a face needs room: push the branches out past the bigger centre plate
        spots = [hub_frac + 0.1 + (t - 0.3) * (0.9 - hub_frac - 0.1) / 0.5 for t in spots]
        lens = [ln * 0.78 for ln in lens]
    for t, ln in zip(spots, lens):
        if t > stage:
            continue
        y0 = -R * t
        L = R * ln * min(1.0, (stage - t) / 0.25 + 0.2)
        for sd in (-1, 1):
            ex, ey = sd * L * 0.866, y0 - L * 0.5
            st.append((0, y0, ex, ey, w0 * 0.72))
            tips.append((ex, ey, w0 * 0.55))
            if (kind == "fern" and ln > 0.18) or (kind == "stellar" and ln > 0.25):
                for u in ((0.6,) if kind == "fern" else (0.45, 0.72)):
                    bx, by = ex * u, y0 + (ey - y0) * u
                    l2 = L * 0.28
                    # twigs parallel to the spine (pointing outward)
                    st.append((bx, by, bx, by - l2, w0 * 0.42))
    return st, tips


def snowflake_pro(x, y, R=200, kind="stellar", seed=1, palette="ice", rot=0, face=None, look=(0, 0),
                  glow=True, sparkles=True, stage=1.0, opacity=1.0, hub=None):
    """A six-armed snow crystal in storybook style. (x, y) centre, R = arm length in px.
    kind: stellar (branchy star), fern (lots of tiny branches), sectored (wide flat arms), simple (6 plain arms),
    plate (hexagon plate with ridges), hexagon (a plain six-sided crystal), needle (a long thin column).
    face: None or a cute_face mood (happy, joy, blink, surprised, wink, calm, curious).
    stage 0..1 grows the arms (for growth sequences)."""
    P = ICE[palette] if isinstance(palette, str) else palette
    line = P["line"]
    gid, gdef = radial([(0, P["light"], 1), (0.35, P["base"], 1), (0.75, P["mid"], 1), (1, P["dark"], 1)],
                       cx=0, cy=0, r=R * 1.05, units="userSpaceOnUse")
    gid = gid  # gradient in local units
    defs = gdef.replace('cx="0" cy="0"', 'cx="0" cy="0"')
    out = ""
    if kind == "needle":
        L, w = R, R * 0.16
        ng, ndef = linear([(0, P["light"], 1), (0.5, P["mid"], 1), (1, P["dark"], 1)], x1=0, y1=0, x2=1, y2=0)
        body = f'M{-w} {-L + w} L0 {-L} L{w} {-L + w} L{w} {L - w} L0 {L} L{-w} {L - w} Z'
        out = (ndef + f'<path d="{body}" fill="url(#{ng})" stroke="{line}" stroke-width="{max(3, R * 0.03):.1f}" stroke-linejoin="round"/>'
               f'<path d="M0 {-L + w * 1.5} V{L - w * 1.5}" stroke="{P["light"]}" stroke-width="{w * 0.35:.1f}" opacity="0.8" stroke-linecap="round"/>'
               f'<path d="M{w * 0.55:.1f} {-L + w * 2} V{L - w * 2}" stroke="{P["ridge"]}" stroke-width="{w * 0.15:.1f}" opacity="0.8"/>')
        return f'<g transform="translate({x} {y}) rotate({rot})" opacity="{opacity}">{out}</g>'
    hub_r = hub if hub is not None else (R * (0.42 if face else 0.22) if kind not in ("hexagon", "plate") else R)
    if kind == "sectored":
        hub_r = max(hub_r, R * 0.3)
    strokes, tips = _flake_strokes(kind, R, seed, stage, hub_r / R)
    ow = max(3.0, R * 0.022)
    allst, alltips = [], []
    for k in range(6):
        a = math.radians(60 * k)
        ca, sa = math.cos(a), math.sin(a)
        rotp = lambda px, py: (px * ca - py * sa, px * sa + py * ca)
        for (x1, y1, x2, y2, w) in strokes:
            p1, p2 = rotp(x1, y1), rotp(x2, y2)
            allst.append((p1[0], p1[1], p2[0], p2[1], w))
        for (tx, ty, tr) in tips:
            q = rotp(tx, ty)
            alltips.append((q[0], q[1], tr, 60 * k))
    glow_svg = ""
    if glow:
        bid, bdef = blur_filter(R * 0.06)
        g = "".join(f'<path d="M{a:.1f} {b:.1f} L{c:.1f} {d:.1f}" stroke="#ffffff" stroke-width="{w * 2.6:.1f}" stroke-linecap="round"/>'
                    for a, b, c, d, w in allst)
        hx = " ".join(f"{px:.1f},{py:.1f}" for px, py in _hex_pts(hub_r * 1.15))
        glow_svg = bdef + f'<g filter="url(#{bid})" opacity="0.55">{g}<polygon points="{hx}" fill="#ffffff"/></g>'
    o_l = "".join(f'<path d="M{a:.1f} {b:.1f} L{c:.1f} {d:.1f}" stroke-width="{w + 2 * ow:.1f}"/>' for a, b, c, d, w in allst)
    o_f = "".join(f'<path d="M{a:.1f} {b:.1f} L{c:.1f} {d:.1f}" stroke-width="{w:.1f}"/>' for a, b, c, d, w in allst)
    tip_l, tip_f = "", ""
    for tx, ty, tr, ang in alltips:
        hp = " ".join(f"{px:.1f},{py:.1f}" for px, py in _hex_pts(tr, ang, tx, ty))
        tip_l += f'<polygon points="{hp}" stroke-width="{2 * ow:.1f}" stroke-linejoin="round"/>'
        tip_f += f'<polygon points="{hp}"/>'
    sectors = ""
    if kind == "sectored":
        for k in range(6):
            a = math.radians(60 * k - 90)
            pts = []
            for (rr, da) in [(hub_r * 0.9, -26), (R * 0.82, -9), (R * 0.95, 0), (R * 0.82, 9), (hub_r * 0.9, 26)]:
                pts.append((math.cos(a + math.radians(da)) * rr, math.sin(a + math.radians(da)) * rr))
            pp = " ".join(f"{px:.1f},{py:.1f}" for px, py in pts)
            sectors += f'<polygon points="{pp}"/>'
    hex_pts = " ".join(f"{px:.1f},{py:.1f}" for px, py in _hex_pts(hub_r))
    body = (f'<g stroke="{line}" stroke-linecap="round" fill="{line}">{o_l}{tip_l}'
            f'{sectors.replace("<polygon", "<polygon stroke-width=" + chr(34) + f"{2 * ow:.1f}" + chr(34) + " stroke-linejoin=" + chr(34) + "round" + chr(34))}'
            f'<polygon points="{hex_pts}" stroke-width="{2 * ow:.1f}" stroke-linejoin="round"/></g>'
            f'<g stroke="url(#{gid})" stroke-linecap="round" fill="url(#{gid})">{o_f}{tip_f}{sectors}'
            f'<polygon points="{hex_pts}" stroke="none"/></g>')
    # ridges down the middle of each arm and the inner hexagon of the plate
    ridge = "".join(f'<path d="M{a:.1f} {b:.1f} L{c:.1f} {d:.1f}" stroke="{P["ridge"]}" stroke-width="{max(1.5, w * 0.16):.1f}" '
                    f'stroke-linecap="round" opacity="0.75"/>' for a, b, c, d, w in allst if w >= R * 0.06)
    inner = " ".join(f"{px:.1f},{py:.1f}" for px, py in _hex_pts(hub_r * (0.62 if not face else 0.86)))
    ridge += f'<polygon points="{inner}" fill="none" stroke="{P["ridge"]}" stroke-width="{max(2, hub_r * 0.04):.1f}" opacity="0.8"/>'
    if (kind in ("plate", "hexagon", "sectored") or hub_r > R * 0.3) and not face:
        for k in range(6):
            px, py = _hex_pts(hub_r * 0.62)[k]
            qx, qy = _hex_pts(hub_r)[k]
            ridge += f'<path d="M{px:.1f} {py:.1f} L{qx:.1f} {qy:.1f}" stroke="{P["ridge"]}" stroke-width="{max(2, hub_r * 0.03):.1f}" opacity="0.6"/>'
        if kind == "plate":
            inner2 = " ".join(f"{px:.1f},{py:.1f}" for px, py in _hex_pts(hub_r * 0.3))
            ridge += f'<polygon points="{inner2}" fill="none" stroke="{P["ridge"]}" stroke-width="{max(2, hub_r * 0.035):.1f}" opacity="0.8"/>'
    # gloss: a white sheen on the upper-left
    gloss = ""
    for a, b, c, d, w in allst:
        if w >= R * 0.06 and (a + c) / 2 < 0 and (b + d) / 2 < R * 0.2:
            gloss += (f'<path d="M{a + (c - a) * 0.15 - w * 0.18:.1f} {b + (d - b) * 0.15 - w * 0.18:.1f} L{a + (c - a) * 0.7 - w * 0.18:.1f} '
                      f'{b + (d - b) * 0.7 - w * 0.18:.1f}" stroke="#ffffff" stroke-width="{w * 0.22:.1f}" stroke-linecap="round" opacity="0.8"/>')
    gx, gy = (-0.38, -0.45) if not face else (-0.42, -0.66)
    gloss += (f'<ellipse cx="{hub_r * gx:.1f}" cy="{hub_r * gy:.1f}" rx="{hub_r * 0.3:.1f}" ry="{hub_r * 0.12:.1f}" fill="#ffffff" '
              f'opacity="0.75" transform="rotate(-30 {hub_r * gx:.1f} {hub_r * gy:.1f})"/>')
    sp = ""
    if sparkles and kind not in ("hexagon",):
        r_ = random.Random(seed + 7)
        for k in r_.sample(range(6), 3):
            a = math.radians(60 * k - 90)
            rs = hub_r * 0.9 if kind == "plate" else R * stage * 1.04
            sp += sparkle(math.cos(a) * rs, math.sin(a) * rs, R * 0.07, "#ffffff")
    fc = ""
    if face:
        fs = hub_r / 92
        fc = cute_face(0, -hub_r * 0.12, fs, face, line=_shade(line, -0.3), iris=P["dark"], look=look, eye_gap=40, eye_r=22, mouth_y=36)
    return (defs + f'<g transform="translate({x} {y}) rotate({rot})" opacity="{opacity}">{glow_svg}{body}{ridge}{gloss}{sp}{fc}</g>')


def ice_hexagon(x, y, r=120, palette="ice", face=None, look=(0, 0), tilt=0.42, rot=0):
    """The baby snow crystal: a chunky six-sided ice plate seen a little from above, with an optional face."""
    P = ICE[palette] if isinstance(palette, str) else palette
    line = P["line"]
    top = [(px, py * (1 - tilt * 0.6)) for px, py in _hex_pts(r, 0)]
    th = r * 0.22
    gid, gdef = radial([(0, P["light"], 1), (0.5, P["base"], 1), (1, P["mid"], 1)], cx=0.38, cy=0.32, r=0.8)
    sid, sdef = linear([(0, P["mid"], 1), (1, P["dark"], 1)])
    tp = " ".join(f"{px:.1f},{py:.1f}" for px, py in top)
    # side band: the lower three edges extruded down
    side = ""
    for i in (0, 1, 2):
        (ax, ay), (bx, by) = top[i], top[(i + 1) % 6]
        if ay < 0 and by < 0:
            continue
        side += f'<polygon points="{ax:.1f},{ay:.1f} {bx:.1f},{by:.1f} {bx:.1f},{by + th:.1f} {ax:.1f},{ay + th:.1f}" fill="url(#{sid})" stroke="{line}" stroke-width="{r * 0.05:.1f}" stroke-linejoin="round"/>'
    for i in (5,):
        (ax, ay), (bx, by) = top[i], top[(i + 1) % 6]
        side += f'<polygon points="{ax:.1f},{ay:.1f} {bx:.1f},{by:.1f} {bx:.1f},{by + th:.1f} {ax:.1f},{ay + th:.1f}" fill="url(#{sid})" stroke="{line}" stroke-width="{r * 0.05:.1f}" stroke-linejoin="round"/>'
    inner = " ".join(f"{px * 0.62:.1f},{py * 0.62:.1f}" for px, py in top)
    gloss = (f'<path d="M{top[3][0] * 0.8:.1f} {top[3][1] * 0.8 + 6:.1f} L{top[4][0] * 0.8:.1f} {top[4][1] * 0.8 + 6:.1f}" stroke="#ffffff" '
             f'stroke-width="{r * 0.08:.1f}" stroke-linecap="round" opacity="0.85"/>'
             f'<circle cx="{top[4][0] * 0.45:.1f}" cy="{top[4][1] * 0.6:.1f}" r="{r * 0.05:.1f}" fill="#ffffff" opacity="0.9"/>')
    fc = cute_face(0, -r * 0.05, r / 170, face, line=_shade(line, -0.3), iris=P["dark"], look=look, eye_gap=42, eye_r=24, mouth_y=38) if face else ""
    return (gdef + sdef + f'<g transform="translate({x} {y}) rotate({rot})">{side}'
            f'<polygon points="{tp}" fill="url(#{gid})" stroke="{line}" stroke-width="{r * 0.055:.1f}" stroke-linejoin="round"/>'
            f'<polygon points="{inner}" fill="none" stroke="{P["ridge"]}" stroke-width="{r * 0.03:.1f}" opacity="0.8"/>{gloss}{fc}</g>')


CLOUD_TONES = {"day": ("#ffffff", "#d6e6ff", "#8fb0e0"), "snow": ("#f6f8ff", "#b3c0de", "#6f80aa"),
               "night": ("#d4dbf5", "#7a84b8", "#3f4878"), "pink": ("#fff3f8", "#e2b3d8", "#9a6aa0"),
               "storm": ("#e3e8f5", "#8f9bbd", "#4f5a80")}


def cloud_pro(x, y, w=600, seed=1, tone="snow", face=None, shadow=True, opacity=1.0):
    """A soft, puffy storybook cloud, (x, y) = centre of its flat bottom, w = width."""
    top, bottom, line = CLOUD_TONES.get(tone, CLOUD_TONES["snow"])
    r = random.Random(seed)
    h = w * 0.42
    gid, gdef = linear([(0, top, 1), (0.55, _shade(top, -0.03), 1), (1, bottom, 1)], units="userSpaceOnUse",
                       x1=0, y1=-h, x2=0, y2=0)
    puffs = [(0, -h * 0.05, w * 0.5, h * 0.32)]  # base (as an ellipse)
    circles = []
    n = 5
    for i in range(n):
        t = (i + 0.5) / n
        cx = -w * 0.42 + w * 0.84 * t + r.uniform(-w * 0.03, w * 0.03)
        rr = w * (0.13 + 0.12 * math.sin(math.pi * t)) * r.uniform(0.9, 1.1)
        cy = -h * 0.28 - rr * 0.55 * math.sin(math.pi * t)
        circles.append((cx, cy, rr))
    shp = f'<ellipse cx="0" cy="{-h * 0.18:.1f}" rx="{w * 0.5:.1f}" ry="{h * 0.3:.1f}"/>' + "".join(
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{rr:.1f}"/>' for cx, cy, rr in circles)
    sh = ""
    if shadow:
        bid, bdef = blur_filter(w * 0.03)
        sh = bdef + f'<g fill="{line}" opacity="0.28" filter="url(#{bid})" transform="translate(0 {h * 0.1:.1f})">{shp}</g>'
    hl = "".join(f'<circle cx="{cx - rr * 0.3:.1f}" cy="{cy - rr * 0.35:.1f}" r="{rr * 0.45:.1f}" fill="#ffffff" opacity="0.55"/>'
                 for cx, cy, rr in circles[:4])
    cid = _id("cc")
    clip = f'<clipPath id="{cid}">{shp}</clipPath>'
    belly = f'<g clip-path="url(#{cid})"><ellipse cx="0" cy="{h * 0.05:.1f}" rx="{w * 0.55:.1f}" ry="{h * 0.16:.1f}" fill="{bottom}" opacity="0.8"/>{hl}</g>'
    fc = cute_face(0, -h * 0.3, w / 620, face, line=_shade(line, -0.4), iris="#4b6fd8") if face else ""
    return (gdef + clip + f'<g transform="translate({x} {y})" opacity="{opacity}">{sh}'
            f'<g fill="{line}" stroke="{line}" stroke-width="{w * 0.022:.1f}">{shp}</g>'
            f'<g fill="url(#{gid})">{shp}</g>{belly}{fc}</g>')


def zoomy_pro(x, y, s=1.0, rot=-18, face="happy", trail=True, flame=True, look=(0, 0), level_face=False):
    """Zoomy, the channel's rocket mascot, in the storybook style. (x, y) = middle of the body, pointing right.
    level_face=True keeps the face upright when Zoomy is turned a lot (rot=-90 = standing on its fins, nose up)."""
    body_g, body_d = radial([(0, "#ffffff", 1), (0.6, "#f2f5ff", 1), (1, "#c9d3f2", 1)], cx=0.4, cy=0.3, r=0.8)
    nose_g, nose_d = radial([(0, "#ff9fb3", 1), (0.55, "#ff4d6d", 1), (1, "#c81e4a", 1)], cx=0.3, cy=0.3, r=0.85)
    fin_g, fin_d = linear([(0, "#5ff2c8", 1), (1, "#03a67b", 1)])
    fl_g, fl_d = radial([(0, "#fff7b0", 1), (0.5, "#ffc23d", 1), (1, "#ff7a1a", 1)], cx=0.8, cy=0.5, r=0.8)
    ink = "#1b1d3a"
    tr = ""
    if trail:
        bid, bdef = blur_filter(6)
        for c, dy in (("#ffd23f", -40), ("#ff4d8d", 0), ("#38e8ff", 40)):
            d = f"M-40 {dy} C -170 {dy - 10}, -260 {dy + 40}, -420 {dy + 25}"
            tr += (f'<path d="{d}" stroke="{c}" stroke-width="44" fill="none" stroke-linecap="round" opacity="0.35" filter="url(#{bid})"/>'
                   f'<path d="{d}" stroke="{c}" stroke-width="32" fill="none" stroke-linecap="round"/>'
                   f'<path d="{d}" stroke="#ffffff" stroke-width="7" fill="none" stroke-linecap="round" opacity="0.45" transform="translate(0 -7)"/>')
        tr = bdef + tr
    fl = ""
    if flame:
        fl = (f'<path d="M-118 -38 C -190 -30, -215 0, -190 0 C -215 0, -190 30, -118 38 Z" fill="url(#{fl_g})" stroke="#c0560a" stroke-width="7" stroke-linejoin="round"/>'
              f'<path d="M-118 -20 C -160 -15, -170 0, -158 0 C -170 0, -160 15, -118 20 Z" fill="#fff3a6"/>')
    fins = (f'<path d="M-70 -62 L-130 -125 L-150 -118 L-118 -40 Z" fill="url(#{fin_g})" stroke="{ink}" stroke-width="8" stroke-linejoin="round"/>'
            f'<path d="M-70 62 L-130 125 L-150 118 L-118 40 Z" fill="url(#{fin_g})" stroke="{ink}" stroke-width="8" stroke-linejoin="round"/>'
            f'<path d="M-86 -66 L-128 -110" stroke="#c9fff0" stroke-width="5" stroke-linecap="round" opacity="0.8"/>')
    body = (f'<path d="M-130 -70 C -40 -95, 90 -95, 160 -30 C 185 -10, 185 10, 160 30 C 90 95, -40 95, -130 70 Z" fill="url(#{body_g})" stroke="{ink}" stroke-width="9" stroke-linejoin="round"/>'
            f'<path d="M110 -66 C 140 -55, 160 -40, 172 -20 C 182 0, 182 0, 172 20 C 160 40, 140 55, 110 66 C 125 30, 125 -30, 110 -66 Z" fill="url(#{nose_g})" stroke="{ink}" stroke-width="8" stroke-linejoin="round"/>'
            f'<path d="M128 -48 C 148 -36, 160 -22, 166 -8" stroke="#ffd0da" stroke-width="7" fill="none" stroke-linecap="round" opacity="0.9"/>'
            f'<path d="M-112 -52 C -60 -66, 0 -68, 40 -60" stroke="#ffffff" stroke-width="12" fill="none" stroke-linecap="round"/>'
            f'<path d="M-118 56 C -60 72, 20 74, 80 62" stroke="#b7c3ea" stroke-width="8" fill="none" stroke-linecap="round" opacity="0.7"/>')
    fc = cute_face(43, -16, 0.95, face, line=ink, iris="#3a6bff", look=look, eye_gap=26, eye_r=22, mouth_y=36)
    if level_face:
        fc = f'<g transform="rotate({-rot} 30 0)">{fc}</g>'
    return (body_d + nose_d + fin_d + fl_d +
            f'<g transform="translate({x} {y}) rotate({rot}) scale({s})">{tr}{fl}{fins}{body}{fc}</g>')


def mitten_pro(x, y, s=1.0, color="#e63950", cuff="#ffffff", rot=0, flip=False, pattern=True):
    """A knitted mitten, palm facing the viewer, thumb on the left. (x, y) = middle of the palm."""
    line = _shade(color, -0.55)
    mg, mdef = radial([(0, _shade(color, 0.35), 1), (0.6, color, 1), (1, _shade(color, -0.3), 1)], cx=0.4, cy=0.3, r=0.8)
    cg, cdef = linear([(0, cuff, 1), (1, _shade(cuff, -0.15), 1)])
    hand = "M-120 80 C -130 -40, -120 -170, -20 -200 C 70 -225, 135 -150, 130 -40 C 128 20, 125 60, 120 80 Z"
    thumb = "M-112 10 C -175 0, -205 -60, -185 -100 C -165 -135, -120 -110, -100 -60 Z"
    knit = ""
    if pattern:
        for row in range(-170, 80, 34):
            for col in range(-100, 120, 34):
                if (col / 130) ** 2 + ((row + 60) / 150) ** 2 < 1.05:
                    knit += f'<path d="M{col - 9} {row - 6} L{col} {row + 6} L{col + 9} {row - 6}" stroke="{_shade(color, -0.2)}" stroke-width="4" fill="none" stroke-linecap="round" opacity="0.55"/>'
        knit += (f'<path d="M-140 -30 H140" stroke="{cuff}" stroke-width="30"/>'
                 f'<path d="M-140 -30 H140" stroke="{color}" stroke-width="8" stroke-dasharray="12 22"/>'
                 f'<path d="M-140 -52 H140 M-140 -8 H140" stroke="{_shade(cuff, -0.2)}" stroke-width="4" opacity="0.6"/>')
    cid = _id("mt")
    ribs = "".join(f'<path d="M{xx} 82 V178" stroke="{_shade(cuff, -0.25)}" stroke-width="5" opacity="0.7"/>' for xx in range(-110, 125, 22))
    sx = -s if flip else s
    return (mdef + cdef + f'<clipPath id="{cid}"><path d="{hand}"/></clipPath>'
            f'<g transform="translate({x} {y}) rotate({rot}) scale({sx} {s})">'
            f'<path d="{thumb}" fill="url(#{mg})" stroke="{line}" stroke-width="9" stroke-linejoin="round"/>'
            f'<path d="{hand}" fill="url(#{mg})" stroke="{line}" stroke-width="9" stroke-linejoin="round"/>'
            f'<g clip-path="url(#{cid})">{knit}</g>'
            f'<path d="M-60 -170 C -20 -195, 40 -195, 70 -175" stroke="#ffffff" stroke-width="12" fill="none" opacity="0.4" stroke-linecap="round"/>'
            f'<rect x="-132" y="72" width="264" height="112" rx="26" fill="url(#{cg})" stroke="{_shade(cuff, -0.55)}" stroke-width="8"/>{ribs}'
            f'<rect x="-118" y="82" width="236" height="20" rx="10" fill="#ffffff" opacity="0.45"/></g>')


def thermometer_pro(x, y, h=520, level=0.3, color="#2f7bff", ticks=True):
    """A friendly glass thermometer; (x, y) = centre of the bulb, h = tube height, level 0..1."""
    line = "#1b2a5e"
    tg, tdef = linear([(0, "#ffffff", 1), (0.5, "#eef4ff", 1), (1, "#c7d6f5", 1)], x1=0, y1=0, x2=1, y2=0)
    lg, ldef = linear([(0, _shade(color, 0.3), 1), (1, _shade(color, -0.2), 1)], x1=0, y1=0, x2=1, y2=0)
    bg, bdef = radial([(0, _shade(color, 0.6), 1), (0.6, color, 1), (1, _shade(color, -0.35), 1)], cx=0.38, cy=0.35, r=0.75)
    tw = 70
    out = (tdef + ldef + bdef +
           f'<rect x="{-tw / 2}" y="{-h}" width="{tw}" height="{h + 10}" rx="{tw / 2}" fill="url(#{tg})" stroke="{line}" stroke-width="9"/>'
           f'<rect x="{-tw / 2 + 16}" y="{-h * level - 10:.0f}" width="{tw - 32}" height="{h * level + 20:.0f}" rx="{(tw - 32) / 2}" fill="url(#{lg})"/>'
           f'<circle cx="0" cy="40" r="70" fill="url(#{bg})" stroke="{line}" stroke-width="9"/>'
           f'<rect x="{-tw / 2 + 16}" y="-20" width="{tw - 32}" height="40" fill="{color}"/>'
           f'<ellipse cx="-22" cy="16" rx="16" ry="10" fill="#ffffff" opacity="0.75" transform="rotate(-35 -22 16)"/>'
           f'<path d="M{-tw / 2 + 12} {-h + 40} V-40" stroke="#ffffff" stroke-width="9" stroke-linecap="round" opacity="0.8"/>')
    if ticks:
        for k in range(1, 9):
            yy = -h * k / 9
            out += f'<path d="M{tw / 2 + 6} {yy:.0f} h {26 if k % 2 == 0 else 16}" stroke="{line}" stroke-width="6" stroke-linecap="round"/>'
    return f'<g transform="translate({x} {y})">{out}</g>'


def magnifier_pro(x, y, r=300, inside="", handle_angle=45, rim="#2b2f4a", rim_light="#c9d2ff", wood="#8a5a35"):
    """A big magnifying glass; `inside` is SVG drawn in the lens's own coordinates (centre 0,0), clipped to the lens."""
    cid = _id("lens")
    a = math.radians(handle_angle)
    hx1, hy1 = math.cos(a) * r * 1.02, math.sin(a) * r * 1.02
    hx2, hy2 = math.cos(a) * r * 1.75, math.sin(a) * r * 1.75
    return (f'<g transform="translate({x} {y})">'
            f'<path d="M{hx1:.0f} {hy1:.0f} L{hx2:.0f} {hy2:.0f}" stroke="{_shade(wood, -0.4)}" stroke-width="{r * 0.2:.0f}" stroke-linecap="round"/>'
            f'<path d="M{hx1:.0f} {hy1:.0f} L{hx2:.0f} {hy2:.0f}" stroke="{wood}" stroke-width="{r * 0.13:.0f}" stroke-linecap="round"/>'
            f'<path d="M{hx1 * 1.12:.0f} {hy1 * 1.12 - r * 0.02:.0f} L{hx2 * 0.95:.0f} {hy2 * 0.95 - r * 0.02:.0f}" stroke="#ffffff" stroke-width="{r * 0.03:.0f}" stroke-linecap="round" opacity="0.35"/>'
            f'<clipPath id="{cid}"><circle cx="0" cy="0" r="{r}"/></clipPath>'
            f'<g clip-path="url(#{cid})">{inside}</g>'
            f'<circle cx="0" cy="0" r="{r * 1.03:.0f}" fill="none" stroke="{rim}" stroke-width="{r * 0.1:.0f}"/>'
            f'<circle cx="0" cy="0" r="{r * 1.03:.0f}" fill="none" stroke="{rim_light}" stroke-width="{r * 0.045:.0f}"/>'
            f'<path d="M{-r * 0.72:.0f} {-r * 0.3:.0f} A {r * 0.8:.0f} {r * 0.8:.0f} 0 0 1 {-r * 0.25:.0f} {-r * 0.74:.0f}" stroke="#ffffff" '
            f'stroke-width="{r * 0.06:.0f}" fill="none" opacity="0.6" stroke-linecap="round"/></g>')


def dust_speck(x, y, r=60, seed=3, color="#a07850", face=None):
    """A fuzzy speck of dust (a lumpy little grain), optional face."""
    rr = random.Random(seed)
    pts = []
    for k in range(14):
        a = 2 * math.pi * k / 14
        m = rr.uniform(0.78, 1.12)
        pts.append((math.cos(a) * r * m, math.sin(a) * r * m * 0.9))
    d = "M" + " ".join(f"{(px + qx) / 2:.1f} {(py + qy) / 2:.1f} Q {qx:.1f} {qy:.1f}" for (px, py), (qx, qy) in zip(pts, pts[1:] + pts[:1]))
    d = "M" + f"{(pts[-1][0] + pts[0][0]) / 2:.1f} {(pts[-1][1] + pts[0][1]) / 2:.1f}" + "".join(
        f" Q {pts[i][0]:.1f} {pts[i][1]:.1f} {(pts[i][0] + pts[(i + 1) % 14][0]) / 2:.1f} {(pts[i][1] + pts[(i + 1) % 14][1]) / 2:.1f}" for i in range(14)) + " Z"
    g, gdef = radial([(0, _shade(color, 0.45), 1), (0.6, color, 1), (1, _shade(color, -0.35), 1)], cx=0.38, cy=0.32, r=0.8)
    fuzz = "".join(f'<path d="M{math.cos(a) * r * 0.95:.1f} {math.sin(a) * r * 0.85:.1f} l {math.cos(a) * r * 0.18:.1f} {math.sin(a) * r * 0.18:.1f}" '
                   f'stroke="{_shade(color, -0.3)}" stroke-width="{r * 0.05:.1f}" stroke-linecap="round"/>' for a in [k * 0.45 for k in range(14)])
    dots = "".join(f'<circle cx="{rr.uniform(-r * 0.5, r * 0.5):.1f}" cy="{rr.uniform(-r * 0.4, r * 0.5):.1f}" r="{rr.uniform(r * 0.05, r * 0.1):.1f}" fill="{_shade(color, -0.25)}" opacity="0.6"/>' for _ in range(6))
    fc = cute_face(0, -r * 0.05, r / 150, face, line="#3b2414", iris="#6a3f1f", eye_gap=40, eye_r=22, mouth_y=36) if face else ""
    return (gdef + f'<g transform="translate({x} {y})">{fuzz}<path d="{d}" fill="url(#{g})" stroke="{_shade(color, -0.55)}" stroke-width="{r * 0.07:.1f}" stroke-linejoin="round"/>'
            f'{dots}<ellipse cx="{-r * 0.35:.1f}" cy="{-r * 0.4:.1f}" rx="{r * 0.22:.1f}" ry="{r * 0.12:.1f}" fill="#ffffff" opacity="0.5" transform="rotate(-30 {-r * 0.35:.1f} {-r * 0.4:.1f})"/>{fc}</g>')


def pollen_grain(x, y, r=40, color="#ffcf3f"):
    """A round pollen grain with little spikes."""
    g, gdef = radial([(0, _shade(color, 0.55), 1), (0.6, color, 1), (1, _shade(color, -0.3), 1)], cx=0.38, cy=0.32, r=0.8)
    line = _shade(color, -0.55)
    spikes = "".join(f'<path d="M{math.cos(a) * r:.1f} {math.sin(a) * r:.1f} L{math.cos(a) * r * 1.28:.1f} {math.sin(a) * r * 1.28:.1f}" stroke="{line}" stroke-width="{r * 0.12:.1f}" stroke-linecap="round"/>'
                     for a in [k * math.pi / 8 for k in range(16)])
    pits = "".join(f'<circle cx="{math.cos(a) * r * 0.5:.1f}" cy="{math.sin(a) * r * 0.5:.1f}" r="{r * 0.1:.1f}" fill="{_shade(color, -0.2)}"/>' for a in [k * 1.26 for k in range(5)])
    return (gdef + f'<g transform="translate({x} {y})">{spikes}<circle r="{r}" fill="url(#{g})" stroke="{line}" stroke-width="{r * 0.09:.1f}"/>{pits}'
            f'<ellipse cx="{-r * 0.35:.1f}" cy="{-r * 0.4:.1f}" rx="{r * 0.25:.1f}" ry="{r * 0.13:.1f}" fill="#ffffff" opacity="0.65" transform="rotate(-30 {-r * 0.35:.1f} {-r * 0.4:.1f})"/></g>')


def cozy_house(x, y, s=1.0, wall="#e8774a", roof="#5a3a8c", night=True):
    """A small snowy cottage with glowing windows. (x, y) = bottom centre."""
    line = "#2c1f3f"
    wg, wdef = linear([(0, _shade(wall, 0.15), 1), (1, _shade(wall, -0.2), 1)])
    rg, rdef = linear([(0, _shade(roof, 0.2), 1), (1, _shade(roof, -0.25), 1)])
    glow = ""
    if night:
        gid, gdef = radial([(0, "#ffe9a8", 0.7), (1, "#ffe9a8", 0)])
        glow = gdef + "".join(f'<circle cx="{cx}" cy="-150" r="110" fill="url(#{gid})"/>' for cx in (-95, 95))
    win = ""
    for cx in (-95, 95):
        win += (f'<rect x="{cx - 45}" y="-195" width="90" height="90" rx="10" fill="#ffd66b" stroke="{line}" stroke-width="8"/>'
                f'<path d="M{cx} -195 V-105 M{cx - 45} -150 H{cx + 45}" stroke="{line}" stroke-width="7"/>'
                f'<path d="M{cx - 50} -108 q 50 -14 100 0 v 10 h -100 Z" fill="#ffffff" stroke="{line}" stroke-width="5"/>')
    return (wdef + rdef + f'<g transform="translate({x} {y}) scale({s})">{glow}'
            f'<rect x="170" y="-430" width="60" height="140" fill="#8a4b3a" stroke="{line}" stroke-width="8"/>'
            f'<path d="M160 -440 q 40 -26 80 0 v 18 h -80 Z" fill="#ffffff" stroke="{line}" stroke-width="6"/>'
            f'<rect x="-230" y="-280" width="460" height="285" fill="url(#{wg})" stroke="{line}" stroke-width="9"/>'
            f'<path d="M-280 -270 L0 -470 L280 -270 Z" fill="url(#{rg})" stroke="{line}" stroke-width="9" stroke-linejoin="round"/>'
            f'<path d="M-300 -262 C -200 -300, -120 -380, 0 -490 C 120 -380, 200 -300, 300 -262 C 280 -240, 240 -250, 200 -258 '
            f'C 120 -300, 60 -380, 0 -430 C -60 -380, -120 -300, -200 -258 C -240 -250, -280 -240, -300 -262 Z" fill="#ffffff" stroke="{line}" stroke-width="7" stroke-linejoin="round"/>'
            f'<rect x="-40" y="-150" width="80" height="155" rx="36" fill="#6b3f2a" stroke="{line}" stroke-width="8"/>'
            f'<circle cx="22" cy="-70" r="7" fill="#ffd23f"/>{win}</g>')


def water_molecule(x, y, s=1.0, rot=0, o_color="#ff5a6e", h_color="#ffffff", face=None):
    """A water molecule: one big oxygen ball and two small hydrogen balls at a wide angle (about 104 degrees)."""
    og, odef = radial([(0, _shade(o_color, 0.55), 1), (0.6, o_color, 1), (1, _shade(o_color, -0.35), 1)], cx=0.38, cy=0.32, r=0.8)
    hg, hdef = radial([(0, "#ffffff", 1), (0.7, h_color, 1), (1, "#c9d6ee", 1)], cx=0.38, cy=0.32, r=0.8)
    line = _shade(o_color, -0.6)
    out = ""
    for a in (-52, 52):
        hx, hy = math.sin(math.radians(a)) * 72, math.cos(math.radians(a)) * 72
        out += (f'<path d="M0 0 L{hx:.1f} {hy:.1f}" stroke="{line}" stroke-width="16" stroke-linecap="round"/>'
                f'<circle cx="{hx:.1f}" cy="{hy:.1f}" r="30" fill="url(#{hg})" stroke="{line}" stroke-width="6"/>'
                f'<ellipse cx="{hx - 9:.1f}" cy="{hy - 10:.1f}" rx="9" ry="5" fill="#ffffff" opacity="0.9"/>')
    out += (f'<circle r="50" fill="url(#{og})" stroke="{line}" stroke-width="7"/>'
            f'<ellipse cx="-17" cy="-20" rx="15" ry="8" fill="#ffffff" opacity="0.75" transform="rotate(-30 -17 -20)"/>')
    if face:
        out += cute_face(0, -4, 0.42, face, line=line, iris="#2f7bff", eye_gap=36, eye_r=22, mouth_y=34)
    return odef + hdef + f'<g transform="translate({x} {y}) rotate({rot}) scale({s})">{out}</g>'


def ice_cube(x, y, s=1.0, tint="#bfeaff", line="#4f8fd6"):
    """A clear, glassy ice cube seen from a little above. (x, y) = centre of the bottom edge."""
    fg, fdef = linear([(0, "#ffffff", 0.55), (1, tint, 0.35)])
    tg, tdef = linear([(0, "#ffffff", 0.7), (1, tint, 0.45)])
    sg, sdef = linear([(0, tint, 0.5), (1, _shade(tint, -0.25), 0.45)], x1=0, y1=0, x2=1, y2=0)
    front = "M-150 0 L-150 -230 L80 -230 L80 0 Z"
    top = "M-150 -230 L-70 -300 L160 -300 L80 -230 Z"
    side = "M80 0 L80 -230 L160 -300 L160 -70 Z"
    return (fdef + tdef + sdef + f'<g transform="translate({x} {y}) scale({s})" stroke-linejoin="round">'
            f'<path d="{side}" fill="url(#{sg})" stroke="{line}" stroke-width="8"/>'
            f'<path d="{front}" fill="url(#{fg})" stroke="{line}" stroke-width="8"/>'
            f'<path d="{top}" fill="url(#{tg})" stroke="{line}" stroke-width="8"/>'
            f'<path d="M-125 -40 L-125 -200 L-90 -215" stroke="#ffffff" stroke-width="10" fill="none" stroke-linecap="round" opacity="0.9"/>'
            f'<path d="M-60 -265 L90 -265" stroke="#ffffff" stroke-width="7" stroke-linecap="round" opacity="0.8"/>'
            f'<path d="M100 -60 L100 -200" stroke="#ffffff" stroke-width="6" stroke-linecap="round" opacity="0.6"/>'
            f'<circle cx="-20" cy="-120" r="10" fill="#ffffff" opacity="0.6"/><circle cx="20" cy="-80" r="6" fill="#ffffff" opacity="0.5"/></g>')


# ================================================================ WINTER ANIMALS (Dec 2026, guess-the-animal video)
# Reusable pieces: arctic_fox_pro() (winter/summer coat, sit or snow-dive), snowy_owl_pro() (male/female, folded or
# open wings), emperor_penguin_pro() (optional egg on the feet), polar_bear_pro(), wood_frog_pro() (also a frozen
# palette), snow_globe_pro(), leaf_pro(), earth_poles(), sea_ice(). Every animal takes palette/coat
# "silhouette" for guessing games: one flat colour, no face, no details.

SIL = "#26305e"


def _sil(P):
    """A palette where every colour is the silhouette colour."""
    return {k: SIL for k in P}


def bez_pts(p0, p1, p2, p3, n=24):
    """n+1 points along a cubic Bezier."""
    out = []
    for i in range(n + 1):
        t = i / n
        a, b, c, d = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t ** 2, t ** 3
        out.append((a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]))
    return out


def ribbon(center, widths):
    """Closed outline around a centre line: widths[i] is the full width at center[i]."""
    left, right = [], []
    n = len(center)
    for i, (cx, cy) in enumerate(center):
        ax, ay = center[max(0, i - 1)]
        bx, by = center[min(n - 1, i + 1)]
        dx, dy = bx - ax, by - ay
        L = math.hypot(dx, dy) or 1
        nx, ny = -dy / L, dx / L
        w = widths[i] / 2
        left.append((cx + nx * w, cy + ny * w))
        right.append((cx - nx * w, cy - ny * w))
    return left + right[::-1]


def fluffy(pts, bump=0.35, every=1):
    """A furry, scalloped outline through a polygon: each edge bulges outward. Returns a path 'd'."""
    pts = pts[::every]
    n = len(pts)
    area = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n))
    sgn = 1 if area > 0 else -1
    d = f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"
    for i in range(n):
        (ax, ay), (bx, by) = pts[i], pts[(i + 1) % n]
        dx, dy = bx - ax, by - ay
        L = math.hypot(dx, dy)
        nx, ny = dy / (L or 1) * sgn, -dx / (L or 1) * sgn
        cx, cy = (ax + bx) / 2 + nx * L * bump, (ay + by) / 2 + ny * L * bump
        d += f" Q{cx:.1f} {cy:.1f} {bx:.1f} {by:.1f}"
    return d + " Z"


def smooth_d(pts, closed=True):
    """A smooth (Catmull-Rom) path through points."""
    n = len(pts)
    P = pts + pts[:3] if closed else [pts[0]] + pts + [pts[-1]]
    d = f"M{P[0 if closed else 1][0]:.1f} {P[0 if closed else 1][1]:.1f}"
    rng = range(n) if closed else range(1, n)
    for i in rng:
        p0, p1, p2, p3 = (P[i - 1] if (closed and i > 0) else P[i - 1] if not closed else pts[-1]), P[i], P[i + 1], P[i + 2]
        if not closed:
            p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f" C{c1[0]:.1f} {c1[1]:.1f} {c2[0]:.1f} {c2[1]:.1f} {p2[0]:.1f} {p2[1]:.1f}"
    return d + (" Z" if closed else "")


FOX = {
    "winter": dict(light="#ffffff", base="#f3f6ff", dark="#bfcbea", line="#5b6a99", belly="#ffffff", ear="#ffc6d4",
                   nose="#2a2233", iris="#c07a2c", tip="#ffffff", fur="#cdd8f2"),
    "summer": dict(light="#e2bf8e", base="#a87b4f", dark="#6d4a2c", line="#3d2716", belly="#f1e1c6", ear="#f0b7a8",
                   nose="#24180f", iris="#c98a2c", tip="#7a5636", fur="#86603d"),
}


def arctic_fox_pro(x, y, s=1.0, coat="winter", face="happy", pose="sit", flip=False, look=(0, 0), shadow=True):
    """An original cute Arctic fox. (x, y) = ground under its middle; faces right. ~560 px tall sitting at s=1.
    coat: winter (white), summer (brown), silhouette. pose: sit (fluffy tail wrapped round the paws), dive (a nose-first
    snow dive in mid-air, head down to the right). face: any cute_face mood."""
    sil = coat == "silhouette"
    P = _sil(FOX["winter"]) if sil else FOX[coat]
    line = P["line"]
    bg_, bdef = radial([(0, P["light"], 1), (0.55, P["base"], 1), (1, P["dark"], 1)], cx=0.35, cy=0.3, r=0.85)
    tg, tdef = radial([(0, P["light"], 1), (0.6, P["base"], 1), (1, P["dark"], 1)], cx=0.5, cy=0.3, r=0.8)
    out = bdef + tdef
    fill = P["base"] if sil else f"url(#{bg_})"
    tfill = P["base"] if sil else f"url(#{tg})"
    sw = 8
    st = f'stroke="{line}" stroke-width="{sw}" stroke-linejoin="round"'

    def head(hx, hy, rot=0):
        ears = ""
        for sx in (-1, 1):
            ears += (f'<path d="M{sx * 34} -112 C {sx * 50} -160, {sx * 70} -186, {sx * 92} -190 C {sx * 112} -176, {sx * 116} -128, {sx * 104} -70 Z" '
                     f'fill="{fill}" {st}/>')
            if not sil:
                ears += f'<path d="M{sx * 52} -112 C {sx * 62} -144, {sx * 76} -162, {sx * 88} -165 C {sx * 100} -150, {sx * 100} -118, {sx * 94} -92 Z" fill="{P["ear"]}"/>'
        ruff = [(-104, -40), (-150, 8), (-118, 18), (-148, 52), (-104, 56), (-112, 84), (-62, 86), (0, 104), (62, 86), (112, 84),
                (104, 56), (148, 52), (118, 18), (150, 8), (104, -40)]
        hd = (f"M-104 -40 C -108 -104, -56 -132, 0 -132 C 56 -132, 108 -104, 104 -40 " +
              " ".join(f"L{px} {py}" for px, py in ruff[::-1][1:]) + " Z")
        h = f'<path d="{hd}" fill="{fill}" {st}/>'
        if sil:
            return f'<g transform="translate({hx} {hy}) rotate({rot})">{ears}{h}</g>'
        muzzle = (f'<path d="M-74 4 C -46 -12, -22 0, 0 16 C 22 0, 46 -12, 74 4 C 70 56, 32 96, 0 100 C -32 96, -70 56, -74 4 Z" fill="{P["belly"]}"/>'
                  f'<path d="M-18 46 C -18 34, 18 34, 18 46 C 18 58, 6 64, 0 64 C -6 64, -18 58, -18 46 Z" fill="{P["nose"]}"/>'
                  f'<ellipse cx="-5" cy="42" rx="7" ry="4" fill="#ffffff" opacity="0.75"/>')
        shine = f'<path d="M-64 -104 C -36 -122, 18 -124, 46 -112" stroke="#ffffff" stroke-width="10" fill="none" opacity="0.55" stroke-linecap="round"/>'
        tufts = f'<path d="M-20 -128 l 8 -22 l 8 18 l 10 -16 l 4 20" fill="{P["base"]}" stroke="{line}" stroke-width="6" stroke-linejoin="round"/>'
        fc = cute_face(0, -30, 1.0, face, line=line, iris=P["iris"], look=look, eye_gap=50, eye_r=25, mouth_y=108,
                       blush="#ff9fb8")
        return f'<g transform="translate({hx} {hy}) rotate({rot})">{ears}{h}{tufts}{muzzle}{shine}{fc}</g>'

    def tail(c, widths, tip_from):
        pts = ribbon(c, widths)
        d = fluffy(pts, 0.28, 2)
        t = f'<path d="{d}" fill="{tfill}" {st}/>'
        if not sil:
            tp = ribbon(c[tip_from:], widths[tip_from:])
            t += f'<path d="{fluffy(tp, 0.28, 2)}" fill="{P["tip"]}" opacity="0.95"/>'
            hl = c[2:tip_from]
            t += f'<path d="{smooth_d([(px, py - 18) for px, py in hl[::3]], closed=False)}" stroke="#ffffff" stroke-width="10" fill="none" opacity="0.45" stroke-linecap="round"/>'
        return t

    g = ""
    if pose == "sit":
        if shadow:
            g += ground_shadow(20, 6, 560, 46, 0.3, "#55658f")
        c = bez_pts((-96, -136), (-300, -180), (-370, 44), (-170, 44), 12)[:-1] + bez_pts((-170, 44), (0, 44), (150, 40), (252, -24), 14)
        widths = [70 + 80 * math.sin(math.pi * min(1, i / (len(c) * 0.8))) ** 0.6 for i in range(len(c))]
        widths[-1] *= 0.55
        widths[-2] *= 0.85
        tail_svg = tail(c, widths, len(c) - 7)
        body = [(-150, -24), (-182, -120), (-160, -230), (-90, -310), (10, -330), (110, -312), (150, -240), (156, -150),
                (140, -70), (90, -20), (0, -6), (-90, -6)]
        g += f'<path d="{smooth_d(body)}" fill="{fill}" {st}/>'
        if not sil:
            chest = [(20, -310), (90, -300), (128, -230), (124, -150), (92, -150), (60, -220)]
            g += (f'<path d="{fluffy(chest, 0.25)}" fill="{P["belly"]}" opacity="0.95"/>'
                  f'<path d="M-140 -150 C -126 -240, -60 -296, 10 -306" stroke="#ffffff" stroke-width="12" fill="none" opacity="0.5" stroke-linecap="round"/>'
                  f'<path d="M-70 -200 l -14 -16 M-104 -150 l -16 -12 M-50 -120 l -12 -18" stroke="{P["fur"]}" stroke-width="6" stroke-linecap="round"/>')
        for lx in (46, 112):
            g += (f'<path d="M{lx - 24} -210 C {lx - 26} -140, {lx - 30} -70, {lx - 32} -30 C {lx - 36} -2, {lx + 36} 4, {lx + 34} -22 '
                  f'C {lx + 30} -70, {lx + 28} -140, {lx + 26} -210 Z" fill="{fill}" {st}/>')
            if not sil:
                g += f'<path d="M{lx - 14} -6 l 2 -14 M{lx + 2} -4 l 0 -16 M{lx + 18} -6 l -2 -14" stroke="{P["fur"]}" stroke-width="5" stroke-linecap="round"/>'
        cid = _id("fx")  # the tail grows out of the body: hide its first stub inside the body
        g += (f'<clipPath id="{cid}"><path clip-rule="evenodd" d="M-2000 -2000 H2000 V2000 H-2000 Z M-140 -136 a 50 46 0 1 0 100 0 '
              f'a 50 46 0 1 0 -100 0 Z"/></clipPath><g clip-path="url(#{cid})">{tail_svg}</g>')
        g += head(56, -410)
    else:  # dive
        c = bez_pts((-200, -330), (-290, -370), (-340, -470), (-300, -590), 16)
        widths = [130 + 40 * math.sin(math.pi * i / 16) for i in range(17)]
        widths[-1] *= 0.5
        widths[-2] *= 0.8
        g += tail(c, widths, 11)
        for a, b in [(-236, -336), (-196, -300)]:
            g += (f'<path d="M{a} {b} C {a - 60} {b - 20}, {a - 100} {b - 60}, {a - 112} {b - 104} C {a - 98} {b - 122}, {a - 68} {b - 114}, {a - 62} {b - 92} '
                  f'C {a - 40} {b - 62}, {a - 10} {b - 44}, {a + 30} {b - 34} Z" fill="{fill}" {st}/>')
        body = [(-266, -330), (-236, -420), (-130, -446), (-6, -400), (110, -316), (186, -214), (172, -132), (100, -118),
                (20, -168), (-100, -228), (-226, -256)]
        g += f'<path d="{smooth_d(body)}" fill="{fill}" {st}/>'
        if not sil:
            g += (f'<path d="M-210 -390 C -150 -418, -70 -408, -10 -366" stroke="#ffffff" stroke-width="12" fill="none" opacity="0.5" stroke-linecap="round"/>'
                  f'<path d="M-110 -258 C -30 -232, 50 -190, 110 -150" stroke="{P["belly"]}" stroke-width="24" fill="none" opacity="0.85" stroke-linecap="round"/>')
        for dx in (0, 44):
            g += (f'<path d="M{118 + dx} -232 C {160 + dx} -170, {196 + dx} -100, {222 + dx} -40 C {236 + dx} -8, {196 + dx} 4, {180 + dx} -20 '
                  f'C {150 + dx} -70, {112 + dx} -132, {66 + dx} -180 Z" fill="{fill}" {st}/>')
        g += head(214, -214, rot=36)
    sx = -s if flip else s
    return out + f'<g transform="translate({x} {y}) scale({sx} {s})">{g}</g>'


OWL = {
    "male": dict(light="#ffffff", base="#f7f9ff", dark="#cdd6ee", line="#56628f", disc="#ffffff", beak="#3a3d52",
                 iris="#ffc21a", spot="#7a7f98", n_spots=7, claw="#2b2d3a"),
    "female": dict(light="#ffffff", base="#f4f5fb", dark="#c3cbe2", line="#4f5986", disc="#ffffff", beak="#3a3d52",
                   iris="#ffc21a", spot="#4a4f68", n_spots=34, claw="#2b2d3a"),
}


def snowy_owl_pro(x, y, s=1.0, plumage="male", face="happy", wings="folded", look=(0, 0), shadow=True):
    """An original cute snowy owl, front view. (x, y) = ground under its feathery feet; ~480 px tall at s=1.
    plumage: male (almost all white), female (dark speckles), silhouette. wings: folded or open (flying, ~900 px wide)."""
    sil = plumage == "silhouette"
    P = _sil(OWL["male"]) if sil else OWL[plumage]
    if sil:
        P["n_spots"] = 0
    line = P["line"]
    bg_, bdef = radial([(0, P["light"], 1), (0.6, P["base"], 1), (1, P["dark"], 1)], cx=0.42, cy=0.32, r=0.8)
    wg, wdef = linear([(0, P["base"], 1), (1, P["dark"], 1)])
    fill = P["base"] if sil else f"url(#{bg_})"
    wfill = P["base"] if sil else f"url(#{wg})"
    st = f'stroke="{line}" stroke-width="8" stroke-linejoin="round"'
    r = random.Random(7 if plumage == "female" else 3)
    g = ""
    if shadow and wings == "folded":
        g += ground_shadow(0, 4, 300, 36, 0.3, "#55658f")
    if wings == "open":
        for sx in (-1, 1):
            pts = [(sx * 120, -330), (sx * 260, -420), (sx * 420, -440), (sx * 520, -400), (sx * 500, -350), (sx * 470, -330),
                   (sx * 480, -290), (sx * 440, -270), (sx * 440, -230), (sx * 390, -220), (sx * 380, -180), (sx * 320, -190),
                   (sx * 290, -160), (sx * 230, -190), (sx * 150, -200)]
            g += f'<path d="{fluffy(pts, 0.22)}" fill="{wfill}" {st}/>'
            if not sil:
                for k in range(4):
                    fx = sx * (300 + k * 50)
                    g += f'<path d="M{sx * 200} {-330 + k * 8} Q {fx} {-330 + k * 22} {fx + sx * 60} {-270 + k * 20}" stroke="{P["dark"]}" stroke-width="6" fill="none" stroke-linecap="round" opacity="0.8"/>'
                for _ in range(P["n_spots"] // 3):
                    px, py = sx * r.uniform(200, 440), r.uniform(-380, -260)
                    g += f'<path d="M{px - 12:.0f} {py:.0f} q 12 -10 24 0" stroke="{P["spot"]}" stroke-width="6" fill="none" stroke-linecap="round"/>'
    body = [(0, -464), (80, -458), (138, -428), (158, -372), (160, -310), (182, -230), (184, -150), (150, -76), (80, -36),
            (0, -28), (-80, -36), (-150, -76), (-184, -150), (-182, -230), (-160, -310), (-158, -372), (-138, -428), (-80, -458)]
    g += f'<path d="{smooth_d(body)}" fill="{fill}" {st}/>'
    if not sil:
        g += (f'<path d="M-120 -400 C -80 -446, 0 -458, 50 -446" stroke="#ffffff" stroke-width="14" fill="none" opacity="0.7" stroke-linecap="round"/>'
              f'<path d="{fluffy([(-128, -300), (-60, -262), (0, -250), (60, -262), (128, -300), (100, -210), (0, -180), (-100, -210)], 0.2)}" fill="{P["disc"]}" opacity="0.6"/>')
    if wings == "folded":
        for sx in (-1, 1):
            wp = [(sx * 150, -320), (sx * 196, -250), (sx * 204, -160), (sx * 176, -84), (sx * 134, -58), (sx * 142, -140),
                  (sx * 140, -230)]
            g += f'<path d="{smooth_d(wp)}" fill="{wfill}" {st}/>'
            if not sil:
                g += (f'<path d="M{sx * 150} -250 Q {sx * 170} -200 {sx * 160} -150 M{sx * 140} -200 Q {sx * 160} -150 {sx * 145} -100" '
                      f'stroke="{P["dark"]}" stroke-width="6" fill="none" stroke-linecap="round"/>')
    if not sil:
        rows = [(-215, 3), (-175, 4), (-135, 5), (-95, 4)] if P["n_spots"] > 10 else [(-180, 2), (-120, 3)]
        for k, (py, n) in enumerate(rows):
            for j in range(n):
                px = (j - (n - 1) / 2) * 58 + (14 if k % 2 else -14) + r.uniform(-6, 6)
                g += f'<path d="M{px - 13:.0f} {py + 4:.0f} q 13 -12 26 0" stroke="{P["spot"]}" stroke-width="7" fill="none" stroke-linecap="round" opacity="0.85"/>'
        if P["n_spots"] > 10:
            for px in (-70, -24, 24, 70):
                g += f'<circle cx="{px}" cy="{-430 + abs(px) * 0.25:.0f}" r="6" fill="{P["spot"]}" opacity="0.75"/>'
    # feathery feet like slippers
    for sx in (-1, 1):
        fx = sx * 52
        if wings == "open":
            continue
        fp = [(fx - 52, -20), (fx - 40, -60), (fx, -72), (fx + 40, -60), (fx + 52, -20), (fx + 30, 6), (fx, 10), (fx - 30, 6)]
        g += f'<path d="{fluffy(fp, 0.3)}" fill="{fill}" {st}/>'
        if not sil:
            for tx in (-26, 0, 26):
                g += f'<path d="M{fx + tx - 6} 6 Q {fx + tx} 22 {fx + tx + 7} 10" stroke="{P["claw"]}" stroke-width="7" fill="none" stroke-linecap="round"/>'
    if sil:  # a mystery owl: just two glowing eyes in the dark shape
        for ex in (-60, 60):
            g += (f'<circle cx="{ex}" cy="-350" r="30" fill="#ffd23f"/><circle cx="{ex + 3}" cy="-346" r="14" fill="#120f1f"/>'
                  f'<circle cx="{ex + 9}" cy="-356" r="5" fill="#ffffff"/>')
    if not sil:
        g += cute_face(0, -350, 1.0, face, line=P["line"], iris=P["iris"], look=look, eye_gap=60, eye_r=36, lashes=True, mouth=False,
                       blush="#ffb3c6")
        g += (f'<path d="M-18 -318 C -8 -326, 8 -326, 18 -318 C 14 -296, 6 -282, 0 -276 C -6 -282, -14 -296, -18 -318 Z" fill="{P["beak"]}" stroke="{P["beak"]}" stroke-width="3" stroke-linejoin="round"/>'
              f'<path d="M-8 -316 q 6 -3 10 2" stroke="#ffffff" stroke-width="3" fill="none" opacity="0.6" stroke-linecap="round"/>'
              f'<path d="{fluffy([(-60, -306), (-30, -296), (-20, -280), (-40, -270), (-66, -284)], 0.3)}" fill="{P["disc"]}"/>'
              f'<path d="{fluffy([(60, -306), (30, -296), (20, -280), (40, -270), (66, -284)], 0.3)}" fill="{P["disc"]}"/>')
    return bdef + wdef + f'<g transform="translate({x} {y}) scale({s})">{g}</g>'


PENGUIN = dict(back="#262a40", back_light="#4a5170", line="#121426", belly="#ffffff", belly_shade="#d9e0f0", gold="#ffc93d",
               orange="#ff9f1c", beak="#1d1f30", stripe="#ff8a3d", feet="#3b3f55", iris="#4a2c1a")


def emperor_penguin_pro(x, y, s=1.0, palette="emperor", face="happy", egg=False, flip=False, look=(0, 0), shadow=True, lean=0):
    """An original cute emperor penguin, three-quarter view facing right. (x, y) = ground under its feet; ~600 px tall
    at s=1. palette: emperor or silhouette. egg=True: an egg resting on its feet under a warm fold of belly skin."""
    sil = palette == "silhouette"
    P = _sil(PENGUIN) if sil else PENGUIN
    line = P["line"]
    bk, bkdef = radial([(0, P["back_light"], 1), (0.6, P["back"], 1), (1, P["line"], 1)], cx=0.3, cy=0.25, r=0.9)
    bl, bldef = linear([(0, P["gold"], 1), (0.22, "#fff4cf", 1), (0.5, P["belly"], 1), (1, P["belly_shade"], 1)])
    eg, egdef = radial([(0, "#ffffff", 1), (0.6, "#f4efe2", 1), (1, "#d6ccb4", 1)], cx=0.38, cy=0.3, r=0.8)
    bfill = P["back"] if sil else f"url(#{bk})"
    st = f'stroke="{line}" stroke-width="8" stroke-linejoin="round"'
    g = ""
    if shadow:
        g += ground_shadow(10, 4, 330, 36, 0.32, "#4a5a8a")
    # feet
    for fx in (-30, 52):
        g += f'<path d="M{fx - 40} 0 C {fx - 40} -24, {fx + 40} -24, {fx + 46} 0 Z" fill="{P["feet"]}" stroke="{line}" stroke-width="6" stroke-linejoin="round"/>'
    # far flipper
    g += f'<path d="M-118 -360 C -170 -300, -196 -210, -186 -150 C -160 -196, -138 -260, -110 -320 Z" fill="{bfill}" {st}/>'
    body = [(-10, -566), (60, -556), (110, -506), (122, -430), (136, -320), (146, -200), (126, -90), (70, -20), (0, -6),
            (-70, -14), (-130, -60), (-150, -150), (-146, -280), (-120, -420), (-80, -520)]
    g += f'<path d="{smooth_d(body)}" fill="{bfill}" {st}/>'
    if not sil:
        belly = [(36, -452), (92, -420), (122, -320), (130, -200), (112, -96), (60, -34), (0, -24), (-60, -40), (-96, -110),
                 (-104, -220), (-80, -340), (-30, -420)]
        g += f'<path d="{smooth_d(belly)}" fill="url(#{bl})"/>'
        g += (f'<path d="M14 -470 C 50 -484, 84 -466, 90 -440 C 80 -420, 50 -410, 24 -424 Z" fill="{P["gold"]}"/>'
              f'<path d="M22 -462 C 46 -472, 70 -462, 76 -446" stroke="#fff1b8" stroke-width="6" fill="none" stroke-linecap="round"/>'
              f'<path d="M-60 -520 C -30 -552, 20 -560, 56 -548" stroke="#7b84aa" stroke-width="12" fill="none" opacity="0.6" stroke-linecap="round"/>')
        g += cute_face(-6, -512, 0.95, face, line="#0c0d18", iris=P["iris"], look=look, eye_gap=30, eye_r=24, lashes=True, mouth=False,
                       blush="#ff8fb0")
    # beak (kept in the silhouette so it still reads as a bird)
    g += (f'<path d="M58 -502 C 100 -508, 140 -490, 166 -460 C 132 -460, 94 -468, 58 -476 Z" fill="{P["beak"]}" stroke="{line}" stroke-width="5" stroke-linejoin="round"/>')
    if not sil:
        g += f'<path d="M70 -480 C 98 -474, 126 -468, 154 -462" stroke="{P["stripe"]}" stroke-width="9" stroke-linecap="round"/>'
    if egg:
        g += egdef + f'<ellipse cx="34" cy="-62" rx="54" ry="62" fill="{"url(#" + eg + ")" if not sil else P["back"]}" stroke="{line if sil else "#9c8f72"}" stroke-width="6"/>'
        if not sil:
            fg, fdef = linear([(0, P["belly"], 1), (1, P["belly_shade"], 1)])
            g += (fdef + f'<path d="M-78 -150 C -70 -110, -40 -88, -16 -84 C 0 -96, 14 -82, 30 -88 C 46 -96, 60 -82, 76 -90 C 92 -98, 104 -90, 118 -104 '
                  f'C 120 -130, 116 -150, 110 -170 Z" fill="url(#{fg})"/>'
                  f'<path d="M-78 -150 C -70 -110, -40 -88, -16 -84 C 0 -96, 14 -82, 30 -88 C 46 -96, 60 -82, 76 -90 C 92 -98, 104 -90, 118 -104" '
                  f'stroke="#9aa6c4" stroke-width="6" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
                  f'<ellipse cx="12" cy="-50" rx="11" ry="16" fill="#ffffff" opacity="0.75"/>')
            for tx in (-6, 16, 60, 82):
                g += f'<path d="M{tx - 8} -4 Q {tx} 6 {tx + 8} -4" stroke="{P["feet"]}" stroke-width="12" fill="none" stroke-linecap="round"/>'

    # near flipper
    g += f'<path d="M92 -392 C 150 -340, 176 -250, 162 -170 C 134 -214, 110 -290, 84 -350 Z" fill="{bfill}" {st}/>'
    if not sil:
        g += f'<path d="M104 -360 C 132 -320, 148 -270, 150 -220" stroke="#7b84aa" stroke-width="7" fill="none" opacity="0.6" stroke-linecap="round"/>'
    sx = -s if flip else s
    return bkdef + bldef + f'<g transform="translate({x} {y}) rotate({lean}) scale({sx} {s})">{g}</g>'


BEAR = dict(light="#ffffff", base="#f7f3e8", dark="#c9cbe0", line="#5c6488", snout="#fffbf2", nose="#1d1b26", iris="#3a2a20",
            pad="#2a2733", inner_ear="#e9c9cf")


def polar_bear_pro(x, y, s=1.0, palette="bear", face="happy", flip=False, look=(0, 0), shadow=True, walk=0):
    """An original cute polar bear standing on four paws, body facing right, head turned to the viewer.
    (x, y) = ground under its middle; ~720 px long, ~470 px tall at s=1. palette: bear or silhouette.
    walk: -1..1 swings the legs a little."""
    sil = palette == "silhouette"
    P = _sil(BEAR) if sil else BEAR
    line = P["line"]
    bg_, bdef = radial([(0, P["light"], 1), (0.55, P["base"], 1), (1, P["dark"], 1)], cx=0.4, cy=0.2, r=0.9)
    hg, hdef = radial([(0, P["light"], 1), (0.6, P["base"], 1), (1, P["dark"], 1)], cx=0.4, cy=0.3, r=0.8)
    lg, ldef = linear([(0, P["base"], 1), (1, P["dark"], 1)])
    fill = P["base"] if sil else f"url(#{bg_})"
    hfill = P["base"] if sil else f"url(#{hg})"
    st = f'stroke="{line}" stroke-width="8" stroke-linejoin="round"'
    g = ""
    if shadow:
        g += ground_shadow(10, 6, 700, 50, 0.3, "#4a5a8a")

    def hind(dx, f, rot):
        return (f'<g transform="translate({dx} 0) rotate({rot} -150 -200) scale(1.08 0.74)"><path d="M-250 -290 C -200 -330, -110 -310, -100 -240 C -96 -180, -100 -90, -98 -30 '
                f'C -96 -8, -84 0, -60 4 C -50 20, -190 22, -200 4 C -206 -60, -214 -150, -250 -290 Z" fill="{f}" {st}/>'
                + ("" if sil else f'<path d="M-170 6 l 0 -14 M-140 8 l 0 -15 M-110 8 l 0 -15 M-82 6 l 0 -14" stroke="{P["dark"]}" stroke-width="5" stroke-linecap="round"/>')
                + '</g>')

    def front(dx, f, rot):
        return (f'<g transform="translate({dx} 0) rotate({rot} 200 -200) scale(1.08 0.74)"><path d="M140 -320 C 190 -340, 250 -320, 252 -250 C 254 -170, 250 -90, 254 -30 '
                f'C 256 -8, 270 0, 292 4 C 302 20, 160 22, 156 4 C 152 -70, 140 -160, 140 -320 Z" fill="{f}" {st}/>'
                + ("" if sil else f'<path d="M180 8 l 0 -15 M210 8 l 0 -15 M240 8 l 0 -15 M268 6 l 0 -14" stroke="{P["dark"]}" stroke-width="5" stroke-linecap="round"/>')
                + '</g>')

    sw_ = 5 * walk
    far_f = _shade(P["dark"], -0.06) if not sil else P["base"]
    near_f = P["base"] if sil else f"url(#{lg})"
    g += hind(70, far_f, sw_) + front(-60, far_f, -sw_)
    body = [(-310, -250), (-302, -336), (-244, -398), (-140, -410), (-20, -392), (90, -412), (176, -402), (244, -352), (272, -290),
            (252, -222), (180, -190), (60, -172), (-80, -170), (-220, -182), (-292, -212)]
    g += f'<g transform="translate(0 -40) scale(1 0.9)"><path d="{smooth_d([(px, py + 70) for px, py in body])}" fill="{fill}" {st}/>'
    g += f'<path d="M-304 -236 C -336 -248, -340 -210, -312 -200 Z" fill="{fill}" stroke="{line}" stroke-width="6"/>'
    if not sil:
        g += (f'<path d="M-270 -270 C -210 -322, -100 -326, -20 -310 C 40 -324, 100 -334, 160 -326" stroke="#ffffff" stroke-width="16" fill="none" opacity="0.7" stroke-linecap="round"/>'
              f'<path d="M-200 -120 C -120 -108, 40 -106, 160 -126" stroke="{P["dark"]}" stroke-width="10" fill="none" opacity="0.45" stroke-linecap="round"/>'
              f'<path d="M-130 -240 l -16 -10 M-60 -266 l -16 -8 M30 -240 l -14 -12" stroke="{P["dark"]}" stroke-width="6" stroke-linecap="round" opacity="0.8"/>')
    g += '</g>'
    g += hind(0, near_f, -sw_) + front(0, near_f, sw_)
    # neck and head (turned to the viewer)
    g += f'<path d="M160 -350 C 230 -376, 300 -350, 340 -300 L 334 -212 C 290 -176, 216 -178, 182 -212 Z" fill="{fill}" {st}/>'
    hx, hy = 352, -268
    head = ""
    for ex in (-62, 62):
        head += f'<circle cx="{ex}" cy="-78" r="34" fill="{hfill}" {st}/>'
        if not sil:
            head += f'<circle cx="{ex}" cy="-74" r="18" fill="{P["inner_ear"]}"/>'
    hd = [(0, -104), (70, -92), (108, -40), (110, 24), (80, 70), (0, 88), (-80, 70), (-110, 24), (-108, -40), (-70, -92)]
    head += f'<path d="{smooth_d(hd)}" fill="{hfill}" {st}/>'
    if not sil:
        head += (f'<path d="M-62 -76 C -30 -96, 30 -98, 60 -82" stroke="#ffffff" stroke-width="10" fill="none" opacity="0.6" stroke-linecap="round"/>'
                 f'<ellipse cx="0" cy="40" rx="58" ry="42" fill="{P["snout"]}" stroke="{P["dark"]}" stroke-width="4"/>'
                 f'<path d="M-20 22 C -20 8, 20 8, 20 22 C 20 36, 6 42, 0 42 C -6 42, -20 36, -20 22 Z" fill="{P["nose"]}"/>'
                 f'<ellipse cx="-6" cy="17" rx="7" ry="4" fill="#ffffff" opacity="0.75"/>')
        head += cute_face(0, -14, 0.95, face, line="#2a2440", iris=P["iris"], look=look, eye_gap=40, eye_r=21, mouth_y=72,
                          blush="#ffb0c4")
    head = f'<g transform="scale(1.22)">{head}</g>'
    g += f'<g transform="translate({hx} {hy})">{head}</g>'
    sx = -s if flip else s
    return bdef + hdef + ldef + f'<g transform="translate({x} {y}) scale({sx} {s})">{g}</g>'


FROG = {
    "wood": dict(light="#f2cf9c", base="#c98f5a", dark="#8c5a31", line="#4a2a14", belly="#f8ead2", mask="#3d2414",
                 ridge="#e8bb84", iris="#b8742a", toe="#b97a48"),
    "frozen": dict(light="#ffffff", base="#bfe3ff", dark="#7fb0e8", line="#2b5c9e", belly="#eef8ff", mask="#9bbbe6",
                   ridge="#e3f4ff", iris="#4a7fd0", toe="#a8d2f5"),
}


def wood_frog_pro(x, y, s=1.0, palette="wood", face="happy", pose="sit", flip=False, look=(0, 0), shadow=True):
    """An original cute wood frog (brown, with its dark eye mask), three-quarter view facing right.
    (x, y) = ground under its middle; ~420 px long, ~330 px tall sitting at s=1.
    palette: wood, frozen (icy blue with frost, for winter), silhouette. pose: sit or hop (legs stretched back)."""
    sil = palette == "silhouette"
    P = _sil(FROG["wood"]) if sil else FROG[palette]
    line = P["line"]
    bg_, bdef = radial([(0, P["light"], 1), (0.55, P["base"], 1), (1, P["dark"], 1)], cx=0.4, cy=0.25, r=0.85)
    fill = P["base"] if sil else f"url(#{bg_})"
    st = f'stroke="{line}" stroke-width="8" stroke-linejoin="round"'
    g = ""
    if shadow and pose == "sit":
        g += ground_shadow(0, 4, 440, 40, 0.3, "#4a3a2a")
    if pose == "sit":
        # far front leg, far hind foot
        g += f'<path d="M150 -110 C 170 -70, 176 -30, 186 -6 L 214 -4 C 200 -40, 190 -90, 176 -120 Z" fill="{P["dark"] if not sil else SIL}" {st}/>'
        g += f'<path d="M-170 -10 C -120 -24, -60 -20, -30 -6 L -40 4 L -170 6 Z" fill="{P["dark"] if not sil else SIL}" {st}/>'
        body = [(-170, -60), (-150, -150), (-70, -220), (40, -250), (140, -250), (210, -210), (228, -150), (210, -100), (150, -60),
                (60, -30), (-60, -20), (-150, -24)]
    else:
        g += (f'<path d="M-140 -150 C -230 -170, -330 -160, -420 -120 C -430 -100, -410 -90, -390 -100 C -310 -130, -230 -130, -150 -110 Z" '
              f'fill="{P["dark"] if not sil else SIL}" {st}/>')
        body = [(-170, -110), (-130, -190), (-40, -240), (60, -256), (160, -246), (226, -200), (236, -140), (200, -96), (120, -70),
                (20, -64), (-90, -70), (-160, -84)]
    g += f'<path d="{smooth_d(body)}" fill="{fill}" {st}/>'
    if not sil:
        g += (f'<path d="M-60 -180 C 0 -226, 80 -236, 150 -232" stroke="{P["ridge"]}" stroke-width="10" fill="none" stroke-linecap="round"/>'
              f'<path d="M-120 -120 C -80 -160, -30 -186, 30 -200" stroke="#ffffff" stroke-width="12" fill="none" opacity="0.4" stroke-linecap="round"/>')
        g += (f'<path d="M60 -60 C 120 -66, 180 -90, 214 -130 C 222 -100, 200 -70, 150 -52 C 110 -38, 70 -38, 60 -60 Z" fill="{P["belly"]}"/>')
        for sx_, sy_ in [(-90, -130), (-40, -170), (-110, -80), (20, -150)]:
            g += f'<ellipse cx="{sx_}" cy="{sy_}" rx="12" ry="8" fill="{P["dark"]}" opacity="0.55"/>'
    if pose == "sit":
        # near hind leg: big folded thigh and a webbed foot
        g += f'<path d="M-180 -40 C -200 -110, -120 -150, -40 -120 C 20 -96, 30 -40, -10 -20 C -60 4, -160 10, -180 -40 Z" fill="{fill}" {st}/>'
        foot = "M-40 -6 C 0 -16, 40 -14, 70 -8 L 96 -14 L 90 2 L 100 12 L 70 10 L 60 18 L 30 8 C 0 10, -30 8, -50 4 Z"
        g += f'<path d="{foot}" fill="{fill}" {st}/>'
        # near front leg
        g += (f'<path d="M110 -100 C 126 -70, 130 -36, 136 -10 C 120 -4, 110 4, 104 12 L 148 12 L 160 4 L 176 10 C 172 -4, 160 -6, 156 -12 '
              f'C 150 -46, 146 -80, 140 -110 Z" fill="{fill}" {st}/>')
        if not sil:
            g += f'<path d="M-150 -60 C -120 -100, -70 -116, -30 -104" stroke="#ffffff" stroke-width="9" fill="none" opacity="0.4" stroke-linecap="round"/>'
            for bx in (-120, -70, -20):
                g += f'<path d="M{bx} -110 l 10 26" stroke="{P["dark"]}" stroke-width="8" stroke-linecap="round" opacity="0.5"/>'
    else:
        g += (f'<path d="M-140 -120 C -220 -110, -330 -80, -420 -40 C -432 -20, -412 -10, -392 -20 C -300 -60, -220 -76, -140 -84 Z" '
              f'fill="{fill}" {st}/>'
              f'<path d="M176 -112 C 230 -124, 282 -136, 322 -156 L 340 -168 L 338 -146 L 354 -136 L 324 -130 C 280 -112, 230 -98, 168 -90 Z" fill="{fill}" {st}/>')
    # head: eyes on top, mask through the eyes
    hx, hy = 150, -236
    for ex in (-52, 52):
        g += f'<circle cx="{hx + ex}" cy="{hy}" r="44" fill="{fill}" {st}/>'
    if not sil:
        # the wood frog's dark mask across its eyes, drawn like a little superhero mask with ties at the back
        m = (f"M-112 -4 C -104 -42, -62 -50, -26 -32 C -10 -24, 10 -24, 26 -32 C 62 -50, 104 -42, 114 -8 C 106 28, 64 42, 30 28 "
             f"C 14 22, -14 22, -30 28 C -64 42, -106 30, -112 -4 Z")
        ties = "M-106 2 C -140 -16, -168 -30, -190 -18 C -170 -4, -156 14, -108 16 Z M-104 14 C -134 26, -156 44, -176 52 C -150 54, -130 44, -100 26 Z"
        g += (f'<g transform="translate({hx} {hy})"><path d="{ties}" fill="{P["mask"]}" stroke="{line}" stroke-width="4" stroke-linejoin="round"/>'
              f'<path d="{m}" fill="{P["mask"]}" stroke="{line}" stroke-width="4" stroke-linejoin="round"/>'
              f'<path d="M-90 -30 C -70 -42, -50 -42, -36 -34" stroke="#ffffff" stroke-width="6" fill="none" opacity="0.35" stroke-linecap="round"/></g>')
        g += cute_face(hx, hy - 2, 1.0, face, line=line, iris=P["iris"], look=look, eye_gap=52, eye_r=30, mouth_y=82, lashes=True,
                       blush="#ff9fb0")
        if palette == "frozen":
            for fx_, fy_, fr in [(-120, -190, 20), (40, -270, 16), (230, -120, 18), (-60, -40, 14), (120, -300, 12)]:
                g += sparkle(fx_, fy_, fr, "#ffffff")
            g += (f'<path d="M-130 -150 l 16 -10 l 6 14 l 14 -12 M60 -250 l 14 -8 l 6 12 l 12 -10" stroke="#ffffff" stroke-width="6" fill="none" '
                  f'stroke-linecap="round" stroke-linejoin="round" opacity="0.9"/>')
    sx = -s if flip else s
    if pose == "hop":
        g = f'<g transform="rotate(-14 0 -150)">{g}</g>'
    return bdef + f'<g transform="translate({x} {y}) scale({sx} {s})">{g}</g>'


def snow_globe_pro(x, y, r=200, inside="", base="#d94a5a", seed=1, snow=True):
    """A glass snow globe on a little stand. `inside` is SVG in the globe's own coordinates (centre 0,0), clipped to
    the glass. (x, y) = centre of the glass ball."""
    cid = _id("gb")
    rr = random.Random(seed)
    gl, gldef = radial([(0, "#ffffff", 0.0), (0.75, "#dff2ff", 0.08), (0.95, "#bfe4ff", 0.45), (1, "#9fd0ff", 0.7)])
    sg, sdef = linear([(0, "#ffffff", 1), (1, "#d3e1f7", 1)])
    bg_, bdef = linear([(0, _shade(base, 0.25), 1), (0.5, base, 1), (1, _shade(base, -0.35), 1)], x1=0, y1=0, x2=1, y2=0)
    mound = f'<path d="M{-r} {r * 0.55:.0f} C {-r * 0.5:.0f} {r * 0.38:.0f}, {r * 0.4:.0f} {r * 0.42:.0f}, {r} {r * 0.5:.0f} V{r} H{-r} Z" fill="url(#{sg})"/>'
    flakes = ""
    if snow:
        for _ in range(int(r / 9)):
            fx, fy = rr.uniform(-r * 0.85, r * 0.85), rr.uniform(-r * 0.85, r * 0.45)
            if fx * fx + fy * fy < (r * 0.9) ** 2:
                flakes += f'<circle cx="{fx:.0f}" cy="{fy:.0f}" r="{rr.uniform(r * 0.012, r * 0.03):.1f}" fill="#ffffff" opacity="0.9"/>'
    stand = (f'<path d="M{-r * 0.78:.0f} {r * 0.72:.0f} L{r * 0.78:.0f} {r * 0.72:.0f} L{r * 0.95:.0f} {r * 1.22:.0f} L{-r * 0.95:.0f} {r * 1.22:.0f} Z" '
             f'fill="url(#{bg_})" stroke="{_shade(base, -0.55)}" stroke-width="{r * 0.035:.1f}" stroke-linejoin="round"/>'
             f'<rect x="{-r * 0.86:.0f}" y="{r * 0.88:.0f}" width="{r * 1.72:.0f}" height="{r * 0.12:.0f}" rx="{r * 0.05:.0f}" fill="#ffd23f" stroke="#a86a00" stroke-width="{r * 0.02:.1f}"/>'
             f'<path d="M{-r * 0.7:.0f} {r * 0.78:.0f} L{r * 0.2:.0f} {r * 0.78:.0f}" stroke="#ffffff" stroke-width="{r * 0.03:.1f}" opacity="0.4" stroke-linecap="round"/>')
    return (gldef + sdef + bdef + f'<g transform="translate({x} {y})">'
            f'<ellipse cx="0" cy="{r * 1.24:.0f}" rx="{r * 1.05:.0f}" ry="{r * 0.1:.0f}" fill="#000000" opacity="0.2"/>{stand}'
            f'<clipPath id="{cid}"><circle cx="0" cy="0" r="{r}"/></clipPath>'
            f'<circle cx="0" cy="0" r="{r}" fill="#cfe9ff" opacity="0.35"/>'
            f'<g clip-path="url(#{cid})">{inside}{mound}{flakes}</g>'
            f'<circle cx="0" cy="0" r="{r}" fill="url(#{gl})" stroke="#8fc4f0" stroke-width="{r * 0.03:.1f}"/>'
            f'<path d="M{-r * 0.72:.0f} {-r * 0.32:.0f} A {r * 0.8:.0f} {r * 0.8:.0f} 0 0 1 {-r * 0.22:.0f} {-r * 0.76:.0f}" stroke="#ffffff" stroke-width="{r * 0.07:.0f}" fill="none" opacity="0.75" stroke-linecap="round"/>'
            f'<circle cx="{r * 0.55:.0f}" cy="{-r * 0.55:.0f}" r="{r * 0.06:.0f}" fill="#ffffff" opacity="0.8"/></g>')


def leaf_pro(x, y, s=1.0, color="#e0782c", rot=0):
    """An autumn leaf lying flat (forest floor, fall scenes). (x, y) = middle; ~120 px long at s=1."""
    gid, gdef = linear([(0, _shade(color, 0.3), 1), (1, _shade(color, -0.2), 1)])
    line = _shade(color, -0.5)
    return (gdef + f'<g transform="translate({x} {y}) rotate({rot}) scale({s})">'
            f'<path d="M-62 0 C -40 -34, 20 -38, 60 0 C 20 38, -40 34, -62 0 Z" fill="url(#{gid})" stroke="{line}" stroke-width="5" stroke-linejoin="round"/>'
            f'<path d="M-74 4 L 56 0 M-20 0 L 0 -20 M10 0 L 28 -18 M-20 0 L 0 20 M10 0 L 28 18" stroke="{line}" stroke-width="4" fill="none" stroke-linecap="round" opacity="0.7"/></g>')


def earth_poles(x, y, r=330, seed=4):
    """A friendly cartoon Earth with an ice cap at the top (Arctic) and at the bottom (Antarctica)."""
    cid = _id("ea")
    rr = random.Random(seed)
    og, odef = radial([(0, "#6fd0ff", 1), (0.7, "#2a8fe0", 1), (1, "#1559a8", 1)], cx=0.4, cy=0.35, r=0.75)
    lg, ldef = radial([(0, "#9be27a", 1), (1, "#3fa35a", 1)], cx=0.4, cy=0.3, r=0.8)
    land = ""
    for cx_, cy_, w_ in [(-0.45, -0.25, 0.42), (0.35, -0.1, 0.5), (-0.1, 0.35, 0.38), (0.55, 0.45, 0.25), (-0.6, 0.3, 0.2)]:
        pts = []
        for k in range(9):
            a = k / 9 * math.tau
            rad = w_ * r * rr.uniform(0.55, 1.0)
            pts.append((cx_ * r + math.cos(a) * rad, cy_ * r + math.sin(a) * rad * 0.75))
        land += f'<path d="{smooth_d(pts)}" fill="url(#{lg})" stroke="#2c7a43" stroke-width="{r * 0.015:.1f}"/>'
    caps = (f'<path d="M{-r} {-r * 0.78:.0f} C {-r * 0.5:.0f} {-r * 0.6:.0f}, {r * 0.5:.0f} {-r * 0.66:.0f}, {r} {-r * 0.74:.0f} V{-r} H{-r} Z" fill="#ffffff" stroke="#bcd6f2" stroke-width="{r * 0.02:.1f}"/>'
            f'<path d="M{-r} {r * 0.76:.0f} C {-r * 0.4:.0f} {r * 0.62:.0f}, {r * 0.4:.0f} {r * 0.66:.0f}, {r} {r * 0.78:.0f} V{r} H{-r} Z" fill="#ffffff" stroke="#bcd6f2" stroke-width="{r * 0.02:.1f}"/>')
    return (odef + ldef + f'<g transform="translate({x} {y})"><circle cx="0" cy="{r * 0.06:.0f}" r="{r * 1.02:.0f}" fill="#000000" opacity="0.18"/>'
            f'<clipPath id="{cid}"><circle cx="0" cy="0" r="{r}"/></clipPath>'
            f'<g clip-path="url(#{cid})"><circle cx="0" cy="0" r="{r}" fill="url(#{og})"/>{land}{caps}</g>'
            f'<circle cx="0" cy="0" r="{r}" fill="none" stroke="#0f3f7a" stroke-width="{r * 0.03:.1f}"/>'
            f'<path d="M{-r * 0.7:.0f} {-r * 0.35:.0f} A {r * 0.8:.0f} {r * 0.8:.0f} 0 0 1 {-r * 0.3:.0f} {-r * 0.72:.0f}" stroke="#ffffff" stroke-width="{r * 0.05:.0f}" fill="none" opacity="0.5" stroke-linecap="round"/></g>')


def sea_ice(y=760, seed=5, water_top="#2f7fd6", water_bottom="#0d3a7a"):
    """Arctic or Antarctic sea: dark water from y down, with flat white ice floes floating on it."""
    rr = random.Random(seed)
    wg, wdef = linear([(0, water_top, 1), (1, water_bottom, 1)], units="userSpaceOnUse", x1=0, y1=y, x2=0, y2=H)
    ig, idef = linear([(0, "#ffffff", 1), (1, "#dcecff", 1)])
    out = wdef + idef + f'<rect x="0" y="{y}" width="{W}" height="{H - y}" fill="url(#{wg})"/>'
    out += "".join(f'<path d="M{rr.uniform(0, W):.0f} {y + rr.uniform(20, 300):.0f} q 40 -8 80 0" stroke="#ffffff" stroke-width="5" fill="none" opacity="0.35" stroke-linecap="round"/>' for _ in range(16))
    for k in range(7):
        cx, cy, w_ = rr.uniform(0, W), y + 30 + k * 40 + rr.uniform(-10, 10), rr.uniform(140, 320)
        pts = [(cx + math.cos(a) * w_ * rr.uniform(0.7, 1.0), cy + math.sin(a) * w_ * 0.18 * rr.uniform(0.7, 1.0)) for a in [i / 7 * math.tau for i in range(7)]]
        d = "M" + " L".join(f"{px:.0f} {py:.0f}" for px, py in pts) + " Z"
        out += (f'<path d="{d}" fill="#7fb6e8" transform="translate(0 14)"/>'
                f'<path d="{d}" fill="url(#{ig})" stroke="#9cc4ec" stroke-width="4" stroke-linejoin="round"/>')
    return out


# ================================================================ MOON & SPACE (Dec 2026, what-if-you-went-to-the-Moon video)
# space_sky, moon_ground, crater_pro, moon_globe, earth_pro (with phases), astronaut_pro (a kid in a spacesuit:
# stand / wave / jump / walk / shout, several skin and hair colours), boot_print, capsule_pro, car_pro, scale_pro,
# sound_waves, radio_waves, calendar_pro, kettle_pro, launch_tower, lander_base.

def space_sky(kind="black", seed=1, n_stars=70, y_max=1080):
    """Space or the Moon's sky. kind: black (the Moon's pitch-black sky), deep (dark navy space), dusk (Earth at launch),
    mars (a dusty butterscotch daytime sky; use n_stars=0)."""
    stops = {"black": [(0, "#04050d", 1), (0.7, "#0b0d1f", 1), (1, "#161a33", 1)],
             "deep": [(0, "#070a24", 1), (0.6, "#141a4a", 1), (1, "#2a2470", 1)],
             "dusk": [(0, "#0d1440", 1), (0.45, "#3a2f8a", 1), (0.8, "#d06fa0", 1), (1, "#ffb08a", 1)],
             "mars": [(0, "#d98a5e", 1), (0.55, "#efb98a", 1), (1, "#f7d6b0", 1)]}[kind]
    gid, gdef = linear(stops)
    out = gdef + f'<rect width="{W}" height="{H}" fill="url(#{gid})"/>'
    if n_stars:
        out += glow_stars(n_stars, seed, y_max)
    return out


def crater_pro(x, y, w=200, tone="gray", depth=1.0):
    """A bowl-shaped crater seen from a low angle: lit rim at the back, shadow inside at the front."""
    base = {"gray": "#b8bcc8", "warm": "#c9c0b0", "dark": "#7d8296", "mars": "#c9744a"}[tone]
    h = w * 0.3
    ig, idef = linear([(0, _shade(base, -0.45), 1), (0.6, _shade(base, -0.2), 1), (1, _shade(base, 0.05), 1)])
    return (idef + f'<g transform="translate({x} {y})">'
            f'<ellipse cx="0" cy="{h * 0.08:.1f}" rx="{w * 0.56:.1f}" ry="{h * 0.62:.1f}" fill="{_shade(base, 0.25)}"/>'
            f'<ellipse cx="0" cy="0" rx="{w * 0.5:.1f}" ry="{h * 0.5:.1f}" fill="url(#{ig})"/>'
            f'<path d="M{-w * 0.5:.1f} 0 A {w * 0.5:.1f} {h * 0.5:.1f} 0 0 0 {w * 0.5:.1f} 0" fill="none" stroke="{_shade(base, 0.45)}" '
            f'stroke-width="{w * 0.035 * depth:.1f}" stroke-linecap="round"/>'
            f'<path d="M{-w * 0.44:.1f} {-h * 0.12:.1f} A {w * 0.46:.1f} {h * 0.4:.1f} 0 0 1 {w * 0.44:.1f} {-h * 0.12:.1f}" fill="none" '
            f'stroke="{_shade(base, -0.5)}" stroke-width="{w * 0.025:.1f}" opacity="0.55"/></g>')


def moon_ground(y=760, seed=1, tone="gray", craters=6, far=True, curve=30, light="left"):
    """The Moon's surface from y down to the bottom: soft blurred far ridges, a gently curved horizon, craters,
    pebbles and powdery dust speckles."""
    r = random.Random(seed)
    base = {"gray": ("#d9dce6", "#a6abbb", "#7d8296"), "warm": ("#e3ddd0", "#b3aa98", "#867e70"),
            "night": ("#6f7690", "#4a5069", "#2f3449"),
            "mars": ("#f2a77a", "#d0703f", "#93401f")}[tone]
    out = ""
    if far:
        bid, bdef = blur_filter(4)
        d = f"M-40 {y + 10}"
        xx = -40
        while xx < W + 80:
            nx = xx + r.uniform(160, 320)
            d += f" Q {(xx + nx) / 2:.0f} {y - r.uniform(30, 110):.0f} {nx:.0f} {y + r.uniform(-5, 15):.0f}"
            xx = nx
        d += f" L{W + 80} {y + 60} L-40 {y + 60} Z"
        out += bdef + f'<path d="{d}" fill="{_shade(base[2], 0.1)}" opacity="0.9" filter="url(#{bid})"/>'
    gid, gdef = linear([(0, base[0], 1), (0.35, base[1], 1), (1, base[2], 1)], units="userSpaceOnUse", x1=0, y1=y - curve, x2=0, y2=H)
    out += gdef + (f'<path d="M-40 {y + curve} Q {W / 2} {y - curve} {W + 40} {y + curve} L{W + 40} {H + 20} L-40 {H + 20} Z" '
                   f'fill="url(#{gid})"/>'
                   f'<path d="M-40 {y + curve} Q {W / 2} {y - curve} {W + 40} {y + curve}" stroke="#ffffff" stroke-width="6" fill="none" opacity="0.5"/>')
    spots = []
    for _ in range(craters):
        for _try in range(20):
            cx_, cy_ = r.uniform(80, W - 80), r.uniform(y + 70, H - 40)
            w_ = r.uniform(110, 300) * (0.6 + 0.6 * (cy_ - y) / (H - y))
            if all(abs(cx_ - a) > (w_ + b) * 0.55 or abs(cy_ - c) > 60 for a, c, b in spots):
                spots.append((cx_, cy_, w_))
                break
    for cx_, cy_, w_ in sorted(spots, key=lambda t: t[1]):
        out += crater_pro(cx_, cy_, w_, {"night": "dark", "warm": "warm", "mars": "mars"}.get(tone, "gray"))
    for _ in range(26):
        px, py = r.uniform(0, W), r.uniform(y + 30, H)
        pw = r.uniform(8, 26) * (0.6 + (py - y) / (H - y))
        out += (f'<ellipse cx="{px:.0f}" cy="{py + pw * 0.25:.0f}" rx="{pw * 0.9:.1f}" ry="{pw * 0.3:.1f}" fill="#000000" opacity="0.15"/>'
                f'<ellipse cx="{px:.0f}" cy="{py:.0f}" rx="{pw * 0.7:.1f}" ry="{pw * 0.45:.1f}" fill="{base[1]}" stroke="{base[2]}" stroke-width="2"/>'
                f'<ellipse cx="{px - pw * 0.2:.0f}" cy="{py - pw * 0.15:.0f}" rx="{pw * 0.25:.1f}" ry="{pw * 0.13:.1f}" fill="#ffffff" opacity="0.5"/>')
    out += "".join(f'<circle cx="{r.uniform(0, W):.0f}" cy="{r.uniform(y + 20, H):.0f}" r="{r.uniform(1.5, 3.5):.1f}" '
                   f'fill="{r.choice(["#ffffff", base[2]])}" opacity="0.35"/>' for _ in range(140))
    return out


def moon_globe(x, y, r=200, seed=3, face=None, glow=True, look=(0, 0), tone="silver"):
    """The whole Moon as a glossy ball with dark maria and craters; face= gives it a cute face."""
    rr = random.Random(seed)
    c0, c1, c2 = {"silver": ("#ffffff", "#e3e1da", "#a9a59c"), "gold": ("#fffbe8", "#f6e7b0", "#c9b06a")}[tone]
    mg, mdef = radial([(0, c0, 1), (0.55, c1, 1), (1, c2, 1)], cx=0.38, cy=0.35, r=0.75)
    cid = _id("mn")
    out = mdef
    if glow:
        gg, gdef = radial([(0, "#fff8dc", 0.55), (0.45, "#fff3c4", 0.18), (1, "#fff3c4", 0)])
        out += gdef + f'<circle cx="{x}" cy="{y}" r="{r * 2.2:.0f}" fill="url(#{gg})"/>'
    maria = ""
    for mx, my, mw in [(-0.3, -0.25, 0.32), (0.2, -0.35, 0.22), (0.25, 0.05, 0.3), (-0.15, 0.3, 0.2)]:
        pts = [(mx * r + math.cos(a) * mw * r * rr.uniform(0.6, 1.0), my * r + math.sin(a) * mw * r * rr.uniform(0.6, 1.0))
               for a in [i / 8 * math.tau for i in range(8)]]
        maria += f'<path d="{smooth_d(pts)}" fill="{_shade(c2, -0.12)}" opacity="0.45"/>'
    cr = ""
    for _ in range(9):
        a, d_ = rr.uniform(0, math.tau), rr.uniform(0, 0.8)
        cx_, cy_, w_ = math.cos(a) * d_ * r, math.sin(a) * d_ * r, rr.uniform(0.06, 0.14) * r
        cr += (f'<circle cx="{cx_:.1f}" cy="{cy_:.1f}" r="{w_:.1f}" fill="{_shade(c2, -0.05)}" opacity="0.6"/>'
               f'<path d="M{cx_ - w_ * 0.8:.1f} {cy_ + w_ * 0.4:.1f} A {w_:.1f} {w_:.1f} 0 0 0 {cx_ + w_ * 0.8:.1f} {cy_ + w_ * 0.4:.1f}" '
               f'stroke="#ffffff" stroke-width="{w_ * 0.25:.1f}" fill="none" opacity="0.6"/>')
    out += (f'<g transform="translate({x} {y})"><clipPath id="{cid}"><circle cx="0" cy="0" r="{r}"/></clipPath>'
            f'<circle cx="0" cy="0" r="{r}" fill="url(#{mg})"/><g clip-path="url(#{cid})">{maria}{cr}'
            f'<circle cx="{r * 0.25:.0f}" cy="{r * 0.25:.0f}" r="{r * 1.05:.0f}" fill="none" stroke="{_shade(c2, -0.3)}" stroke-width="{r * 0.25:.0f}" opacity="0.25"/></g>'
            f'<circle cx="0" cy="0" r="{r}" fill="none" stroke="{_shade(c2, -0.35)}" stroke-width="{max(3, r * 0.025):.1f}"/>'
            f'<path d="M{-r * 0.7:.0f} {-r * 0.32:.0f} A {r * 0.78:.0f} {r * 0.78:.0f} 0 0 1 {-r * 0.28:.0f} {-r * 0.72:.0f}" stroke="#ffffff" '
            f'stroke-width="{r * 0.06:.1f}" fill="none" opacity="0.7" stroke-linecap="round"/>')
    if face:
        out += cute_face(0, r * 0.05, r / 210, face, line="#4a4a63", iris="#6b7bd8", look=look)
    return out + "</g>"


def earth_pro(x, y, r=200, seed=4, lit=1.0, glow=True, face=None, look=(0, 0), clouds=True):
    """A glossy Earth seen from space: oceans, green land, swirling clouds and a blue atmosphere glow.
    lit < 1 draws the night side from the left, so a row of Earths can show its phases (1 = full, 0.2 = crescent)."""
    rr = random.Random(seed)
    og, odef = radial([(0, "#7fdcff", 1), (0.6, "#2a8fe0", 1), (1, "#123f8f", 1)], cx=0.4, cy=0.35, r=0.75)
    lg, ldef = radial([(0, "#a8eb7c", 1), (0.7, "#4cb85a", 1), (1, "#2f8a45", 1)], cx=0.4, cy=0.3, r=0.8)
    cid = _id("ep")
    out = odef + ldef
    if glow:
        gg, gdef = radial([(0, "#7fd0ff", 0), (0.62, "#7fd0ff", 0.0), (0.72, "#7fd0ff", 0.45), (1, "#7fd0ff", 0)])
        out += gdef + f'<circle cx="{x}" cy="{y}" r="{r * 1.4:.0f}" fill="url(#{gg})"/>'
    land = ""
    for cx_, cy_, w_ in [(-0.45, -0.3, 0.38), (0.3, -0.15, 0.45), (-0.2, 0.35, 0.33), (0.55, 0.5, 0.22), (-0.65, 0.2, 0.18)]:
        pts = [(cx_ * r + math.cos(a) * w_ * r * rr.uniform(0.55, 1.0), cy_ * r + math.sin(a) * w_ * r * 0.8 * rr.uniform(0.55, 1.0))
               for a in [k / 9 * math.tau for k in range(9)]]
        land += f'<path d="{smooth_d(pts)}" fill="url(#{lg})" stroke="#2c7a43" stroke-width="{r * 0.012:.1f}"/>'
    land += (f'<path d="M{-r} {-r * 0.82:.0f} C {-r * 0.4:.0f} {-r * 0.7:.0f}, {r * 0.4:.0f} {-r * 0.74:.0f}, {r} {-r * 0.8:.0f} V{-r} H{-r} Z" fill="#ffffff" opacity="0.95"/>'
             f'<path d="M{-r} {r * 0.84:.0f} C {-r * 0.4:.0f} {r * 0.74:.0f}, {r * 0.4:.0f} {r * 0.76:.0f}, {r} {r * 0.84:.0f} V{r} H{-r} Z" fill="#ffffff" opacity="0.95"/>')
    cl = ""
    if clouds:
        for _ in range(6):
            cx_, cy_ = rr.uniform(-0.7, 0.7) * r, rr.uniform(-0.6, 0.6) * r
            ln = rr.uniform(0.25, 0.5) * r
            cl += (f'<path d="M{cx_ - ln:.0f} {cy_:.0f} C {cx_ - ln * 0.3:.0f} {cy_ - ln * 0.35:.0f}, {cx_ + ln * 0.3:.0f} {cy_ + ln * 0.3:.0f}, {cx_ + ln:.0f} {cy_ - ln * 0.05:.0f}" '
                   f'stroke="#ffffff" stroke-width="{r * 0.06:.1f}" fill="none" stroke-linecap="round" opacity="0.8"/>')
    night = ""
    if lit < 0.999:
        f = max(0.0, min(1.0, lit))
        a = r * abs(1 - 2 * f)
        night = (f'<path d="M0 {-r * 1.02:.1f} A {r * 1.02:.1f} {r * 1.02:.1f} 0 0 0 0 {r * 1.02:.1f} '
                 f'A {a:.1f} {r * 1.02:.1f} 0 0 {0 if f < 0.5 else 1} 0 {-r * 1.02:.1f} Z" fill="#060a22" opacity="0.86"/>')
    out += (f'<g transform="translate({x} {y})"><clipPath id="{cid}"><circle cx="0" cy="0" r="{r}"/></clipPath>'
            f'<g clip-path="url(#{cid})"><circle cx="0" cy="0" r="{r}" fill="url(#{og})"/>{land}{cl}{night}</g>'
            f'<circle cx="0" cy="0" r="{r}" fill="none" stroke="#bfe8ff" stroke-width="{max(3, r * 0.035):.1f}" opacity="0.8"/>'
            f'<circle cx="0" cy="0" r="{r * 1.02:.1f}" fill="none" stroke="#0f3f7a" stroke-width="{max(2, r * 0.015):.1f}" opacity="0.6"/>')
    if lit >= 0.999:
        out += (f'<path d="M{-r * 0.72:.0f} {-r * 0.3:.0f} A {r * 0.8:.0f} {r * 0.8:.0f} 0 0 1 {-r * 0.3:.0f} {-r * 0.72:.0f}" stroke="#ffffff" '
                f'stroke-width="{r * 0.06:.1f}" fill="none" opacity="0.6" stroke-linecap="round"/>')
    if face:
        out += cute_face(r * 0.05, 0, r / 230, face, line="#0f2f6a", iris="#2a6fe0", look=look)
    return out + "</g>"


SKIN = {"tan": ("#f1b58c", "#c9835a"), "light": ("#ffd9bd", "#d9a07c"), "brown": ("#b97a52", "#8a5233"),
        "deep": ("#8a5a3c", "#5e3a24"), "olive": ("#dba67c", "#a8754e")}
HAIR = {"brown": "#5a3520", "black": "#1f1a24", "red": "#c4512a", "blond": "#e8b84a", "auburn": "#8a3a1f"}


def _limb(points, w, fill, line, band=None):
    """A puffy spacesuit limb along a polyline, with an outline and an optional coloured band near the end."""
    d = "M" + " L".join(f"{px:.1f} {py:.1f}" for px, py in points)
    out = (f'<path d="{d}" stroke="{line}" stroke-width="{w + 14}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
           f'<path d="{d}" stroke="{fill}" stroke-width="{w}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')
    if band:
        (ax, ay), (bx, by) = points[-2], points[-1]
        t = 0.72
        mx, my = ax + (bx - ax) * t, ay + (by - ay) * t
        nx, ny = bx - ax, by - ay
        ln = math.hypot(nx, ny) or 1
        nx, ny = nx / ln * 9, ny / ln * 9
        out += f'<path d="M{mx - nx:.1f} {my - ny:.1f} L{mx + nx:.1f} {my + ny:.1f}" stroke="{band}" stroke-width="{w}" stroke-linecap="butt"/>'
    out += f'<path d="{d}" stroke="#ffffff" stroke-width="{w * 0.18:.1f}" fill="none" stroke-linecap="round" opacity="0.55" transform="translate({-w * 0.18:.1f} {-w * 0.12:.1f})"/>'
    return out


def astronaut_pro(x, y, s=1.0, pose="stand", face="happy", skin="tan", hair="brown", hair_style="short",
                  suit="#f4f6ff", accent="#ff5a6e", flip=False, look=(0, 0), shadow=True, visor="clear", antenna=True,
                  helmet=True, hat=None, scarf=None, mittens=None, adult=False):
    """A cute kid astronaut in a puffy spacesuit with a big glass bubble helmet. (x, y) = between the boots on the ground.
    pose: stand, wave, jump (knees tucked, arms up), walk, point (arm forward), sit. face: any cute_face mood, or
    "shout" (an open mouth). hair_style: short, puffs, bob. visor: clear, or gold (a reflective visor, face hidden).
    helmet=False: the same kid at home in cosy space pyjamas (no helmet, no backpack, bare hands; try suit="#9fd0ff").
    Winter clothes (helmet=False): suit = the coat colour, hat = a knit hat with a pompom, scarf, mittens (colours).
    adult=True: grown-up proportions (longer legs, a smaller head), for a parent next to a kid."""
    line = "#5a6790"
    sk, skd = SKIN.get(skin, SKIN["tan"])
    hc = HAIR.get(hair, hair)
    sg, sdef = radial([(0, "#ffffff", 1), (0.6, suit, 1), (1, _shade(suit, -0.22), 1)], cx=0.35, cy=0.3, r=0.85)
    hg, hdef = radial([(0, "#ffffff", 0.05), (0.75, "#cfe9ff", 0.18), (1, "#9fcfff", 0.55)], cx=0.4, cy=0.35, r=0.6)
    out = sdef + hdef
    shade = '<ellipse cx="0" cy="6" rx="150" ry="22" fill="#000000" opacity="0.28"/>' if shadow and pose != "jump" else ""
    # pose geometry (body origin: feet at y=0)
    P = {
        "stand": dict(lh=[(-40, -150), (-46, -78), (-50, -18)], rh=[(40, -150), (46, -78), (50, -18)],
                      la=[(-92, -262), (-132, -205), (-140, -150)], ra=[(92, -262), (132, -205), (140, -150)], body=0),
        "wave": dict(lh=[(-40, -150), (-46, -78), (-50, -18)], rh=[(40, -150), (46, -78), (50, -18)],
                     la=[(-92, -262), (-132, -205), (-140, -150)], ra=[(92, -262), (150, -300), (170, -380)], body=0),
        "point": dict(lh=[(-40, -150), (-46, -78), (-50, -18)], rh=[(40, -150), (46, -78), (50, -18)],
                      la=[(-92, -262), (-132, -205), (-140, -150)], ra=[(92, -262), (170, -270), (235, -290)], body=0),
        "walk": dict(lh=[(-40, -150), (-70, -80), (-100, -22)], rh=[(40, -150), (60, -80), (70, -18)],
                     la=[(-92, -262), (-140, -215), (-120, -160)], ra=[(92, -262), (140, -230), (180, -200)], body=4),
        "jump": dict(lh=[(-40, -150), (-100, -110), (-60, -50)], rh=[(40, -150), (100, -110), (60, -50)],
                     la=[(-92, -262), (-160, -320), (-190, -400)], ra=[(92, -262), (160, -320), (190, -400)], body=0),
        "sit": dict(lh=[(-40, -150), (-60, -150), (-90, -60)], rh=[(40, -150), (60, -150), (90, -60)],
                    la=[(-92, -262), (-130, -205), (-110, -160)], ra=[(92, -262), (130, -205), (110, -160)], body=0),
    }[pose]
    bodyg = ""
    # backpack (behind)
    if helmet:
        bodyg += (f'<rect x="-118" y="-330" width="236" height="190" rx="46" fill="{_shade(suit, -0.18)}" stroke="{line}" stroke-width="9"/>'
              f'<rect x="-100" y="-318" width="60" height="40" rx="14" fill="#ffffff" opacity="0.5"/>')
    if antenna and helmet:
        bodyg += (f'<path d="M92 -318 L168 -478" stroke="{line}" stroke-width="9" stroke-linecap="round"/>'
                  f'<circle cx="171" cy="-486" r="15" fill="{accent}" stroke="{line}" stroke-width="7"/>'
                  f'<circle cx="166" cy="-491" r="5" fill="#ffffff" opacity="0.8"/>')
    # legs and boots (a grown-up gets longer legs; everything above the hips is lifted to match)
    lift = 80 if adult else 0
    if adult:
        P = dict(P, lh=[(px, py * (150 + lift) / 150) for px, py in P["lh"]], rh=[(px, py * (150 + lift) / 150) for px, py in P["rh"]])
    legs_g, bodyg = bodyg, ""
    for leg in (P["lh"], P["rh"]):
        bodyg += _limb(leg, 66, f"url(#{sg})", line, band=accent)
        bx, by = leg[-1]
        dirx = -1 if bx < 0 else 1
        bodyg += (f'<path d="M{bx - 42:.0f} {by + 18:.0f} C {bx - 44:.0f} {by - 20:.0f}, {bx + 40:.0f} {by - 24:.0f}, {bx + 44 + dirx * 10:.0f} {by + 10:.0f} '
                  f'C {bx + 46 + dirx * 10:.0f} {by + 26:.0f}, {bx - 40:.0f} {by + 30:.0f}, {bx - 42:.0f} {by + 18:.0f} Z" fill="#7d86a8" stroke="{line}" stroke-width="8"/>'
                  f'<path d="M{bx - 30:.0f} {by + 2:.0f} q 30 -12 60 -2" stroke="#ffffff" stroke-width="6" fill="none" opacity="0.5" stroke-linecap="round"/>')
    legs_g, bodyg = legs_g + bodyg, ""
    # torso
    bodyg += (f'<path d="M-100 -300 C -110 -230, -100 -165, -80 -140 L80 -140 C 100 -165, 110 -230, 100 -300 C 60 -322, -60 -322, -100 -300 Z" '
              f'fill="url(#{sg})" stroke="{line}" stroke-width="9" stroke-linejoin="round"/>'
              f'<path d="M-86 -150 H86" stroke="{accent}" stroke-width="16"/>')
    if not helmet and (hat or scarf):
        bodyg += (f'<path d="M0 -296 V-146" stroke="{_shade(suit, -0.45)}" stroke-width="7"/>'
                  + "".join(f'<path d="M-8 {yy} H8" stroke="{_shade(suit, -0.45)}" stroke-width="4"/>' for yy in range(-280, -150, 18))
                  + f'<path d="M-74 -200 Q -50 -190 -26 -200 M26 -200 Q 50 -190 74 -200" stroke="{_shade(suit, -0.45)}" stroke-width="6" fill="none" stroke-linecap="round"/>')
    else:
        bodyg += (f'<rect x="-48" y="-262" width="96" height="62" rx="14" fill="#e7ebfa" stroke="{line}" stroke-width="7"/>'
              f'<circle cx="-24" cy="-231" r="10" fill="#ff5a6e"/><circle cx="2" cy="-231" r="10" fill="#ffd23f"/><circle cx="26" cy="-231" r="10" fill="#38c8ff"/>')
    bodyg += (f'<path d="M-82 -290 C -70 -240, -72 -200, -66 -170" stroke="#ffffff" stroke-width="12" fill="none" opacity="0.6" stroke-linecap="round"/>')
    # arms and gloves
    for arm in (P["la"], P["ra"]):
        bodyg += _limb(arm, 54, f"url(#{sg})", line, band=accent)
        hx, hy = arm[-1]
        hf, hl = (accent, line) if helmet else ((mittens, _shade(mittens, -0.5)) if mittens else (sk, skd))
        bodyg += (f'<circle cx="{hx:.0f}" cy="{hy:.0f}" r="{31 if (helmet or mittens) else 27}" fill="{hf}" stroke="{hl}" stroke-width="8"/>'
                  f'<circle cx="{hx - 9:.0f}" cy="{hy - 10:.0f}" r="9" fill="#ffffff" opacity="0.55"/>')
    # helmet collar (or, without a helmet, a neck and a pyjama collar)
    if helmet:
        bodyg += (f'<ellipse cx="0" cy="-312" rx="96" ry="30" fill="{_shade(suit, -0.12)}" stroke="{line}" stroke-width="9"/>'
                  f'<ellipse cx="0" cy="-318" rx="78" ry="18" fill="{accent}" opacity="0.85"/>')
    else:
        bodyg += f'<rect x="-30" y="-372" width="60" height="70" rx="20" fill="{skd}"/>'
        if scarf:
            sl = _shade(scarf, -0.5)
            bodyg += (f'<path d="M30 -318 L70 -200 L30 -192 L4 -300 Z" fill="{scarf}" stroke="{sl}" stroke-width="6" stroke-linejoin="round"/>'
                      f'<path d="M44 -262 L16 -256 M56 -228 L26 -222" stroke="#ffffff" stroke-width="8" opacity="0.6"/>'
                      f'<path d="M-80 -330 Q 0 -296 80 -330 L76 -296 Q 0 -262 -76 -296 Z" fill="{scarf}" stroke="{sl}" stroke-width="6" stroke-linejoin="round"/>'
                      f'<path d="M-60 -310 Q 0 -284 60 -310" stroke="#ffffff" stroke-width="8" fill="none" opacity="0.5"/>'
                      + "".join(f'<path d="M{fx_} -192 v18" stroke="{scarf}" stroke-width="6" stroke-linecap="round"/>' for fx_ in (36, 50, 64)))
        else:
            bodyg += f'<path d="M-60 -312 Q 0 -280 60 -312 L40 -296 Q 0 -276 -40 -296 Z" fill="{accent}" stroke="{line}" stroke-width="6"/>'
    # head inside the helmet
    hcy = -430
    head = ""
    if visor == "gold":
        vg, vdef = linear([(0, "#ffe9a0", 1), (0.5, "#f2b33a", 1), (1, "#b06a12", 1)])
        head = vdef + (f'<ellipse cx="0" cy="{hcy + 8}" rx="100" ry="86" fill="url(#{vg})" stroke="#8a5a12" stroke-width="7"/>'
                       f'<path d="M-70 {hcy - 30} C -40 {hcy - 60}, 20 {hcy - 64}, 50 {hcy - 48}" stroke="#fff6d0" stroke-width="14" fill="none" stroke-linecap="round" opacity="0.8"/>')
    else:
        fgid, fgdef = radial([(0, _shade(sk, 0.25), 1), (0.7, sk, 1), (1, skd, 1)], cx=0.42, cy=0.38, r=0.7)
        head += fgdef
        if hair_style == "puffs":
            head += (f'<circle cx="-86" cy="{hcy - 62}" r="40" fill="{hc}"/><circle cx="86" cy="{hcy - 62}" r="40" fill="{hc}"/>'
                     f'<circle cx="-94" cy="{hcy - 72}" r="12" fill="#ffffff" opacity="0.2"/>')
        if hair_style == "bob":
            head += f'<path d="M-96 {hcy + 30} C -110 {hcy - 70}, -60 {hcy - 108}, 0 {hcy - 108} C 60 {hcy - 108}, 110 {hcy - 70}, 96 {hcy + 30} Z" fill="{hc}"/>'
        head += f'<circle cx="0" cy="{hcy}" r="84" fill="url(#{fgid})" stroke="{skd}" stroke-width="5"/>'
        head += (f'<circle cx="-82" cy="{hcy + 4}" r="17" fill="{sk}" stroke="{skd}" stroke-width="5"/>'
                 f'<circle cx="82" cy="{hcy + 4}" r="17" fill="{sk}" stroke="{skd}" stroke-width="5"/>')
        fringe = {"short": f'M-84 {hcy - 4} C -92 {hcy - 70}, -40 {hcy - 98}, 6 {hcy - 96} C 56 {hcy - 96}, 96 {hcy - 64}, 84 {hcy - 6} '
                           f'C 60 {hcy - 40}, 30 {hcy - 58}, 0 {hcy - 50} C -30 {hcy - 62}, -60 {hcy - 40}, -84 {hcy - 4} Z',
                  "puffs": f'M-80 {hcy - 20} C -80 {hcy - 80}, 80 {hcy - 80}, 80 {hcy - 20} C 50 {hcy - 50}, -50 {hcy - 50}, -80 {hcy - 20} Z',
                  "bob": f'M-86 {hcy - 4} C -90 {hcy - 80}, 90 {hcy - 80}, 86 {hcy - 4} C 70 {hcy - 40}, 20 {hcy - 50}, -20 {hcy - 42} C -50 {hcy - 36}, -70 {hcy - 24}, -86 {hcy - 4} Z'}
        head += f'<path d="{fringe.get(hair_style, fringe["short"])}" fill="{hc}"/>'
        head += f'<path d="M-40 {hcy - 74} C -20 {hcy - 84}, 10 {hcy - 86}, 30 {hcy - 80}" stroke="#ffffff" stroke-width="8" fill="none" opacity="0.25" stroke-linecap="round"/>'
        mood = "surprised" if face == "shout" else face
        head += cute_face(0, hcy + 4, 0.9, mood, line="#3a2440", iris="#6a4a2a", look=look, eye_gap=32, eye_r=19, mouth_y=36)
        if face == "shout":
            head += f'<ellipse cx="0" cy="{hcy + 50}" rx="16" ry="20" fill="#c2335e" stroke="#3a2440" stroke-width="5"/>'
        if hat and not helmet:
            hl_ = _shade(hat, -0.5)
            hg_, hgdef = radial([(0, _shade(hat, 0.4), 1), (0.6, hat, 1), (1, _shade(hat, -0.25), 1)], cx=0.35, cy=0.3, r=0.85)
            head += (hgdef + f'<path d="M-94 {hcy - 22} C -100 {hcy - 128}, 100 {hcy - 128}, 94 {hcy - 22} Z" fill="url(#{hg_})" stroke="{hl_}" stroke-width="7" stroke-linejoin="round"/>'
                     + "".join(f'<path d="M{k_ * 26} {hcy - 34} C {k_ * 24} {hcy - 70}, {k_ * 20} {hcy - 96}, {k_ * 14} {hcy - 112}" stroke="{hl_}" stroke-width="4" fill="none" opacity="0.35"/>' for k_ in range(-3, 4))
                     + f'<rect x="-100" y="{hcy - 46}" width="200" height="44" rx="22" fill="{_shade(hat, -0.12)}" stroke="{hl_}" stroke-width="7"/>'
                     + "".join(f'<path d="M{xx} {hcy - 40} v32" stroke="{hl_}" stroke-width="4" opacity="0.45" stroke-linecap="round"/>' for xx in range(-80, 90, 20))
                     + f'<path d="M{-60} {hcy - 104} C -30 {hcy - 118}, 10 {hcy - 120}, 30 {hcy - 112}" stroke="#ffffff" stroke-width="9" fill="none" opacity="0.35" stroke-linecap="round"/>'
                     + f'<path d="{fluffy([(math.cos(k_ * 0.785) * 30, hcy - 128 + math.sin(k_ * 0.785) * 30) for k_ in range(8)], 0.35)}" fill="#ffffff" stroke="{_shade("#ffffff", -0.3)}" stroke-width="5"/>')
    glass = (f'<circle cx="0" cy="{hcy}" r="124" fill="url(#{hg})" stroke="{line}" stroke-width="10"/>'
              f'<path d="M-92 {hcy - 30} A 100 100 0 0 1 -30 {hcy - 98}" stroke="#ffffff" stroke-width="16" fill="none" stroke-linecap="round" opacity="0.85"/>'
              f'<circle cx="-14" cy="{hcy - 104}" r="8" fill="#ffffff" opacity="0.9"/>'
              f'<path d="M70 {hcy + 70} A 100 100 0 0 0 104 {hcy + 20}" stroke="#ffffff" stroke-width="9" fill="none" stroke-linecap="round" opacity="0.45"/>') if helmet else ""
    sx = -s if flip else s
    if adult:
        head = f'<g transform="translate(0 -330) scale(0.8) translate(0 330)">{head}{glass}</g>'
        glass = ""
    upper = f'<g transform="translate(0 {-lift})">{bodyg}{head}{glass}</g>' if lift else bodyg + head + glass
    return out + f'<g transform="translate({x} {y}) scale({sx} {s})">{shade}<g transform="rotate({P["body"]})">{legs_g}{upper}</g></g>'


def boot_print(x, y, s=1.0, rot=0, tone="gray"):
    """A spacesuit bootprint pressed into powdery dust, seen from a low angle. (x, y) = centre.
    rot turns the print on the ground (0 = toe pointing away from the viewer)."""
    base = {"gray": "#a7acbd", "warm": "#b3aa98"}[tone]
    sole = ("M0 -110 C 40 -110, 56 -80, 54 -40 C 52 0, 40 20, 38 50 C 36 85, 26 110, 0 110 "
            "C -26 110, -36 85, -38 50 C -40 20, -52 0, -54 -40 C -56 -80, -40 -110, 0 -110 Z")
    ridges = "".join(f'<path d="M-60 {yy} H60" stroke="{_shade(base, -0.42)}" stroke-width="11"/>' for yy in range(-92, 110, 24))
    cid = _id("bp")
    return (f'<g transform="translate({x} {y}) scale({s} {s * 0.42})"><g transform="rotate({rot})">'
            f'<clipPath id="{cid}"><path d="{sole}"/></clipPath>'
            f'<path d="{sole}" fill="{_shade(base, 0.4)}" transform="translate(0 10) scale(1.16)"/>'
            f'<path d="{sole}" fill="{_shade(base, -0.18)}"/>'
            f'<g clip-path="url(#{cid})">{ridges}'
            f'<path d="{sole}" fill="none" stroke="{_shade(base, -0.6)}" stroke-width="22" opacity="0.45" transform="translate(0 -14)"/></g>'
            f'<path d="M-30 100 C -10 112, 10 112, 30 100" stroke="#ffffff" stroke-width="8" fill="none" opacity="0.5" stroke-linecap="round"/></g></g>')


def capsule_pro(x, y, s=1.0, rot=0, body="#e9edf8", accent="#ff7a3d", panels=True):
    """A generic crew spaceship: a cone capsule with four round windows on a short service module with solar wings.
    (x, y) = centre, nose pointing right before rotation. No logos or flags."""
    line = "#3d4670"
    bg, bdef = linear([(0, "#ffffff", 1), (0.5, body, 1), (1, _shade(body, -0.25), 1)])
    sg, sdef = linear([(0, "#cfd6ea", 1), (1, "#8f98b8", 1)])
    pg, pdef = linear([(0, "#3f7bff", 1), (1, "#1c3fa8", 1)])
    out = bdef + sdef + pdef
    g = ""
    if panels:
        for sy in (-1, 1):
            g += (f'<path d="M-150 {sy * 40} L-150 {sy * 220}" stroke="{line}" stroke-width="8"/>'
                  f'<rect x="-205" y="{(sy * 130) - 45 if sy > 0 else -175}" width="110" height="90" rx="8" fill="url(#{pg})" stroke="{line}" stroke-width="7"/>'
                  + "".join(f'<path d="M{xx} {(sy * 130) - 45 if sy > 0 else -175} v90" stroke="#9fc4ff" stroke-width="3" opacity="0.7"/>' for xx in (-178, -150, -122))
                  + f'<path d="M-205 {(sy * 130) if sy > 0 else -130} h110" stroke="#9fc4ff" stroke-width="3" opacity="0.7"/>')
    g += (f'<rect x="-220" y="-58" width="120" height="116" rx="14" fill="url(#{sg})" stroke="{line}" stroke-width="8"/>'
          f'<path d="M-220 -20 h120 M-220 20 h120" stroke="{line}" stroke-width="4" opacity="0.4"/>'
          f'<path d="M-100 -86 L-100 86 L-80 92 L120 30 C 140 22, 140 -22, 120 -30 L-80 -92 Z" fill="url(#{bg})" stroke="{line}" stroke-width="9" stroke-linejoin="round"/>'
          f'<path d="M-100 -86 L-100 86" stroke="{accent}" stroke-width="18"/>'
          f'<path d="M-70 -70 L100 -24" stroke="#ffffff" stroke-width="10" stroke-linecap="round" opacity="0.7"/>')
    for k, (wx, wy) in enumerate([(-40, -38), (0, -24), (40, -12), (-40, 20)]):
        g += (f'<circle cx="{wx}" cy="{wy}" r="15" fill="#1b2a5e" stroke="{line}" stroke-width="5"/>'
              f'<circle cx="{wx - 4}" cy="{wy - 4}" r="5" fill="#bfe8ff"/>')
    return out + f'<g transform="translate({x} {y}) rotate({rot}) scale({s})">{g}</g>'


def car_pro(x, y, s=1.0, color="#ff5a6e", flip=False, rider=True):
    """A cute round little car (no brand). (x, y) = ground point under its middle; drives right."""
    line = _shade(color, -0.55)
    cg, cdef = radial([(0, _shade(color, 0.45), 1), (0.6, color, 1), (1, _shade(color, -0.3), 1)], cx=0.35, cy=0.3, r=0.8)
    g = (f'<ellipse cx="0" cy="4" rx="190" ry="20" fill="#000000" opacity="0.25"/>'
         f'<path d="M-180 -40 C -185 -100, -150 -120, -90 -125 C -60 -200, 60 -205, 100 -130 C 160 -125, 190 -100, 185 -40 Z" fill="url(#{cg})" stroke="{line}" stroke-width="9" stroke-linejoin="round"/>'
         f'<path d="M-70 -128 C -50 -180, 50 -182, 80 -130 Z" fill="#bfe8ff" stroke="{line}" stroke-width="7"/>'
         f'<path d="M-40 -150 C -30 -166, -10 -170, 6 -168" stroke="#ffffff" stroke-width="8" fill="none" stroke-linecap="round" opacity="0.8"/>'
         f'<path d="M-160 -90 C -120 -110, -40 -116, 20 -112" stroke="#ffffff" stroke-width="10" fill="none" stroke-linecap="round" opacity="0.45"/>'
         f'<circle cx="168" cy="-72" r="16" fill="#fff3a6" stroke="{line}" stroke-width="6"/>')
    if rider:
        g += (f'<circle cx="0" cy="-150" r="30" fill="#ffffff" opacity="0.9" stroke="#5a6790" stroke-width="5"/>'
              f'<circle cx="0" cy="-148" r="20" fill="#f1b58c"/>'
              f'<circle cx="-7" cy="-152" r="4" fill="#3a2440"/><circle cx="7" cy="-152" r="4" fill="#3a2440"/>'
              f'<path d="M-6 -142 q 6 5 12 0" stroke="#3a2440" stroke-width="3" fill="none" stroke-linecap="round"/>')
    for wx in (-110, 110):
        g += (f'<circle cx="{wx}" cy="-36" r="46" fill="#2b2f4a" stroke="{line}" stroke-width="6"/>'
              f'<circle cx="{wx}" cy="-36" r="20" fill="#c9d2ff"/><circle cx="{wx - 6}" cy="-42" r="6" fill="#ffffff"/>')
    sx = -s if flip else s
    return cdef + f'<g transform="translate({x} {y}) scale({sx} {s})">{g}</g>'


def scale_pro(x, y, s=1.0, value="?", color="#38c8ff", unit="LB"):
    """A bathroom scale seen from the front, with a digital window showing `value`. (x, y) = ground under the middle."""
    line = "#1b2a5e"
    bg, bdef = linear([(0, _shade(color, 0.4), 1), (1, _shade(color, -0.25), 1)])
    g = (f'<ellipse cx="0" cy="6" rx="210" ry="22" fill="#000000" opacity="0.25"/>'
         f'<path d="M-200 -10 L-180 -80 L180 -80 L200 -10 Q 200 6 184 6 L-184 6 Q -200 6 -200 -10 Z" fill="url(#{bg})" stroke="{line}" stroke-width="9" stroke-linejoin="round"/>'
         f'<path d="M-170 -66 H170" stroke="#ffffff" stroke-width="7" opacity="0.6" stroke-linecap="round"/>'
         f'<rect x="-120" y="-64" width="240" height="56" rx="12" fill="#14213f" stroke="{line}" stroke-width="6"/>'
         f'<text x="-8" y="-20" font-family="Luckiest Guy" font-size="46" fill="#8dffb4" text-anchor="middle">{value}</text>'
         f'<text x="82" y="-22" font-family="Poppins" font-weight="800" font-size="22" fill="#8dffb4" text-anchor="middle">{unit}</text>')
    return bdef + f'<g transform="translate({x} {y}) scale({s})">{g}</g>'


def sound_waves(x, y, n=4, r0=50, step=42, angle=0, spread=70, color="#ffffff", width=12, opacity=1.0):
    """Curved sound waves spreading from (x, y) towards `angle` (degrees, 0 = right)."""
    out = ""
    for k in range(n):
        rr = r0 + k * step
        a0, a1 = math.radians(angle - spread / 2), math.radians(angle + spread / 2)
        x0, y0 = x + math.cos(a0) * rr, y + math.sin(a0) * rr
        x1, y1 = x + math.cos(a1) * rr, y + math.sin(a1) * rr
        out += (f'<path d="M{x0:.0f} {y0:.0f} A {rr} {rr} 0 0 1 {x1:.0f} {y1:.0f}" stroke="{color}" stroke-width="{width}" '
                f'fill="none" stroke-linecap="round" opacity="{opacity * (1 - k * 0.15):.2f}"/>')
    return out


def radio_waves(x1, y1, x2, y2, color="#7dffcf", width=10, zig=7, amp=26):
    """A zig-zag radio signal from (x1, y1) to (x2, y2) with a soft glow."""
    pts = []
    for k in range(zig * 2 + 1):
        t = k / (zig * 2)
        px, py = x1 + (x2 - x1) * t, y1 + (y2 - y1) * t
        dx, dy = -(y2 - y1), (x2 - x1)
        ln = math.hypot(dx, dy) or 1
        o = (amp if k % 2 else -amp) if 0 < k < zig * 2 else 0
        pts.append((px + dx / ln * o, py + dy / ln * o))
    d = "M" + " L".join(f"{px:.0f} {py:.0f}" for px, py in pts)
    bid, bdef = blur_filter(8)
    return (bdef + f'<path d="{d}" stroke="{color}" stroke-width="{width * 2.6}" fill="none" opacity="0.45" filter="url(#{bid})" stroke-linejoin="round"/>'
            f'<path d="{d}" stroke="{color}" stroke-width="{width}" fill="none" stroke-linejoin="round" stroke-linecap="round"/>'
            f'<path d="{d}" stroke="#ffffff" stroke-width="{width * 0.35:.1f}" fill="none" stroke-linejoin="round" opacity="0.8"/>')


def calendar_pro(x, y, s=1.0, big="8", small="MONTHS", top="#ff5a6e"):
    """A tear-off calendar page with rings. (x, y) = centre."""
    line = "#1b2a5e"
    g = (f'<rect x="-150" y="-150" width="300" height="320" rx="30" fill="#000000" opacity="0.2" transform="translate(0 12)"/>'
         f'<rect x="-150" y="-150" width="300" height="320" rx="30" fill="#ffffff" stroke="{line}" stroke-width="9"/>'
         f'<path d="M-150 -60 V-120 Q -150 -150 -120 -150 H120 Q 150 -150 150 -120 V-60 Z" fill="{top}" stroke="{line}" stroke-width="9"/>'
         + "".join(f'<rect x="{rx - 12}" y="-178" width="24" height="56" rx="12" fill="#c9d2ff" stroke="{line}" stroke-width="7"/>' for rx in (-80, 0, 80))
         + f'<text x="0" y="{60 if len(big) < 4 else 40}" font-family="Luckiest Guy" font-size="{130 if len(big) < 3 else (92 if len(big) < 5 else 66)}" fill="{line}" text-anchor="middle">{big}</text>'
         f'<text x="0" y="135" font-family="Luckiest Guy" font-size="{min(46, int(270 / (max(1, len(small)) * 0.6)))}" fill="{top}" text-anchor="middle">{small}</text>')
    return f'<g transform="translate({x} {y}) scale({s})">{g}</g>'


def kettle_pro(x, y, s=1.0, color="#38c8ff", steam=True):
    """A round kettle with steam puffs (boiling water). (x, y) = ground under its middle."""
    line = _shade(color, -0.6)
    kg, kdef = radial([(0, _shade(color, 0.5), 1), (0.6, color, 1), (1, _shade(color, -0.35), 1)], cx=0.35, cy=0.3, r=0.8)
    g = (f'<ellipse cx="0" cy="4" rx="150" ry="18" fill="#000000" opacity="0.25"/>'
         f'<path d="M120 -110 C 170 -120, 200 -160, 215 -190" stroke="{line}" stroke-width="40" fill="none" stroke-linecap="round"/>'
         f'<path d="M120 -110 C 170 -120, 200 -160, 215 -190" stroke="{color}" stroke-width="26" fill="none" stroke-linecap="round"/>'
         f'<path d="M-140 -20 C -160 -150, -90 -220, 0 -220 C 90 -220, 160 -150, 140 -20 Q 138 0 118 0 L-118 0 Q -138 0 -140 -20 Z" fill="url(#{kg})" stroke="{line}" stroke-width="9"/>'
         f'<path d="M-80 -250 C -80 -330, 80 -330, 80 -250" stroke="{line}" stroke-width="22" fill="none" stroke-linecap="round"/>'
         f'<ellipse cx="0" cy="-220" rx="50" ry="14" fill="{_shade(color, -0.2)}" stroke="{line}" stroke-width="7"/>'
         f'<circle cx="0" cy="-238" r="14" fill="{_shade(color, -0.3)}" stroke="{line}" stroke-width="6"/>'
         f'<path d="M-100 -150 C -90 -180, -60 -200, -30 -205" stroke="#ffffff" stroke-width="14" fill="none" stroke-linecap="round" opacity="0.6"/>')
    if steam:
        bid, bdef = blur_filter(5)
        g += bdef + "".join(f'<circle cx="{215 + dx}" cy="{-215 + dy}" r="{rr}" fill="#ffffff" opacity="0.75" filter="url(#{bid})"/>'
                            for dx, dy, rr in [(0, 0, 22), (20, -40, 30), (0, -90, 36), (30, -140, 30)])
    return kdef + f'<g transform="translate({x} {y}) scale({s})">{g}</g>'


def launch_tower(x, y, h=620, color="#ff7a3d"):
    """A simple lattice launch tower standing on the ground at (x, y)."""
    line = "#2b2f4a"
    g = (f'<rect x="-50" y="{-h}" width="100" height="{h}" fill="none" stroke="{line}" stroke-width="10"/>'
         f'<rect x="-50" y="{-h}" width="100" height="{h}" fill="none" stroke="{color}" stroke-width="5"/>')
    for k in range(0, h, 80):
        g += (f'<path d="M-50 {-k} L50 {-k - 80} M50 {-k} L-50 {-k - 80}" stroke="{color}" stroke-width="5" opacity="0.9"/>'
              f'<path d="M-50 {-k} H50" stroke="{line}" stroke-width="6"/>')
    g += f'<rect x="-80" y="{-h - 30}" width="160" height="30" rx="8" fill="{color}" stroke="{line}" stroke-width="7"/>'
    g += f'<circle cx="0" cy="{-h - 50}" r="12" fill="#ff3b3b" stroke="{line}" stroke-width="5"/>'
    return f'<g transform="translate({x} {y})">{g}</g>'


def lander_base(x, y, s=1.0):
    """The bottom half of a generic Moon lander left on the surface: a gold-foil box on four splayed legs."""
    line = "#5a3d10"
    fg, fdef = linear([(0, "#ffe9a0", 1), (0.4, "#f2b33a", 1), (0.7, "#d48a1a", 1), (1, "#ffd36e", 1)], x1=0, y1=0, x2=1, y2=1)
    g = (f'<ellipse cx="0" cy="6" rx="260" ry="26" fill="#000000" opacity="0.25"/>'
         f'<path d="M-120 -60 L-230 0 M120 -60 L230 0 M-70 -40 L-120 4 M70 -40 L120 4" stroke="#c9d2ff" stroke-width="14" stroke-linecap="round"/>'
         f'<path d="M-120 -60 L-230 0 M120 -60 L230 0 M-70 -40 L-120 4 M70 -40 L120 4" stroke="#5a6790" stroke-width="4" stroke-linecap="round"/>'
         + "".join(f'<ellipse cx="{fx}" cy="2" rx="34" ry="10" fill="#c9d2ff" stroke="#5a6790" stroke-width="5"/>' for fx in (-230, -120, 120, 230))
         + f'<path d="M-150 -170 L150 -170 L170 -50 L-170 -50 Z" fill="url(#{fg})" stroke="{line}" stroke-width="8" stroke-linejoin="round"/>'
         f'<path d="M-140 -140 L120 -150 M-150 -100 L160 -95" stroke="#fff6d0" stroke-width="6" opacity="0.7"/>'
         f'<path d="M-60 -170 L-70 -50 M50 -170 L60 -50" stroke="{line}" stroke-width="5" opacity="0.5"/>')
    return fdef + f'<g transform="translate({x} {y}) scale({s})">{g}</g>'


# ================================================================ MICRO WORLD (Dec 2026, water-bear countdown video)
# tardigrade_pro (a cute water bear: walk / stand / wave / float / curl / tun; palettes moss, amber, rose, mint, frozen,
# dry, silhouette), tardigrade_egg, moss_pro (a cushion of moss), moss_stem (one moss plant, tree-sized for micro
# scenes), moss_jungle (a whole micro-world background), microscope_pro, petri_dish_pro, freezer_pro, test_box_pro,
# mars_globe, and the "mars" tone for moon_ground / crater_pro / space_sky.

TARDI = {
    "moss": dict(light="#fff6ea", base="#f5cfa8", dark="#d99a6c", line="#8a4a2e", belly="#ffe9d2", claw="#5a2a1a",
                 gut="#8fd66b", iris="#6a3a2a", blush="#ff8f9a"),
    "amber": dict(light="#fff8d6", base="#ffd36b", dark="#e09a2a", line="#8a5208", belly="#fff0b8", claw="#5a3204",
                  gut="#a8d86a", iris="#7a4a10", blush="#ff9a7a"),
    "rose": dict(light="#fff0f4", base="#ffc2d4", dark="#e88aa8", line="#9a3a5e", belly="#ffe2ea", claw="#5e1a34",
                 gut="#9fdc84", iris="#8a2a5a", blush="#ff7fa0"),
    "mint": dict(light="#f0fff8", base="#bff0dc", dark="#7cccb0", line="#2e7a64", belly="#e2fff2", claw="#1a4a3c",
                 gut="#d8f07a", iris="#1f6a5a", blush="#ff9fb0"),
    "frozen": dict(light="#ffffff", base="#d6efff", dark="#94c6f0", line="#3a6fb0", belly="#eef8ff", claw="#2a4a7a",
                   gut="#bfe0ff", iris="#2f6fd0", blush="#ffb0c8"),
    "dry": dict(light="#f6e2c0", base="#d8b07a", dark="#a8794a", line="#6a4422", belly="#ecd2a6", claw="#4a2a12",
                gut="#c8a66a", iris="#6a4422", blush="#e8a08a"),
}
# leg attach x (near side, rear to front) and default angles per pose (deg; + = foot forward)
_TLEG_X = (-165, -68, 32, 128)
_TLEG_ANG = {"stand": (-30, -4, 4, 10), "walk": (-38, 14, -10, 18), "wave": (-30, -4, 2, 58),
             "float": (-55, -20, 22, 58), "curl": (-20, 0, 0, 10)}


def _tardi_leg(ax, ay, L, w, ang, fill, line, claw, near=True, sil=False):
    """One stubby leg hanging from (ax, ay), local axis down; ang > 0 swings the foot forward (to the right)."""
    hw, fw = w / 2, w * 0.44
    body = (f"M{-hw:.1f} -14 C {-hw:.1f} {L * 0.35:.1f}, {-fw - 4:.1f} {L * 0.7:.1f}, {-fw:.1f} {L - 10:.1f} "
            f"Q {-fw:.1f} {L + 8:.1f} 0 {L + 8:.1f} Q {fw:.1f} {L + 8:.1f} {fw:.1f} {L - 10:.1f} "
            f"C {fw + 4:.1f} {L * 0.7:.1f}, {hw:.1f} {L * 0.35:.1f}, {hw:.1f} -14")
    g = f'<path d="{body} Z" fill="{fill}"/>'
    if near:  # open outline: no seam where the leg joins the body
        g += f'<path d="{body}" fill="none" stroke="{line}" stroke-width="7" stroke-linejoin="round" stroke-linecap="round"/>'
    else:
        g += f'<path d="{body} Z" fill="none" stroke="{line}" stroke-width="7" stroke-linejoin="round"/>'
    if not sil:
        g += (f'<path d="M{-hw * 0.7:.1f} {L * 0.42:.1f} Q 0 {L * 0.52:.1f} {hw * 0.7:.1f} {L * 0.42:.1f}" stroke="{line}" stroke-width="4" '
              f'fill="none" opacity="0.35" stroke-linecap="round"/>'
              f'<path d="M{-hw * 0.55:.1f} 4 C {-hw * 0.6:.1f} {L * 0.35:.1f}, {-fw * 0.7:.1f} {L * 0.6:.1f}, {-fw * 0.6:.1f} {L * 0.8:.1f}" '
              f'stroke="#ffffff" stroke-width="6" fill="none" opacity="0.35" stroke-linecap="round"/>')
    # four little curved claws on the front of the foot
    for k, cx in enumerate((-fw * 0.35, -fw * 0.05, fw * 0.3, fw * 0.62)):
        cy = L + 6 - abs(cx) * 0.12
        g += (f'<path d="M{cx:.1f} {cy:.1f} q {7 + k:.1f} 3 {12 + k * 1.5:.1f} -6" stroke="{claw}" stroke-width="5.5" fill="none" '
              f'stroke-linecap="round"/>')
    return f'<g transform="translate({ax} {ay}) rotate({-ang})">{g}</g>'


def tardigrade_pro(x, y, s=1.0, palette="moss", face="happy", pose="walk", flip=False, look=(0, 0), shadow=True,
                   legs=None, gut=True, zz=False):
    """An original cute water bear (tardigrade): a chubby, glossy, segmented body on eight stubby clawed legs, a round
    'o' snout and big eyes. Side view facing right. (x, y) = ground under its middle; ~500 px long, ~270 px tall at s=1.
    pose: walk, stand, wave (front leg up), float (legs spread, for space), curl (pulling in), tun (dried into a little
    wrinkled barrel, eyes shut). palette: moss, amber, rose, mint, frozen, dry, silhouette. legs: four near-side angles
    to override the pose. zz=True adds sleepy Zs (tun)."""
    sil = palette == "silhouette"
    P = _sil(TARDI["moss"]) if sil else TARDI["dry" if (pose == "tun" and palette == "moss") else palette]
    line = P["line"]
    g = ""
    bg_, bdef = radial([(0, P["light"], 1), (0.55, P["base"], 1), (1, P["dark"], 1)], cx=0.38, cy=0.28, r=0.85)
    lg_, ldef = linear([(0, P["base"], 1), (1, P["dark"], 1)])
    fill = P["base"] if sil else f"url(#{bg_})"
    lfill = P["base"] if sil else f"url(#{lg_})"
    st = f'stroke="{line}" stroke-width="8" stroke-linejoin="round"'
    if pose == "tun":
        if shadow:
            g += ground_shadow(0, 4, 330, 36, 0.3, "#4a3a2a")
        body = [(-150, -70), (-160, -120), (-135, -165), (-70, -192), (10, -198), (90, -190), (145, -160), (160, -112),
                (148, -66), (95, -26), (10, -16), (-80, -24), (-135, -42)]
        g += f'<path d="{smooth_d(body)}" fill="{fill}" {st}/>'
        if not sil:
            for k, xx in enumerate((-105, -55, -5, 45, 95)):
                top, bot = -192 + abs(xx) * 0.22, -20 - abs(xx) * 0.12
                g += (f'<path d="M{xx} {top:.0f} C {xx + 16} {top + 50:.0f}, {xx + 16} {bot - 50:.0f}, {xx + 2} {bot:.0f}" '
                      f'stroke="{P["dark"]}" stroke-width="7" fill="none" opacity="0.6" stroke-linecap="round"/>')
            for xx, yy in ((-120, -40), (-40, -22), (40, -20), (115, -38)):   # tucked-in leg nubs
                g += f'<ellipse cx="{xx}" cy="{yy}" rx="20" ry="11" fill="{P["dark"]}" stroke="{line}" stroke-width="5"/>'
            g += (f'<path d="M-110 -160 C -50 -190, 40 -192, 110 -165" stroke="#ffffff" stroke-width="12" fill="none" opacity="0.45" '
                  f'stroke-linecap="round"/>')
            g += cute_face(70, -112, 0.8, "blink" if face not in ("joy", "calm") else face, line=line, iris=P["iris"],
                           blush=P["blush"], eye_gap=34, eye_r=20, mouth_y=34, lashes=True)
            if zz:
                g += "".join(f'<text x="{150 + k * 46}" y="{-200 - k * 52}" font-family="Luckiest Guy" font-size="{54 + k * 14}" '
                             f'fill="#ffffff" stroke="{line}" stroke-width="7" paint-order="stroke">Z</text>' for k in range(3))
        sx = -s if flip else s
        return bdef + ldef + f'<g transform="translate({x} {y}) scale({sx} {s})">{g}</g>'

    angs = list(legs or _TLEG_ANG.get(pose, _TLEG_ANG["walk"]))
    curl = pose == "curl"
    L = 60 if curl else 96
    lift = -40 if pose == "float" else 0
    if shadow and pose != "float":
        g += ground_shadow(0, 6, 460 if not curl else 360, 40, 0.3, "#4a3a2a")
    inner = ""
    # far legs (behind the body, darker): opposite phase to the near legs
    for k, ax in enumerate(_TLEG_X):
        fa = angs[k] * (-0.6 if pose == "walk" else 0.8) + (8 if pose == "float" else 0)
        if pose == "wave" and k == 3:
            fa = 12
        inner += _tardi_leg(ax * (0.8 if curl else 1) + 30, -100 - 8, L * 0.94, 52, fa, P["dark"] if not sil else SIL, line,
                            P["claw"], near=False, sil=sil)
    body = [(-215, -120), (-200, -185), (-150, -232), (-70, -252), (20, -256), (110, -250), (180, -228), (228, -190),
            (254, -145), (250, -104), (226, -80), (170, -68), (80, -64), (-20, -64), (-120, -68), (-188, -86)]
    if curl:
        body = [(int(px * 0.78), int(py * 0.92 - 10)) for px, py in body]
    inner += f'<path d="{smooth_d(body)}" fill="{fill}" {st}/>'
    k_ = 0.78 if curl else 1
    if not sil:
        if gut:
            gb, gbdef = blur_filter(10)
            inner += gbdef + (f'<ellipse cx="{-20 * k_:.0f}" cy="-150" rx="{125 * k_:.0f}" ry="40" fill="{P["gut"]}" opacity="0.28" '
                              f'filter="url(#{gb})"/>')
        for xx in (-125, -28, 72):     # soft segment creases
            xx = xx * k_
            inner += (f'<path d="M{xx - 6:.0f} -238 C {xx + 16:.0f} -196, {xx + 18:.0f} -118, {xx + 4:.0f} -74" stroke="{P["dark"]}" '
                      f'stroke-width="6" fill="none" opacity="0.45" stroke-linecap="round"/>')
        inner += (f'<path d="M{-170 * k_:.0f} -96 C {-60 * k_:.0f} -80, {100 * k_:.0f} -78, {205 * k_:.0f} -94 C {150 * k_:.0f} -72, '
                  f'{-110 * k_:.0f} -70, {-170 * k_:.0f} -96 Z" fill="{P["belly"]}" opacity="0.75"/>')
        inner += (f'<path d="M{-160 * k_:.0f} -206 C {-80 * k_:.0f} -244, {60 * k_:.0f} -250, {150 * k_:.0f} -230" stroke="#ffffff" '
                  f'stroke-width="15" fill="none" opacity="0.5" stroke-linecap="round"/>'
                  f'<ellipse cx="{-90 * k_:.0f}" cy="-218" rx="22" ry="9" fill="#ffffff" opacity="0.7" transform="rotate(-12 {-90 * k_:.0f} -218)"/>')
        for bx, by in ((-150, -150), (-100, -196), (10, -214), (120, -200), (-60, -120), (40, -112)):   # little skin bumps
            inner += f'<circle cx="{bx * k_:.0f}" cy="{by}" r="6" fill="{P["dark"]}" opacity="0.35"/>'
    # near legs (in front of the body)
    for k, ax in enumerate(_TLEG_X):
        waving = pose == "wave" and k == 3
        inner += _tardi_leg(150 if waving else ax * k_, -100, L, 60, angs[k],
                            lfill, line, P["claw"], near=True, sil=sil)
    if pose == "wave" and not sil:
        inner += "".join(f'<path d="M{262 + 20 * j} {-40 - 30 * j} q 16 -2 24 14" stroke="{line}" stroke-width="6" fill="none" '
                         f'stroke-linecap="round" opacity="0.55"/>' for j in range(2))
    if not sil:
        # the round 'o' snout and the face
        sx_, sy_ = 252 * k_ + 4, -128
        inner += (f'<circle cx="{sx_:.0f}" cy="{sy_}" r="17" fill="{P["belly"]}" stroke="{line}" stroke-width="6"/>'
                  f'<circle cx="{sx_ + 2:.0f}" cy="{sy_}" r="7" fill="{line}" opacity="0.75"/>')
        fx = 186 * k_
        inner += cute_face(fx, -172, 1.0, face, line=line, iris=P["iris"], blush=P["blush"], look=look, eye_gap=34, eye_r=22,
                           mouth_y=36, lashes=True)
    g += f'<g transform="translate(0 {lift})">{inner}</g>' if lift else inner
    if pose == "float":
        g = f'<g transform="rotate(-8 0 -150)">{g}</g>'
    sx = -s if flip else s
    return bdef + ldef + f'<g transform="translate({x} {y}) scale({sx} {s})">{g}</g>'


def tardigrade_egg(x, y, r=60, palette="moss", hatch=False, face=None):
    """A water-bear egg: a round egg decorated with little knobs all around. hatch=True cracks the top and a baby
    water bear peeks out. (x, y) = centre."""
    P = TARDI[palette]
    line = P["line"]
    eg, edef = radial([(0, "#ffffff", 1), (0.5, P["belly"], 1), (1, P["dark"], 1)], cx=0.38, cy=0.3, r=0.8)
    g = f'<ellipse cx="0" cy="{r * 1.02:.0f}" rx="{r * 0.8:.0f}" ry="{r * 0.16:.0f}" fill="#000000" opacity="0.18"/>'
    knobs = ""
    for k in range(14):
        a = k / 14 * 2 * math.pi
        knobs += (f'<circle cx="{math.cos(a) * r * 0.98:.1f}" cy="{math.sin(a) * r * 0.98:.1f}" r="{r * 0.16:.1f}" fill="{P["base"]}" '
                  f'stroke="{line}" stroke-width="{max(2.5, r * 0.06):.1f}"/>')
    g += knobs + f'<circle cx="0" cy="0" r="{r:.0f}" fill="url(#{eg})" stroke="{line}" stroke-width="{max(3, r * 0.08):.1f}"/>'
    for k in range(9):
        a = k / 9 * 2 * math.pi + 0.3
        g += f'<circle cx="{math.cos(a) * r * 0.55:.1f}" cy="{math.sin(a) * r * 0.55:.1f}" r="{r * 0.08:.1f}" fill="{P["dark"]}" opacity="0.4"/>'
    g += f'<ellipse cx="{-r * 0.35:.1f}" cy="{-r * 0.42:.1f}" rx="{r * 0.24:.1f}" ry="{r * 0.13:.1f}" fill="#ffffff" opacity="0.8" transform="rotate(-30 {-r * 0.35:.1f} {-r * 0.42:.1f})"/>'
    if hatch:
        zig = [(-r * 1.2, r * 0.1)] + [(-r + k * r / 4, (-r * 0.16 if k % 2 else r * 0.06)) for k in range(9)] + [(r * 1.2, r * 0.1)]
        zd = "M" + " L".join(f"{a:.1f} {b:.1f}" for a, b in zig)
        lo_, hi_ = _id("eggb"), _id("eggt")
        whole = knobs + f'<circle cx="0" cy="0" r="{r:.0f}" fill="url(#{eg})" stroke="{line}" stroke-width="{max(3, r * 0.08):.1f}"/>'
        baby = tardigrade_pro(-r * 0.4, r * 0.24, r / 320, palette, face or "joy", "curl", shadow=False, gut=False)
        g = (f'<ellipse cx="0" cy="{r * 1.02:.0f}" rx="{r * 0.8:.0f}" ry="{r * 0.16:.0f}" fill="#000000" opacity="0.18"/>' + baby
             + f'<clipPath id="{lo_}"><path d="{zd} L{r * 1.2:.1f} {r * 1.3:.1f} L{-r * 1.2:.1f} {r * 1.3:.1f} Z"/></clipPath>'
             + f'<g clip-path="url(#{lo_})">{whole}</g>'
             + f'<path d="{zd}" stroke="{line}" stroke-width="{max(3, r * 0.07):.1f}" fill="none" stroke-linejoin="round"/>'
             + f'<clipPath id="{hi_}"><path d="{zd} L{r * 1.2:.1f} {-r * 1.3:.1f} L{-r * 1.2:.1f} {-r * 1.3:.1f} Z"/></clipPath>'
             + f'<g transform="translate({r * 0.75:.1f} {-r * 0.95:.1f}) rotate(28)"><g clip-path="url(#{hi_})">{whole}</g></g>')
    elif face:
        g += cute_face(0, -r * 0.05, r / 110, face, line=line, iris=P["iris"], blush=P["blush"], eye_gap=30, eye_r=17, mouth_y=30)
    return edef + f'<g transform="translate({x} {y})">{g}</g>'


MOSS = {"green": ("#9fe06a", "#4fae4a", "#2a7a3a", "#1c5a2c"), "dry": ("#e8d89a", "#bfa556", "#8a7432", "#5e4e22"),
        "frost": ("#ffffff", "#bfe8d0", "#7fb8a0", "#4a7a6a"), "deep": ("#7fd08a", "#3a9a5a", "#1f6a44", "#123f2a")}


def moss_pro(x, y, w=500, seed=1, tone="green", stalks=3, drops=0):
    """A soft cushion of moss on the ground: a dome of tiny star-shaped leaves, a few thin stalks with capsules on top,
    and optional glossy water drops. (x, y) = bottom centre; tone: green, dry, frost, deep."""
    r = random.Random(seed)
    hi, mid, lo, ink = MOSS[tone]
    h = w * 0.42
    gid, gdef = radial([(0, hi, 1), (0.6, mid, 1), (1, lo, 1)], cx=0.4, cy=0.2, r=0.85)
    out = gdef + ground_shadow(x, y + 4, w * 1.02, 34, 0.3, "#1c3a1c")
    d = f"M{x - w / 2:.0f} {y}"
    n = 9
    for k in range(n):
        x0 = x - w / 2 + w * k / n
        x1 = x - w / 2 + w * (k + 1) / n
        t = (k + 0.5) / n
        top = y - h * math.sin(math.pi * t) ** 0.7 - h * 0.08
        d += f" Q {(x0 + x1) / 2:.0f} {top - r.uniform(10, 30):.0f} {x1:.0f} {y - h * math.sin(math.pi * (k + 1) / n) ** 0.7:.0f}"
    d += " Z"
    for sk in range(stalks):   # spore stalks behind
        sx_ = x + r.uniform(-w * 0.3, w * 0.3)
        top = y - h - r.uniform(h * 0.4, h * 0.9)
        bend = r.uniform(-30, 30)
        out += (f'<path d="M{sx_:.0f} {y - h * 0.6:.0f} Q {sx_ + bend:.0f} {(y - h + top) / 2:.0f} {sx_ + bend * 0.6:.0f} {top:.0f}" '
                f'stroke="#b8742a" stroke-width="{w * 0.012 + 2:.1f}" fill="none" stroke-linecap="round"/>'
                f'<ellipse cx="{sx_ + bend * 0.6:.0f}" cy="{top - w * 0.02:.0f}" rx="{w * 0.018 + 4:.1f}" ry="{w * 0.032 + 6:.1f}" '
                f'fill="#d88a3a" stroke="#7a4214" stroke-width="3" transform="rotate({bend * 0.4:.0f} {sx_ + bend * 0.6:.0f} {top - w * 0.02:.0f})"/>')
    out += f'<path d="{d}" fill="url(#{gid})" stroke="{ink}" stroke-width="{max(3, w * 0.012):.1f}" stroke-linejoin="round"/>'
    stars = ""
    for _ in range(int(w * 0.16)):
        t = r.random()
        px = x - w / 2 + w * (0.04 + 0.92 * t)
        ytop = y - h * math.sin(math.pi * t) ** 0.7 - h * 0.05
        py = r.uniform(ytop + 6, y - 8)
        rr_ = w * r.uniform(0.012, 0.022)
        col = r.choice([hi, hi, mid, lo])
        pts = []
        for j in range(10):
            a = j / 10 * 2 * math.pi + r.random()
            q = rr_ if j % 2 == 0 else rr_ * 0.4
            pts.append(f"{px + math.cos(a) * q:.1f},{py + math.sin(a) * q:.1f}")
        stars += f'<polygon points="{" ".join(pts)}" fill="{col}" opacity="0.9"/>'
    cid = _id("moss")
    out += f'<clipPath id="{cid}"><path d="{d}"/></clipPath><g clip-path="url(#{cid})">{stars}'
    out += (f'<path d="M{x - w * 0.32:.0f} {y - h * 0.62:.0f} Q {x - w * 0.1:.0f} {y - h * 1.02:.0f} {x + w * 0.18:.0f} {y - h * 0.86:.0f}" '
            f'stroke="#ffffff" stroke-width="{w * 0.02:.1f}" fill="none" opacity="0.35" stroke-linecap="round"/></g>')
    for _ in range(drops):
        t = r.uniform(0.2, 0.8)
        px = x - w / 2 + w * t
        py = y - h * math.sin(math.pi * t) ** 0.7 - 6
        out += glossy_drop(px, py, w * 0.0009, "#8fd8ff", "#2a6aa0")
    return out


def moss_stem(x, y, h=700, s=1.0, seed=1, tone="green", capsule=False, sway=0):
    """One moss plant drawn tree-sized for micro scenes: a stem with small pointed leaves spiralling up, a leafy tuft
    at the top, and an optional spore capsule on a thin stalk. (x, y) = foot of the stem."""
    r = random.Random(seed)
    hi, mid, lo, ink = MOSS[tone]
    lg_, ldef = linear([(0, hi, 1), (1, lo, 1)], x1=0, y1=0, x2=1, y2=1)
    out = ldef
    top_x = x + sway
    out += (f'<path d="M{x} {y} Q {x + sway * 0.3:.0f} {y - h * 0.5:.0f} {top_x:.0f} {y - h:.0f}" stroke="{lo}" stroke-width="{18 * s:.1f}" '
            f'fill="none" stroke-linecap="round"/>')
    leaves = []
    n = int(h / (28 * s))
    for k in range(n):
        t = k / n
        cx = x + sway * (t ** 2) + (0.3 * sway * t * (1 - t))
        cy = y - h * t
        side = 1 if k % 2 == 0 else -1
        L = (110 - 55 * t) * s * r.uniform(0.85, 1.1)
        a = side * (55 - 20 * t) + r.uniform(-8, 8)
        leaves.append((cy, cx, L, a))
    for cy, cx, L, a in leaves:
        out += (f'<g transform="translate({cx:.0f} {cy:.0f}) rotate({a:.0f})">'
                f'<path d="M0 0 C {L * 0.22:.1f} {-L * 0.35:.1f}, {L * 0.16:.1f} {-L * 0.8:.1f}, 0 {-L:.1f} C {-L * 0.16:.1f} {-L * 0.8:.1f}, '
                f'{-L * 0.22:.1f} {-L * 0.35:.1f}, 0 0 Z" fill="url(#{lg_})" stroke="{ink}" stroke-width="{3.5 * s:.1f}" stroke-linejoin="round"/>'
                f'<path d="M0 {-L * 0.1:.1f} L0 {-L * 0.85:.1f}" stroke="{ink}" stroke-width="{2 * s:.1f}" opacity="0.4"/>'
                f'<path d="M{-L * 0.07:.1f} {-L * 0.3:.1f} Q {-L * 0.1:.1f} {-L * 0.6:.1f} {-L * 0.03:.1f} {-L * 0.8:.1f}" stroke="#ffffff" '
                f'stroke-width="{3 * s:.1f}" fill="none" opacity="0.45" stroke-linecap="round"/></g>')
    for k in range(7):  # tuft at the top
        a = -90 + (k - 3) * 26
        L = 90 * s
        out += (f'<g transform="translate({top_x:.0f} {y - h:.0f}) rotate({a + 90:.0f})">'
                f'<path d="M0 0 C {L * 0.25:.1f} {-L * 0.35:.1f}, {L * 0.18:.1f} {-L * 0.8:.1f}, 0 {-L:.1f} C {-L * 0.18:.1f} {-L * 0.8:.1f}, '
                f'{-L * 0.25:.1f} {-L * 0.35:.1f}, 0 0 Z" fill="url(#{lg_})" stroke="{ink}" stroke-width="{3.5 * s:.1f}"/></g>')
    if capsule:
        cx_, cy_ = top_x + 40 * s, y - h - 260 * s
        out += (f'<path d="M{top_x:.0f} {y - h + 10:.0f} Q {top_x + 50 * s:.0f} {y - h - 130 * s:.0f} {cx_:.0f} {cy_ + 40 * s:.0f}" '
                f'stroke="#b8742a" stroke-width="{9 * s:.1f}" fill="none" stroke-linecap="round"/>'
                f'<ellipse cx="{cx_:.0f}" cy="{cy_:.0f}" rx="{24 * s:.1f}" ry="{46 * s:.1f}" fill="#e09a4a" stroke="#7a4214" stroke-width="{4 * s:.1f}" '
                f'transform="rotate(14 {cx_:.0f} {cy_:.0f})"/>'
                f'<path d="M{cx_ - 10 * s:.0f} {cy_ - 40 * s:.0f} q {10 * s:.1f} {-18 * s:.1f} {22 * s:.1f} 0" fill="#c0702a" stroke="#7a4214" '
                f'stroke-width="{3 * s:.1f}"/>'
                f'<ellipse cx="{cx_ - 8 * s:.0f}" cy="{cy_ - 10 * s:.0f}" rx="{6 * s:.1f}" ry="{16 * s:.1f}" fill="#ffffff" opacity="0.5"/>')
    return out


def moss_jungle(seed=1, tone="green", ground=900, light=True, drops=True):
    """A micro-world background: hazy sunlit air, blurred moss 'trees' far away, bigger moss plants on the sides,
    a damp ground of tiny grains and, optionally, giant glossy water drops."""
    r = random.Random(seed)
    hi, mid, lo, ink = MOSS[tone]
    sky = {"green": [(0, "#fffbe0", 1), (0.5, "#dff5c8", 1), (1, "#a8dca0", 1)],
           "dry": [(0, "#fff4d0", 1), (0.6, "#f6e2a8", 1), (1, "#e2c57a", 1)],
           "frost": [(0, "#ffffff", 1), (0.6, "#e2f4ff", 1), (1, "#bfe0f0", 1)],
           "deep": [(0, "#e8ffe0", 1), (0.5, "#b8e8b0", 1), (1, "#6fb880", 1)]}[tone]
    gid, gdef = linear(sky)
    out = gdef + f'<rect width="{W}" height="{H}" fill="url(#{gid})"/>'
    if light:
        rg, rdef = radial([(0, "#ffffff", 0.75), (0.5, "#fff8c0", 0.25), (1, "#fff8c0", 0)], cx=0.75, cy=0.05, r=0.7)
        out += rdef + f'<rect width="{W}" height="{H}" fill="url(#{rg})"/>'
    b1, b1d = blur_filter(9)
    far = ""
    for k in range(9):
        fx = -60 + k * 250 + r.uniform(-60, 60)
        far += moss_stem(fx, ground + 20, r.uniform(420, 640), 0.8, seed * 31 + k, tone, sway=r.uniform(-40, 40))
    out += b1d + f'<g opacity="0.45" filter="url(#{b1})">{far}</g>'
    ggid, ggdef = linear([(0, mid, 1), (0.3, lo, 1), (1, ink, 1)], units="userSpaceOnUse", x1=0, y1=ground - 30, x2=0, y2=H)
    out += ggdef + (f'<path d="M-40 {ground} C 400 {ground - 40}, 900 {ground + 20}, 1300 {ground - 20} S 1800 {ground - 30}, 1960 {ground} '
                    f'V{H + 20} H-40 Z" fill="url(#{ggid})"/>')
    for _ in range(120):
        px, py = r.uniform(0, W), r.uniform(ground + 10, H)
        pr = r.uniform(4, 12) * (0.6 + (py - ground) / (H - ground))
        out += (f'<ellipse cx="{px:.0f}" cy="{py:.0f}" rx="{pr * 1.3:.1f}" ry="{pr:.1f}" fill="{r.choice(["#8a6a3a", "#6a4e2a", lo, mid])}" '
                f'opacity="0.55"/>')
    out += (f'<path d="M-40 {ground} C 400 {ground - 40}, 900 {ground + 20}, 1300 {ground - 20} S 1800 {ground - 30}, 1960 {ground}" '
            f'stroke="#ffffff" stroke-width="6" fill="none" opacity="0.4"/>')
    if drops:
        for k, (dx, dr) in enumerate([(r.uniform(120, 320), 70), (r.uniform(1560, 1800), 95)]):
            out += _micro_drop(dx, ground + 10 - dr * 0.85, dr)
    return out


def _micro_drop(x, y, r):
    """A giant water drop resting on the ground (seen at water-bear size): a clear glossy dome."""
    g, d = radial([(0, "#ffffff", 0.9), (0.45, "#dff6ff", 0.55), (0.85, "#8fd0ff", 0.55), (1, "#4a9ad8", 0.8)], cx=0.38, cy=0.3, r=0.8)
    return (d + f'<ellipse cx="{x:.0f}" cy="{y + r * 0.8:.0f}" rx="{r * 1.05:.0f}" ry="{r * 0.18:.0f}" fill="#2a6aa0" opacity="0.2"/>'
            f'<path d="M{x - r:.0f} {y + r * 0.8:.0f} C {x - r:.0f} {y - r * 0.6:.0f}, {x + r:.0f} {y - r * 0.6:.0f}, {x + r:.0f} {y + r * 0.8:.0f} Z" '
            f'fill="url(#{g})" stroke="#4a9ad8" stroke-width="4"/>'
            f'<ellipse cx="{x - r * 0.4:.0f}" cy="{y - r * 0.05:.0f}" rx="{r * 0.16:.0f}" ry="{r * 0.3:.0f}" fill="#ffffff" opacity="0.85" '
            f'transform="rotate(30 {x - r * 0.4:.0f} {y - r * 0.05:.0f})"/>'
            f'<circle cx="{x + r * 0.35:.0f}" cy="{y + r * 0.45:.0f}" r="{r * 0.07:.0f}" fill="#ffffff" opacity="0.7"/>')


def microscope_pro(x, y, s=1.0, color="#38c8ff", light=True):
    """A friendly glossy school microscope standing on a table, seen from the side: base, curved arm, a stage with a
    glass slide, lenses pointing down at it and the eyepiece tilted up and back. (x, y) = bottom centre of the base;
    ~600 px tall at s=1. The stage and lenses face right."""
    line = "#1f2a4a"
    cg, cdef = linear([(0, _shade(color, 0.35), 1), (0.5, color, 1), (1, _shade(color, -0.3), 1)], x1=0, y1=0, x2=1, y2=0)
    mg, mdef = linear([(0, "#f4f6ff", 1), (0.5, "#c9d2e8", 1), (1, "#8f98b8", 1)], x1=0, y1=0, x2=1, y2=0)
    dg, ddef = linear([(0, "#4a5478", 1), (1, "#1f2a4a", 1)])
    st = f'stroke="{line}" stroke-width="9" stroke-linejoin="round"'
    g = (f'<ellipse cx="0" cy="6" rx="230" ry="26" fill="#000000" opacity="0.22"/>'
         # eyepiece tube (behind the head), tilted up and back
         f'<g transform="rotate(-32 -40 -470)"><rect x="-80" y="-640" width="80" height="190" rx="18" fill="url(#{mg})" {st}/>'
         f'<rect x="-96" y="-676" width="112" height="50" rx="16" fill="url(#{dg})" {st}/>'
         f'<rect x="-66" y="-620" width="14" height="150" rx="7" fill="#ffffff" opacity="0.5"/></g>'
         # base
         f'<rect x="-200" y="-70" width="400" height="70" rx="30" fill="url(#{dg})" {st}/>'
         f'<rect x="-180" y="-60" width="200" height="14" rx="7" fill="#ffffff" opacity="0.25"/>'
         # curved arm from the base up to the head
         f'<path d="M-150 -70 C -190 -200, -170 -360, -60 -440 L 0 -380 C -90 -320, -100 -190, -70 -70 Z" fill="url(#{cg})" {st}/>'
         f'<path d="M-150 -110 C -170 -210, -150 -320, -90 -390" stroke="#ffffff" stroke-width="10" fill="none" opacity="0.4" stroke-linecap="round"/>'
         # head
         f'<rect x="-90" y="-500" width="230" height="110" rx="40" fill="url(#{cg})" {st}/>'
         f'<path d="M-60 -480 H100" stroke="#ffffff" stroke-width="10" opacity="0.4" stroke-linecap="round"/>'
         # nosepiece and two lenses pointing down at the slide
         f'<path d="M30 -392 H150 L 135 -360 H45 Z" fill="url(#{mg})" {st}/>'
         f'<rect x="58" y="-362" width="34" height="66" rx="8" fill="url(#{mg})" {st}/>'
         f'<rect x="104" y="-362" width="30" height="44" rx="8" fill="url(#{mg})" {st} transform="rotate(-14 119 -362)"/>'
         # stage, slide, clip
         f'<rect x="-60" y="-270" width="290" height="34" rx="12" fill="url(#{dg})" {st}/>'
         f'<rect x="10" y="-287" width="180" height="20" rx="6" fill="#dff6ff" stroke="#4a9ad8" stroke-width="5"/>'
         f'<circle cx="75" cy="-277" r="7" fill="#8fd66b"/>'
         f'<path d="M150 -290 L200 -296" stroke="#c9d2e8" stroke-width="9" stroke-linecap="round"/>'
         # focus knob
         f'<circle cx="-118" cy="-250" r="46" fill="url(#{mg})" {st}/><circle cx="-118" cy="-250" r="17" fill="{line}" opacity="0.6"/>')
    if light:
        lgid, ldef = radial([(0, "#fffbe0", 1), (0.5, "#ffe066", 0.8), (1, "#ffe066", 0)])
        g += (ldef + f'<path d="M75 -236 V-70" stroke="{line}" stroke-width="12"/><path d="M75 -236 V-70" stroke="#8f98b8" stroke-width="5"/>'
              f'<circle cx="75" cy="-185" r="50" fill="url(#{lgid})"/><circle cx="75" cy="-185" r="18" fill="#fff6c2" stroke="{line}" stroke-width="6"/>')
    return cdef + mdef + ddef + f'<g transform="translate({x} {y}) scale({s})">{g}</g>'


def petri_dish_pro(x, y, r=300, inside="", water=True, lid=False):
    """A round glass lab dish seen from a little above. `inside` is SVG in the dish's own coordinates (centre 0,0,
    an ellipse r wide and r*0.42 tall), clipped to the dish. (x, y) = centre of the dish floor."""
    ry = r * 0.42
    wall = r * 0.16
    cid = _id("dish")
    wg, wdef = radial([(0, "#dff6ff", 0.9), (0.7, "#a8dcff", 0.7), (1, "#6fb8f0", 0.8)], cx=0.45, cy=0.4, r=0.7)
    g = (f'<ellipse cx="0" cy="{wall * 0.6:.0f}" rx="{r * 1.06:.0f}" ry="{ry * 1.1:.0f}" fill="#000000" opacity="0.18"/>'
         f'<ellipse cx="0" cy="0" rx="{r:.0f}" ry="{ry:.0f}" fill="#eef8ff" stroke="#6a9ac8" stroke-width="6"/>')
    if water:
        g += f'<ellipse cx="0" cy="0" rx="{r * 0.96:.0f}" ry="{ry * 0.94:.0f}" fill="url(#{wg})"/>'
    g += (f'<clipPath id="{cid}"><ellipse cx="0" cy="0" rx="{r * 0.95:.0f}" ry="{ry * 0.92:.0f}"/></clipPath>'
          f'<g clip-path="url(#{cid})">{inside}</g>'
          # front wall of the dish
          f'<path d="M{-r:.0f} 0 A {r:.0f} {ry:.0f} 0 0 0 {r:.0f} 0 L {r:.0f} {wall:.0f} A {r:.0f} {ry:.0f} 0 0 1 {-r:.0f} {wall:.0f} Z" '
          f'fill="#cfeaff" opacity="0.55" stroke="#6a9ac8" stroke-width="6" stroke-linejoin="round"/>'
          f'<path d="M{-r * 0.75:.0f} {ry * 0.8:.0f} A {r:.0f} {ry:.0f} 0 0 0 {-r * 0.2:.0f} {ry * 1.08:.0f}" stroke="#ffffff" stroke-width="8" '
          f'fill="none" opacity="0.8" stroke-linecap="round"/>'
          f'<path d="M{r * 0.3:.0f} {-ry * 0.98:.0f} A {r:.0f} {ry:.0f} 0 0 1 {r * 0.8:.0f} {-ry * 0.6:.0f}" stroke="#ffffff" stroke-width="8" '
          f'fill="none" opacity="0.7" stroke-linecap="round"/>')
    if lid:
        g += (f'<ellipse cx="0" cy="{-wall * 0.6:.0f}" rx="{r * 1.03:.0f}" ry="{ry * 1.03:.0f}" fill="#eef8ff" opacity="0.35" stroke="#6a9ac8" '
              f'stroke-width="5"/>')
    return wdef + f'<g transform="translate({x} {y})">{g}</g>'


def freezer_pro(x, y, s=1.0, color="#eaf4ff", accent="#38c8ff", frost=True, face=None, open_=False):
    """A friendly upright lab freezer with frosty corners. (x, y) = bottom centre; ~520 px tall at s=1.
    open_=True swings the door open to show icy shelves."""
    line = "#2a4a7a"
    bg, bdef = linear([(0, "#ffffff", 1), (0.5, color, 1), (1, _shade(color, -0.18), 1)], x1=0, y1=0, x2=1, y2=0)
    st = f'stroke="{line}" stroke-width="9" stroke-linejoin="round"'
    g = (f'<ellipse cx="0" cy="6" rx="200" ry="22" fill="#000000" opacity="0.22"/>'
         f'<rect x="-170" y="-520" width="340" height="520" rx="36" fill="url(#{bg})" {st}/>')
    if open_:
        g += (f'<rect x="-145" y="-495" width="290" height="470" rx="20" fill="#cfe8ff" stroke="{line}" stroke-width="6"/>'
              + "".join(f'<path d="M-145 {yy} H145" stroke="#8fb8e0" stroke-width="10"/>' for yy in (-370, -250, -130))
              + f'<path d="M170 -500 L 300 -540 L 300 20 L 170 -20 Z" fill="url(#{bg})" {st}/>')
    else:
        g += (f'<path d="M-170 -360 H170" stroke="{line}" stroke-width="7"/>'
              f'<rect x="110" y="-470" width="26" height="80" rx="13" fill="{accent}" stroke="{line}" stroke-width="6"/>'
              f'<rect x="110" y="-300" width="26" height="140" rx="13" fill="{accent}" stroke="{line}" stroke-width="6"/>'
              f'<path d="M-140 -480 V-140" stroke="#ffffff" stroke-width="16" opacity="0.6" stroke-linecap="round"/>')
        g += snowflake_pro(-20, -440, 46, "stellar", 3, "ice")
    if frost:
        for cx_, cy_, rot in ((-170, -520, 0), (170, -520, 90), (-170, 0, -90), (170, 0, 180)):
            g += (f'<path d="M{cx_} {cy_} q {40 if cx_ < 0 else -40} {6 if cy_ < -10 else -6} {70 if cx_ < 0 else -70} {30 if cy_ < -10 else -30} '
                  f'q {-30 if cx_ < 0 else 30} {4 if cy_ < -10 else -4} {-70 if cx_ < 0 else 70} {50 if cy_ < -10 else -50} Z" fill="#ffffff" opacity="0.9"/>')
        g += "".join(sparkle(sx_, sy_, rr_, "#ffffff") for sx_, sy_, rr_ in ((-120, -490, 16), (130, -40, 14), (150, -330, 10)))
    if face and not open_:
        g += cute_face(-10, -250, 1.1, face, line=line, iris="#2f7bff", eye_gap=46, eye_r=26, mouth_y=44)
    return bdef + f'<g transform="translate({x} {y}) scale({s})">{g}</g>'


def test_box_pro(x, y, w=360, h=260, inside="", lid="#8a93b3", glow=None):
    """A glass lab test box (a little sealed chamber) in gentle perspective. `inside` is SVG in the box's own
    coordinates (front window from -w/2..w/2, -h..0), clipped to the window. (x, y) = bottom centre of the front."""
    line = "#2b2f4a"
    d = w * 0.16   # depth of the top face
    cid = _id("tb")
    gg, gdef = linear([(0, "#ffffff", 0.55), (0.35, "#e8f6ff", 0.12), (0.7, "#ffffff", 0.05), (1, "#cfeaff", 0.35)], x1=0, y1=0, x2=1, y2=1)
    g = f'<ellipse cx="{d * 0.5:.0f}" cy="8" rx="{w * 0.62:.0f}" ry="24" fill="#000000" opacity="0.2"/>'
    if glow:
        rg, rdef = radial([(0, glow, 0.7), (1, glow, 0)])
        g += rdef + f'<ellipse cx="0" cy="{-h / 2:.0f}" rx="{w * 0.8:.0f}" ry="{h * 0.8:.0f}" fill="url(#{rg})"/>'
    g += (f'<path d="M{w / 2:.0f} {-h:.0f} L{w / 2 + d:.0f} {-h - d:.0f} L{w / 2 + d:.0f} {-d:.0f} L{w / 2:.0f} 0 Z" fill="#cfe2f2" opacity="0.8" '
          f'stroke="{line}" stroke-width="7" stroke-linejoin="round"/>'
          f'<clipPath id="{cid}"><rect x="{-w / 2:.0f}" y="{-h:.0f}" width="{w:.0f}" height="{h:.0f}"/></clipPath>'
          f'<rect x="{-w / 2:.0f}" y="{-h:.0f}" width="{w:.0f}" height="{h:.0f}" fill="#eef8ff"/>'
          f'<g clip-path="url(#{cid})">{inside}</g>'
          f'<rect x="{-w / 2:.0f}" y="{-h:.0f}" width="{w:.0f}" height="{h:.0f}" fill="url(#{gg})" stroke="{line}" stroke-width="8"/>'
          f'<path d="M{-w / 2:.0f} {-h:.0f} L{-w / 2 + d:.0f} {-h - d:.0f} L{w / 2 + d:.0f} {-h - d:.0f} L{w / 2:.0f} {-h:.0f} Z" fill="{lid}" '
          f'stroke="{line}" stroke-width="7" stroke-linejoin="round"/>'
          f'<path d="M{-w * 0.38:.0f} {-h * 0.9:.0f} L{-w * 0.2:.0f} {-h * 0.55:.0f} M{-w * 0.3:.0f} {-h * 0.92:.0f} L{-w * 0.24:.0f} {-h * 0.8:.0f}" '
          f'stroke="#ffffff" stroke-width="10" opacity="0.7" stroke-linecap="round"/>'
          f'<rect x="{-w * 0.08:.0f}" y="{-h - d * 0.75:.0f}" width="{w * 0.16:.0f}" height="{d * 0.4:.0f}" rx="6" fill="{_shade(lid, -0.3)}"/>')
    return gdef + f'<g transform="translate({x} {y})">{g}</g>'


def mars_globe(x, y, r=200, seed=5, face=None, glow=True, look=(0, 0)):
    """Mars as a glossy rusty-red ball with darker patches, craters and a white polar cap."""
    rr = random.Random(seed)
    mg, mdef = radial([(0, "#ffb07a", 1), (0.55, "#e0683a", 1), (1, "#8a2e18", 1)], cx=0.38, cy=0.32, r=0.8)
    cid = _id("mg")
    out = mdef
    if glow:
        gg, gdef = radial([(0, "#ff9a6a", 0), (0.66, "#ff9a6a", 0.0), (0.74, "#ff9a6a", 0.35), (1, "#ff9a6a", 0)])
        out += gdef + f'<circle cx="{x}" cy="{y}" r="{r * 1.35:.0f}" fill="url(#{gg})"/>'
    inner = f'<circle cx="{x}" cy="{y}" r="{r}" fill="url(#{mg})"/>'
    for _ in range(6):
        px, py = x + rr.uniform(-0.7, 0.7) * r, y + rr.uniform(-0.4, 0.6) * r
        inner += (f'<ellipse cx="{px:.0f}" cy="{py:.0f}" rx="{r * rr.uniform(0.18, 0.4):.0f}" ry="{r * rr.uniform(0.08, 0.16):.0f}" '
                  f'fill="#7a2a14" opacity="0.35" transform="rotate({rr.uniform(-25, 25):.0f} {px:.0f} {py:.0f})"/>')
    for _ in range(7):
        px, py = x + rr.uniform(-0.7, 0.7) * r, y + rr.uniform(-0.6, 0.7) * r
        cr = r * rr.uniform(0.04, 0.09)
        inner += (f'<circle cx="{px:.0f}" cy="{py:.0f}" r="{cr:.1f}" fill="#b8481f" opacity="0.6"/>'
                  f'<path d="M{px - cr:.0f} {py:.0f} A {cr:.1f} {cr:.1f} 0 0 1 {px + cr:.0f} {py:.0f}" stroke="#ffc09a" stroke-width="{max(2, r * 0.015):.1f}" fill="none" opacity="0.6"/>')
    inner += f'<ellipse cx="{x - r * 0.1:.0f}" cy="{y - r * 0.93:.0f}" rx="{r * 0.4:.0f}" ry="{r * 0.16:.0f}" fill="#ffffff" opacity="0.95"/>'
    inner += f'<ellipse cx="{x - r * 0.42:.0f}" cy="{y - r * 0.45:.0f}" rx="{r * 0.2:.0f}" ry="{r * 0.1:.0f}" fill="#ffffff" opacity="0.45" transform="rotate(-35 {x - r * 0.42:.0f} {y - r * 0.45:.0f})"/>'
    out += f'<clipPath id="{cid}"><circle cx="{x}" cy="{y}" r="{r}"/></clipPath><g clip-path="url(#{cid})">{inner}</g>'
    out += f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="#6a200e" stroke-width="{max(4, r * 0.035):.1f}"/>'
    if face:
        out += cute_face(x, y - r * 0.05, r / 200, face, line="#6a200e", iris="#c0501f", look=look, eye_gap=52, eye_r=28, mouth_y=48)
    return out


# ================================================================ GLOW WORLD (Dec 2026, animals-that-glow-under-UV video)
# Reusable pieces: squirrel_pro() (flying, gray, fox, red; sit or glide; palettes day / uv (glows pink) / dim (a squirrel
# that does NOT glow, seen under UV) / silhouette), platypus_pro() (walk or swim; day / uv / silhouette), puffin_pro()
# (day / uv / silhouette, optional tiny sunglasses), tree_frog_pro() (polka / uv / silhouette), dwarf_porcupine_pro()
# (sit or climb; day / uv / silhouette, feet_glow), uv_flashlight_pro() with uv_beam(), firefly_pro(), bumblebee_pro(),
# night_forest_pro() (night / uv / dusk), bird_feeder_pro(), specimen_cabinet_pro(), neon() (an outer glow for any fragment).

def neon(frag, color, std=14, opacity=0.85):
    """Wrap a fragment in a soft outer glow of `color` (the look of something fluorescing under UV light)."""
    fid, fdef = glow_filter(std, color, opacity)
    return fdef + f'<g filter="url(#{fid})">{frag}</g>'


def uv_beam(x, y, ang=0, length=700, spread=16, width=60, color="#b98cff", opacity=0.5):
    """A soft violet flashlight beam starting at (x, y) (the lens), pointing at angle `ang` degrees (0 = right)."""
    a = math.radians(ang)
    h = width / 2
    far = h + length * math.tan(math.radians(spread))
    gid, gdef = linear([(0, color, opacity), (0.55, color, opacity * 0.45), (1, color, 0)], x1=0, y1=0, x2=1, y2=0)
    g = (f'<path d="M0 {-h} L{length} {-far:.0f} Q {length + far * 0.25:.0f} 0 {length} {far:.0f} L0 {h} Z" fill="url(#{gid})"/>'
         f'<path d="M0 {-h * 0.5} L{length * 0.8:.0f} {-far * 0.35:.0f} L{length * 0.8:.0f} {far * 0.35:.0f} L0 {h * 0.5} Z" fill="url(#{gid})" opacity="0.7"/>')
    return gdef + f'<g transform="translate({x} {y}) rotate({math.degrees(a):.1f})">{g}</g>'


def uv_flashlight_pro(x, y, s=1.0, rot=0, on=True, beam=700, spread=16, body="#3a3f5c", band="#8a5cf0"):
    """A chunky UV flashlight ('black light'). (x, y) = the lens; it points along `rot` degrees (0 = right).
    on=True draws the violet beam and a glowing lens; on=False shows a dark lens and an OFF switch."""
    lg, ldef = radial([(0, "#ffffff", 1), (0.35, "#e0c8ff", 1), (1, "#8a4cff", 1)] if on else
                      [(0, "#6a6f90", 1), (1, "#2a2e48", 1)], cx=0.4, cy=0.4, r=0.7)
    bg_, bdef = linear([(0, _shade(body, 0.35), 1), (0.5, body, 1), (1, _shade(body, -0.35), 1)])
    out = ldef + bdef
    g = (f'<rect x="-330" y="-34" width="250" height="68" rx="20" fill="url(#{bg_})" stroke="#15182b" stroke-width="7"/>'
         + "".join(f'<path d="M{-300 + k * 34} -30 V30" stroke="#15182b" stroke-width="5" opacity="0.35"/>' for k in range(5))
         + f'<path d="M-90 -40 L-20 -56 H8 V56 H-20 L-90 40 Z" fill="url(#{bg_})" stroke="#15182b" stroke-width="7" stroke-linejoin="round"/>'
         f'<rect x="-120" y="-36" width="30" height="72" rx="8" fill="{band}" stroke="#15182b" stroke-width="6"/>'
         f'<ellipse cx="8" cy="0" rx="14" ry="56" fill="url(#{lg})" stroke="#15182b" stroke-width="6"/>'
         f'<path d="M-310 -22 H-110" stroke="#ffffff" stroke-width="7" opacity="0.3" stroke-linecap="round"/>'
         f'<rect x="-230" y="-52" width="54" height="22" rx="9" fill="{"#7dff9a" if on else "#ff5a6e"}" stroke="#15182b" stroke-width="5"/>')
    if on:
        g = uv_beam(0, 0, 0, beam / s, spread, 70) + g + neon(f'<ellipse cx="8" cy="0" rx="10" ry="48" fill="#f2e6ff"/>', "#b98cff", 14, 0.9)
    return out + f'<g transform="translate({x} {y}) rotate({rot}) scale({s})">{g}</g>'


SQ = {
    "flying": dict(light="#ddd0bf", base="#a08e7c", dark="#6b5a4b", line="#3e3128", belly="#fbf6ec", ear="#f2c4c4",
                   nose="#e88a9a", iris="#2a1a10", tail="#94826f", tip="#6b5a4b", glow=None),
    "gray": dict(light="#e6e9f0", base="#9ca2b2", dark="#666c80", line="#34384a", belly="#f6f6f8", ear="#f0c0c4",
                 nose="#d98a9a", iris="#4a2a14", tail="#a8adbb", tip="#eceef4", glow=None),
    "fox": dict(light="#f2c48a", base="#c8803e", dark="#8a4e20", line="#4a2810", belly="#f7d9a8", ear="#f0b8a0",
                nose="#c46a6a", iris="#4a2a14", tail="#c27a36", tip="#ecb26a", glow=None),
    "red": dict(light="#f5a878", base="#d0602c", dark="#93391a", line="#4f1e0c", belly="#fff4e8", ear="#f4b4a0",
                nose="#c45a5a", iris="#3a1a0c", tail="#c4562a", tip="#9a3a18", glow=None),
    "uv": dict(light="#ffe6fb", base="#ff74da", dark="#c8279f", line="#7a1068", belly="#ffd6f6", ear="#ffb6ee",
               nose="#ffa6e2", iris="#3a0a40", tail="#ff5fd2", tip="#ffb0ec", glow="#ff4fd0"),
    "dim": dict(light="#5c5686", base="#3e3a66", dark="#2a2648", line="#15122b", belly="#4c4776", ear="#4c4776",
                nose="#4c4776", iris="#120f24", tail="#3c3864", tip="#4a4572", glow=None),
}


def squirrel_pro(x, y, s=1.0, kind="flying", palette="day", face="happy", pose="sit", flip=False, look=(0, 0), shadow=True):
    """An original cute squirrel, three-quarter view facing right. kind: flying (big dark eyes, flat tail, a furry
    gliding flap along its side), gray, fox, red (bushy tails). palette: day (its real colours), uv (fluorescent pink,
    the flying squirrel under a UV light), dim (a squirrel that does not glow, seen under UV light), silhouette.
    pose: sit ((x, y) = ground under it, ~450 px tall at s=1) or glide (seen from below, limbs out and the flap
    stretched like a cape; (x, y) = its middle, ~560 px wide)."""
    sil = palette == "silhouette"
    if sil:
        P = _sil(SQ[kind]); P["glow"] = None
    elif palette in ("uv", "dim"):
        P = dict(SQ[palette])
    else:
        P = SQ[kind]
    flying = kind == "flying"
    line = P["line"]
    bg_, bdef = radial([(0, P["light"], 1), (0.55, P["base"], 1), (1, P["dark"], 1)], cx=0.38, cy=0.3, r=0.85)
    tg, tdef = radial([(0, P["light"], 1), (0.6, P["tail"], 1), (1, P["dark"], 1)], cx=0.5, cy=0.35, r=0.8)
    fill = P["base"] if sil else f"url(#{bg_})"
    tfill = P["base"] if sil else f"url(#{tg})"
    st = f'stroke="{line}" stroke-width="8" stroke-linejoin="round"'
    eye_r = 31 if flying else 24
    iris = P["iris"]

    def head(hx, hy, front=False):
        h = ""
        for ex, ey in ((-46, -84), (50, -92)):
            h += f'<ellipse cx="{ex}" cy="{ey}" rx="30" ry="40" fill="{fill}" {st} transform="rotate({-20 if ex < 0 else 18} {ex} {ey})"/>'
            if not sil:
                h += f'<ellipse cx="{ex}" cy="{ey + 4}" rx="16" ry="25" fill="{P["ear"]}" transform="rotate({-20 if ex < 0 else 18} {ex} {ey})"/>'
        if kind == "red" and not sil:
            h += f'<path d="M-54 -112 l -6 -30 l 16 22 Z M58 -120 l 6 -30 l -16 22 Z" fill="{P["dark"]}"/>'
        hd = "M-104 6 C -112 -60, -60 -98, 0 -98 C 66 -98, 112 -62, 108 4 C 104 58, 60 90, 0 92 C -60 90, -100 58, -104 6 Z"
        h += f'<path d="{hd}" fill="{fill}" {st}/>'
        if sil:
            return f'<g transform="translate({hx} {hy})">{h}</g>'
        mx = 0 if front else 30
        h += (f'<ellipse cx="{mx}" cy="40" rx="70" ry="46" fill="{P["belly"]}" opacity="0.95"/>'
              f'<path d="M-70 -70 C -40 -90, 20 -92, 50 -80" stroke="#ffffff" stroke-width="10" fill="none" opacity="0.45" stroke-linecap="round"/>')
        if kind == "red":
            for ex in (-40 + mx * 0.6, 44 + mx * 0.6):
                h += f'<circle cx="{ex}" cy="-6" r="{eye_r + 9}" fill="{P["belly"]}" opacity="0.9"/>'
        h += cute_face(mx * 0.6, -6, 1.0, face, line=line, iris=iris, look=look, eye_gap=42, eye_r=eye_r, mouth_y=58, blush="#ff9fb8",
                       mouth=False)
        h += (f'<ellipse cx="{mx * 0.8:.0f}" cy="30" rx="15" ry="11" fill="{P["nose"]}" stroke="{line}" stroke-width="4"/>'
              f'<ellipse cx="{mx * 0.8 - 4:.0f}" cy="26" rx="5" ry="3" fill="#ffffff" opacity="0.8"/>'
              f'<path d="M{mx * 0.8 - 16:.0f} 48 Q {mx * 0.8 - 8:.0f} 58 {mx * 0.8:.0f} 46 Q {mx * 0.8 + 8:.0f} 58 {mx * 0.8 + 16:.0f} 48" '
              f'stroke="{line}" stroke-width="5" fill="none" stroke-linecap="round"/>')
        wc = "#ffffff" if palette not in ("uv",) else "#ffe6fb"
        for sgn in (-1, 1):
            for k in range(2):
                h += (f'<path d="M{mx * 0.8 + sgn * 26:.0f} {36 + k * 10} q {sgn * 40} {-8 + k * 10} {sgn * 74} {-4 + k * 18}" '
                      f'stroke="{wc}" stroke-width="3" fill="none" opacity="0.7" stroke-linecap="round"/>')
        return f'<g transform="translate({hx} {hy})">{h}</g>'

    g = ""
    if pose == "sit":
        if shadow:
            g += ground_shadow(-30, 4, 470, 40, 0.3, "#3a2a2a")
        # tail behind the body, rising and curling over the back
        c = bez_pts((-60, -40), (-250, -30), (-300, -250), (-200, -360), 14)
        c += bez_pts((-200, -360), (-150, -420), (-70, -420), (-60, -380), 6)[1:]
        n = len(c)
        if flying:
            widths = [70 + 70 * math.sin(math.pi * min(1, i / (n * 0.9))) for i in range(n)]
        else:
            widths = [80 + 110 * math.sin(math.pi * min(1, i / (n * 0.85))) ** 0.7 for i in range(n)]
        widths[-1] *= 0.6
        pts = ribbon(c, widths)
        g += f'<path d="{fluffy(pts, 0.18 if flying else 0.3, 2)}" fill="{tfill}" {st}/>'
        if not sil:
            g += f'<path d="{smooth_d([(px + 10, py) for px, py in c[2:-3:2]], closed=False)}" stroke="#ffffff" stroke-width="12" fill="none" opacity="0.35" stroke-linecap="round"/>'
            if not flying:
                g += f'<path d="{fluffy(ribbon(c[-6:], [w * 0.8 for w in widths[-6:]]), 0.3, 1)}" fill="{P["tip"]}" opacity="0.55"/>'
        body = [(-110, -40), (-132, -130), (-104, -222), (-34, -272), (48, -270), (102, -220), (118, -130), (98, -52), (40, -12), (-40, -6)]
        g += f'<path d="{smooth_d(body)}" fill="{fill}" {st}/>'
        if not sil:
            belly = [(4, -236), (62, -222), (88, -150), (74, -62), (24, -30), (-14, -84), (-20, -176)]
            g += f'<path d="{smooth_d(belly)}" fill="{P["belly"]}" opacity="0.95"/>'
            g += f'<path d="M-108 -150 C -100 -210, -60 -250, -10 -262" stroke="#ffffff" stroke-width="12" fill="none" opacity="0.4" stroke-linecap="round"/>'
            if flying:  # the folded gliding flap: a soft furry fold along the side
                g += (f'<path d="M70 -150 C 20 -120, -50 -96, -112 -70" stroke="{P["dark"]}" stroke-width="7" fill="none" opacity="0.4" stroke-linecap="round"/>'
                      f'<path d="M70 -142 C 20 -112, -50 -88, -112 -62" stroke="{P["belly"]}" stroke-width="5" fill="none" opacity="0.6" stroke-linecap="round"/>')
        # thigh and long hind foot
        g += f'<path d="M-118 -60 C -130 -140, -40 -160, -6 -100 C 14 -62, -10 -20, -60 -16 C -96 -14, -114 -30, -118 -60 Z" fill="{fill}" {st}/>'
        g += f'<path d="M-70 -6 C -40 -30, 40 -30, 76 -12 C 86 -2, 70 8, 40 6 L -60 6 C -76 6, -80 0, -70 -6 Z" fill="{fill}" {st}/>'
        # little arms held in front of the chest, paws together
        for ax, ay in ((58, -226), (92, -214)):
            arm = f"M{ax} {ay} C {ax + 10} {ay + 24}, {ax + 16} {ay + 44}, {ax + 26} {ay + 62}"
            g += (f'<path d="{arm}" stroke="{line}" stroke-width="38" fill="none" stroke-linecap="round"/>'
                  f'<path d="{arm}" stroke="{P["base"] if sil else P["light"]}" stroke-width="24" fill="none" stroke-linecap="round"/>')
            if not sil:
                g += f'<path d="M{ax + 18} {ay + 66} l 4 -10 M{ax + 28} {ay + 68} l 2 -12" stroke="{line}" stroke-width="4" stroke-linecap="round"/>'
        g += head(52, -330)
    else:  # glide: seen from below, flap stretched between wrists and ankles
        wr, an = (-262, -176), (-226, 178)
        flap = (f"M-56 -150 Q -150 -118 {wr[0]} {wr[1]} Q -180 0 {an[0]} {an[1]} Q -130 120 -46 150 L 46 150 "
                f"Q 130 120 {-an[0]} {an[1]} Q 180 0 {-wr[0]} {wr[1]} Q 150 -118 56 -150 Z")
        c = bez_pts((0, 120), (10, 220), (-10, 330), (0, 440), 12)
        widths = [70 + 70 * math.sin(math.pi * i / 12) for i in range(13)]
        widths[-1] *= 0.6
        g += f'<path d="{fluffy(ribbon(c, widths), 0.16 if flying else 0.3, 2)}" fill="{tfill}" {st}/>'
        g += f'<path d="{flap}" fill="{fill}" {st}/>'
        if not sil:
            for sx_ in (-1, 1):  # furry fringe on the outer edges and the limbs inside the flap
                g += (f'<path d="M{sx_ * (-wr[0] - 14)} {wr[1] + 22} Q {sx_ * 172} 0 {sx_ * (-an[0] - 12)} {an[1] - 22}" stroke="{P["belly"]}" stroke-width="9" fill="none" opacity="0.7" stroke-linecap="round"/>'
                      f'<path d="M{sx_ * 60} -90 L{sx_ * (-wr[0] - 20)} {wr[1] + 8}" stroke="{P["dark"]}" stroke-width="16" opacity="0.35" stroke-linecap="round"/>'
                      f'<path d="M{sx_ * 60} 100 L{sx_ * (-an[0] - 18)} {an[1] - 8}" stroke="{P["dark"]}" stroke-width="16" opacity="0.35" stroke-linecap="round"/>')
        g += f'<ellipse cx="0" cy="10" rx="96" ry="150" fill="{fill}" {st}/>'
        if not sil:
            g += f'<ellipse cx="0" cy="20" rx="64" ry="118" fill="{P["belly"]}" opacity="0.95"/>'
        for sx_ in (-1, 1):  # paws at the wrists and ankles
            g += f'<ellipse cx="{sx_ * (-wr[0] + 4)}" cy="{wr[1] - 6}" rx="22" ry="18" fill="{fill}" {st}/>'
            g += f'<ellipse cx="{sx_ * (-an[0] + 4)}" cy="{an[1] + 10}" rx="20" ry="26" fill="{fill}" {st}/>'
        g += head(0, -190, front=True)
    if P.get("glow"):
        g = neon(g, P["glow"], 16, 0.8)
    sx = -s if flip else s
    return bdef + tdef + f'<g transform="translate({x} {y}) scale({sx} {s})">{g}</g>'


PLATY = {
    "day": dict(light="#c69a6c", base="#7d5636", dark="#4e3220", line="#2b1a0e", belly="#c9a07a", bill="#4b5062",
                bill_light="#8a90a6", bill_line="#1f222c", foot="#6e5a54", iris="#2a1a10", glow=None),
    "uv": dict(light="#dcfff6", base="#3ce8c6", dark="#0e9488", line="#065656", belly="#a6fff0", bill="#2e2a52",
               bill_light="#5a5490", bill_line="#151230", foot="#3a3466", iris="#2a1a10", glow="#22ffd0"),
}


def platypus_pro(x, y, s=1.0, palette="day", face="happy", pose="walk", flip=False, look=(0, 0), shadow=True):
    """An original cute platypus, side view facing right: duck-like bill, flat beaver-like tail, webbed feet.
    (x, y) = ground under its middle; ~700 px long at s=1. palette: day, uv (its blue-green glow under UV light),
    silhouette. pose: walk or swim (tilted, feet paddling back; use face='joy' for eyes closed under water)."""
    sil = palette == "silhouette"
    P = dict(_sil(PLATY["day"])) if sil else PLATY[palette]
    if sil:
        P["glow"] = None
    line = P["line"]
    bg_, bdef = radial([(0, P["light"], 1), (0.55, P["base"], 1), (1, P["dark"], 1)], cx=0.4, cy=0.25, r=0.85)
    bl, bldef = linear([(0, P["bill_light"], 1), (1, P["bill"], 1)])
    fill = P["base"] if sil else f"url(#{bg_})"
    bfill = P["bill"] if sil else f"url(#{bl})"
    st = f'stroke="{line}" stroke-width="8" stroke-linejoin="round"'
    bst = f'stroke="{P["bill_line"]}" stroke-width="7" stroke-linejoin="round"'
    g = ""
    if shadow and pose == "walk":
        g += ground_shadow(0, 4, 620, 40, 0.3, "#3a2a2a")
    swim = pose == "swim"

    def leg(lx, near=True):
        col = P["foot"] if near else _shade(P["foot"], -0.25) if not sil else SIL
        if swim:
            limb = f"M{lx} -50 C {lx - 30} -20, {lx - 70} 0, {lx - 100} 10"
            fan = (f"M{lx - 96} -4 C {lx - 120} -14, {lx - 160} -6, {lx - 178} 10 L{lx - 170} 22 L{lx - 186} 32 L{lx - 168} 40 "
                   f"L{lx - 176} 54 C {lx - 150} 46, {lx - 120} 34, {lx - 96} 22 Z")
        else:
            limb = f"M{lx} -60 C {lx + 2} -36, {lx + 6} -20, {lx + 12} -10"
            fan = (f"M{lx - 8} -8 C {lx + 10} -24, {lx + 52} -24, {lx + 74} -10 L{lx + 82} 2 L{lx + 64} 2 L{lx + 58} 12 L{lx + 42} 4 "
                   f"L{lx + 30} 12 L{lx + 16} 4 L{lx - 2} 8 Z")
        return (f'<path d="{limb}" stroke="{line}" stroke-width="44" fill="none" stroke-linecap="round"/>'
                f'<path d="{limb}" stroke="{P["base"] if sil else P["dark"] if not near else P["base"]}" stroke-width="30" fill="none" stroke-linecap="round"/>'
                f'<path d="{fan}" fill="{col}" {st}/>')
    g += leg(150, False) + leg(-110, False)
    # tail: flat paddle
    g += f'<path d="M-190 -60 C -240 -110, -340 -110, -370 -70 C -380 -40, -330 -10, -270 -14 C -230 -18, -200 -30, -186 -40 Z" fill="{fill}" {st}/>'
    if not sil:
        g += f'<path d="M-230 -88 C -280 -96, -330 -90, -352 -72" stroke="#ffffff" stroke-width="9" fill="none" opacity="0.35" stroke-linecap="round"/>'
        for k in range(4):
            g += f'<path d="M{-330 + k * 30} -60 l 14 -8" stroke="{P["dark"]}" stroke-width="5" opacity="0.5" stroke-linecap="round"/>'
    body = [(-210, -46), (-196, -128), (-100, -178), (40, -180), (120, -166), (176, -180), (234, -156), (258, -104), (232, -50), (140, -18),
            (-40, -10), (-170, -18)]
    g += f'<path d="{smooth_d(body)}" fill="{fill}" {st}/>'
    if not sil:
        g += f'<path d="{smooth_d([(-150, -40), (-40, -30), (100, -36), (200, -60), (120, -22), (-40, -16), (-150, -26)])}" fill="{P["belly"]}" opacity="0.55"/>'
        g += f'<path d="M-170 -120 C -110 -166, -10 -172, 80 -166" stroke="#ffffff" stroke-width="12" fill="none" opacity="0.4" stroke-linecap="round"/>'
        g += f'<path d="M150 -170 C 180 -184, 214 -176, 236 -158" stroke="#ffffff" stroke-width="9" fill="none" opacity="0.4" stroke-linecap="round"/>'
        for fx_, fy_ in ((-120, -110), (-60, -140), (20, -120), (-20, -80), (90, -130), (60, -80)):
            g += f'<path d="M{fx_} {fy_} q 8 -10 18 -4" stroke="{P["dark"]}" stroke-width="5" fill="none" opacity="0.45" stroke-linecap="round"/>'
    # bill: broad, flat and rounded at the front, like a duck's
    bill = "M240 -146 C 300 -158, 380 -154, 424 -132 C 456 -116, 456 -78, 424 -66 C 380 -54, 300 -56, 240 -68 Z"
    g += f'<path d="{bill}" fill="{bfill}" {bst}/>'
    g += f'<path d="M246 -70 C 300 -58, 380 -54, 418 -64 C 400 -40, 320 -36, 252 -50 Z" fill="{P["bill"]}" {bst}/>'
    if not sil:
        g += (f'<path d="M262 -140 C 320 -148, 380 -142, 418 -124" stroke="#ffffff" stroke-width="8" fill="none" opacity="0.4" stroke-linecap="round"/>'
              f'<ellipse cx="392" cy="-124" rx="8" ry="5" fill="{P["bill_line"]}"/><ellipse cx="414" cy="-118" rx="7" ry="5" fill="{P["bill_line"]}"/>'
              f'<path d="M240 -150 C 226 -120, 226 -92, 240 -64" stroke="{P["dark"]}" stroke-width="16" fill="none" stroke-linecap="round"/>')
        g += cute_face(198, -140, 0.66, face, line=line, iris=P["iris"], look=look, eye_gap=34, eye_r=24, mouth=False, blush="#ff9fb8")
    g += leg(130) + leg(-130)
    if P.get("glow"):
        fur, rest = g, ""
        g = neon(fur, P["glow"], 18, 0.75)
    sx = -s if flip else s
    rot = ' rotate(-10)' if swim else ""
    return bdef + bldef + f'<g transform="translate({x} {y}) scale({sx} {s}){rot}">{g}</g>'


PUFFIN = {
    "day": dict(back="#22243a", back_light="#4a4e72", white="#ffffff", white_shade="#d6dbea", line="#141526",
                bill_base="#7d8fb6", bill_mid="#ff6a2a", bill_tip="#ff3d24", ridge="#ffd23a", ridge_line="#b88a00",
                foot="#ff8a2a", iris="#3a2a1a", glow=None),
    "uv": dict(back="#1d1a40", back_light="#35306a", white="#8a86d4", white_shade="#5c58a8", line="#0f0c26",
               bill_base="#4a4f8c", bill_mid="#5a4890", bill_tip="#4a3a80", ridge="#8affd8", ridge_line="#2aa88a",
               foot="#5a4a8a", iris="#2a1a3a", glow="#4dffc4"),
}


def puffin_pro(x, y, s=1.0, palette="day", face="happy", sunglasses=False, flip=False, look=(0, 0), shadow=True):
    """An original cute Atlantic puffin standing, three-quarter view facing right: black back, white face and belly,
    a big striped bill with two yellow ridges (the parts that glow), orange feet. (x, y) = ground under its feet;
    ~470 px tall at s=1. palette: day, uv (everything dim except the glowing bill ridges), silhouette.
    sunglasses=True gives it tiny round sunglasses."""
    sil = palette == "silhouette"
    P = dict(_sil(PUFFIN["day"])) if sil else PUFFIN[palette]
    if sil:
        P["glow"] = None
    line = P["line"]
    bb, bbdef = radial([(0, P["back_light"], 1), (1, P["back"], 1)], cx=0.35, cy=0.3, r=0.8)
    wg, wgdef = radial([(0, P["white"], 1), (0.7, P["white"], 1), (1, P["white_shade"], 1)], cx=0.45, cy=0.35, r=0.7)
    back = P["back"] if sil else f"url(#{bb})"
    white = P["white"] if sil else f"url(#{wg})"
    st = f'stroke="{line}" stroke-width="8" stroke-linejoin="round"'
    g = ""
    if shadow:
        g += ground_shadow(0, 4, 300, 34, 0.3, "#2a2a3a")
    # feet
    for fx in (-44, 44):
        g += (f'<path d="M{fx - 12} -44 L{fx - 8} -10 L{fx - 56} 2 L{fx - 42} 10 L{fx} 2 L{fx + 42} 10 L{fx + 56} 2 L{fx + 12} -10 L{fx + 16} -44 Z" '
              f'fill="{P["foot"]}" {st}/>')
    body = [(-118, -70), (-126, -200), (-90, -290), (0, -320), (84, -300), (120, -214), (112, -96), (64, -30), (-60, -28)]
    g += f'<path d="{smooth_d(body)}" fill="{back}" {st}/>'
    if not sil:
        belly = [(-30, -250), (40, -262), (96, -214), (104, -110), (62, -42), (-10, -40), (-60, -90), (-66, -180)]
        g += f'<path d="{smooth_d(belly)}" fill="{white}"/>'
        g += (f'<path d="M-120 -180 C -150 -120, -140 -60, -96 -30 C -80 -80, -80 -140, -100 -200 Z" fill="{back}" {st}/>'
              f'<path d="M-104 -250 C -80 -290, -30 -310, 20 -314" stroke="#ffffff" stroke-width="10" fill="none" opacity="0.25" stroke-linecap="round"/>')
    # head
    hx, hy = 30, -380
    g += f'<circle cx="{hx}" cy="{hy}" r="100" fill="{back}" {st}/>'
    if not sil:
        g += f'<path d="M{hx - 40} {hy - 40} C {hx} {hy - 76}, {hx + 70} {hy - 60}, {hx + 92} {hy - 10} C {hx + 96} {hy + 40}, {hx + 60} {hy + 80}, {hx} {hy + 84} C {hx - 50} {hy + 70}, {hx - 70} {hy + 20}, {hx - 40} {hy - 40} Z" fill="{white}"/>'
        g += f'<path d="M{hx - 80} {hy - 50} C {hx - 50} {hy - 92}, {hx + 10} {hy - 100}, {hx + 50} {hy - 86}" stroke="#ffffff" stroke-width="9" fill="none" opacity="0.3" stroke-linecap="round"/>'
    # bill: tall triangle pointing right, bands of colour, two yellow ridges (lamella at the base, rosette at the corner)
    bx = hx + 64
    bill = (f"M{bx} {hy - 72} C {bx + 54} {hy - 58}, {bx + 116} {hy - 14}, {bx + 138} {hy + 18} "
            f"C {bx + 104} {hy + 40}, {bx + 44} {hy + 56}, {bx} {hy + 60} Z")
    g += f'<path d="{bill}" fill="{P["bill_mid"]}" {st}/>'
    ridges = ""
    if not sil:
        cid = _id("pb")
        g += (f'<clipPath id="{cid}"><path d="{bill}"/></clipPath><g clip-path="url(#{cid})">'
              f'<rect x="{bx - 10}" y="{hy - 80}" width="46" height="150" fill="{P["bill_base"]}"/>'
              f'<path d="M{bx + 62} {hy - 70} C {bx + 54} {hy - 10}, {bx + 56} {hy + 20}, {bx + 64} {hy + 70}" stroke="{P["ridge"] if palette == "day" else P["bill_base"]}" stroke-width="7" fill="none" opacity="0.8"/>'
              f'<path d="M{bx + 88} {hy - 60} L{bx + 150} {hy - 60} L{bx + 150} {hy + 70} L{bx + 96} {hy + 70} C {bx + 84} {hy + 20}, {bx + 84} {hy - 20}, {bx + 88} {hy - 60} Z" fill="{P["bill_tip"]}"/>'
              f'<path d="M{bx + 6} {hy - 52} C {bx + 50} {hy - 38}, {bx + 94} {hy - 10}, {bx + 118} {hy + 8}" stroke="#ffffff" stroke-width="7" fill="none" opacity="0.4" stroke-linecap="round"/>'
              f'<path d="M{bx} {hy + 14} C {bx + 40} {hy + 20}, {bx + 84} {hy + 26}, {bx + 132} {hy + 20}" stroke="{line}" stroke-width="5" fill="none" opacity="0.7"/></g>')
        g += f'<path d="{bill}" fill="none" {st}/>'
        # lamella: a yellow strip along the base of the bill; rosette: a little yellow flower at the corner of the mouth
        rx_, ry_ = bx - 6, hy + 18
        ridges = (f'<path d="M{bx - 2} {hy - 68} C {bx + 8} {hy - 24}, {bx + 8} {hy + 24}, {bx - 2} {hy + 56}" stroke="{P["ridge"]}" stroke-width="16" fill="none" stroke-linecap="round"/>'
                  f'<path d="M{bx - 2} {hy - 68} C {bx + 8} {hy - 24}, {bx + 8} {hy + 24}, {bx - 2} {hy + 56}" stroke="{P["ridge_line"]}" stroke-width="3" fill="none" stroke-linecap="round" opacity="0.6"/>'
                  + "".join(f'<circle cx="{rx_ + 12 * math.cos(a):.1f}" cy="{ry_ + 12 * math.sin(a):.1f}" r="9" fill="{P["ridge"]}" stroke="{P["ridge_line"]}" stroke-width="3"/>'
                            for a in [k * 2 * math.pi / 5 for k in range(5)])
                  + f'<circle cx="{rx_}" cy="{ry_}" r="9" fill="{P["ridge"]}"/>')
        if P.get("glow"):
            ridges = neon(ridges, P["glow"], 12, 0.95) + neon(ridges, P["glow"], 26, 0.6)
        g += ridges
        g += cute_face(hx + 34, hy - 18, 0.9, face, line=line, iris=P["iris"], look=look, eye_gap=30, eye_r=20, mouth=False, blush="#ff9fb8")
        # the little grey triangle above and line behind each eye
        g += (f'<path d="M{hx + 2} {hy - 54} l 12 -18 l 10 16 Z M{hx + 56} {hy - 54} l 12 -18 l 10 16 Z" fill="#8f97b2" opacity="0.8"/>')
        if sunglasses:
            gl = "#141526"
            g += (f'<path d="M{hx - 60} {hy - 30} C {hx - 80} {hy - 40}, {hx - 96} {hy - 30}, {hx - 98} {hy - 20}" stroke="{gl}" stroke-width="7" fill="none"/>'
                  f'<circle cx="{hx + 7}" cy="{hy - 16}" r="30" fill="{gl}" stroke="#3a3f5c" stroke-width="5"/>'
                  f'<circle cx="{hx + 66}" cy="{hy - 18}" r="27" fill="{gl}" stroke="#3a3f5c" stroke-width="5"/>'
                  f'<path d="M{hx + 36} {hy - 22} Q {hx + 38} {hy - 32} {hx + 42} {hy - 22}" stroke="#3a3f5c" stroke-width="6" fill="none"/>'
                  f'<path d="M{hx - 23} {hy - 18} L{hx - 60} {hy - 30}" stroke="#3a3f5c" stroke-width="6"/>'
                  f'<path d="M{hx - 6} {hy - 30} l 16 -8 M{hx + 54} {hy - 32} l 14 -7" stroke="#ffffff" stroke-width="6" stroke-linecap="round" opacity="0.7"/>')
    sx = -s if flip else s
    return bbdef + wgdef + f'<g transform="translate({x} {y}) scale({sx} {s})">{g}</g>'


TFROG = {
    "polka": dict(light="#e2fbb0", base="#93d24e", dark="#4f962a", line="#28561a", belly="#f6f2d6", dot="#d23a4c",
                  toe="#c6ea86", stripe="#fff3b0", iris="#c0482a", glow=None),
    "uv": dict(light="#f0ffe0", base="#6cff52", dark="#20c040", line="#0c6a22", belly="#c8ffb8", dot="#2fd04e",
               toe="#a8ff94", stripe="#d8ffc8", iris="#2a5a1a", glow="#5cff50"),
}


def tree_frog_pro(x, y, s=1.0, palette="polka", face="happy", flip=False, look=(0, 0), shadow=True):
    """An original cute tree frog sitting, seen from the front: big eyes on top, sticky round toe pads, little red
    polka dots. (x, y) = ground (or leaf) under it; ~330 px tall, ~420 px wide at s=1.
    palette: polka (green with red dots), uv (its bright green glow under UV light), silhouette."""
    sil = palette == "silhouette"
    P = dict(_sil(TFROG["polka"])) if sil else TFROG[palette]
    if sil:
        P["glow"] = None
    line = P["line"]
    bg_, bdef = radial([(0, P["light"], 1), (0.5, P["base"], 1), (1, P["dark"], 1)], cx=0.45, cy=0.3, r=0.8)
    fill = P["base"] if sil else f"url(#{bg_})"
    st = f'stroke="{line}" stroke-width="8" stroke-linejoin="round"'
    g = ""
    if shadow:
        g += ground_shadow(0, 4, 420, 36, 0.3, "#1f3a1a")

    def toes(cx, cy, sgn):
        t = ""
        for k, a in enumerate((-50, -15, 20)):
            r_ = math.radians(a)
            tx, ty = cx + sgn * math.sin(r_ + 0.2) * 44, cy - math.cos(r_ + 0.2) * 6 + 4
            t += f'<path d="M{cx} {cy - 10} L{tx:.0f} {ty:.0f}" stroke="{line}" stroke-width="20" stroke-linecap="round"/>'
            t += f'<path d="M{cx} {cy - 10} L{tx:.0f} {ty:.0f}" stroke="{P["base"] if sil else P["toe"]}" stroke-width="10" stroke-linecap="round"/>'
            t += f'<circle cx="{tx:.0f}" cy="{ty:.0f}" r="13" fill="{P["toe"] if not sil else SIL}" stroke="{line}" stroke-width="5"/>'
        return t

    # folded hind legs at the sides
    for sgn in (-1, 1):
        g += f'<ellipse cx="{sgn * 150}" cy="-60" rx="80" ry="58" fill="{fill}" {st} transform="rotate({sgn * -20} {sgn * 150} -60)"/>'
        g += toes(sgn * 190, -6, sgn)
    body = [(-150, -44), (-148, -140), (-96, -206), (0, -224), (96, -206), (148, -140), (150, -44), (90, -10), (-90, -10)]
    g += f'<path d="{smooth_d(body)}" fill="{fill}" {st}/>'
    if not sil:
        g += f'<ellipse cx="0" cy="-62" rx="96" ry="56" fill="{P["belly"]}" opacity="0.95"/>'
        g += f'<path d="M-140 -110 C -130 -160, -90 -196, -40 -210" stroke="{P["stripe"]}" stroke-width="10" fill="none" opacity="0.7" stroke-linecap="round"/>'
        g += f'<path d="M140 -110 C 130 -160, 90 -196, 40 -210" stroke="{P["stripe"]}" stroke-width="10" fill="none" opacity="0.7" stroke-linecap="round"/>'
        for dx, dy, dr in ((-110, -150, 11), (-60, -184, 8), (64, -186, 9), (112, -146, 11), (-124, -96, 8), (126, -92, 8),
                           (-30, -150, 6), (36, -152, 7)):
            g += f'<circle cx="{dx}" cy="{dy}" r="{dr}" fill="{P["dot"]}" opacity="0.9"/>'
    # front arms with toe pads
    for sgn in (-1, 1):
        g += f'<path d="M{sgn * 70} -110 C {sgn * 86} -70, {sgn * 92} -40, {sgn * 92} -20" stroke="{line}" stroke-width="40" fill="none" stroke-linecap="round"/>'
        g += f'<path d="M{sgn * 70} -110 C {sgn * 86} -70, {sgn * 92} -40, {sgn * 92} -20" stroke="{P["base"] if sil else P["light"]}" stroke-width="26" fill="none" stroke-linecap="round"/>'
        g += toes(sgn * 92, -8, sgn)
    # eyes on top
    for sgn in (-1, 1):
        g += f'<circle cx="{sgn * 74}" cy="-214" r="58" fill="{fill}" {st}/>'
    if not sil:
        g += cute_face(0, -214, 1.0, face, line=line, iris=P["iris"], look=look, eye_gap=74, eye_r=40, mouth_y=84, blush="#ff8fa6")
        g += f'<path d="M-120 -250 C -100 -278, -60 -284, -36 -270" stroke="#ffffff" stroke-width="9" fill="none" opacity="0.5" stroke-linecap="round"/>'
    if P.get("glow"):
        g = neon(g, P["glow"], 18, 0.8)
    sx = -s if flip else s
    return bdef + f'<g transform="translate({x} {y}) scale({sx} {s})">{g}</g>'


PORC = {
    "day": dict(hair="#4e3a2c", hair_light="#86664c", hair_line="#24170e", quill="#f2e08a", quill_tip="#8a5a2a",
                face_light="#b08a6a", face="#7a5a44", face_line="#3a281a", nose="#f2a2aa", skin="#c99a92",
                palm="#d8aaa2", tail="#5e4436", tail_tip="#3e2c26", iris="#1e140e", glow=None, palm_glow=None, head_glow=None),
    "uv": dict(hair="#1e2c4a", hair_light="#2e4a6a", hair_line="#0c1426", quill="#9dff6a", quill_tip="#5ab8ff",
               face_light="#c8fff4", face="#4ff0d0", face_line="#0e6a66", nose="#b884ff", skin="#6a5aa8",
               palm="#fff24a", tail="#1f5a66", tail_tip="#1e2c4a", iris="#120f24", glow="#6dff8a", palm_glow="#fff04a", head_glow="#3dffd8"),
}


def dwarf_porcupine_pro(x, y, s=1.0, palette="day", face="happy", pose="sit", feet_glow=True, flip=False, look=(0, 0), shadow=True):
    """An original cute hairy dwarf porcupine, three-quarter view facing right: a round ball of long dark hair with
    short quills poking through, a big round pink nose, grabbing hands and a curly gripping tail.
    (x, y) = ground (or the top of a branch) under it; ~420 px tall at s=1. palette: day, uv (head greenish-blue,
    quills green with blue tips, palms and soles bright yellow; feet_glow=False keeps the yellow hidden), silhouette.
    pose: sit, or climb (hands and feet wrapped over a branch at y, tail curled under it)."""
    sil = palette == "silhouette"
    P = dict(_sil(PORC["day"])) if sil else dict(PORC[palette])
    if sil:
        P["glow"] = P["palm_glow"] = P["head_glow"] = None
    if palette == "uv" and not feet_glow:
        P["palm"], P["palm_glow"] = P["skin"], None
    hl = P["hair_line"]
    hg, hgdef = radial([(0, P["hair_light"], 1), (1, P["hair"], 1)], cx=0.4, cy=0.3, r=0.8)
    fg, fgdef = radial([(0, P["face_light"], 1), (1, P["face"], 1)], cx=0.45, cy=0.35, r=0.75)
    hair = P["hair"] if sil else f"url(#{hg})"
    fface = P["face"] if sil else f"url(#{fg})"
    st = f'stroke="{hl}" stroke-width="8" stroke-linejoin="round"'
    g = ""
    climb = pose == "climb"
    if shadow and not climb:
        g += ground_shadow(0, 4, 440, 38, 0.3, "#2a2018")
    # gripping tail, behind
    if climb:
        tail_d = "M-150 -110 C -220 -80, -250 -10, -220 30 C -196 62, -140 56, -140 20 C -140 -4, -170 -6, -176 10"
    else:
        tail_d = "M-150 -80 C -230 -60, -270 -10, -250 30 C -232 60, -180 54, -186 22 C -190 2, -214 4, -216 18"
    g += f'<path d="{tail_d}" stroke="{hl}" stroke-width="46" fill="none" stroke-linecap="round"/>'
    g += f'<path d="{tail_d}" stroke="{P["tail"]}" stroke-width="32" fill="none" stroke-linecap="round"/>'
    if not sil:
        g += f'<path d="{tail_d}" stroke="{P["tail_tip"]}" stroke-width="32" fill="none" stroke-linecap="round" stroke-dasharray="0 230 400"/>'
    # body: a round, hairy ball
    ring = [(-20 + math.cos(t) * 175, -170 + math.sin(t) * 150) for t in [i / 22 * 2 * math.pi for i in range(22)]]
    body_d = fluffy(ring, 0.32)
    # quills poking out along the back
    quills = ""
    r = random.Random(7)
    for i in range(34):
        t = math.pi * (0.95 + 1.05 * i / 33)
        bx_, by_ = -20 + math.cos(t) * 165, -170 + math.sin(t) * 140
        L = r.uniform(26, 44)
        ex_, ey_ = bx_ + math.cos(t + r.uniform(-0.25, 0.25)) * L, by_ + math.sin(t + r.uniform(-0.25, 0.25)) * L
        mx_, my_ = bx_ + (ex_ - bx_) * 0.7, by_ + (ey_ - by_) * 0.7
        quills += (f'<path d="M{bx_:.0f} {by_:.0f} L{mx_:.0f} {my_:.0f}" stroke="{P["quill"]}" stroke-width="7" stroke-linecap="round"/>'
                   f'<path d="M{mx_:.0f} {my_:.0f} L{ex_:.0f} {ey_:.0f}" stroke="{P["quill_tip"]}" stroke-width="6" stroke-linecap="round"/>')
    if sil:
        quills = quills.replace(P["quill"], SIL).replace(P["quill_tip"], SIL)
    if P.get("glow"):
        quills = neon(quills, P["glow"], 10, 0.9)
    g += quills
    g += f'<path d="{body_d}" fill="{hair}" {st}/>'
    if not sil:
        r2 = random.Random(3)
        strands = ""
        for i in range(26):
            sx0, sy0 = r2.uniform(-170, 120), r2.uniform(-290, -60)
            strands += (f'<path d="M{sx0:.0f} {sy0:.0f} q {r2.uniform(-10, 10):.0f} {r2.uniform(20, 34):.0f} {r2.uniform(-18, 6):.0f} {r2.uniform(40, 60):.0f}" '
                        f'stroke="{P["hair_light"]}" stroke-width="5" fill="none" opacity="0.55" stroke-linecap="round"/>')
        g += strands
        # a few short quills showing through the hair
        q2 = ""
        for i in range(14):
            qx, qy = r2.uniform(-150, 60), r2.uniform(-290, -150)
            q2 += (f'<path d="M{qx:.0f} {qy:.0f} l {r2.uniform(-14, -4):.0f} {r2.uniform(-22, -14):.0f}" stroke="{P["quill"]}" stroke-width="6" stroke-linecap="round"/>')
        if P.get("glow"):
            q2 = neon(q2, P["glow"], 8, 0.8)
        g += q2
        g += f'<path d="M-150 -210 C -120 -270, -60 -300, 10 -300" stroke="#ffffff" stroke-width="12" fill="none" opacity="0.18" stroke-linecap="round"/>'
    # feet and hands (palms show)
    def paw(px, py, rot, big=1.0):
        p = (f'<g transform="translate({px} {py}) rotate({rot}) scale({big})">'
             f'<ellipse cx="0" cy="0" rx="34" ry="24" fill="{P["skin"] if not sil else SIL}" stroke="{hl}" stroke-width="6"/>'
             f'<ellipse cx="2" cy="6" rx="22" ry="13" fill="{P["palm"] if not sil else SIL}"/>'
             + "".join(f'<path d="M{cx_} 16 q 6 14 -4 22" stroke="{SIL if sil else hl if palette == "day" else "#e8e0ff"}" stroke-width="5" fill="none" stroke-linecap="round"/>' for cx_ in (-18, -4, 10, 24))
             + '</g>')
        return p
    paws = ""
    if climb:
        paws += paw(-90, -6, 0) + paw(120, -8, 0)
        paws += paw(30, -4, 0, 0.9)
    else:
        paws += paw(-70, -10, 0) + paw(60, -10, 0) + paw(170, -12, 0, 0.85)
    if P.get("palm_glow"):
        paws = neon(paws, P["palm_glow"], 14, 0.95)
    g += paws
    # head
    hx, hy = 140, -250
    head = (f'<path d="M-90 10 C -100 -60, -40 -100, 20 -96 C 80 -92, 116 -50, 112 10 C 108 60, 60 92, 0 92 C -60 90, -86 54, -90 10 Z" '
            f'fill="{fface}" stroke="{P["face_line"] if not sil else SIL}" stroke-width="8" stroke-linejoin="round"/>')
    if not sil:
        head += (f'<path d="M-60 -60 C -30 -84, 20 -86, 54 -70" stroke="#ffffff" stroke-width="9" fill="none" opacity="0.35" stroke-linecap="round"/>'
                 f'<circle cx="-56" cy="-74" r="16" fill="{P["face"]}" stroke="{P["face_line"]}" stroke-width="5"/>')
        head += cute_face(18, -14, 0.8, face, line=P["face_line"], iris=P["iris"], look=look, eye_gap=40, eye_r=20, mouth=False, blush="#ff9fb8")
        head += (f'<circle cx="96" cy="26" r="38" fill="{P["nose"]}" stroke="{P["face_line"]}" stroke-width="6"/>'
                 f'<ellipse cx="84" cy="12" rx="13" ry="8" fill="#ffffff" opacity="0.6"/>'
                 f'<ellipse cx="112" cy="34" rx="6" ry="9" fill="{P["face_line"]}" opacity="0.7"/>'
                 f'<path d="M50 58 Q 66 72 82 60" stroke="{P["face_line"]}" stroke-width="5" fill="none" stroke-linecap="round"/>')
        for k in range(3):
            head += f'<path d="M110 {40 + k * 8} q 40 {k * 6 - 4} 70 {k * 12 - 6}" stroke="#ffffff" stroke-width="3" fill="none" opacity="0.6" stroke-linecap="round"/>'
    head = f'<g transform="translate({hx} {hy})">{head}</g>'
    if P.get("head_glow"):
        head = neon(head, P["head_glow"], 18, 0.85)
    g += head
    sx = -s if flip else s
    return hgdef + fgdef + f'<g transform="translate({x} {y}) scale({sx} {s})">{g}</g>'


def firefly_pro(x, y, s=1.0, glow=True, face="happy", rot=0, look=(0, 0)):
    """An original cute firefly flying, wings up, its tail lantern glowing yellow-green (it makes its own light).
    (x, y) = its middle; ~260 px long at s=1."""
    line = "#1a1a2e"
    bg_, bdef = linear([(0, "#4a4a6a", 1), (1, "#22223a", 1)])
    lg, ldef = radial([(0, "#ffffff", 1), (0.45, "#f6ff9a", 1), (1, "#b8f03a", 1)] if glow else [(0, "#d8d8a0", 1), (1, "#9a9a70", 1)], cx=0.4, cy=0.4, r=0.7)
    g = ""
    if glow:
        hg, hdef = radial([(0, "#f6ff9a", 0.85), (0.5, "#d8ff5a", 0.3), (1, "#d8ff5a", 0)], r=0.5)
        g += hdef + f'<circle cx="-90" cy="20" r="150" fill="url(#{hg})"/>'
    # wings
    g += (f'<ellipse cx="-10" cy="-70" rx="70" ry="38" fill="#dff0ff" opacity="0.6" stroke="#8fa8d8" stroke-width="5" transform="rotate(-30 -10 -70)"/>'
          f'<ellipse cx="34" cy="-74" rx="62" ry="34" fill="#dff0ff" opacity="0.6" stroke="#8fa8d8" stroke-width="5" transform="rotate(-50 34 -74)"/>')
    # lantern tail
    g += f'<ellipse cx="-80" cy="14" rx="66" ry="46" fill="url(#{lg})" stroke="{line}" stroke-width="6"/>'
    g += f'<path d="M-50 -26 C -30 -20, -20 0, -24 30" stroke="{line}" stroke-width="5" fill="none" opacity="0.5"/>'
    # body + wing cases
    g += f'<path d="M-40 -30 C 0 -50, 60 -40, 80 -10 C 90 10, 70 40, 20 46 C -20 50, -46 30, -46 4 Z" fill="url(#{bg_})" stroke="{line}" stroke-width="6"/>'
    g += f'<path d="M-30 -24 C 10 -40, 50 -34, 70 -14" stroke="#8a8ab0" stroke-width="6" fill="none" opacity="0.6" stroke-linecap="round"/>'
    # head shield (red-orange) and head
    g += f'<path d="M66 -30 C 96 -40, 124 -26, 128 0 C 130 20, 110 34, 80 30 Z" fill="#ff7a4a" stroke="{line}" stroke-width="6"/>'
    g += f'<circle cx="128" cy="10" r="40" fill="#2e2e48" stroke="{line}" stroke-width="6"/>'
    g += cute_face(134, 4, 0.55, face, line=line, iris="#5ac8ff", look=look, eye_gap=26, eye_r=18, mouth_y=36, blush="#ff9fb8")
    g += (f'<path d="M140 -28 C 150 -70, 170 -90, 190 -96" stroke="{line}" stroke-width="5" fill="none" stroke-linecap="round"/>'
          f'<path d="M120 -28 C 120 -70, 134 -96, 150 -108" stroke="{line}" stroke-width="5" fill="none" stroke-linecap="round"/>'
          f'<circle cx="190" cy="-96" r="7" fill="{line}"/><circle cx="150" cy="-108" r="7" fill="{line}"/>')
    for lx in (0, 30, 56):
        g += f'<path d="M{lx} 40 l -10 26 l -14 6" stroke="{line}" stroke-width="5" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
    out = bdef + ldef + f'<g transform="translate({x} {y}) rotate({rot}) scale({s})">{g}</g>'
    return out


def bumblebee_pro(x, y, s=1.0, face="happy", rot=0, look=(0, 0)):
    """An original cute round bumblebee flying. (x, y) = its middle; ~240 px wide at s=1."""
    line = "#2a1e0e"
    yg, ydef = radial([(0, "#fff6b0", 1), (0.6, "#ffd23a", 1), (1, "#e09a10", 1)], cx=0.4, cy=0.35, r=0.75)
    g = (f'<ellipse cx="-30" cy="-80" rx="58" ry="36" fill="#e8f6ff" opacity="0.75" stroke="#9ab8d8" stroke-width="5" transform="rotate(-25 -30 -80)"/>'
         f'<ellipse cx="26" cy="-84" rx="50" ry="30" fill="#e8f6ff" opacity="0.75" stroke="#9ab8d8" stroke-width="5" transform="rotate(-60 26 -84)"/>'
         f'<path d="M-104 10 L-140 18 L-106 30 Z" fill="{line}"/>'
         f'<ellipse cx="0" cy="10" rx="110" ry="86" fill="url(#{yg})" stroke="{line}" stroke-width="7"/>')
    cid = _id("bee")
    g += (f'<clipPath id="{cid}"><ellipse cx="0" cy="10" rx="106" ry="82"/></clipPath><g clip-path="url(#{cid})">'
          f'<path d="M-60 -80 C -80 -20, -80 40, -60 100 L-30 100 C -50 40, -50 -20, -30 -80 Z" fill="{line}"/>'
          f'<path d="M0 -80 C -16 -20, -16 40, 0 100 L28 100 C 14 40, 14 -20, 28 -80 Z" fill="{line}"/></g>')
    g += f'<path d="M-70 -40 C -40 -66, 0 -70, 30 -60" stroke="#ffffff" stroke-width="10" fill="none" opacity="0.55" stroke-linecap="round"/>'
    g += cute_face(52, 0, 0.62, face, line=line, iris="#3a2a10", look=look, eye_gap=30, eye_r=20, mouth_y=36, blush="#ff9fb8")
    g += (f'<path d="M60 -60 C 64 -100, 80 -116, 100 -120" stroke="{line}" stroke-width="5" fill="none" stroke-linecap="round"/>'
          f'<path d="M36 -64 C 30 -104, 40 -124, 56 -134" stroke="{line}" stroke-width="5" fill="none" stroke-linecap="round"/>'
          f'<circle cx="100" cy="-120" r="7" fill="{line}"/><circle cx="56" cy="-134" r="7" fill="{line}"/>')
    return ydef + f'<g transform="translate({x} {y}) rotate({rot}) scale({s})">{g}</g>'


def night_forest_pro(seed=1, ground=880, tone="night", moon=True, stars_n=70):
    """A full-frame forest at night: a starry sky, blurred far trees, tall near trunks and a grassy floor.
    tone: night (deep blue), uv (violet, as if lit by a UV flashlight), dusk (lighter blue-violet)."""
    T = {"night": ("#0d1240", "#2a2f7a", "#1a2456", "#141c44", "#1a3340", "#0f2230"),
         "uv": ("#12062e", "#3a1670", "#24124e", "#1a0c3a", "#2a1650", "#160a30"),
         "dusk": ("#2a3f9a", "#8a7ad0", "#3a4a8a", "#2c3a74", "#2f5a5a", "#1f4044")}[tone]
    sky_top, sky_bot, far, near, grass, grass_dark = T
    r = random.Random(seed)
    gid, gdef = linear([(0, sky_top, 1), (1, sky_bot, 1)])
    out = gdef + f'<rect width="1920" height="1080" fill="url(#{gid})"/>'
    out += glow_stars(stars_n, seed, ground - 300)
    if moon:
        out += moon_pro(1640 if seed % 2 else 300, 150, 60)
    bid, bdef = blur_filter(5)
    far_trees = ""
    for i in range(14):
        tx = r.uniform(-40, 1960)
        th = r.uniform(380, 560)
        tw = r.uniform(90, 150)
        far_trees += (f'<path d="M{tx:.0f} {ground - th:.0f} L{tx + tw / 2:.0f} {ground - th * 0.45:.0f} L{tx + tw * 0.2:.0f} {ground - th * 0.48:.0f} '
                      f'L{tx + tw * 0.65:.0f} {ground - th * 0.1:.0f} L{tx - tw * 0.65:.0f} {ground - th * 0.1:.0f} L{tx - tw * 0.2:.0f} {ground - th * 0.48:.0f} '
                      f'L{tx - tw / 2:.0f} {ground - th * 0.45:.0f} Z" fill="{far}"/>'
                      f'<rect x="{tx - 8:.0f}" y="{ground - th * 0.12:.0f}" width="16" height="{th * 0.12 + 20:.0f}" fill="{far}"/>')
    out += bdef + f'<g filter="url(#{bid})" opacity="0.85">{far_trees}</g>'
    out += f'<rect x="0" y="{ground - 60}" width="1920" height="120" fill="{far}" opacity="0.5"/>'
    # near trunks
    for i in range(4):
        tx = [80, 560, 1380, 1840][i] + r.uniform(-40, 40)
        w = r.uniform(70, 110)
        tg, tdef = linear([(0, _shade(near, 0.25), 1), (1, _shade(near, -0.2), 1)], x1=0, y1=0, x2=1, y2=0)
        out += tdef + (f'<path d="M{tx - w / 2:.0f} -10 L{tx + w / 2:.0f} -10 L{tx + w / 2 + 14:.0f} {ground + 10} L{tx - w / 2 - 14:.0f} {ground + 10} Z" fill="url(#{tg})"/>'
                       f'<path d="M{tx - w * 0.2:.0f} 80 V{ground - 40}" stroke="{_shade(near, 0.35)}" stroke-width="6" opacity="0.5"/>')
    gg, ggdef = linear([(0, grass, 1), (1, grass_dark, 1)])
    out += ggdef + f'<path d="M-20 {ground} C 400 {ground - 20}, 1200 {ground + 16}, 1940 {ground - 10} V1100 H-20 Z" fill="url(#{gg})"/>'
    for i in range(60):
        gx = r.uniform(0, 1920)
        gy = ground + r.uniform(-6, 150)
        out += f'<path d="M{gx:.0f} {gy:.0f} q 4 -24 -6 -40 M{gx + 8:.0f} {gy:.0f} q 2 -20 12 -34" stroke="{_shade(grass, 0.25)}" stroke-width="5" fill="none" opacity="0.7" stroke-linecap="round"/>'
    return out


def bird_feeder_pro(x, y, s=1.0, rope=300, roof="#d9534f", wood="#b8743a", seeds=True):
    """A little wooden bird feeder hanging from a rope. (x, y) = the middle of its tray."""
    line = "#3a2414"
    g = (f'<path d="M0 {-170 - rope} V-170" stroke="#d8c8a8" stroke-width="7"/>'
         f'<path d="M-130 -100 L0 -180 L130 -100 Z" fill="{roof}" stroke="{line}" stroke-width="7" stroke-linejoin="round"/>'
         f'<path d="M-100 -112 L0 -170" stroke="#ffffff" stroke-width="8" opacity="0.35" stroke-linecap="round"/>'
         f'<rect x="-80" y="-100" width="160" height="90" fill="#e8f4ff" opacity="0.55" stroke="{line}" stroke-width="6"/>')
    if seeds:
        r = random.Random(4)
        g += f'<rect x="-76" y="-54" width="152" height="44" fill="#d8b070"/>'
        g += "".join(f'<ellipse cx="{r.uniform(-70, 70):.0f}" cy="{r.uniform(-50, -14):.0f}" rx="6" ry="4" fill="#8a5a2a"/>' for _ in range(22))
    g += (f'<rect x="-110" y="-12" width="220" height="26" rx="8" fill="{wood}" stroke="{line}" stroke-width="6"/>'
          f'<path d="M-100 -6 H100" stroke="#ffffff" stroke-width="5" opacity="0.3"/>'
          f'<rect x="-84" y="-104" width="14" height="100" fill="{wood}" stroke="{line}" stroke-width="4"/>'
          f'<rect x="70" y="-104" width="14" height="100" fill="{wood}" stroke="{line}" stroke-width="4"/>')
    return f'<g transform="translate({x} {y}) scale({s})">{g}</g>'


def specimen_cabinet_pro(x, y, s=1.0, cols=3, rows=4, open_row=2, inside="", wood="#a8643a", label="#fff6dc"):
    """A tall wooden museum cabinet full of drawers, one pulled open to show `inside` (drawn in the drawer's own
    coordinates: a 300 x 120 tray with (0, 0) at its middle). (x, y) = floor under the cabinet's middle; ~720 px tall."""
    line = "#3a2010"
    W_, H_ = cols * 170 + 40, rows * 150 + 60
    wg, wdef = linear([(0, _shade(wood, 0.25), 1), (1, _shade(wood, -0.2), 1)], x1=0, y1=0, x2=1, y2=1)
    g = wdef + ground_shadow(0, 6, W_ * 1.1, 40, 0.3, "#2a1a10")
    g += f'<rect x="{-W_ / 2}" y="{-H_}" width="{W_}" height="{H_}" rx="14" fill="url(#{wg})" stroke="{line}" stroke-width="8"/>'
    g += f'<rect x="{-W_ / 2 - 16}" y="{-H_ - 30}" width="{W_ + 32}" height="40" rx="10" fill="{_shade(wood, -0.1)}" stroke="{line}" stroke-width="7"/>'
    for rr in range(rows):
        for cc in range(cols):
            dx = -W_ / 2 + 20 + cc * 170
            dy = -H_ + 30 + rr * 150
            if rr == open_row and cc == cols // 2:
                continue
            g += (f'<rect x="{dx}" y="{dy}" width="150" height="130" rx="8" fill="{_shade(wood, 0.08)}" stroke="{line}" stroke-width="5"/>'
                  f'<rect x="{dx + 45}" y="{dy + 22}" width="60" height="30" rx="4" fill="{label}" stroke="{line}" stroke-width="3"/>'
                  f'<rect x="{dx + 55}" y="{dy + 80}" width="40" height="14" rx="7" fill="#e8c46a" stroke="{line}" stroke-width="3"/>')
    # the open drawer sticks out toward us, bigger
    ox, oy = 0, -H_ + 30 + open_row * 150 + 80
    g += (f'<rect x="{ox - 190}" y="{oy - 20}" width="380" height="150" rx="10" fill="{_shade(wood, -0.25)}" stroke="{line}" stroke-width="6"/>'
          f'<rect x="{ox - 170}" y="{oy - 4}" width="340" height="100" rx="6" fill="#fff8e8" stroke="{line}" stroke-width="4"/>'
          f'<g transform="translate({ox} {oy + 46})">{inside}</g>'
          f'<rect x="{ox - 190}" y="{oy + 96}" width="380" height="34" rx="6" fill="{wood}" stroke="{line}" stroke-width="6"/>'
          f'<rect x="{ox - 30}" y="{oy + 104}" width="60" height="16" rx="8" fill="#e8c46a" stroke="{line}" stroke-width="3"/>')
    return f'<g transform="translate({x} {y}) scale({s})">{g}</g>'


# ================================================================ NIGHT SKY & METEORS (Dec 2026, Geminid shooting-star riddles video)
# meteor_pro (a shooting star: glowing head and tapering tail in 6 colours, optional friendly face), meteor_shower (many
# meteors fanning out from one radiant point), asteroid_pro (a lumpy glossy space rock with craters, an optional trail of
# rocky bits, a faint tail, a "?" silhouette), comet_pro (an icy comet with a glowing coma, a dust tail and an ion tail),
# constellation_pro + gemini_pro / gemini_xy (the real star pattern of Gemini, the Twins, from star positions, with Castor
# and Pollux), crescent_moon_pro (a thin Moon at any crescent phase, sleepy face and nightcap), clock_pro (an alarm clock with
# a highlighted minutes wedge), telescope_pro, airplane_pro, firework_pro, spacecraft_pro (a space telescope or a probe),
# blanket_pro, and winter clothes for astronaut_pro(helmet=False): hat, scarf and mittens.

METEOR_COLORS = {"white": ("#ffffff", "#bcd8ff"), "yellow": ("#fff6c2", "#ffc93c"), "green": ("#e6ffe0", "#4dff88"),
                 "blue": ("#e6f3ff", "#4d9dff"), "red": ("#ffe0da", "#ff5a4d"), "orange": ("#fff0d6", "#ff9a3d")}


def meteor_pro(x, y, length=520, angle=35, color="white", head_r=14, face=None, look=(0, 0), glow=True, width=None):
    """A shooting star. (x, y) = the glowing head; angle = its direction of travel in degrees (0 = right, 90 = down);
    the tail streams out behind it. color: white, yellow, green, blue, red, orange (or any hex).
    face: a cute_face mood for a big friendly meteor (use head_r >= 50; the face stays upright)."""
    core, hue = METEOR_COLORS.get(color, (color, color))
    w = width or head_r * 2.2
    tg, tdef = linear([(0, hue, 0.0), (0.55, hue, 0.35), (0.9, core, 0.85), (1, core, 1)], x1=0, y1=0, x2=1, y2=0)
    cg, cdef = linear([(0, core, 0.0), (1, core, 1)], x1=0, y1=0, x2=1, y2=0)
    out = tdef + cdef
    rot = (f'<g transform="translate({x:.1f} {y:.1f}) rotate({angle:.1f})">'
           f'<path d="M{-length:.1f} 0 C {-length * 0.5:.1f} {-w * 0.18:.1f}, {-head_r * 2:.1f} {-w / 2:.1f}, 0 {-w / 2:.1f} '
           f'A {w / 2:.1f} {w / 2:.1f} 0 0 1 0 {w / 2:.1f} C {-head_r * 2:.1f} {w / 2:.1f}, {-length * 0.5:.1f} {w * 0.18:.1f}, {-length:.1f} 0 Z" fill="url(#{tg})"/>'
           f'<path d="M{-length * 0.75:.1f} 0 L0 0" stroke="url(#{cg})" stroke-width="{max(2.0, w * 0.22):.1f}" stroke-linecap="round"/></g>')
    out += rot
    if glow:
        hg, hdef = radial([(0, core, 0.95), (0.35, hue, 0.45), (1, hue, 0)])
        out += hdef + f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{head_r * (3.2 if face else 4.2):.1f}" fill="url(#{hg})"/>'
    if face:
        bg, bdef = radial([(0, "#ffffff", 1), (0.55, core, 1), (1, hue, 1)], cx=0.38, cy=0.32, r=0.8)
        out += (bdef + f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{head_r:.1f}" fill="url(#{bg})" stroke="{_shade(hue, -0.45)}" stroke-width="{head_r * 0.08:.1f}"/>'
                f'<ellipse cx="{x - head_r * 0.38:.1f}" cy="{y - head_r * 0.45:.1f}" rx="{head_r * 0.28:.1f}" ry="{head_r * 0.14:.1f}" fill="#ffffff" opacity="0.8" '
                f'transform="rotate(-30 {x - head_r * 0.38:.1f} {y - head_r * 0.45:.1f})"/>'
                + cute_face(x, y - head_r * 0.08, head_r / 120, face, line=_shade(hue, -0.6), iris=_shade(hue, -0.35), look=look,
                            eye_gap=38, eye_r=20, mouth_y=34))
    else:
        out += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{head_r * 0.62:.1f}" fill="{core}"/>'
    return out


def meteor_shower(rx, ry, n=9, seed=1, r0=120, r1=700, colors=("white", "yellow", "white", "green"), length=(160, 380),
                  head=(6, 11), spread=(0, 360)):
    """Many meteors fanning out from one radiant point (rx, ry), all travelling away from it.
    spread = the range of directions in degrees (0 = right, 90 = down)."""
    r = random.Random(seed)
    out = ""
    for k in range(n):
        a = r.uniform(*spread)
        d = r.uniform(r0, r1)
        hx, hy = rx + math.cos(math.radians(a)) * d, ry + math.sin(math.radians(a)) * d
        L = min(r.uniform(*length), d * 0.9)
        out += meteor_pro(hx, hy, L, a, colors[k % len(colors)], r.uniform(*head))
    return out


ROCK_TONES = {"gray": ("#e2ddd4", "#a59d92", "#5e574e", "#3f3a33"), "warm": ("#f0d8bc", "#b8926a", "#73553a", "#4a3420"),
              "dark": ("#9fa0b4", "#5f6178", "#33344a", "#22233a"), "silhouette": ("#2a2f5a", "#1d2147", "#141838", "#8a93c8")}


def asteroid_pro(x, y, r=200, seed=3, tone="gray", face=None, look=(0, 0), trail=0, trail_angle=180, tail=False,
                 craters=5, rot=0, glow=None):
    """A lumpy, glossy space rock with craters. (x, y) = its middle, r = its rough radius.
    tone: gray, warm, dark, silhouette (a dark mystery shape with a light rim, for riddles - no craters or face).
    trail: how many rocky bits stream away behind it along trail_angle (degrees; 180 = to the left).
    tail: a faint glowing tail (the little tail Phaethon grows near the Sun). glow: a colour for a soft halo."""
    rr = random.Random(seed)
    light, base, dark, line = ROCK_TONES.get(tone, ROCK_TONES["gray"])
    pts = []
    for k in range(13):
        a = 2 * math.pi * k / 13 + rr.uniform(-0.08, 0.08)
        m = rr.uniform(0.84, 1.08)
        pts.append((math.cos(a) * r * m, math.sin(a) * r * m * 0.86))
    d = smooth_d(pts)
    out = ""
    ta = math.radians(trail_angle)
    if tail:
        tg, tdef = linear([(0, "#cfe8ff", 0.55), (1, "#cfe8ff", 0)], x1=0, y1=0, x2=1, y2=0)
        out += tdef + (f'<g transform="translate({x} {y}) rotate({trail_angle})">'
                       f'<path d="M0 {-r * 0.55:.0f} C {r * 1.2:.0f} {-r * 0.6:.0f}, {r * 2.6:.0f} {-r * 0.3:.0f}, {r * 3.4:.0f} 0 '
                       f'C {r * 2.6:.0f} {r * 0.3:.0f}, {r * 1.2:.0f} {r * 0.6:.0f}, 0 {r * 0.55:.0f} Z" fill="url(#{tg})"/></g>')
    if trail:
        for k in range(trail):
            dist = r * (1.25 + k * 0.55 + rr.uniform(0, 0.25))
            off = rr.uniform(-r * 0.35, r * 0.35) * (1 + k * 0.08)
            bx = x + math.cos(ta) * dist - math.sin(ta) * off
            by = y + math.sin(ta) * dist + math.cos(ta) * off
            br = max(4.0, r * rr.uniform(0.05, 0.11) * (1 - k / (trail * 1.4)))
            bp = [(bx + math.cos(2 * math.pi * j / 6) * br * rr.uniform(0.7, 1.15), by + math.sin(2 * math.pi * j / 6) * br * rr.uniform(0.7, 1.15)) for j in range(6)]
            out += (f'<circle cx="{bx + rr.uniform(-br, br) * 2:.1f}" cy="{by + rr.uniform(-br, br) * 2:.1f}" r="{max(1.5, br * 0.3):.1f}" fill="{light}" opacity="0.6"/>'
                    f'<path d="{smooth_d(bp)}" fill="{base}" stroke="{line}" stroke-width="{max(1.5, br * 0.22):.1f}"/>'
                    f'<circle cx="{bx - br * 0.3:.1f}" cy="{by - br * 0.3:.1f}" r="{br * 0.3:.1f}" fill="{light}" opacity="0.7"/>')
    if glow:
        hg, hdef = radial([(0, glow, 0.5), (1, glow, 0)])
        out += hdef + f'<circle cx="{x}" cy="{y}" r="{r * 1.7:.0f}" fill="url(#{hg})"/>'
    g, gdef = radial([(0, light, 1), (0.55, base, 1), (1, dark, 1)], cx=0.36, cy=0.3, r=0.85)
    cid = _id("ast")
    body = gdef + f'<clipPath id="{cid}"><path d="{d}"/></clipPath>'
    body += f'<path d="{d}" fill="url(#{g})"/>'
    if tone != "silhouette":
        inner = ""
        for k in range(craters):
            cx_, cy_ = rr.uniform(-r * 0.6, r * 0.6), rr.uniform(-r * 0.5, r * 0.55)
            cw = r * rr.uniform(0.12, 0.26)
            inner += (f'<ellipse cx="{cx_:.1f}" cy="{cy_:.1f}" rx="{cw:.1f}" ry="{cw * 0.72:.1f}" fill="{dark}" opacity="0.5"/>'
                      f'<ellipse cx="{cx_ + cw * 0.18:.1f}" cy="{cy_ + cw * 0.14:.1f}" rx="{cw * 0.72:.1f}" ry="{cw * 0.5:.1f}" fill="{base}" opacity="0.9"/>'
                      f'<ellipse cx="{cx_ - cw * 0.05:.1f}" cy="{cy_ - cw * 0.05:.1f}" rx="{cw * 0.62:.1f}" ry="{cw * 0.42:.1f}" fill="{dark}" opacity="0.35"/>')
        for k in range(18):
            inner += f'<circle cx="{rr.uniform(-r, r):.1f}" cy="{rr.uniform(-r, r):.1f}" r="{rr.uniform(2, r * 0.03):.1f}" fill="{dark}" opacity="0.5"/>'
        inner += f'<path d="{d}" fill="none" stroke="{dark}" stroke-width="{r * 0.16:.1f}" opacity="0.35" transform="translate({r * 0.06:.1f} {r * 0.08:.1f})"/>'
        body += f'<g clip-path="url(#{cid})">{inner}</g>'
        body += f'<ellipse cx="{-r * 0.38:.1f}" cy="{-r * 0.42:.1f}" rx="{r * 0.26:.1f}" ry="{r * 0.12:.1f}" fill="#ffffff" opacity="0.55" transform="rotate(-28 {-r * 0.38:.1f} {-r * 0.42:.1f})"/>'
        body += f'<path d="{d}" fill="none" stroke="{line}" stroke-width="{max(3.0, r * 0.045):.1f}" stroke-linejoin="round"/>'
    else:
        body += f'<path d="{d}" fill="none" stroke="{line}" stroke-width="{max(4.0, r * 0.05):.1f}" stroke-linejoin="round" opacity="0.9"/>'
    if face and tone != "silhouette":
        body += cute_face(0, r * 0.02, r / 170, face, line="#2a2018", iris="#5a3a22", look=look, eye_gap=46, eye_r=24, mouth_y=40)
    return out + f'<g transform="translate({x} {y}) rotate({rot})">{body}</g>'


def comet_pro(x, y, r=46, angle=200, length=700, face=None, look=(0, 0)):
    """An icy comet: a small lumpy ice ball in a glowing cloud (coma), a wide curved dust tail and a straight blue ion tail.
    (x, y) = the nucleus; angle = the direction the tails point (comet tails point away from the Sun)."""
    dg, ddef = linear([(0, "#fff3c8", 0.9), (0.5, "#ffe7a8", 0.35), (1, "#ffe7a8", 0)], x1=0, y1=0, x2=1, y2=0)
    ig, idef = linear([(0, "#bfe4ff", 0.9), (1, "#6fb8ff", 0)], x1=0, y1=0, x2=1, y2=0)
    cg, cdef = radial([(0, "#ffffff", 0.95), (0.35, "#d8f0ff", 0.55), (1, "#9fd0ff", 0)])
    L = length
    bid, bdef = blur_filter(max(4, r * 0.25))
    tails = (bdef + f'<g transform="translate({x} {y}) rotate({angle})" filter="url(#{bid})">'
             f'<path d="M0 {-r * 1.0:.0f} C {L * 0.35:.0f} {-r * 1.3:.0f}, {L * 0.75:.0f} {L * 0.02:.0f}, {L:.0f} {L * 0.2:.0f} '
             f'C {L * 0.72:.0f} {L * 0.16:.0f}, {L * 0.3:.0f} {r * 1.1:.0f}, 0 {r * 1.0:.0f} Z" fill="url(#{dg})"/>'
             f'<path d="M0 {-r * 0.35:.0f} L{L * 1.1:.0f} {-r * 0.6:.0f} L{L * 1.1:.0f} {-r * 0.1:.0f} L0 {r * 0.35:.0f} Z" fill="url(#{ig})"/></g>')
    nucleus = asteroid_pro(x, y, r, seed=11, tone="dark", face=face, look=look, craters=2)
    nucleus = nucleus.replace(ROCK_TONES["dark"][0], "#eaf6ff").replace(ROCK_TONES["dark"][1], "#a9c8e8")
    return ddef + idef + cdef + tails + f'<circle cx="{x}" cy="{y}" r="{r * 3.4:.0f}" fill="url(#{cg})"/>' + nucleus


# Gemini's main stars: (right ascension in hours, declination in degrees, visual magnitude). Positions J2000, rounded.
GEMINI_STARS = {
    "Castor": (7.577, 31.89, 1.6), "Pollux": (7.755, 28.03, 1.1), "Alhena": (6.629, 16.40, 1.9), "Mebsuta": (6.732, 25.13, 3.0),
    "Tejat": (6.383, 22.51, 2.9), "Propus": (6.248, 22.51, 3.3), "Wasat": (7.335, 21.98, 3.5), "Mekbuda": (7.069, 20.57, 3.8),
    "kappa": (7.741, 24.40, 3.6), "iota": (7.429, 27.80, 3.8), "tau": (7.186, 30.25, 4.4), "theta": (6.879, 33.96, 3.6),
    "upsilon": (7.599, 26.90, 4.1), "lambda": (7.302, 16.54, 3.6), "xi": (6.755, 12.90, 3.4), "nu": (6.483, 20.21, 4.1),
}
GEMINI_LINES = [("Castor", "tau"), ("tau", "theta"), ("tau", "Mebsuta"), ("Mebsuta", "Tejat"), ("Tejat", "Propus"), ("Mebsuta", "nu"),
                ("tau", "iota"), ("iota", "upsilon"), ("Pollux", "upsilon"), ("upsilon", "kappa"), ("upsilon", "Wasat"),
                ("Wasat", "Mekbuda"), ("Mekbuda", "Alhena"), ("Wasat", "lambda"), ("lambda", "xi")]


def gemini_xy(name, x=960, y=540, s=1.0, rot=90):
    """Screen position of one of Gemini's stars, as drawn by gemini_pro with the same x, y, s, rot.
    rot=90 stands the Twins up (Castor and Pollux at the top, as when Gemini sets in the west); rot=0 is north-up."""
    ra0 = sum(v[0] for v in GEMINI_STARS.values()) / len(GEMINI_STARS)
    de0 = sum(v[1] for v in GEMINI_STARS.values()) / len(GEMINI_STARS)
    ra, de, _ = GEMINI_STARS[name]
    px = -(ra - ra0) * 15 * math.cos(math.radians(de0)) * 38 * s
    py = -(de - de0) * 38 * s
    a = math.radians(rot)
    return x + px * math.cos(a) - py * math.sin(a), y + px * math.sin(a) + py * math.cos(a)


def constellation_pro(stars, lines=(), line_color="#9fc0ff", line_opacity=0.55, colors=None, faces=None, names=None,
                      size=1.0, name_size=40):
    """Draw a star pattern. stars: {name: (x, y, magnitude)} in screen pixels; lines: pairs of names.
    colors: {name: hex} (default white-blue); faces: {name: cute_face mood}; names: {name: label text}."""
    colors, faces, names = colors or {}, faces or {}, names or {}
    out = ""
    for a, b in lines:
        (ax, ay, _), (bx, by, _) = stars[a], stars[b]
        out += f'<path d="M{ax:.1f} {ay:.1f} L{bx:.1f} {by:.1f}" stroke="{line_color}" stroke-width="{5 * size:.1f}" stroke-linecap="round" opacity="{line_opacity}" stroke-dasharray="{2 * size:.0f} {12 * size:.0f}"/>'
    for n_, (sx, sy, mag) in stars.items():
        col = colors.get(n_, "#eaf2ff")
        rad = max(5.0, (5.2 - mag) * 5.5) * size
        if n_ in faces:
            rad = max(rad, 46 * size)
        hg, hdef = radial([(0, col, 0.9), (0.3, col, 0.35), (1, col, 0)])
        out += hdef + f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{rad * 3.6:.1f}" fill="url(#{hg})"/>'
        if n_ in faces:
            bg, bdef = radial([(0, "#ffffff", 1), (0.6, col, 1), (1, _shade(col, -0.25), 1)], cx=0.38, cy=0.32, r=0.8)
            pts = [(sx + math.cos(-math.pi / 2 + k * math.pi / 5) * (rad * 1.25 if k % 2 == 0 else rad * 0.62),
                    sy + math.sin(-math.pi / 2 + k * math.pi / 5) * (rad * 1.25 if k % 2 == 0 else rad * 0.62)) for k in range(10)]
            out += bdef + (f'<path d="{smooth_d(pts)}" fill="url(#{bg})" stroke="{_shade(col, -0.55)}" stroke-width="{rad * 0.08:.1f}" stroke-linejoin="round"/>'
                           + cute_face(sx, sy + rad * 0.05, rad / 150, faces[n_], line=_shade(col, -0.65), iris=_shade(col, -0.45),
                                       eye_gap=40, eye_r=22, mouth_y=36))
        else:
            out += sparkle(sx, sy, rad * 1.7, col) + f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{rad * 0.55:.1f}" fill="#ffffff"/>'
        if n_ in names:
            out += pro_label(sx, sy + rad * (2.6 if n_ in faces else 2.4) + name_size * 0.5, names[n_], name_size, col)
    return out


def gemini_pro(x=960, y=540, s=1.0, rot=90, lines=True, faces=None, names=False, minor=True, size=None,
               castor="#f4f8ff", pollux="#ffd27a"):
    """Gemini, the Twins, from the real star positions. Castor shines white and Pollux golden (EarthSky).
    faces: {"Castor": mood, "Pollux": mood} gives the two bright stars friendly faces. names=True labels them."""
    st = {n_: (*gemini_xy(n_, x, y, s, rot), v[2]) for n_, v in GEMINI_STARS.items() if minor or v[2] < 3.0}
    ln = [p for p in GEMINI_LINES if p[0] in st and p[1] in st] if lines else []
    nm = {"Castor": "CASTOR", "Pollux": "POLLUX"} if names else {}
    return constellation_pro(st, ln, colors={"Castor": castor, "Pollux": pollux}, faces=faces, names=nm, size=size or s)


def crescent_moon_pro(x, y, r=120, lit=0.2, rot=-25, face=None, nightcap=False, glow=True, earthshine=True):
    """A thin Moon. lit = how much of it is lit (0.05 = a sliver, 0.45 = nearly half); the lit side is on the right before
    rot turns it. face: a cute_face mood drawn on the thick part ("blink" looks sleepy). nightcap=True adds a floppy
    nightcap (the Moon going to bed early)."""
    rx = r * (1 - 2 * min(0.49, lit))
    g, gdef = radial([(0, "#fffdf0", 1), (0.6, "#fff1b8", 1), (1, "#e9c86a", 1)], cx=0.75, cy=0.35, r=0.9)
    d = f"M0 {-r} A {r} {r} 0 0 1 0 {r} A {rx:.1f} {r} 0 0 0 0 {-r} Z"
    out = gdef
    if glow:
        hg, hdef = radial([(0, "#fff6d0", 0.45), (0.5, "#fff6d0", 0.12), (1, "#fff6d0", 0)])
        out += hdef + f'<circle cx="{r * 0.4:.0f}" cy="0" r="{r * 2.6:.0f}" fill="url(#{hg})"/>'
    if earthshine:
        out += f'<circle cx="0" cy="0" r="{r}" fill="#3a4a8a" opacity="0.28"/>'
    out += (f'<path d="{d}" fill="url(#{g})" stroke="#b89a3a" stroke-width="{max(3.0, r * 0.035):.1f}" stroke-linejoin="round"/>'
            f'<path d="M{r * 0.35:.1f} {-r * 0.86:.1f} A {r * 0.95:.1f} {r * 0.95:.1f} 0 0 1 {r * 0.92:.1f} {-r * 0.1:.1f}" stroke="#ffffff" '
            f'stroke-width="{r * 0.07:.1f}" fill="none" opacity="0.7" stroke-linecap="round"/>')
    if face:
        fx = (rx + r) / 2 + r * 0.02
        er = r * 0.07
        if face in ("blink", "joy"):
            eye = f'<path d="M{fx - er * 1.3:.1f} {-r * 0.22:.1f} Q {fx:.1f} {-r * 0.22 + er * 1.2:.1f} {fx + er * 1.3:.1f} {-r * 0.22:.1f}" stroke="#7a5a1a" stroke-width="{er * 0.45:.1f}" fill="none" stroke-linecap="round"/>'
        else:
            eye = (f'<circle cx="{fx:.1f}" cy="{-r * 0.22:.1f}" r="{er * 1.25:.1f}" fill="#4a3a1a"/>'
                   f'<circle cx="{fx - er * 0.4:.1f}" cy="{-r * 0.22 - er * 0.45:.1f}" r="{er * 0.45:.1f}" fill="#ffffff"/>')
        out += (eye + f'<ellipse cx="{fx + er * 0.2:.1f}" cy="{-r * 0.02:.1f}" rx="{er * 1.2:.1f}" ry="{er * 0.7:.1f}" fill="#ff9fb0" opacity="0.7"/>'
                f'<path d="M{fx - er * 1.1:.1f} {r * 0.16:.1f} Q {fx:.1f} {r * 0.16 + er * 1.4:.1f} {fx + er * 1.1:.1f} {r * 0.14:.1f}" stroke="#7a5a1a" stroke-width="{er * 0.4:.1f}" fill="none" stroke-linecap="round"/>')
    if nightcap:
        cg, cdef = linear([(0, "#7a8cff", 1), (1, "#4a52c8", 1)], x1=0, y1=0, x2=1, y2=1)
        out += cdef + (f'<path d="M{-r * 0.12:.1f} {-r * 0.82:.1f} C {r * 0.1:.1f} {-r * 1.5:.1f}, {r * 0.7:.1f} {-r * 1.55:.1f}, {r * 1.25:.1f} {-r * 1.1:.1f} '
                       f'C {r * 0.95:.1f} {-r * 1.05:.1f}, {r * 0.75:.1f} {-r * 0.8:.1f}, {r * 0.62:.1f} {-r * 0.62:.1f} Z" fill="url(#{cg})" stroke="#2a2a7a" stroke-width="{r * 0.04:.1f}" stroke-linejoin="round"/>'
                       f'<path d="M{-r * 0.2:.1f} {-r * 0.78:.1f} Q {r * 0.25:.1f} {-r * 0.92:.1f} {r * 0.68:.1f} {-r * 0.56:.1f}" stroke="#ffffff" stroke-width="{r * 0.16:.1f}" fill="none" stroke-linecap="round"/>'
                       f'<circle cx="{r * 1.28:.1f}" cy="{-r * 1.08:.1f}" r="{r * 0.13:.1f}" fill="#ffffff" stroke="#2a2a7a" stroke-width="{r * 0.03:.1f}"/>')
    return f'<g transform="translate({x} {y}) rotate({rot})">{out}</g>'


def clock_pro(x, y, r=150, hour=9, minute=0, wedge=None, color="#38c8ff", face=None, bells=True, hands=True):
    """A cute alarm clock. wedge=(from_minute, to_minute, colour) shades part of the dial (e.g. (0, 30, "#ffd23f") for
    half an hour). face: a cute_face mood on the lower dial. (x, y) = the dial's centre."""
    line = _shade(color, -0.6)
    g, gdef = radial([(0, _shade(color, 0.5), 1), (0.6, color, 1), (1, _shade(color, -0.3), 1)], cx=0.35, cy=0.3, r=0.85)
    out = gdef
    if bells:
        for sgn in (-1, 1):
            bx, by = sgn * r * 0.62, -r * 0.92
            out += (f'<path d="M{bx - r * 0.3:.1f} {by + r * 0.12:.1f} A {r * 0.3:.1f} {r * 0.3:.1f} 0 0 1 {bx + r * 0.3:.1f} {by + r * 0.12:.1f} Z" '
                    f'fill="url(#{g})" stroke="{line}" stroke-width="{r * 0.05:.1f}" transform="rotate({sgn * 28} {bx:.1f} {by:.1f})"/>')
        out += (f'<path d="M{-r * 0.55:.1f} {r * 0.85:.1f} L{-r * 0.75:.1f} {r * 1.12:.1f} M{r * 0.55:.1f} {r * 0.85:.1f} L{r * 0.75:.1f} {r * 1.12:.1f}" '
                f'stroke="{line}" stroke-width="{r * 0.1:.1f}" stroke-linecap="round"/>')
    out += f'<circle r="{r}" fill="url(#{g})" stroke="{line}" stroke-width="{r * 0.05:.1f}"/><circle r="{r * 0.8:.1f}" fill="#ffffff" stroke="{line}" stroke-width="{r * 0.03:.1f}"/>'
    if wedge:
        m0, m1, wc = wedge
        a0, a1 = math.radians(m0 * 6 - 90), math.radians(m1 * 6 - 90)
        R = r * 0.8
        big = 1 if (m1 - m0) % 60 > 30 else 0
        out += (f'<path d="M0 0 L{math.cos(a0) * R:.1f} {math.sin(a0) * R:.1f} A {R:.1f} {R:.1f} 0 {big} 1 {math.cos(a1) * R:.1f} {math.sin(a1) * R:.1f} Z" '
                f'fill="{wc}" opacity="0.75"/>')
    for k in range(12):
        a = math.radians(k * 30 - 90)
        L1 = r * (0.62 if k % 3 == 0 else 0.68)
        out += (f'<path d="M{math.cos(a) * L1:.1f} {math.sin(a) * L1:.1f} L{math.cos(a) * r * 0.74:.1f} {math.sin(a) * r * 0.74:.1f}" '
                f'stroke="{line}" stroke-width="{r * (0.04 if k % 3 == 0 else 0.025):.1f}" stroke-linecap="round"/>')
    if face:
        out += cute_face(0, r * 0.3, r / 420, face, line=line, iris=_shade(color, -0.4), eye_gap=40, eye_r=22, mouth_y=36)
    if hands:
        ah = math.radians((hour % 12 + minute / 60) * 30 - 90)
        am = math.radians(minute * 6 - 90)
        out += (f'<path d="M0 0 L{math.cos(ah) * r * 0.42:.1f} {math.sin(ah) * r * 0.42:.1f}" stroke="{line}" stroke-width="{r * 0.075:.1f}" stroke-linecap="round"/>'
                f'<path d="M0 0 L{math.cos(am) * r * 0.62:.1f} {math.sin(am) * r * 0.62:.1f}" stroke="{line}" stroke-width="{r * 0.05:.1f}" stroke-linecap="round"/>'
                f'<circle r="{r * 0.07:.1f}" fill="#ff5a6e" stroke="{line}" stroke-width="{r * 0.025:.1f}"/>')
    out += f'<path d="M{-r * 0.7:.1f} {-r * 0.35:.1f} A {r * 0.78:.1f} {r * 0.78:.1f} 0 0 1 {-r * 0.3:.1f} {-r * 0.72:.1f}" stroke="#ffffff" stroke-width="{r * 0.06:.1f}" fill="none" opacity="0.6" stroke-linecap="round"/>'
    return f'<g transform="translate({x} {y})">{out}</g>'


def telescope_pro(x, y, s=1.0, rot=-28, color="#5a6ad0"):
    """A little telescope on a tripod. (x, y) = the ground under the tripod; rot tilts the tube (negative = up and right)."""
    line = _shade(color, -0.6)
    tg, tdef = linear([(0, _shade(color, 0.45), 1), (0.5, color, 1), (1, _shade(color, -0.35), 1)])
    g = (f'<ellipse cx="0" cy="4" rx="150" ry="18" fill="#000000" opacity="0.25"/>'
         f'<path d="M0 -230 L-120 0 M0 -230 L120 0 M0 -230 L10 4" stroke="#6b4a2c" stroke-width="16" stroke-linecap="round"/>'
         f'<path d="M0 -230 L-120 0 M0 -230 L120 0" stroke="#a8784a" stroke-width="7" stroke-linecap="round"/>'
         f'<g transform="translate(0 -250) rotate({rot})">'
         f'<rect x="-170" y="-34" width="300" height="68" rx="20" fill="url(#{tg})" stroke="{line}" stroke-width="8"/>'
         f'<rect x="120" y="-46" width="60" height="92" rx="16" fill="{_shade(color, -0.15)}" stroke="{line}" stroke-width="8"/>'
         f'<ellipse cx="180" cy="0" rx="12" ry="40" fill="#bfe8ff" stroke="{line}" stroke-width="6"/>'
         f'<rect x="-210" y="-16" width="44" height="32" rx="8" fill="#3a3f5c" stroke="{line}" stroke-width="6"/>'
         f'<path d="M-140 -20 H90" stroke="#ffffff" stroke-width="9" opacity="0.4" stroke-linecap="round"/>'
         f'<rect x="-20" y="-40" width="40" height="80" rx="10" fill="#ffd23f" stroke="{line}" stroke-width="6"/></g>'
         f'<circle cx="0" cy="-250" r="16" fill="#3a3f5c" stroke="{line}" stroke-width="6"/>')
    return tdef + f'<g transform="translate({x} {y}) scale({s})">{g}</g>'


def airplane_pro(x, y, s=1.0, color="#ffffff", accent="#38c8ff", flip=False):
    """A friendly passenger jet seen from the side (no airline). (x, y) = its middle; flies right."""
    line = "#3a4a7a"
    fg, fdef = linear([(0, "#ffffff", 1), (0.6, color, 1), (1, _shade(color, -0.2), 1)])
    g = (f'<path d="M-40 -10 L-120 -120 L-70 -120 L60 -10 Z" fill="{accent}" stroke="{line}" stroke-width="7" stroke-linejoin="round"/>'
         f'<path d="M-250 -30 L-300 -140 L-250 -140 L-190 -40 Z" fill="{accent}" stroke="{line}" stroke-width="7" stroke-linejoin="round"/>'
         f'<path d="M-300 -40 C -300 -70, -250 -76, -200 -76 L190 -76 C 260 -76, 310 -50, 320 -16 C 300 14, 250 22, 190 22 L-230 22 C -280 22, -300 0, -300 -40 Z" '
         f'fill="url(#{fg})" stroke="{line}" stroke-width="8" stroke-linejoin="round"/>'
         f'<path d="M240 -62 C 268 -58, 292 -44, 302 -30 L262 -30 Z" fill="#5a7ad0" stroke="{line}" stroke-width="5"/>'
         + "".join(f'<circle cx="{-160 + k * 42}" cy="-42" r="11" fill="#bfe8ff" stroke="{line}" stroke-width="4"/>' for k in range(9))
         + f'<path d="M-260 -6 H250" stroke="{accent}" stroke-width="10"/>'
         f'<path d="M-30 6 L-140 110 L-80 110 L70 6 Z" fill="{_shade(accent, -0.15)}" stroke="{line}" stroke-width="7" stroke-linejoin="round"/>'
         f'<rect x="-70" y="30" width="80" height="34" rx="16" fill="#c9d2e8" stroke="{line}" stroke-width="6"/>'
         f'<path d="M-200 -66 H160" stroke="#ffffff" stroke-width="8" opacity="0.7" stroke-linecap="round"/>')
    sx = -s if flip else s
    return fdef + f'<g transform="translate({x} {y}) scale({sx} {s})">{g}</g>'


def firework_pro(x, y, r=180, colors=("#ff5a6e", "#ffd23f", "#4dff88", "#4d9dff"), seed=1, rays=18):
    """A firework burst: rays of glowing dots fanning out from the middle."""
    rr = random.Random(seed)
    hg, hdef = radial([(0, "#ffffff", 0.5), (0.4, colors[0], 0.18), (1, colors[0], 0)])
    out = hdef + f'<circle cx="{x}" cy="{y}" r="{r * 1.3:.0f}" fill="url(#{hg})"/>'
    for k in range(rays):
        a = 2 * math.pi * k / rays + rr.uniform(-0.05, 0.05)
        col = colors[k % len(colors)]
        L = r * rr.uniform(0.85, 1.05)
        out += (f'<path d="M{x + math.cos(a) * r * 0.25:.1f} {y + math.sin(a) * r * 0.25:.1f} L{x + math.cos(a) * L * 0.85:.1f} {y + math.sin(a) * L * 0.85:.1f}" '
                f'stroke="{col}" stroke-width="{r * 0.035:.1f}" stroke-linecap="round" opacity="0.8"/>'
                f'<circle cx="{x + math.cos(a) * L:.1f}" cy="{y + math.sin(a) * L:.1f}" r="{r * 0.05:.1f}" fill="{col}"/>'
                f'<circle cx="{x + math.cos(a) * L:.1f}" cy="{y + math.sin(a) * L:.1f}" r="{r * 0.022:.1f}" fill="#ffffff"/>')
    return out + sparkle(x, y, r * 0.22, "#ffffff")


def spacecraft_pro(x, y, s=1.0, kind="telescope", rot=0, panel="#3a6ad0"):
    """A generic spacecraft. kind: telescope (a tube with an open end and two solar panels, like an early infrared
    space telescope) or probe (a gold box with long solar panels and a dish). (x, y) = its middle."""
    line = "#2a3358"
    pg, pdef = linear([(0, _shade(panel, 0.3), 1), (1, _shade(panel, -0.25), 1)], x1=0, y1=0, x2=1, y2=1)
    def wing(x0, w, h, y0=0):
        cells = "".join(f'<path d="M{x0 + w * k / 4:.1f} {y0 - h / 2:.1f} V{y0 + h / 2:.1f}" stroke="#bfd6ff" stroke-width="3" opacity="0.6"/>' for k in range(1, 4))
        return (f'<rect x="{x0:.1f}" y="{y0 - h / 2:.1f}" width="{w}" height="{h}" rx="6" fill="url(#{pg})" stroke="{line}" stroke-width="6"/>'
                f'<path d="M{x0:.1f} {y0} H{x0 + w:.1f}" stroke="#bfd6ff" stroke-width="3" opacity="0.6"/>{cells}')
    if kind == "probe":
        gg, gdef = linear([(0, "#ffe9a0", 1), (0.5, "#f2b33a", 1), (1, "#b06a12", 1)], x1=0, y1=0, x2=1, y2=1)
        g = (gdef + f'<path d="M-90 0 H-300 M90 0 H300" stroke="{line}" stroke-width="10"/>' + wing(-320, 200, 90) + wing(120, 200, 90)
             + f'<rect x="-80" y="-80" width="160" height="160" rx="16" fill="url(#{gg})" stroke="{line}" stroke-width="8"/>'
             f'<path d="M-60 -50 L40 -60 M-50 20 L50 30" stroke="#fff3c0" stroke-width="6" opacity="0.6"/>'
             f'<path d="M0 -80 V-110" stroke="{line}" stroke-width="8"/><path d="M-70 -110 Q 0 -190 70 -110 Z" fill="#eef2ff" stroke="{line}" stroke-width="7"/>'
             f'<circle cx="0" cy="-138" r="9" fill="{line}"/>')
    else:
        tg, tdef = linear([(0, "#ffffff", 1), (0.5, "#d8deef", 1), (1, "#9aa4c4", 1)])
        g = (tdef + f'<path d="M0 -70 V-110 M0 70 V110" stroke="{line}" stroke-width="10"/>'
             + wing(-80, 160, 110, -170) + wing(-80, 160, 110, 170)
             + f'<rect x="-190" y="-70" width="380" height="140" rx="34" fill="url(#{tg})" stroke="{line}" stroke-width="8"/>'
             f'<ellipse cx="190" cy="0" rx="26" ry="70" fill="#2a3358" stroke="{line}" stroke-width="8"/>'
             f'<ellipse cx="190" cy="0" rx="12" ry="44" fill="#5a6ad0"/>'
             f'<rect x="-120" y="-70" width="30" height="140" fill="#ffd23f" stroke="{line}" stroke-width="5"/>'
             f'<path d="M-160 -44 H150" stroke="#ffffff" stroke-width="10" opacity="0.7" stroke-linecap="round"/>')
    return pdef + f'<g transform="translate({x} {y}) rotate({rot}) scale({s})">{g}</g>'


def blanket_pro(x, y, w=620, h=170, color="#ff5a6e", stripe="#ffd23f"):
    """A cosy plaid blanket lying on the ground, seen in perspective. (x, y) = its middle."""
    line = _shade(color, -0.55)
    cid = _id("bk")
    top, bot = w * 0.42, w * 0.5
    d = f"M{-top:.1f} {-h / 2:.1f} L{top:.1f} {-h / 2:.1f} L{bot:.1f} {h / 2:.1f} L{-bot:.1f} {h / 2:.1f} Z"
    stripes = "".join(f'<path d="M{-top + k * top / 3:.1f} {-h / 2:.1f} L{-bot + k * bot / 3:.1f} {h / 2:.1f}" stroke="{stripe}" stroke-width="{w * 0.025:.1f}" opacity="0.8"/>' for k in range(1, 6))
    stripes += "".join(f'<path d="M{-w:.1f} {-h / 2 + k * h / 4:.1f} H{w:.1f}" stroke="#ffffff" stroke-width="{h * 0.06:.1f}" opacity="0.45"/>' for k in range(1, 4))
    fringe = "".join(f'<path d="M{-bot + k * bot / 10:.1f} {h / 2:.1f} v{h * 0.12:.1f}" stroke="{stripe}" stroke-width="5" stroke-linecap="round"/>' for k in range(1, 20))
    return (f'<g transform="translate({x} {y})"><ellipse cx="0" cy="{h * 0.55:.1f}" rx="{bot * 1.05:.1f}" ry="{h * 0.2:.1f}" fill="#000000" opacity="0.18"/>'
            f'<clipPath id="{cid}"><path d="{d}"/></clipPath><path d="{d}" fill="{color}"/>'
            f'<g clip-path="url(#{cid})">{stripes}</g>{fringe}<path d="{d}" fill="none" stroke="{line}" stroke-width="7" stroke-linejoin="round"/></g>')


# ================================================================ ANIMAL SENSES (Dec 2026, would-you-rather super senses video)
# Reusable pieces: eagle_pro() (golden eagle, perched or soaring), chameleon_pro() (each turret eye looks its own way,
# optional sticky tongue, curly tail, on a branch), bat_pro() (front view, wings open, sound waves are separate),
# elephant_pro() (African elephant, lifts a front foot to "listen", trunk down/up/ground), dog_pro() (floppy-eared,
# stand or sniff, wiggly nostrils), snake_pro() (friendly coiled snake, forked tongue), butterfly_pro() (wings open,
# six little legs, glowing taste-feet), catfish_pro() (long whiskers, optional glowing taste buds), star_mole_pro()
# (the star-nosed mole with its 22-ray star, nose_hidden for quizzes, a sniffing bubble), rabbit_pro(), moth_pro(),
# sense_icon_pro() (eye, ear, nose, tongue, hand - the five senses), and places: savanna_pro(), meadow_pro(),
# rainforest_pro(), mountains_pro(), soil_section() (a mole tunnel), murky_river(), branch_pro().
# Every animal takes palette "silhouette" (one flat colour, no face) for guessing games.


def _g(x, y, s, flip, inner, rot=0):
    sx = -s if flip else s
    r = f" rotate({rot})" if rot else ""
    return f'<g transform="translate({x} {y}) scale({sx} {s}){r}">{inner}</g>'


def _grad3(P, cx=0.4, cy=0.3, r=0.8):
    gid, gdef = radial([(0, P["light"], 1), (0.55, P["base"], 1), (1, P["dark"], 1)], cx=cx, cy=cy, r=r)
    return gid, gdef


EAGLE = {
    "golden": dict(light="#c98a4e", base="#7a4a2a", dark="#4a2a16", line="#2a170c", nape="#f2b440", nape_light="#ffe08a",
                   wing="#5e3820", wing_light="#8a5a34", cere="#ffcf3f", beak="#4a4f66", beak_light="#9aa3c0",
                   foot="#ffc53a", talon="#1f1a24", iris="#b8641e", tail="#6a4228", band="#e8d2b0"),
}


def eagle_pro(x, y, s=1.0, palette="golden", face="happy", pose="perch", flip=False, look=(0, 0), shadow=False):
    """An original cute golden eagle. pose perch: standing, facing right, wings folded; (x, y) = under its feet
    (put it on a rock or branch); ~560 px tall at s=1. pose fly: soaring with wings spread (~980 px wide), (x, y) = body
    centre. palette: golden, silhouette. Big glossy eyes under a friendly brow, yellow cere, dark hooked beak tip."""
    sil = palette == "silhouette"
    P = dict(_sil(EAGLE["golden"])) if sil else EAGLE[palette]
    line = P["line"]
    st = f'stroke="{line}" stroke-width="8" stroke-linejoin="round"'
    bg_, bdef = _grad3(P)
    ng, ndef = radial([(0, P["nape_light"], 1), (0.6, P["nape"], 1), (1, P["base"], 1)], cx=0.45, cy=0.35, r=0.7)
    wg, wdef = linear([(0, P["wing_light"], 1), (1, P["wing"], 1)])
    body = P["base"] if sil else f"url(#{bg_})"
    nape = P["nape"] if sil else f"url(#{ng})"
    wing = P["wing"] if sil else f"url(#{wg})"
    g = bdef + ndef + wdef

    def head(hx, hy, r=86):
        out = f'<circle cx="{hx}" cy="{hy}" r="{r}" fill="{body}" {st}/>'
        if not sil:
            cid = _id("en")
            out += (f'<clipPath id="{cid}"><circle cx="{hx}" cy="{hy}" r="{r - 4}"/></clipPath><g clip-path="url(#{cid})">'
                    f'<path d="M{hx - r * 1.1} {hy + r * 0.5} C {hx - r * 0.9} {hy - r * 0.6}, {hx - r * 0.2} {hy - r * 1.1}, {hx + r * 0.5} {hy - r * 1.05} '
                    f'C {hx + r * 0.2} {hy - r * 0.7}, {hx - r * 0.3} {hy - r * 0.3}, {hx - r * 0.45} {hy + r * 0.6} Z" fill="{nape}"/>'
                    f'<ellipse cx="{hx + r * 0.3}" cy="{hy + r * 0.05}" rx="{r * 0.55}" ry="{r * 0.5}" fill="{P["light"]}" opacity="0.45"/></g>')
        # hooked beak: yellow cere, dark hooked tip, facing right
        bk = (f"M{hx + r * 0.62} {hy - r * 0.42} C {hx + r * 1.2} {hy - r * 0.62}, {hx + r * 1.72} {hy - r * 0.2}, {hx + r * 1.66} {hy + r * 0.42} "
              f"C {hx + r * 1.62} {hy + r * 0.62}, {hx + r * 1.48} {hy + r * 0.6}, {hx + r * 1.44} {hy + r * 0.42} "
              f"C {hx + r * 1.36} {hy + r * 0.2}, {hx + r * 1.0} {hy + r * 0.18}, {hx + r * 0.6} {hy + r * 0.22} Z")
        out += f'<path d="{bk}" fill="{P["beak"]}" {st}/>'
        if not sil:
            out += (f'<path d="M{hx + r * 0.6} {hy - r * 0.44} C {hx + r * 0.95} {hy - r * 0.58}, {hx + r * 1.15} {hy - r * 0.5}, {hx + r * 1.2} {hy - r * 0.3} '
                    f'C {hx + r * 1.22} {hy - r * 0.05}, {hx + r * 1.1} {hy + r * 0.2}, {hx + r * 0.6} {hy + r * 0.22} Z" fill="{P["cere"]}" {st}/>'
                    f'<path d="M{hx + r * 1.28} {hy - r * 0.36} C {hx + r * 1.5} {hy - r * 0.24}, {hx + r * 1.6} {hy}, {hx + r * 1.58} {hy + r * 0.22}" '
                    f'stroke="{P["beak_light"]}" stroke-width="7" fill="none" stroke-linecap="round" opacity="0.8"/>'
                    f'<ellipse cx="{hx + r * 0.95}" cy="{hy - r * 0.22}" rx="{r * 0.08}" ry="{r * 0.05}" fill="{line}"/>'
                    f'<path d="M{hx + r * 0.66} {hy + r * 0.24} C {hx + r * 0.9} {hy + r * 0.4}, {hx + r * 1.2} {hy + r * 0.38}, {hx + r * 1.42} {hy + r * 0.36}" '
                    f'stroke="{line}" stroke-width="6" fill="none" stroke-linecap="round"/>')
            out += f'<path d="M{hx - r * 0.75} {hy - r * 0.3} C {hx - r * 0.5} {hy - r * 0.85}, {hx + r * 0.1} {hy - r * 0.98}, {hx + r * 0.5} {hy - r * 0.78}" stroke="#ffffff" stroke-width="10" fill="none" opacity="0.35" stroke-linecap="round"/>'
            for k in range(5):
                fx_, fy_ = hx - r * 0.7 + k * r * 0.22, hy + r * 0.55 + (k % 2) * 8
                out += f'<path d="M{fx_} {fy_} q 10 18 22 4" stroke="{P["base"]}" stroke-width="6" fill="none" opacity="0.55" stroke-linecap="round"/>'
            out += cute_face(hx + r * 0.26, hy - r * 0.1, r / 86 * 0.95, face, line=line, iris=P["iris"], look=look, eye_gap=34, eye_r=27, mouth=False, blush="#ff9f9f")
            # a friendly brow ridge (the "eagle look", kept soft)
            if face not in ("joy", "blink"):
                out += (f'<path d="M{hx - r * 0.22} {hy - r * 0.6} Q {hx + r * 0.25} {hy - r * 0.78} {hx + r * 0.7} {hy - r * 0.55}" '
                        f'stroke="{P["dark"]}" stroke-width="{r * 0.14:.1f}" fill="none" stroke-linecap="round" opacity="0.8"/>')
        return out

    if pose == "fly":
        wings = ""
        for sd in (-1, 1):
            tip = [(sd * 60, -30), (sd * 200, -110), (sd * 360, -120), (sd * 470, -90)]
            fingers = ""
            for k in range(5):
                fx_ = sd * (400 + k * 18)
                fy_ = -96 + k * 30
                fingers += (f'<path d="M{sd * 380} {fy_ - 4} C {sd * 430} {fy_ - 22}, {fx_ + sd * 70} {fy_ - 14}, {fx_ + sd * 96} {fy_ + 6} '
                            f'C {fx_ + sd * 60} {fy_ + 22}, {sd * 420} {fy_ + 24}, {sd * 380} {fy_ + 22} Z" fill="{wing}" {st}/>')
            wpath = (f"M{sd * 50} -40 C {sd * 160} -130, {sd * 300} -140, {sd * 420} -110 L{sd * 430} 40 "
                     f"C {sd * 330} 60, {sd * 200} 70, {sd * 60} 50 Z")
            wings += fingers + f'<path d="{wpath}" fill="{wing}" {st}/>'
            if not sil:
                wings += (f'<path d="M{sd * 70} -30 C {sd * 170} -110, {sd * 300} -118, {sd * 410} -96 L{sd * 410} -50 '
                          f'C {sd * 300} -60, {sd * 170} -40, {sd * 70} 0 Z" fill="{P["wing_light"]}" opacity="0.55"/>')
                for k in range(6):
                    fx_ = sd * (110 + k * 55)
                    wings += f'<path d="M{fx_} 20 q {sd * 20} 34 {sd * 44} 30" stroke="{line}" stroke-width="5" fill="none" opacity="0.5" stroke-linecap="round"/>'
        g += wings
        g += f'<path d="M-46 60 L-80 190 C -40 210, 40 210, 80 190 L46 60 Z" fill="{P["tail"]}" {st}/>'
        if not sil:
            g += f'<path d="M-60 160 C -20 176, 20 176, 60 160" stroke="{P["band"]}" stroke-width="9" fill="none" opacity="0.7"/>'
        g += f'<ellipse cx="0" cy="10" rx="80" ry="110" fill="{body}" {st}/>'
        g += f'<path d="M-30 100 C -30 130, -10 140, -6 120 M30 100 C 30 130, 10 140, 6 120" stroke="{P["foot"]}" stroke-width="16" fill="none" stroke-linecap="round"/>'
        g += head(10, -110, 74)
        return _g(x, y, s, flip, g)

    if shadow:
        g += ground_shadow(0, 4, 300, 34, 0.3, "#2a1a10")
    # tail hanging behind the perch
    g += f'<path d="M-50 -150 L-130 40 C -104 58, -66 62, -40 52 L10 -120 Z" fill="{P["tail"]}" {st}/>'
    if not sil:
        g += f'<path d="M-108 24 C -90 34, -66 36, -46 30" stroke="{P["band"]}" stroke-width="8" fill="none" opacity="0.6"/>'
    bodyp = [(-80, -130), (-104, -250), (-72, -350), (10, -392), (80, -360), (104, -260), (90, -150), (44, -84), (-36, -76)]
    g += f'<path d="{smooth_d(bodyp)}" fill="{body}" {st}/>'
    if not sil:
        g += f'<path d="{smooth_d([(20, -340), (80, -320), (96, -240), (80, -150), (40, -110), (30, -200)])}" fill="{P["light"]}" opacity="0.45"/>'
        for k in range(9):
            fx_, fy_ = 30 + (k % 3) * 22, -300 + (k // 3) * 60
            g += f'<path d="M{fx_} {fy_} q 8 12 18 2" stroke="{P["dark"]}" stroke-width="5" fill="none" opacity="0.5" stroke-linecap="round"/>'
    # feathered legs ("trousers") and yellow feet with dark talons
    for lx in (-30, 34):
        g += f'<path d="{fluffy([(lx - 34, -120), (lx + 30, -120), (lx + 26, -36), (lx - 30, -36)], 0.22)}" fill="{body}" {st}/>'
        for k, (tx, ty) in enumerate(((lx - 40, 2), (lx - 8, 8), (lx + 26, 6), (lx + 50, 0))):
            g += (f'<path d="M{lx} -38 Q {(lx + tx) / 2} {ty - 26} {tx} {ty - 4}" stroke="{line}" stroke-width="26" fill="none" stroke-linecap="round"/>'
                  f'<path d="M{lx} -38 Q {(lx + tx) / 2} {ty - 26} {tx} {ty - 4}" stroke="{P["foot"]}" stroke-width="16" fill="none" stroke-linecap="round"/>'
                  f'<path d="M{tx} {ty - 6} q {6 if tx > lx else -6} 6 {2 if tx > lx else -2} 16" stroke="{P["talon"]}" stroke-width="9" fill="none" stroke-linecap="round"/>')
    # folded wing (near side)
    wp = [(-34, -330), (14, -300), (30, -220), (12, -130), (-36, -50), (-96, -26), (-120, -96), (-106, -236)]
    g += f'<path d="{smooth_d(wp)}" fill="{wing}" {st}/>'
    if not sil:
        g += f'<path d="{smooth_d([(-24, -312), (8, -290), (18, -230), (-60, -200), (-94, -230), (-74, -300)])}" fill="{P["wing_light"]}" opacity="0.6"/>'
        for k in range(5):
            y_ = -160 + k * 26
            g += f'<path d="M{-100 + k * 12} {y_} C {-60 + k * 6} {y_ + 16}, {-10} {y_ + 6}, {30 - k * 8} {y_ - 20}" stroke="{line}" stroke-width="5" fill="none" opacity="0.45" stroke-linecap="round"/>'
        g += f'<path d="M-96 -240 C -80 -300, -40 -326, 0 -330" stroke="#ffffff" stroke-width="9" fill="none" opacity="0.3" stroke-linecap="round"/>'
    g += head(30, -430)
    return _g(x, y, s, flip, g)


CHAM = {
    "green": dict(light="#e4ff9e", base="#7ed44a", dark="#3a9a2e", line="#1f5a1e", stripe="#f6ffb0", crest="#5ab83a",
                  eye="#9be05a", pupil="#1b1d3a", belly="#d4f59a", tongue="#ff7aa0", tongue_line="#a83a5a"),
    "turquoise": dict(light="#c8fff4", base="#3fd0b8", dark="#188a86", line="#0d4a52", stripe="#fff2a8", crest="#2ab0a0",
                      eye="#6ae8d0", pupil="#1b1d3a", belly="#bff5e6", tongue="#ff7aa0", tongue_line="#a83a5a"),
}


def chameleon_pro(x, y, s=1.0, palette="green", face="happy", look_front=0, look_back=180, tongue=0.0, tongue_angle=-8,
                  flip=False, shadow=False):
    """An original cute chameleon gripping a branch, facing right; (x, y) = the top of the branch under its middle.
    ~330 px tall (plus a curly tail below the branch), ~560 px long at s=1. Two cone-shaped turret eyes look their own
    way: look_front / look_back are angles in degrees (0 = right, 90 = down, 180 = left, -90 = up).
    tongue: 0 (in) .. 1 (shot out ~420 px) along tongue_angle. face: happy, joy (eyes closed), blink.
    palette: green, turquoise, silhouette. Draw the branch itself with branch_pro()."""
    sil = palette == "silhouette"
    P = dict(_sil(CHAM["green"])) if sil else CHAM[palette]
    line = P["line"]
    st = f'stroke="{line}" stroke-width="8" stroke-linejoin="round"'
    bg_, bdef = _grad3(P, 0.45, 0.3, 0.8)
    body = P["base"] if sil else f"url(#{bg_})"
    g = bdef
    # curly tail (below the branch): back, down, then coiled inward
    pts = [(-150, -74), (-200, -50), (-238, -4)]
    cx_, cy_ = -205, 62
    for k in range(60):
        t = k / 59
        ang = math.radians(195 - t * 520)
        rad = 72 * (1 - t) + 9
        pts.append((cx_ + math.cos(ang) * rad, cy_ + math.sin(ang) * rad))
    wid = [64 - 50 * (i / (len(pts) - 1)) ** 0.8 for i in range(len(pts))]
    g += f'<path d="{smooth_d(ribbon(pts, wid))}" fill="{body}" {st}/>'

    def leg(ax, ay, fx, near):
        col = P["base"] if near or sil else P["dark"]
        out = (f'<path d="M{ax} {ay} Q {(ax + fx) / 2 + 30} {ay + 50} {fx} -6" stroke="{line}" stroke-width="40" fill="none" stroke-linecap="round"/>'
               f'<path d="M{ax} {ay} Q {(ax + fx) / 2 + 30} {ay + 50} {fx} -6" stroke="{col}" stroke-width="26" fill="none" stroke-linecap="round"/>')
        # mitten feet clasping the branch (two bundles of toes)
        out += (f'<path d="M{fx - 6} -10 C {fx - 34} -4, {fx - 40} 22, {fx - 24} 30" stroke="{line}" stroke-width="22" fill="none" stroke-linecap="round"/>'
                f'<path d="M{fx - 6} -10 C {fx - 34} -4, {fx - 40} 22, {fx - 24} 30" stroke="{col}" stroke-width="12" fill="none" stroke-linecap="round"/>'
                f'<path d="M{fx + 6} -10 C {fx + 34} -4, {fx + 40} 22, {fx + 24} 30" stroke="{line}" stroke-width="22" fill="none" stroke-linecap="round"/>'
                f'<path d="M{fx + 6} -10 C {fx + 34} -4, {fx + 40} 22, {fx + 24} 30" stroke="{col}" stroke-width="12" fill="none" stroke-linecap="round"/>')
        return out
    g += leg(-70, -80, -110, False) + leg(110, -80, 150, False)
    bodyp = [(-170, -90), (-150, -190), (-80, -250), (30, -262), (120, -226), (176, -150), (160, -80), (60, -46), (-80, -48)]
    g += f'<path d="{smooth_d(bodyp)}" fill="{body}" {st}/>'
    if not sil:
        cid = _id("ch")
        g += f'<clipPath id="{cid}"><path d="{smooth_d(bodyp)}"/></clipPath><g clip-path="url(#{cid})">'
        for k, bx in enumerate((-110, -30, 50, 120)):
            g += f'<path d="M{bx} -270 C {bx + 20} -200, {bx - 10} -120, {bx + 10} -40" stroke="{P["stripe"]}" stroke-width="22" fill="none" opacity="0.55"/>'
        g += f'<path d="M-180 -70 C -60 -40, 80 -40, 180 -90 L180 -30 L-180 -30 Z" fill="{P["belly"]}" opacity="0.6"/>'
        for k in range(14):
            g += f'<circle cx="{-140 + k * 22}" cy="{-120 + (k % 3) * 22}" r="5" fill="{P["dark"]}" opacity="0.35"/>'
        g += '</g>'
        g += f'<path d="M-140 -190 C -90 -240, -10 -258, 60 -250" stroke="#ffffff" stroke-width="12" fill="none" opacity="0.4" stroke-linecap="round"/>'
    # crest along the back
    crest = "".join(f'<path d="M{cx_ - 14} {cy_ + 4} L{cx_} {cy_ - 20} L{cx_ + 14} {cy_ + 4} Z" fill="{P["crest"]}" {st.replace("8", "5")}/>'
                    for cx_, cy_ in ((-140, -194), (-108, -226), (-72, -246), (-34, -258), (6, -262), (46, -256)))
    g += crest
    # head with a casque
    hp = [(110, -222), (170, -292), (226, -250), (290, -176), (300, -130), (262, -98), (180, -92), (130, -130)]
    # far eye (peeks over the top of the head)
    def turret(ex, ey, r, ang, far=False):
        a = math.radians(ang)
        tx, ty = math.cos(a) * r * 0.36, math.sin(a) * r * 0.36
        col = P["eye"] if not far else _shade(P["eye"], -0.15) if not sil else SIL
        out = f'<circle cx="{ex}" cy="{ey}" r="{r}" fill="{col}" {st}/>'
        if sil:
            return out
        out += "".join(f'<circle cx="{ex + tx * k / 4:.1f}" cy="{ey + ty * k / 4:.1f}" r="{r * (1 - k * 0.2):.1f}" fill="none" stroke="{P["dark"]}" stroke-width="3" opacity="0.5"/>' for k in (1, 2))
        if face in ("joy", "blink"):
            out += (f'<path d="M{ex + tx - r * 0.34:.1f} {ey + ty:.1f} Q {ex + tx:.1f} {ey + ty + r * 0.3:.1f} {ex + tx + r * 0.34:.1f} {ey + ty:.1f}" '
                    f'stroke="{P["pupil"]}" stroke-width="7" fill="none" stroke-linecap="round"/>')
        else:
            out += (f'<circle cx="{ex + tx:.1f}" cy="{ey + ty:.1f}" r="{r * 0.36:.1f}" fill="#ffffff" stroke="{line}" stroke-width="4"/>'
                    f'<circle cx="{ex + tx * 1.12:.1f}" cy="{ey + ty * 1.12:.1f}" r="{r * 0.22:.1f}" fill="{P["pupil"]}"/>'
                    f'<circle cx="{ex + tx * 1.12 + r * 0.08:.1f}" cy="{ey + ty * 1.12 - r * 0.1:.1f}" r="{r * 0.08:.1f}" fill="#ffffff"/>')
        return out
    g += turret(262, -236, 30, look_back, far=True)
    g += f'<path d="{smooth_d(hp)}" fill="{body}" {st}/>'
    if not sil:
        g += f'<path d="M150 -250 C 170 -280, 200 -280, 222 -256" stroke="#ffffff" stroke-width="8" fill="none" opacity="0.4" stroke-linecap="round"/>'
        g += f'<path d="M292 -134 C 262 -118, 230 -112, 196 -124" stroke="{line}" stroke-width="6" fill="none" stroke-linecap="round"/>'
        g += f'<ellipse cx="238" cy="-122" rx="18" ry="9" fill="#ff8fb0" opacity="0.6"/>'
    g += turret(236, -186, 44, look_front)
    if tongue > 0 and not sil:
        a = math.radians(tongue_angle)
        L = 40 + 420 * tongue
        tx, ty = 296 + math.cos(a) * L, -132 + math.sin(a) * L
        g += (f'<path d="M290 -132 L{tx:.1f} {ty:.1f}" stroke="{P["tongue_line"]}" stroke-width="22" stroke-linecap="round"/>'
              f'<path d="M290 -132 L{tx:.1f} {ty:.1f}" stroke="{P["tongue"]}" stroke-width="12" stroke-linecap="round"/>'
              f'<circle cx="{tx:.1f}" cy="{ty:.1f}" r="22" fill="{P["tongue"]}" stroke="{P["tongue_line"]}" stroke-width="6"/>'
              f'<circle cx="{tx - 7:.1f}" cy="{ty - 7:.1f}" r="7" fill="#ffffff" opacity="0.7"/>')
    g += leg(-40, -70, -50, True) + leg(140, -90, 200, True)
    return _g(x, y, s, flip, g)


def branch_pro(x1, y1, x2, y2, w=38, color="#8a5a34", leaves=3, seed=1, leaf="#3fae4a"):
    """A gently curved branch from (x1, y1) to (x2, y2) with bark lines and a few leaves."""
    rr = random.Random(seed)
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2 + 14
    lg, ldef = linear([(0, _shade(color, 0.3), 1), (1, _shade(color, -0.25), 1)])
    d = f"M{x1} {y1} Q {mx} {my} {x2} {y2}"
    out = ldef + (f'<path d="{d}" stroke="{_shade(color, -0.55)}" stroke-width="{w + 12}" fill="none" stroke-linecap="round"/>'
                  f'<path d="{d}" stroke="url(#{lg})" stroke-width="{w}" fill="none" stroke-linecap="round"/>'
                  f'<path d="M{x1} {y1 - w * 0.25} Q {mx} {my - w * 0.25} {x2} {y2 - w * 0.25}" stroke="#ffffff" stroke-width="{w * 0.15:.0f}" fill="none" opacity="0.25" stroke-linecap="round"/>')
    for k in range(int(abs(x2 - x1) / 60)):
        t = rr.uniform(0.05, 0.95)
        px, py = (1 - t) ** 2 * x1 + 2 * (1 - t) * t * mx + t * t * x2, (1 - t) ** 2 * y1 + 2 * (1 - t) * t * my + t * t * y2
        out += f'<path d="M{px:.0f} {py - w * 0.2:.0f} q 10 {w * 0.2:.0f} 0 {w * 0.4:.0f}" stroke="{_shade(color, -0.45)}" stroke-width="4" fill="none" opacity="0.6"/>'
    for k in range(leaves):
        t = (k + 0.5) / leaves
        px, py = (1 - t) ** 2 * x1 + 2 * (1 - t) * t * mx + t * t * x2, (1 - t) ** 2 * y1 + 2 * (1 - t) * t * my + t * t * y2
        out += leaf_pro(px + rr.uniform(-20, 20), py + rr.choice((-1, 1)) * 30, rr.uniform(0.5, 0.75), leaf, rr.uniform(-60, 60))
    return out


BAT = {
    "brown": dict(light="#d9a77a", base="#9a6a48", dark="#5e3a26", line="#2e1a12", chest="#e8c49a", ear="#ffb0b8",
                  wing="#6a4a5a", wing_light="#9a7a8c", bone="#4a2e3a", iris="#3a2a1a"),
}


def bat_pro(x, y, s=1.0, palette="brown", face="happy", flap=0.0, look=(0, 0)):
    """An original cute little brown bat flying, seen from the front: furry round body, big pointy ears, a tiny snout,
    wings open with finger bones and a scalloped edge. (x, y) = body centre; ~820 px wingspan at s=1.
    flap: -1 (wings down) .. 1 (wings up). palette: brown, silhouette. No teeth - always friendly."""
    sil = palette == "silhouette"
    P = dict(_sil(BAT["brown"])) if sil else BAT[palette]
    line = P["line"]
    st = f'stroke="{line}" stroke-width="8" stroke-linejoin="round"'
    bg_, bdef = _grad3(P, 0.45, 0.3, 0.75)
    wg, wdef = radial([(0, P["wing_light"], 1), (1, P["wing"], 1)], cx=0.5, cy=0.2, r=0.9)
    body = P["base"] if sil else f"url(#{bg_})"
    wing = P["wing"] if sil else f"url(#{wg})"
    g = bdef + wdef
    lift = -60 * flap
    for sd in (-1, 1):
        sh = (sd * 50, -40)
        el = (sd * 190, -150 + lift)           # wrist (the bend at the top)
        tips = [(sd * 410, -120 + lift * 1.3), (sd * 400, 10 + lift * 0.8), (sd * 300, 100 + lift * 0.4)]
        edge = f"M{sh[0]} {sh[1]} L{el[0]} {el[1]} L{tips[0][0]} {tips[0][1]}"
        prev = tips[0]
        for t in tips[1:] + [(sd * 60, 70)]:
            mx, my = (prev[0] + t[0]) / 2, (prev[1] + t[1]) / 2
            dx, dy = t[0] - prev[0], t[1] - prev[1]
            nx, ny = -dy, dx
            L = math.hypot(nx, ny) or 1
            k = 0.22 * math.hypot(dx, dy)
            inward = 1 if (nx * (0 - mx) + ny * (-20 - my)) > 0 else -1
            edge += f" Q{mx + nx / L * k * inward:.1f} {my + ny / L * k * inward:.1f} {t[0]:.1f} {t[1]:.1f}"
            prev = t
        edge += " Z"
        g += f'<path d="{edge}" fill="{wing}" {st}/>'
        if not sil:
            for t in tips:
                g += f'<path d="M{el[0]} {el[1]} L{t[0]} {t[1]}" stroke="{P["bone"]}" stroke-width="7" stroke-linecap="round" opacity="0.85"/>'
            g += f'<path d="M{sh[0]} {sh[1]} L{el[0]} {el[1]}" stroke="{P["bone"]}" stroke-width="11" stroke-linecap="round"/>'
            g += f'<path d="M{el[0]} {el[1]} l {sd * 14} -22" stroke="{P["bone"]}" stroke-width="8" stroke-linecap="round"/>'
            g += f'<path d="M{sd * 80} -60 C {sd * 130} -100, {sd * 170} -120, {sd * 200} {-140 + lift}" stroke="#ffffff" stroke-width="7" fill="none" opacity="0.25" stroke-linecap="round"/>'
    # feet
    for sd in (-1, 1):
        g += f'<path d="M{sd * 30} 90 q {sd * 6} 30 {sd * 18} 36" stroke="{line}" stroke-width="10" fill="none" stroke-linecap="round"/>'
    g += f'<path d="{fluffy([(-80, -40), (-60, -110), (0, -126), (60, -110), (82, -40), (70, 60), (30, 104), (-30, 104), (-70, 60)], 0.18)}" fill="{body}" {st}/>'
    if not sil:
        g += f'<path d="{fluffy([(-40, -40), (0, -56), (40, -40), (44, 40), (0, 80), (-44, 40)], 0.16)}" fill="{P["chest"]}" opacity="0.8"/>'
    # ears
    for sd in (-1, 1):
        g += f'<path d="M{sd * 28} -170 C {sd * 30} -250, {sd * 70} -300, {sd * 104} -300 C {sd * 120} -250, {sd * 110} -190, {sd * 84} -150 Z" fill="{body}" {st}/>'
        if not sil:
            g += f'<path d="M{sd * 46} -176 C {sd * 50} -236, {sd * 76} -270, {sd * 96} -272 C {sd * 104} -232, {sd * 98} -196, {sd * 80} -168 Z" fill="{P["ear"]}"/>'
    g += f'<ellipse cx="0" cy="-150" rx="100" ry="86" fill="{body}" {st}/>'
    if not sil:
        g += f'<path d="M-70 -196 C -40 -228, 20 -232, 60 -206" stroke="#ffffff" stroke-width="10" fill="none" opacity="0.35" stroke-linecap="round"/>'
        g += f'<ellipse cx="0" cy="-118" rx="34" ry="24" fill="{P["chest"]}"/>'
        g += f'<path d="M-10 -126 q 10 -10 20 0" stroke="{line}" stroke-width="5" fill="none"/><ellipse cx="-7" cy="-124" rx="4" ry="3" fill="{line}"/><ellipse cx="7" cy="-124" rx="4" ry="3" fill="{line}"/>'
        g += cute_face(0, -158, 0.9, face, line=line, iris=P["iris"], look=look, eye_gap=40, eye_r=22, mouth_y=58)
    return f'<g transform="translate({x} {y}) scale({s})">{g}</g>'


ELEPHANT = {
    "gray": dict(light="#c9d0e0", base="#97a0b8", dark="#5f6880", line="#2f3448", ear="#e0b8c4", nail="#f2ead8",
                 tusk="#fff8e6", iris="#3a3040", foot="#7a839c"),
}


def elephant_pro(x, y, s=1.0, palette="gray", face="happy", lift=0.0, trunk="down", flip=False, look=(0, 0), shadow=True,
                 spots=False):
    """An original cute African elephant, side view facing right. (x, y) = ground under its middle; ~620 px tall and
    ~820 px long at s=1. lift: 0..1 raises the near front foot (an elephant "listening" through the ground).
    trunk: down, up (curled up), ground (resting on the ground). spots=True marks the touch-sensitive edge of each
    foot with glowing dots. palette: gray, silhouette."""
    sil = palette == "silhouette"
    P = dict(_sil(ELEPHANT["gray"])) if sil else ELEPHANT[palette]
    line = P["line"]
    st = f'stroke="{line}" stroke-width="9" stroke-linejoin="round"'
    bg_, bdef = radial([(0, P["light"], 1), (0.5, P["base"], 1), (1, P["dark"], 1)], cx=-40, cy=-640, r=1000, units="userSpaceOnUse")
    body = P["base"] if sil else f"url(#{bg_})"
    g = bdef
    if shadow:
        g += ground_shadow(0, 4, 760, 50, 0.3, "#3a3020")

    def leg(lx, near=True, raise_=0.0):
        col = body if near else (P["dark"] if not sil else SIL)
        w = 124
        if raise_ <= 0:
            out = (f'<path d="M{lx - w / 2} -360 C {lx - w / 2 - 4} -230, {lx - w / 2 - 10} -80, {lx - w / 2 - 8} -18 '
                   f'C {lx - w / 2 - 6} 2, {lx + w / 2 + 6} 2, {lx + w / 2 + 8} -18 C {lx + w / 2 + 10} -80, {lx + w / 2 + 4} -230, {lx + w / 2} -360 Z" fill="{col}" {st}/>')
            if not sil:
                out += "".join(f'<ellipse cx="{lx - 36 + k * 36}" cy="-12" rx="15" ry="10" fill="{P["nail"]}" stroke="{line}" stroke-width="4"/>' for k in range(3))
                out += "".join(f'<path d="M{lx - 36} {-110 - k * 28} q 36 12 72 0" stroke="{line}" stroke-width="4" fill="none" opacity="0.3"/>' for k in range(3))
            return out, None
        hx_, hy_ = lx, -330
        kx, ky = lx + 24 * raise_, -170
        fx, fy = lx - 40 * raise_, -170 + 60 * (1 - raise_) + 40
        d = f"M{hx_} {hy_} L{kx} {ky} L{fx} {fy}"
        out = (f'<path d="{d}" stroke="{line}" stroke-width="{w + 18}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
               f'<path d="{d}" stroke="{body}" stroke-width="{w}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')
        if not sil:
            out += f'<path d="M{hx_ - 34} {hy_ + 40} L{kx - 34} {ky}" stroke="#ffffff" stroke-width="12" fill="none" opacity="0.2" stroke-linecap="round"/>'
        ang = math.degrees(math.atan2(fy - ky, fx - kx))
        sx_, sy_ = fx + math.cos(math.radians(ang)) * 40, fy + math.sin(math.radians(ang)) * 40
        out += f'<ellipse cx="{sx_:.1f}" cy="{sy_:.1f}" rx="{w * 0.3}" ry="{w * 0.6}" transform="rotate({ang:.1f} {sx_:.1f} {sy_:.1f})" fill="{P["foot"]}" {st}/>'
        if not sil:
            out += "".join(f'<ellipse cx="{sx_ - 8:.1f}" cy="{sy_ + (k - 1) * 34:.1f}" rx="9" ry="13" transform="rotate({ang:.1f} {sx_:.1f} {sy_:.1f})" fill="{P["nail"]}" stroke="{line}" stroke-width="3"/>' for k in range(3))
        return out, (sx_, sy_, w * 0.3, w * 0.6, ang)

    o, _ = leg(-250, False)
    g += o
    o, _ = leg(120, False)
    g += o
    o, s1 = leg(-190, True)
    g += o
    if lift <= 0:
        o, s2 = leg(190, True, 0)
        g += o
    # tail
    g += f'<path d="M-330 -380 C -360 -330, -366 -280, -360 -230" stroke="{line}" stroke-width="16" fill="none" stroke-linecap="round"/>'
    g += f'<path d="M-330 -380 C -360 -330, -366 -280, -360 -230" stroke="{P["base"]}" stroke-width="8" fill="none" stroke-linecap="round"/>'
    g += f'<path d="M-372 -250 l 10 46 l 14 -44 Z" fill="{P["dark"]}" {st.replace("9", "5")}/>'
    bodyp = [(-340, -300), (-330, -440), (-220, -540), (-40, -560), (120, -540), (230, -470), (260, -360), (220, -270), (60, -236), (-200, -240)]
    g += f'<path d="{smooth_d(bodyp)}" fill="{body}" {st}/>'
    if not sil:
        g += f'<path d="M-300 -440 C -240 -510, -120 -544, 0 -546" stroke="#ffffff" stroke-width="16" fill="none" opacity="0.35" stroke-linecap="round"/>'
        for k in range(4):
            g += f'<path d="M{-150 + k * 70} -300 q 20 -14 40 0" stroke="{line}" stroke-width="4" fill="none" opacity="0.3"/>'
    soles = []
    if lift > 0:
        o, s2 = leg(190, True, lift)
        g += o
        soles.append(s2)
    # head, ear, trunk
    hx, hy = 290, -470
    g += f'<circle cx="{hx}" cy="{hy}" r="150" fill="{body}" {st}/>'
    tr = {"down": [(370, -430), (450, -360), (440, -220), (436, -120), (476, -70)],
          "up": [(370, -430), (470, -440), (530, -520), (520, -620), (466, -640)],
          "ground": [(370, -430), (460, -340), (470, -180), (480, -50), (540, -14)]}[trunk]
    pts = bez_pts(tr[0], tr[1], tr[2], tr[3], 30)[:-1] + bez_pts(tr[3], (tr[3][0] * 2 - tr[2][0], tr[3][1] * 2 - tr[2][1]), tr[4], tr[4], 8)
    wid = [124 - 66 * (i / (len(pts) - 1)) ** 0.9 for i in range(len(pts))]
    g += f'<path d="{smooth_d(ribbon(pts, wid))}" fill="{body}" {st}/>'
    g += f'<ellipse cx="{hx + 70}" cy="{hy + 30}" rx="74" ry="66" fill="{body}"/>'
    if not sil:
        for i in range(6, len(pts) - 2, 3):
            (ax, ay), (bx, by) = pts[i - 1], pts[i + 1]
            dx, dy = bx - ax, by - ay
            L = math.hypot(dx, dy) or 1
            nx, ny = -dy / L, dx / L
            w_ = wid[i] * 0.38
            g += f'<path d="M{pts[i][0] - nx * w_:.0f} {pts[i][1] - ny * w_:.0f} L{pts[i][0] + nx * w_:.0f} {pts[i][1] + ny * w_:.0f}" stroke="{line}" stroke-width="4" opacity="0.35" stroke-linecap="round"/>'
        ex, ey = tr[-1]
        g += f'<ellipse cx="{ex:.0f}" cy="{ey:.0f}" rx="22" ry="14" fill="{P["dark"]}" opacity="0.6"/>'
        g += f'<path d="M368 -360 C 400 -340, 420 -310, 440 -300 C 430 -292, 410 -296, 380 -320" fill="{P["tusk"]}" {st.replace("9", "6")}/>'
    ear = [(250, -560), (130, -600), (60, -520), (70, -380), (130, -300), (200, -300), (250, -380)]
    g += f'<path d="{smooth_d(ear)}" fill="{body}" {st}/>'
    if not sil:
        g += f'<path d="{smooth_d([(230, -540), (140, -572), (92, -512), (100, -400), (146, -334), (196, -336), (226, -400)])}" fill="{P["ear"]}" opacity="0.55"/>'
        g += f'<path d="M150 -580 C 110 -560, 90 -500, 96 -440" stroke="#ffffff" stroke-width="9" fill="none" opacity="0.35" stroke-linecap="round"/>'
        g += cute_face(338, -500, 0.95, face, line=line, iris=P["iris"], look=look, eye_gap=30, eye_r=22, mouth=False, blush="#ff9fb8")
        g += f'<path d="M344 -398 Q 360 -380 384 -392" stroke="{line}" stroke-width="6" fill="none" stroke-linecap="round"/>'
    if spots and not sil:
        dots = ""
        for (cx_, cy_, rx_, ry_, rot_) in soles:
            for k in range(14):
                a = 2 * math.pi * k / 14
                dots += f'<circle cx="{cx_ + math.cos(a) * rx_ * 0.82:.1f}" cy="{cy_ + math.sin(a) * ry_ * 0.82:.1f}" r="7" fill="#fff36a" transform="rotate({rot_:.1f} {cx_} {cy_})"/>'
        for lx in (-190,) + ((190,) if lift <= 0 else ()):
            dots += "".join(f'<circle cx="{lx - 60 + k * 20}" cy="-4" r="6" fill="#fff36a"/>' for k in range(7))
        g += neon(dots, "#fff36a", 8, 0.9)
    return _g(x, y, s, flip, g)


DOG = {
    "tan": dict(light="#f7d9a8", base="#d9a066", dark="#a06a38", line="#4a2c14", ear="#8a5230", chest="#fff4e2",
                nose="#1f1a24", collar="#38c8ff", tag="#ffd23f", iris="#5a3418", tongue="#ff7a9a"),
    "spotted": dict(light="#ffffff", base="#f2efe8", dark="#c9c2b4", line="#3a3430", ear="#4a3a34", chest="#ffffff",
                    nose="#1f1a24", collar="#ff5a6e", tag="#ffd23f", iris="#4a3018", tongue="#ff7a9a"),
}


def dog_pro(x, y, s=1.0, coat="tan", face="happy", pose="stand", wag=0.0, flip=False, look=(0, 0), shadow=True, sniff_lines=False):
    """An original cute floppy-eared dog (no particular breed), side view facing right. (x, y) = ground under its
    middle; ~540 px tall, ~640 px long at s=1. pose: stand (head up), sniff (nose to the ground). wag: -1..1 tail
    angle. coat: tan, spotted, silhouette. sniff_lines=True adds little scent swirls going into the nose."""
    sil = coat == "silhouette"
    P = dict(_sil(DOG["tan"])) if sil else DOG[coat]
    line = P["line"]
    st = f'stroke="{line}" stroke-width="8" stroke-linejoin="round"'
    bg_, bdef = radial([(0, P["light"], 1), (0.55, P["base"], 1), (1, P["dark"], 1)], cx=0, cy=-420, r=700, units="userSpaceOnUse")
    body = P["base"] if sil else f"url(#{bg_})"
    g = bdef
    if shadow:
        g += ground_shadow(0, 4, 540, 40, 0.3, "#3a2a1a")

    def leg(lx, near, hind=False):
        col = body if near else (P["dark"] if not sil else SIL)
        top = 44 if hind else 36
        out = (f'<path d="M{lx - top} -240 C {lx - top - 6} -150, {lx - 26} -90, {lx - 24} -30 L{lx + 22} -30 '
               f'C {lx + 24} -90, {lx + top - 4} -150, {lx + top} -240 Z" fill="{col}" {st}/>'
               f'<ellipse cx="{lx + 8}" cy="-18" rx="40" ry="22" fill="{col}" {st}/>')
        if not sil and near:
            out += f'<path d="M{lx + 2} -6 l 0 -14 M{lx + 22} -6 l 0 -14" stroke="{line}" stroke-width="4" opacity="0.5" stroke-linecap="round"/>'
        return out
    g += leg(-170, False, True) + leg(110, False) + leg(-200, True, True) + leg(150, True)
    # tail
    ta = math.radians(-60 + 25 * wag)
    tx, ty = -230 + math.cos(ta) * -150, -280 + math.sin(ta) * 150
    g += (f'<path d="M-210 -270 Q -280 -300 {tx:.0f} {ty:.0f}" stroke="{line}" stroke-width="40" fill="none" stroke-linecap="round"/>'
          f'<path d="M-210 -270 Q -280 -300 {tx:.0f} {ty:.0f}" stroke="{P["base"]}" stroke-width="26" fill="none" stroke-linecap="round"/>')
    if not sil:
        g += f'<circle cx="{tx:.0f}" cy="{ty:.0f}" r="12" fill="{P["chest"]}"/>'
    bodyp = [(-240, -250), (-200, -330), (-40, -350), (120, -340), (220, -300), (230, -210), (160, -170), (-40, -166), (-200, -180)]
    g += f'<path d="{smooth_d(bodyp)}" fill="{body}" {st}/>'
    if not sil:
        if coat == "spotted":
            cid = _id("dg")
            g += f'<clipPath id="{cid}"><path d="{smooth_d(bodyp)}"/></clipPath><g clip-path="url(#{cid})">'
            for (sx_, sy_, r_) in ((-120, -300, 46), (10, -320, 30), (60, -230, 38), (-180, -210, 28)):
                g += f'<circle cx="{sx_}" cy="{sy_}" r="{r_}" fill="{P["ear"]}"/>'
            g += '</g>'
        g += f'<path d="M-200 -300 C -140 -340, -40 -346, 60 -340" stroke="#ffffff" stroke-width="12" fill="none" opacity="0.4" stroke-linecap="round"/>'
        g += f'<path d="{smooth_d([(120, -320), (220, -280), (220, -200), (160, -176), (110, -230)])}" fill="{P["chest"]}" opacity="0.85"/>'
    sniff = pose == "sniff"
    hx, hy = (300, -170) if sniff else (250, -400)
    rot = 48 if sniff else 0
    nk = ([(120, -330), (200, -310), (hx + 40, hy + 40), (hx - 70, hy + 10)] if not sniff else
          [(140, -320), (220, -290), (hx + 10, hy + 70), (hx - 80, hy - 10)])
    g += f'<path d="M{nk[0][0]} {nk[0][1]} L{nk[1][0]} {nk[1][1]} L{nk[2][0]} {nk[2][1]} L{nk[3][0]} {nk[3][1]} Z" fill="{body}" {st}/>'
    g += f'<path d="{smooth_d([(110, -300), (200, -300), (230, -230), (140, -200)])}" fill="{body}"/>'
    hd = ""
    # collar
    hd += f'<path d="M-60 40 C -40 70, 40 74, 64 40" stroke="{line}" stroke-width="34" fill="none" stroke-linecap="round"/>'
    hd += f'<path d="M-60 40 C -40 70, 40 74, 64 40" stroke="{P["collar"]}" stroke-width="22" fill="none" stroke-linecap="round"/>'
    if not sil:
        hd += f'<circle cx="2" cy="76" r="16" fill="{P["tag"]}" stroke="{line}" stroke-width="5"/>'
    # head, snout, nose
    hd += f'<ellipse cx="0" cy="-10" rx="100" ry="92" fill="{body}" {st}/>'
    hd += f'<path d="M50 -50 C 110 -64, 170 -50, 180 -10 C 186 30, 140 48, 60 40 Z" fill="{body}" {st}/>'
    if not sil:
        hd += f'<path d="M60 -10 C 110 -6, 150 4, 176 0 C 170 30, 130 44, 60 38 Z" fill="{P["chest"]}" opacity="0.85"/>'
        hd += f'<path d="M-60 -80 C -20 -104, 40 -100, 70 -80" stroke="#ffffff" stroke-width="10" fill="none" opacity="0.4" stroke-linecap="round"/>'
    ng, ndef = radial([(0, "#6a6070", 1), (0.5, P["nose"], 1), (1, "#000000", 1)], cx=0.35, cy=0.3, r=0.8)
    hd += ndef + f'<ellipse cx="176" cy="-28" rx="32" ry="26" fill="{P["nose"] if sil else f"url(#{ng})"}" stroke="{line}" stroke-width="6"/>'
    if not sil:
        hd += f'<ellipse cx="166" cy="-38" rx="10" ry="6" fill="#ffffff" opacity="0.8"/>'
        hd += f'<path d="M180 -10 q -6 10 -2 18 M196 -18 q 4 8 0 16" stroke="{line}" stroke-width="5" fill="none" stroke-linecap="round"/>'
        hd += f'<path d="M120 26 Q 150 40 172 20" stroke="{line}" stroke-width="6" fill="none" stroke-linecap="round"/>'
        if face in ("joy", "happy") and not sniff:
            hd += f'<path d="M136 32 C 140 66, 160 70, 166 40 Z" fill="{P["tongue"]}" stroke="{line}" stroke-width="5"/>'
        hd += cute_face(40, -30, 0.95, face, line=line, iris=P["iris"], look=look, eye_gap=34, eye_r=24, mouth=False, blush="#ff9fb8")
    # floppy ear
    hd += f'<path d="M-40 -80 C -100 -90, -120 -40, -110 30 C -104 80, -70 96, -46 70 C -30 30, -20 -30, -40 -80 Z" fill="{P["ear"]}" {st}/>'
    if not sil:
        hd += f'<path d="M-60 -60 C -90 -40, -96 10, -86 50" stroke="#ffffff" stroke-width="8" fill="none" opacity="0.25" stroke-linecap="round"/>'
    g += f'<g transform="translate({hx} {hy}) rotate({rot})">{hd}</g>'
    if sniff_lines and not sil:
        nx_, ny_ = hx + 176 * math.cos(math.radians(rot)) + 28 * math.sin(math.radians(rot)), hy + 176 * math.sin(math.radians(rot)) - 28 * math.cos(math.radians(rot))
        for k in range(3):
            g += (f'<path d="M{nx_ + 60 + k * 40:.0f} {ny_ - 80 + k * 30:.0f} C {nx_ + 40 + k * 30:.0f} {ny_ - 40 + k * 20:.0f}, {nx_ + 80 + k * 30:.0f} {ny_ - 10 + k * 10:.0f}, {nx_ + 26:.0f} {ny_ + 4:.0f}" '
                  f'stroke="#b07cff" stroke-width="8" fill="none" stroke-linecap="round" stroke-dasharray="2 16" opacity="0.9"/>')
    return _g(x, y, s, flip, g)


SNAKE = {
    "green": dict(light="#d8ff9a", base="#6fcf4a", dark="#2f8a3a", line="#1a4a22", belly="#fff3a8", pattern="#2f8a5a",
                  tongue="#ff5a7a", iris="#3a2a10"),
    "orange": dict(light="#ffe0a0", base="#ff9a3d", dark="#c4561a", line="#5a2410", belly="#fff3c8", pattern="#7a3a8a",
                   tongue="#ff5a7a", iris="#3a2a10"),
}


def snake_pro(x, y, s=1.0, palette="green", face="happy", tongue=True, flip=False, look=(0, 0), shadow=True, scent=False):
    """An original friendly snake lying in a wavy S on the ground, head raised, facing right. (x, y) = ground under
    its middle; ~760 px long, ~330 px tall at s=1. tongue=True: the forked tongue flicks out. scent=True: little
    scent dots drifting into the two tips (smelling in stereo). palette: green, orange, silhouette."""
    sil = palette == "silhouette"
    P = dict(_sil(SNAKE["green"])) if sil else SNAKE[palette]
    line = P["line"]
    st = f'stroke="{line}" stroke-width="8" stroke-linejoin="round"'
    bg_, bdef = radial([(0, P["light"], 1), (0.5, P["base"], 1), (1, P["dark"], 1)], cx=0, cy=-300, r=620, units="userSpaceOnUse")
    body = P["base"] if sil else f"url(#{bg_})"
    g = bdef
    if shadow:
        g += ground_shadow(-20, 2, 700, 40, 0.28, "#3a3020")
    c = (bez_pts((-380, -30), (-300, -70), (-220, 10), (-120, -30), 16)[:-1] + bez_pts((-120, -30), (-20, -70), (60, 0), (150, -40), 16)[:-1]
         + bez_pts((150, -40), (230, -76), (200, -160), (240, -220), 14))
    n = len(c)
    wid = [10 + 64 * min(1, (i / (n - 1)) * 3.2) if i < n * 0.3 else 74 - 14 * ((i / (n - 1) - 0.3) / 0.7) for i in range(n)]
    outline = ribbon(c, wid)
    g += f'<path d="{smooth_d(outline)}" fill="{body}" {st}/>'
    if not sil:
        cid = _id("sn")
        g += f'<clipPath id="{cid}"><path d="{smooth_d(outline)}"/></clipPath><g clip-path="url(#{cid})">'
        # belly stripe along the lower edge and diamonds along the back
        for i in range(2, n - 2):
            (ax, ay), (bx, by) = c[i - 1], c[i + 1]
            dx, dy = bx - ax, by - ay
            L = math.hypot(dx, dy) or 1
            nx, ny = -dy / L, dx / L
            w_ = wid[i] / 2
            g += f'<circle cx="{c[i][0] + nx * w_ * 0.75:.1f}" cy="{c[i][1] + ny * w_ * 0.75:.1f}" r="{w_ * 0.42:.1f}" fill="{P["belly"]}" opacity="0.8"/>'
            if i % 4 == 0 and i < n - 6:
                g += f'<circle cx="{c[i][0] - nx * w_ * 0.1:.1f}" cy="{c[i][1] - ny * w_ * 0.1:.1f}" r="{w_ * 0.38:.1f}" fill="{P["pattern"]}" opacity="0.7"/>'
        g += '</g>'
        g += f'<path d="{smooth_d([(p[0], p[1] - 22) for p in c[6:n - 8]], closed=False)}" stroke="#ffffff" stroke-width="8" fill="none" opacity="0.3" stroke-linecap="round"/>'
    # head
    hx, hy = 262, -250
    hp = [(hx - 60, hy + 30), (hx - 64, hy - 30), (hx - 10, hy - 62), (hx + 70, hy - 50), (hx + 110, hy - 10), (hx + 96, hy + 30), (hx + 20, hy + 46)]
    if tongue and not sil:
        tx, ty = hx + 104, hy + 14
        g += (f'<path d="M{tx} {ty} L{tx + 70} {ty + 6} L{tx + 104} {ty - 14} M{tx + 70} {ty + 6} L{tx + 106} {ty + 22}" stroke="{_shade(P["tongue"], -0.4)}" '
              f'stroke-width="14" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
              f'<path d="M{tx} {ty} L{tx + 70} {ty + 6} L{tx + 104} {ty - 14} M{tx + 70} {ty + 6} L{tx + 106} {ty + 22}" stroke="{P["tongue"]}" '
              f'stroke-width="7" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')
        if scent:
            rr = random.Random(7)
            for k in range(14):
                side = -1 if k % 2 else 1
                px = tx + 140 + rr.uniform(0, 220)
                py = ty + side * (18 + rr.uniform(0, 70))
                g += f'<circle cx="{px:.0f}" cy="{py:.0f}" r="{rr.uniform(6, 11):.0f}" fill="{"#c58aff" if side < 0 else "#7fe0ff"}" opacity="0.85"/>'
    g += f'<path d="{smooth_d(hp)}" fill="{body}" {st}/>'
    if not sil:
        g += f'<path d="M{hx - 40} {hy - 34} C {hx} {hy - 60}, {hx + 50} {hy - 54}, {hx + 80} {hy - 36}" stroke="#ffffff" stroke-width="9" fill="none" opacity="0.4" stroke-linecap="round"/>'
        g += f'<path d="M{hx + 40} {hy + 24} Q {hx + 70} {hy + 32} {hx + 96} {hy + 16}" stroke="{line}" stroke-width="6" fill="none" stroke-linecap="round"/>'
        g += f'<circle cx="{hx + 92}" cy="{hy - 14}" r="4" fill="{line}"/>'
        g += cute_face(hx + 30, hy - 16, 0.82, face, line=line, iris=P["iris"], look=look, eye_gap=32, eye_r=24, mouth=False, blush="#ff9fb8")
    return _g(x, y, s, flip, g)


BUTTERFLY = {
    "orange": dict(w1="#ffb43a", w2="#ff7a1a", edge="#3a2414", spot="#ffffff", body="#3a2a3a", body_light="#6a5a70", line="#24141a", iris="#2a1a10"),
    "blue": dict(w1="#8ae8ff", w2="#2f8aff", edge="#1a2a6a", spot="#ffffff", body="#2a2a4a", body_light="#5a5a80", line="#141430", iris="#1a1a3a"),
    "pink": dict(w1="#ffc2e6", w2="#ff6ab4", edge="#6a1a4a", spot="#fff3a8", body="#4a2a4a", body_light="#7a5a7a", line="#2a1028", iris="#2a1a10"),
}


def butterfly_pro(x, y, s=1.0, palette="orange", face="happy", open_=1.0, feet_glow=False, legs=True, look=(0, 0), rot=0, drum=False):
    """An original cute butterfly seen from the front, wings open, standing on its six little legs.
    (x, y) = where its feet touch (a leaf or flower); ~520 px wide, ~440 px tall at s=1. open_: 1 = wings fully open,
    0.3 = nearly closed (a flap frame). feet_glow=True lights up the taste sensors on its feet. drum=True lifts the two
    front feet with little tap marks (a mother butterfly drumming on a leaf). palette: orange, blue, pink, silhouette."""
    sil = palette == "silhouette"
    P = dict(_sil(BUTTERFLY["orange"])) if sil else BUTTERFLY[palette]
    line = P["line"]
    st = f'stroke="{line}" stroke-width="7" stroke-linejoin="round"'
    wg, wdef = radial([(0, P["w1"], 1), (0.65, P["w2"], 1), (1, _shade(P["w2"], -0.2), 1)], cx=0, cy=-230, r=260, units="userSpaceOnUse")
    wfill = P["w2"] if sil else f"url(#{wg})"
    g = wdef
    by = -200  # body centre height
    if legs:
        feet = []
        for k, (ax, fx, fy) in enumerate(((-10, -90, 0), (-12, -40, 4), (-12, 30, 4), (10, 90, 0), (12, 40, 4), (12, -30, 4))):
            pass
        for sd in (-1, 1):
            for k, (kx, fx) in enumerate(((70, 110), (50, 70), (30, 34))):
                ax, ay = sd * 10, by + 20 + k * 22
                lift = -46 if (drum and k == 0) else 0
                kxp, kyp = sd * kx, by + 90 + k * 10 + lift * 0.4
                fxp, fyp = sd * fx, lift
                g += f'<path d="M{ax} {ay} L{kxp} {kyp} L{fxp} {fyp}" stroke="{line}" stroke-width="7" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
                feet.append((fxp, fyp))
                if drum and k == 0 and not sil:
                    g += (f'<path d="M{fxp - 26} {fyp + 30} l -14 10 M{fxp} {fyp + 34} l 0 16 M{fxp + 26} {fyp + 30} l 14 10" '
                          f'stroke="{line}" stroke-width="5" stroke-linecap="round" opacity="0.7"/>')
        if feet_glow and not sil:
            dots = "".join(f'<circle cx="{fx_}" cy="{fy_}" r="11" fill="#fff36a"/>' for fx_, fy_ in feet)
            g += neon(dots, "#fff36a", 10, 0.95)
    # wings
    for sd in (-1, 1):
        k = open_
        up = [(sd * 14, by - 20), (sd * 120 * k, by - 190), (sd * 250 * k, by - 210), (sd * 270 * k, by - 120), (sd * 200 * k, by - 30), (sd * 20, by)]
        lo = [(sd * 14, by), (sd * 170 * k, by + 10), (sd * 210 * k, by + 90), (sd * 150 * k, by + 160), (sd * 60 * k, by + 150), (sd * 12, by + 40)]
        for pts in (lo, up):
            d = smooth_d(pts)
            g += f'<path d="{d}" fill="{wfill}" stroke="{P["edge"] if not sil else line}" stroke-width="16" stroke-linejoin="round"/>'
            g += f'<path d="{d}" fill="none" stroke="{line}" stroke-width="4" stroke-linejoin="round"/>'
        if not sil and k > 0.5:
            for (sx_, sy_, r_) in ((230, by - 170, 12), (248, by - 130, 10), (196, by - 188, 9), (170, by + 110, 10), (130, by + 140, 9), (200, by + 70, 8)):
                g += f'<circle cx="{sd * sx_ * k:.0f}" cy="{sy_}" r="{r_}" fill="{P["spot"]}"/>'
            g += f'<path d="M{sd * 40} {by - 40} C {sd * 100 * k:.0f} {by - 120}, {sd * 160 * k:.0f} {by - 150}, {sd * 220 * k:.0f} {by - 160}" stroke="{P["edge"]}" stroke-width="5" fill="none" opacity="0.5"/>'
            g += f'<path d="M{sd * 40} {by - 20} C {sd * 100 * k:.0f} {by - 60}, {sd * 170 * k:.0f} {by - 80}, {sd * 230 * k:.0f} {by - 100}" stroke="{P["edge"]}" stroke-width="5" fill="none" opacity="0.5"/>'
            g += f'<path d="M{sd * 40} {by + 20} C {sd * 90 * k:.0f} {by + 40}, {sd * 130 * k:.0f} {by + 80}, {sd * 150 * k:.0f} {by + 120}" stroke="{P["edge"]}" stroke-width="5" fill="none" opacity="0.5"/>'
            g += f'<ellipse cx="{sd * 120 * k:.0f}" cy="{by - 140}" rx="{40 * k:.0f}" ry="16" transform="rotate({sd * -24} {sd * 120 * k:.0f} {by - 140})" fill="#ffffff" opacity="0.35"/>'
    # body
    bg2, b2def = linear([(0, P["body_light"], 1), (1, P["body"], 1)], x1=0, y1=0, x2=1, y2=0)
    g += b2def + f'<ellipse cx="0" cy="{by + 30}" rx="22" ry="92" fill="{P["body"] if sil else f"url(#{bg2})"}" {st}/>'
    if not sil:
        g += "".join(f'<path d="M-18 {by + 10 + k * 26} q 18 8 36 0" stroke="{line}" stroke-width="4" fill="none" opacity="0.5"/>' for k in range(4))
    # head + antennae
    hy = by - 78
    for sd in (-1, 1):
        g += (f'<path d="M{sd * 10} {hy - 30} C {sd * 20} {hy - 90}, {sd * 50} {hy - 130}, {sd * 74} {hy - 150}" stroke="{line}" stroke-width="7" fill="none" stroke-linecap="round"/>'
              f'<circle cx="{sd * 76}" cy="{hy - 152}" r="14" fill="{P["body"]}" {st}/>')
    g += f'<circle cx="0" cy="{hy}" r="46" fill="{P["body"] if sil else f"url(#{bg2})"}" {st}/>'
    if not sil:
        g += cute_face(0, hy - 4, 0.62, face, line="#ffffff" if False else line, iris=P["iris"], look=look, eye_gap=30, eye_r=20, mouth_y=34, blush="#ff9fb8")
    rr = f" rotate({rot})" if rot else ""
    return f'<g transform="translate({x} {y}) scale({s}){rr}">{g}</g>'


CATFISH = {
    "brown": dict(light="#f0d49a", base="#a8844e", dark="#5a4226", line="#2e2012", belly="#fff0d0", fin="#8a6a40",
                  iris="#3a2a10", whisker="#3a3020"),
    "gray": dict(light="#c8d4e0", base="#7a8aa0", dark="#45526a", line="#222a3a", belly="#eef2f8", fin="#5a6a80",
                 iris="#2a2a3a", whisker="#2a3040"),
}


def catfish_pro(x, y, s=1.0, palette="brown", face="happy", buds=False, flip=False, look=(0, 0), swim=0.0):
    """An original cute catfish, side view facing right, with long whiskers (barbels). (x, y) = centre of the fish;
    ~800 px long at s=1. buds=True sprinkles glowing taste buds all over the body, thickest on the whiskers.
    swim: -1..1 bends the tail. palette: brown, gray, silhouette."""
    sil = palette == "silhouette"
    P = dict(_sil(CATFISH["brown"])) if sil else CATFISH[palette]
    line = P["line"]
    st = f'stroke="{line}" stroke-width="8" stroke-linejoin="round"'
    bg_, bdef = radial([(0, P["light"], 1), (0.55, P["base"], 1), (1, P["dark"], 1)], cx=120, cy=-140, r=520, units="userSpaceOnUse")
    body = P["base"] if sil else f"url(#{bg_})"
    g = bdef
    tw = 40 * swim
    # tail
    g += f'<path d="M-296 -30 C -350 {-80 + tw}, -400 {-120 + tw}, -436 {-110 + tw} C -420 {-50 + tw}, -400 {-10 + tw}, -392 {4 + tw} C -400 {20 + tw}, -420 {70 + tw}, -436 {120 + tw} C -400 {120 + tw}, -350 {80 + tw}, -296 30 Z" fill="{P["fin"]}" {st}/>'
    # fins behind the body
    g += f'<path d="M70 -96 C 60 -150, 30 -176, 0 -170 C -20 -150, -30 -120, -40 -90 Z" fill="{P["fin"]}" {st}/>'
    g += f'<path d="M-110 70 L-150 140 L-270 110 L-250 50 Z" fill="{P["fin"]}" {st}/>'
    g += f'<path d="M-200 -62 Q -230 -110 -270 -60 Z" fill="{P["fin"]}" {st}/>'
    bodyp = [(350, 0), (320, -74), (200, -112), (0, -100), (-200, -64), (-310, -30), (-310, 28), (-200, 54), (0, 82), (200, 92), (320, 64)]
    g += f'<path d="{smooth_d(bodyp)}" fill="{body}" {st}/>'
    if not sil:
        cid = _id("cf")
        g += f'<clipPath id="{cid}"><path d="{smooth_d(bodyp)}"/></clipPath><g clip-path="url(#{cid})">'
        g += f'<path d="M-320 20 C -100 40, 150 50, 350 20 L350 120 L-320 120 Z" fill="{P["belly"]}" opacity="0.75"/>'
        rr = random.Random(3)
        for k in range(26):
            g += f'<circle cx="{rr.uniform(-280, 260):.0f}" cy="{rr.uniform(-90, 0):.0f}" r="{rr.uniform(5, 11):.0f}" fill="{P["dark"]}" opacity="0.3"/>'
        g += f'<path d="M-280 -6 C -100 -2, 100 0, 300 -14" stroke="{P["light"]}" stroke-width="4" fill="none" opacity="0.6" stroke-dasharray="10 10"/>'
        g += '</g>'
        g += f'<path d="M-180 -70 C -60 -100, 80 -106, 220 -96" stroke="#ffffff" stroke-width="10" fill="none" opacity="0.35" stroke-linecap="round"/>'
    # pectoral fin
    g += f'<path d="M190 50 C 170 110, 120 140, 90 130 C 110 100, 140 70, 170 46 Z" fill="{P["fin"]}" {st}/>'
    # mouth
    g += f'<path d="M340 6 Q 316 30 270 26" stroke="{line}" stroke-width="7" fill="none" stroke-linecap="round"/>'
    # whiskers (barbels): two long ones from the corners of the mouth, shorter ones under the chin, two on the nose
    wh = [((300, 16), (380, 80), (420, 180), (360, 240)), ((290, 20), (330, 120), (300, 200), (230, 250)),
          ((320, 40), (340, 90), (330, 120), (310, 140)), ((300, 46), (310, 90), (290, 120), (270, 130)),
          ((310, -40), (330, -90), (350, -110), (370, -120))]
    whisk = ""
    for k, (a_, b_, c_, d_) in enumerate(wh):
        dpath = f"M{a_[0]} {a_[1]} C {b_[0]} {b_[1]}, {c_[0]} {c_[1]}, {d_[0]} {d_[1]}"
        w_ = 12 if k < 2 else 9
        whisk += (f'<path d="{dpath}" stroke="{line}" stroke-width="{w_ + 6}" fill="none" stroke-linecap="round"/>'
                  f'<path d="{dpath}" stroke="{P["whisker"] if sil else P["fin"]}" stroke-width="{w_}" fill="none" stroke-linecap="round"/>')
    g += whisk
    if not sil:
        g += cute_face(256, -44, 0.85, face, line=line, iris=P["iris"], look=look, eye_gap=28, eye_r=20, mouth=False, blush="#ff9fb8")
    if buds and not sil:
        rr = random.Random(11)
        dots = ""
        for k in range(70):
            px, py = rr.uniform(-290, 300), rr.uniform(-80, 70)
            if (px / 330) ** 2 + (py / 95) ** 2 < 1:
                dots += f'<circle cx="{px:.0f}" cy="{py:.0f}" r="6" fill="#fff36a"/>'
        for (a_, b_, c_, d_) in wh:
            for t in (0.2, 0.35, 0.5, 0.65, 0.8, 0.95):
                px, py = bez_pts(a_, b_, c_, d_, 20)[int(t * 20)]
                dots += f'<circle cx="{px:.0f}" cy="{py:.0f}" r="7" fill="#fff36a"/>'
        for k in range(8):
            dots += f'<circle cx="{-330 - k * 10:.0f}" cy="{-60 + k * 16 + tw * 0.5:.0f}" r="6" fill="#fff36a"/>'
        g += neon(dots, "#fff36a", 7, 0.95)
    return _g(x, y, s, flip, g)


MOLE = {
    "dark": dict(light="#b08a72", base="#6a4a3e", dark="#34242a", line="#1a1012", star="#ff8fae", star_light="#ffd0de",
                 star_line="#b04a6a", paw="#ffb8c0", claw="#fff4e6", iris="#2a1a1a"),
}


def star_mole_pro(x, y, s=1.0, palette="dark", face="happy", nose_hidden=False, bubble=False, flip=False, look=(0, 0),
                  shadow=True, glow=False):
    """An original cute star-nosed mole, side view facing right, with its pink star of 22 fleshy rays (11 on each
    side of the nostrils) seen at a slight angle, big digging paws and a thick tail. (x, y) = ground under its middle;
    ~600 px long, ~280 px tall at s=1. nose_hidden=True covers the star with a "?" (for a counting quiz).
    bubble=True blows a sniffing bubble from the nose (it smells underwater). glow=True makes the star shine.
    palette: dark, silhouette."""
    sil = palette == "silhouette"
    P = dict(_sil(MOLE["dark"])) if sil else MOLE[palette]
    line = P["line"]
    st = f'stroke="{line}" stroke-width="8" stroke-linejoin="round"'
    bg_, bdef = radial([(0, P["light"], 1), (0.5, P["base"], 1), (1, P["dark"], 1)], cx=20, cy=-260, r=420, units="userSpaceOnUse")
    body = P["base"] if sil else f"url(#{bg_})"
    g = bdef
    if shadow:
        g += ground_shadow(0, 4, 460, 34, 0.3, "#2a1a10")
    # tail and hind foot
    g += (f'<path d="M-200 -70 C -260 -60, -300 -60, -330 -40" stroke="{line}" stroke-width="40" fill="none" stroke-linecap="round"/>'
          f'<path d="M-200 -70 C -260 -60, -300 -60, -330 -40" stroke="{P["base"]}" stroke-width="26" fill="none" stroke-linecap="round"/>')
    g += f'<ellipse cx="-120" cy="-12" rx="46" ry="18" fill="{P["paw"]}" {st}/>'
    bodyp = [(-232, -64), (-218, -164), (-120, -234), (30, -244), (150, -206), (222, -144), (232, -84), (160, -26), (-150, -22)]
    g += f'<path d="{fluffy(bodyp, 0.1)}" fill="{body}" {st}/>'
    if not sil:
        g += f'<path d="M-180 -170 C -120 -224, -20 -236, 60 -226" stroke="#ffffff" stroke-width="12" fill="none" opacity="0.25" stroke-linecap="round"/>'
        g += f'<path d="{smooth_d([(-190, -50), (-60, -40), (120, -40), (200, -80), (120, -30), (-60, -26), (-180, -34)])}" fill="{P["light"]}" opacity="0.45"/>'
        for k in range(10):
            g += f'<path d="M{-170 + k * 36} {-150 + (k % 2) * 30} q 8 12 16 0" stroke="{P["dark"]}" stroke-width="4" fill="none" opacity="0.5"/>'
    # big front digging paw (palm turned out) with five pale claws
    px_, py_ = 150, -24
    if not sil:
        for k in range(5):
            a = math.radians(-24 + k * 22)
            cx_, cy_ = px_ + 44 * math.cos(a), py_ + 30 * math.sin(a)
            g += f'<path d="M{cx_:.0f} {cy_:.0f} l {math.cos(a) * 26:.0f} {math.sin(a) * 22:.0f}" stroke="{line}" stroke-width="15" stroke-linecap="round"/>'
            g += f'<path d="M{cx_:.0f} {cy_:.0f} l {math.cos(a) * 26:.0f} {math.sin(a) * 22:.0f}" stroke="{P["claw"]}" stroke-width="8" stroke-linecap="round"/>'
    g += f'<ellipse cx="{px_}" cy="{py_}" rx="52" ry="34" fill="{P["paw"]}" {st}/>'
    if not sil:
        g += f'<path d="M{px_ - 30} {py_ - 16} q 20 -12 44 -6" stroke="#ffffff" stroke-width="6" fill="none" opacity="0.5" stroke-linecap="round"/>'
    # snout
    g += f'<path d="M196 -176 C 250 -172, 290 -150, 300 -120 C 290 -90, 250 -80, 206 -82 Z" fill="{body}" {st}/>'
    g += f'<ellipse cx="200" cy="-128" rx="26" ry="40" fill="{body}"/>'
    if not sil:
        g += cute_face(200, -152, 0.7, face, line=line, iris=P["iris"], look=look, eye_gap=24, eye_r=15, mouth=False, blush="#ff9fb8")
        g += f'<path d="M226 -98 Q 246 -88 262 -98" stroke="{line}" stroke-width="5" fill="none" stroke-linecap="round"/>'
    # the star: 22 rays, 11 each side, squashed for a 3/4 view
    sx, sy = 318, -124
    star = ""
    sg, sdef = radial([(0, P["star_light"], 1), (1, P["star"], 1)], cx=0.3, cy=0.5, r=0.8)
    for side in (-1, 1):
        for k in range(11):
            ang = math.radians(-90 + side * (12 + k * 15.6))
            L = 50 if k < 9 else 38
            if k == 10:
                L = 30
            cx_, cy_ = math.cos(ang) * (L * 0.55 + 14), math.sin(ang) * (L * 0.55 + 14)
            star += (f'<ellipse cx="{cx_:.1f}" cy="{cy_:.1f}" rx="{L * 0.5:.1f}" ry="{8.5 if k < 10 else 7.5}" '
                     f'transform="rotate({math.degrees(ang):.1f} {cx_:.1f} {cy_:.1f})" fill="{P["star"] if sil else f"url(#{sg})"}" '
                     f'stroke="{P["star_line"] if not sil else line}" stroke-width="3.5"/>')
    star += f'<ellipse cx="0" cy="0" rx="16" ry="16" fill="{P["star"]}" stroke="{P["star_line"] if not sil else line}" stroke-width="3.5"/>'
    if not sil:
        star += f'<ellipse cx="-5" cy="-1" rx="3.5" ry="5" fill="{P["star_line"]}"/><ellipse cx="5" cy="-1" rx="3.5" ry="5" fill="{P["star_line"]}"/>'
    star = sdef + f'<g transform="translate({sx} {sy}) scale(0.62 1)">{star}</g>'
    if glow and not sil:
        star = neon(star, "#ffd0e8", 12, 0.95)
    if nose_hidden:
        star = (f'<circle cx="{sx}" cy="{sy}" r="74" fill="#ffd23f" stroke="#1b1d3a" stroke-width="7"/>'
                f'<text x="{sx}" y="{sy + 34}" font-family="Luckiest Guy" font-size="96" fill="#1b1d3a" text-anchor="middle">?</text>')
    g += star
    if bubble and not sil:
        bgid, bgdef = radial([(0, "#ffffff", 0.1), (0.8, "#bff4ff", 0.35), (1, "#ffffff", 0.9)], cx=0.5, cy=0.5, r=0.5)
        g += bgdef + (f'<circle cx="{sx + 70}" cy="{sy - 6}" r="44" fill="url(#{bgid})" stroke="#ffffff" stroke-width="4"/>'
                      f'<ellipse cx="{sx + 56}" cy="{sy - 24}" rx="12" ry="7" fill="#ffffff" opacity="0.9" transform="rotate(-30 {sx + 56} {sy - 24})"/>')
    return _g(x, y, s, flip, g)


def rabbit_pro(x, y, s=1.0, coat="#b08a68", face="happy", flip=False, look=(0, 0), shadow=True):
    """A small original cute rabbit sitting, side view facing right: long ears, cotton tail. (x, y) = ground under it;
    ~300 px tall at s=1. coat: any colour (try "#b08a68" brown, "#c9ccd6" grey)."""
    line = _shade(coat, -0.6)
    st = f'stroke="{line}" stroke-width="7" stroke-linejoin="round"'
    bg_, bdef = radial([(0, _shade(coat, 0.4), 1), (0.6, coat, 1), (1, _shade(coat, -0.3), 1)], cx=0, cy=-200, r=260, units="userSpaceOnUse")
    g = bdef
    if shadow:
        g += ground_shadow(0, 2, 220, 22, 0.3, "#3a3020")
    g += f'<circle cx="-96" cy="-70" r="30" fill="#ffffff" {st}/>'
    g += f'<path d="{smooth_d([(-100, -40), (-90, -130), (-20, -170), (60, -140), (80, -60), (40, -10), (-60, -8)])}" fill="url(#{bg_})" {st}/>'
    g += f'<ellipse cx="30" cy="-12" rx="40" ry="14" fill="url(#{bg_})" {st}/>'
    for k, (ex, rot) in enumerate(((40, -18), (80, 6))):
        g += (f'<ellipse cx="{ex}" cy="-260" rx="22" ry="70" transform="rotate({rot} {ex} -200)" fill="url(#{bg_})" {st}/>'
              f'<ellipse cx="{ex}" cy="-258" rx="10" ry="52" transform="rotate({rot} {ex} -200)" fill="#ffc6d4"/>')
    g += f'<circle cx="70" cy="-170" r="58" fill="url(#{bg_})" {st}/>'
    g += f'<ellipse cx="124" cy="-160" rx="9" ry="7" fill="#ff8fab"/>'
    g += cute_face(88, -178, 0.6, face, line=line, iris="#3a2414", look=look, eye_gap=26, eye_r=20, mouth_y=40)
    return _g(x, y, s, flip, g)


def moth_pro(x, y, s=1.0, color="#d9c6a0", face="happy", rot=0):
    """A small original cute moth seen from above: fuzzy body, soft triangle wings, feathery antennae. (x, y) = centre;
    ~260 px wide at s=1."""
    line = _shade(color, -0.6)
    st = f'stroke="{line}" stroke-width="6" stroke-linejoin="round"'
    wg, wdef = radial([(0, _shade(color, 0.4), 1), (1, _shade(color, -0.15), 1)], cx=0.5, cy=0.3, r=0.8)
    g = wdef
    for sd in (-1, 1):
        g += f'<path d="M{sd * 10} -20 C {sd * 80} -90, {sd * 140} -70, {sd * 130} -10 C {sd * 120} 40, {sd * 60} 60, {sd * 10} 30 Z" fill="url(#{wg})" {st}/>'
        g += f'<circle cx="{sd * 80}" cy="-20" r="12" fill="{_shade(color, -0.3)}" opacity="0.6"/>'
        g += (f'<path d="M{sd * 8} -60 C {sd * 20} -100, {sd * 50} -120, {sd * 70} -126" stroke="{line}" stroke-width="5" fill="none" stroke-linecap="round"/>'
              + "".join(f'<path d="M{sd * (16 + k * 10)} {-82 - k * 9} l {sd * -8} -12" stroke="{line}" stroke-width="3" stroke-linecap="round"/>' for k in range(5)))
    g += f'<ellipse cx="0" cy="0" rx="20" ry="58" fill="{_shade(color, -0.2)}" {st}/>'
    g += f'<circle cx="0" cy="-58" r="26" fill="{_shade(color, -0.1)}" {st}/>'
    g += cute_face(0, -62, 0.45, face, line=line, iris="#2a1a10", eye_gap=26, eye_r=20, mouth_y=36)
    r_ = f" rotate({rot})" if rot else ""
    return f'<g transform="translate({x} {y}) scale({s}){r_}">{g}</g>'


def sense_icon_pro(x, y, kind="eye", r=120, ring="#ffd23f", fill="#1d1f4a", skin="#f1b58c"):
    """One of the five senses as a glossy round icon: kind = eye, ear, nose, tongue, hand. (x, y) = centre, r = radius.
    Use it for "five senses" lessons, cards and recaps."""
    ink = "#1b1d3a"
    sd_ = _shade(skin, -0.25)
    k = r / 120
    inner = ""
    if kind == "eye":
        inner = (f'<path d="M-82 0 C -50 -56, 50 -56, 82 0 C 50 56, -50 56, -82 0 Z" fill="#ffffff" stroke="{ink}" stroke-width="7"/>'
                 f'<circle cx="0" cy="0" r="36" fill="#4a8ae8"/><circle cx="0" cy="0" r="18" fill="#120f1f"/>'
                 f'<circle cx="-12" cy="-13" r="9" fill="#ffffff"/><circle cx="11" cy="11" r="4" fill="#ffffff"/>'
                 + "".join(f'<path d="M{x_} {y_} l {dx} {dy}" stroke="{ink}" stroke-width="7" stroke-linecap="round"/>'
                           for x_, y_, dx, dy in ((-60, -28, -14, -18), (-26, -42, -4, -22), (10, -44, 4, -22), (46, -34, 12, -18))))
    elif kind == "ear":
        inner = (f'<path d="M-30 -70 C 30 -100, 80 -60, 70 0 C 62 40, 30 50, 20 80 C 12 100, -20 104, -30 80" fill="{skin}" stroke="{ink}" stroke-width="7" stroke-linejoin="round"/>'
                 f'<path d="M-10 -40 C 30 -60, 50 -20, 36 10 C 26 30, 6 30, 4 50" stroke="{sd_}" stroke-width="12" fill="none" stroke-linecap="round"/>'
                 f'<path d="M-20 -10 C 0 -20, 14 -4, 4 10" stroke="{sd_}" stroke-width="10" fill="none" stroke-linecap="round"/>'
                 + "".join(f'<path d="M{-70 - j * 16} {-30 + j * 4} q -14 30 0 60" stroke="#ffd23f" stroke-width="7" fill="none" stroke-linecap="round" opacity="{0.9 - j * 0.25}"/>' for j in range(3)))
    elif kind == "nose":
        inner = (f'<path d="M-6 -80 C 10 -40, 40 10, 50 30 C 58 50, 40 60, 20 56 C 10 66, -16 66, -26 56 C -46 60, -58 46, -44 30 C -34 14, -20 -40, -6 -80 Z" '
                 f'fill="{skin}" stroke="{ink}" stroke-width="7" stroke-linejoin="round"/>'
                 f'<ellipse cx="-22" cy="44" rx="10" ry="6" fill="{sd_}"/><ellipse cx="22" cy="44" rx="10" ry="6" fill="{sd_}"/>'
                 f'<path d="M4 -50 C 14 -20, 30 10, 36 26" stroke="#ffffff" stroke-width="8" fill="none" opacity="0.5" stroke-linecap="round"/>'
                 + "".join(f'<path d="M{70 + j * 6} {-40 + j * 34} c 14 -10 -10 -20 4 -30" stroke="#c58aff" stroke-width="6" fill="none" stroke-linecap="round"/>' for j in range(3)))
    elif kind == "tongue":
        inner = (f'<path d="M-80 -20 C -40 -40, 40 -40, 80 -20 C 70 50, -70 50, -80 -20 Z" fill="#7a1a3a" stroke="{ink}" stroke-width="7" stroke-linejoin="round"/>'
                 f'<path d="M-70 -24 C -30 -36, 30 -36, 70 -24 L 66 -12 C 30 -20, -30 -20, -66 -12 Z" fill="#ffffff"/>'
                 f'<path d="M-40 10 C -40 80, 40 80, 40 10 C 20 20, -20 20, -40 10 Z" fill="#ff7a9a" stroke="{ink}" stroke-width="6"/>'
                 f'<path d="M0 18 L0 54" stroke="#d24a6a" stroke-width="5" stroke-linecap="round"/>'
                 + "".join(f'<circle cx="{cx_}" cy="{cy_}" r="4" fill="#ffd0dc"/>' for cx_, cy_ in ((-20, 30), (16, 34), (-12, 50), (20, 52))))
    elif kind == "hand":
        fingers = [(-56, -10, -60, -60), (-28, -40, -30, -100), (0, -44, 0, -110), (28, -40, 30, -100)]
        inner = (f'<path d="M-50 0 C -54 50, -30 80, 0 82 C 40 84, 60 50, 58 10 L58 -20 L40 -30 Z" fill="{skin}" stroke="{ink}" stroke-width="7" stroke-linejoin="round"/>'
                 + "".join(f'<path d="M{ax} {ay} L{bx} {by}" stroke="{ink}" stroke-width="34" stroke-linecap="round"/>'
                           f'<path d="M{ax} {ay} L{bx} {by}" stroke="{skin}" stroke-width="22" stroke-linecap="round"/>' for ax, ay, bx, by in fingers)
                 + f'<path d="M-50 0 C -54 50, -30 80, 0 82 C 40 84, 60 50, 58 10 L 40 -36 L-40 -30 Z" fill="{skin}"/>'
                 + f'<path d="M-20 40 q 20 12 40 0" stroke="{sd_}" stroke-width="6" fill="none" stroke-linecap="round"/>'
                 + f'<path d="M50 30 L92 -14" stroke="{ink}" stroke-width="34" fill="none" stroke-linecap="round"/>'
                 + f'<path d="M50 30 L92 -14" stroke="{skin}" stroke-width="22" fill="none" stroke-linecap="round"/>'
                 + f'<path d="M-46 10 C -48 50, -26 74, 0 76 C 36 78, 54 50, 52 14 Z" fill="{skin}"/>'
                 + f'<path d="M-20 40 q 20 12 40 0" stroke="{sd_}" stroke-width="6" fill="none" stroke-linecap="round"/>')
    gid, gdef = radial([(0, _shade(fill, 0.25), 1), (1, fill, 1)], cx=0.4, cy=0.3, r=0.8)
    cid = _id("si")
    return (gdef + f'<g transform="translate({x} {y}) scale({k:.3f})">'
            f'<circle cx="0" cy="10" r="120" fill="#000000" opacity="0.25"/>'
            f'<clipPath id="{cid}"><circle cx="0" cy="0" r="118"/></clipPath>'
            f'<circle cx="0" cy="0" r="120" fill="url(#{gid})"/><g clip-path="url(#{cid})">{inner}</g>'
            f'<path d="M-80 -70 C -50 -104, 30 -110, 70 -84" stroke="#ffffff" stroke-width="10" fill="none" opacity="0.25" stroke-linecap="round"/>'
            f'<circle cx="0" cy="0" r="120" fill="none" stroke="{ring}" stroke-width="12"/>'
            f'<circle cx="0" cy="0" r="127" fill="none" stroke="{ink}" stroke-width="5"/></g>')


# ---------------------------------------------------------------- places for the senses animals

def _tuft(x, y, h, color, seed):
    rr = random.Random(seed)
    return "".join(f'<path d="M{x + rr.uniform(-14, 14):.0f} {y} Q {x + rr.uniform(-30, 30):.0f} {y - h * 0.6:.0f} {x + rr.uniform(-40, 40):.0f} {y - h * rr.uniform(0.7, 1.1):.0f}" '
                   f'stroke="{color}" stroke-width="7" fill="none" stroke-linecap="round"/>' for _ in range(5))


def acacia_pro(x, y, s=1.0, color="#3f7a3a", trunk="#6a4a2a"):
    """A flat-topped savanna tree. (x, y) = foot of the trunk; ~420 px tall at s=1."""
    g = (f'<path d="M-14 0 C -10 -120, -30 -200, -90 -260 M0 -120 C 20 -180, 60 -220, 110 -250 M-4 -60 C -4 -140, 0 -200, 10 -270" '
         f'stroke="{trunk}" stroke-width="22" fill="none" stroke-linecap="round"/>')
    for (cx_, cy_, rx_) in ((-90, -280, 130), (80, -275, 150), (0, -310, 170)):
        g += f'<ellipse cx="{cx_}" cy="{cy_}" rx="{rx_}" ry="42" fill="{color}"/>'
        g += f'<ellipse cx="{cx_ - 10}" cy="{cy_ - 14}" rx="{rx_ * 0.7:.0f}" ry="22" fill="{_shade(color, 0.2)}" opacity="0.7"/>'
    return f'<g transform="translate({x} {y}) scale({s})">{g}</g>'


def savanna_pro(seed=1, ground=800, tone="day", trees=((260, 0.8), (1500, 1.0), (1780, 0.6))):
    """An African savanna: warm sky, a soft sun, hazy far hills, flat-topped acacia trees, golden grass.
    tone: day or sunset. trees: (x, scale) pairs on the far horizon."""
    sky = {"day": ("#7fd0ff", "#ffe9b8"), "sunset": ("#ff9a6a", "#ffe0a0")}[tone]
    gid, gdef = linear([(0, sky[0], 1), (1, sky[1], 1)])
    out = gdef + f'<rect width="1920" height="1080" fill="url(#{gid})"/>'
    out += sun_pro(1500, 220, 110) if tone == "day" else sun_pro(960, ground - 60, 160)
    bid, bdef = blur_filter(6)
    out += bdef + f'<g filter="url(#{bid})"><path d="M0 {ground - 80} C 300 {ground - 170}, 600 {ground - 120}, 900 {ground - 150} C 1200 {ground - 180}, 1600 {ground - 110}, 1920 {ground - 150} V{ground + 40} H0 Z" fill="#c9a97a" opacity="0.7"/></g>'
    for tx, ts in trees:
        out += acacia_pro(tx, ground - 30, ts * 0.8, "#4f7a3a", "#5a3e24")
    g2, g2def = linear([(0, "#f2c25a", 1), (1, "#c98a2a", 1)])
    out += g2def + f'<path d="M0 {ground - 30} C 400 {ground - 60}, 1200 {ground - 10}, 1920 {ground - 40} V1080 H0 Z" fill="url(#{g2})"/>'
    rr = random.Random(seed)
    for k in range(40):
        out += _tuft(rr.uniform(0, 1920), rr.uniform(ground, 1080), rr.uniform(30, 70), rr.choice(("#d99a3a", "#b8781e", "#e8b44a")), seed * 100 + k)
    return out


def meadow_pro(seed=1, ground=800, flowers=40, sky=("#6fd0ff", "#dff6ff"), rainbow=False):
    """A sunny flower meadow: soft sky, two blurred green hills, grass and five-petal flowers.
    rainbow=True puts a soft rainbow behind the hills."""
    gid, gdef = linear([(0, sky[0], 1), (1, sky[1], 1)])
    out = gdef + f'<rect width="1920" height="1080" fill="url(#{gid})"/>' + sun_pro(1640, 180, 90)
    if rainbow:
        rid, rdef = blur_filter(3)
        out += rdef + f'<g filter="url(#{rid})" opacity="0.8">' + "".join(
            f'<path d="M{240 + k * 30} {ground} A {720 - k * 30} {640 - k * 30} 0 0 1 {1680 - k * 30} {ground}" stroke="{c_}" stroke-width="32" fill="none"/>'
            for k, c_ in enumerate(("#ff5a6e", "#ff9a3d", "#ffd23f", "#4dd06a", "#38c8ff", "#8a6aff"))) + '</g>'
    out += cloud_pro(420, 200, 380, seed, shadow=False, opacity=0.9) + cloud_pro(1180, 130, 300, seed + 1, shadow=False, opacity=0.8)
    bid, bdef = blur_filter(5)
    out += bdef + (f'<g filter="url(#{bid})"><path d="M0 {ground - 120} C 400 {ground - 260}, 800 {ground - 200}, 1100 {ground - 120} V{ground} H0 Z" fill="#8fd06a"/>'
                   f'<path d="M800 {ground - 100} C 1200 {ground - 240}, 1600 {ground - 220}, 1920 {ground - 160} V{ground} H800 Z" fill="#7cc45a"/></g>')
    g2, g2def = linear([(0, "#7fd05a", 1), (1, "#3f9a3a", 1)])
    out += g2def + f'<path d="M0 {ground - 40} C 500 {ground - 80}, 1300 {ground - 10}, 1920 {ground - 50} V1080 H0 Z" fill="url(#{g2})"/>'
    rr = random.Random(seed)
    for k in range(30):
        out += _tuft(rr.uniform(0, 1920), rr.uniform(ground - 20, 1080), rr.uniform(26, 50), rr.choice(("#3f9a3a", "#5ab84a", "#2f8a3a")), seed * 50 + k)
    for k in range(flowers):
        fx, fy = rr.uniform(20, 1900), rr.uniform(ground - 20, 1060)
        r_ = 10 + (fy - ground) / 280 * 14
        col = rr.choice(("#ff7ab0", "#ffd23f", "#ffffff", "#b98cff", "#ff8a5a"))
        out += f'<path d="M{fx:.0f} {fy:.0f} l 0 {r_ * 2.2:.0f}" stroke="#2f8a3a" stroke-width="4"/>'
        out += "".join(f'<circle cx="{fx + math.cos(a) * r_:.1f}" cy="{fy + math.sin(a) * r_:.1f}" r="{r_ * 0.7:.1f}" fill="{col}"/>' for a in [j * 2 * math.pi / 5 for j in range(5)])
        out += f'<circle cx="{fx:.0f}" cy="{fy:.0f}" r="{r_ * 0.55:.1f}" fill="#ffb02e"/>'
    return out


def rainforest_pro(seed=1, light=True):
    """A green rainforest backdrop: deep green haze, light shafts, blurred big leaves and hanging vines."""
    gid, gdef = linear([(0, "#3fbf7a", 1), (0.6, "#1f7a4a", 1), (1, "#0f4a32", 1)])
    out = gdef + f'<rect width="1920" height="1080" fill="url(#{gid})"/>'
    if light:
        rid, rdef = linear([(0, "#fff6c2", 0.5), (1, "#fff6c2", 0)])
        out += rdef + "".join(f'<path d="M{x0} 0 L{x0 + 160} 0 L{x0 + 520} 1080 L{x0 + 300} 1080 Z" fill="url(#{rid})" opacity="0.5"/>' for x0 in (200, 900, 1500))
    rr = random.Random(seed)
    bid, bdef = blur_filter(8)
    leaves = ""
    for k in range(26):
        lx, ly = rr.uniform(-100, 2000), rr.uniform(-60, 1120)
        sc = rr.uniform(1.6, 3.4)
        leaves += leaf_pro(lx, ly, sc, rr.choice(("#2f9a5a", "#3fae6a", "#1f7a4a", "#4fc07a")), rr.uniform(0, 360))
    out += bdef + f'<g filter="url(#{bid})" opacity="0.85">{leaves}</g>'
    for k in range(7):
        vx = rr.uniform(60, 1860)
        out += f'<path d="M{vx:.0f} -10 C {vx + 40:.0f} 200, {vx - 40:.0f} 360, {vx + 10:.0f} {rr.uniform(380, 640):.0f}" stroke="#1f5a2a" stroke-width="10" fill="none" opacity="0.7"/>'
    return out


def mountains_pro(seed=1, ground=820, snow=True):
    """Layered mountains fading into the haze, with snow caps, under a bright sky. For eagles and high places."""
    gid, gdef = linear([(0, "#4fb8ff", 1), (1, "#d8f2ff", 1)])
    out = gdef + f'<rect width="1920" height="1080" fill="url(#{gid})"/>' + cloud_pro(1500, 160, 340, seed, shadow=False, opacity=0.85)
    rr = random.Random(seed)
    layers = (("#b9d4f0", 300, 0.0), ("#8ab0dc", 420, 0.0), ("#5f86b8", 560, 0.0))
    for li, (col, base, _) in enumerate(layers):
        pts = [(0, ground)]
        xx = -100
        while xx < 2100:
            pk = base + rr.uniform(-60, 80)
            pts += [(xx + rr.uniform(80, 140), pk), (xx + rr.uniform(200, 300), base + 150)]
            xx += rr.uniform(260, 360)
        pts += [(1920, ground), (1920, 1080), (0, 1080)]
        d = "M" + " L".join(f"{px:.0f} {py:.0f}" for px, py in pts) + " Z"
        out += f'<path d="{d}" fill="{col}"/>'
        if snow and li < 2:
            for (px, py) in pts[1:-3:2]:
                out += f'<path d="M{px - 40:.0f} {py + 46:.0f} L{px:.0f} {py:.0f} L{px + 40:.0f} {py + 46:.0f} Q {px:.0f} {py + 30:.0f} {px - 40:.0f} {py + 46:.0f} Z" fill="#ffffff" opacity="0.85"/>'
    return out


def soil_section(seed=1, surface=330, tunnel_y=760):
    """A cut-away of wet ground: sky and grass on top, layers of soil with pebbles and roots, and a cosy tunnel where
    a mole walks. The tunnel floor is at tunnel_y."""
    gid, gdef = linear([(0, "#8fdcff", 1), (1, "#d8f4ff", 1)])
    out = gdef + f'<rect width="1920" height="{surface + 40}" fill="url(#{gid})"/>'
    sg, sdef = linear([(0, "#8a5a3a", 1), (0.5, "#6a4228", 1), (1, "#4a2c1a", 1)])
    out += sdef + f'<rect y="{surface}" width="1920" height="{1080 - surface}" fill="url(#{sg})"/>'
    out += f'<path d="M0 {surface - 10} C 600 {surface - 30}, 1300 {surface + 10}, 1920 {surface - 20} V{surface + 30} H0 Z" fill="#5ab84a"/>'
    rr = random.Random(seed)
    for k in range(22):
        out += _tuft(rr.uniform(0, 1920), surface, rr.uniform(26, 50), rr.choice(("#3f9a3a", "#5ab84a")), seed * 70 + k)
    for k in range(60):
        px, py = rr.uniform(0, 1920), rr.uniform(surface + 60, 1060)
        out += f'<ellipse cx="{px:.0f}" cy="{py:.0f}" rx="{rr.uniform(8, 22):.0f}" ry="{rr.uniform(6, 14):.0f}" fill="{rr.choice(("#9a7a5a", "#7a5a40", "#b08a68"))}" opacity="0.8"/>'
    for k in range(6):
        rx0 = rr.uniform(100, 1800)
        out += f'<path d="M{rx0:.0f} {surface + 20} C {rx0 + 30:.0f} {surface + 120}, {rx0 - 40:.0f} {surface + 200}, {rx0 + 10:.0f} {surface + rr.uniform(240, 320):.0f}" stroke="#c9a070" stroke-width="7" fill="none" opacity="0.8"/>'
    tg, tdef = linear([(0, "#3a2414", 1), (1, "#5a3a24", 1)])
    out += tdef + f'<path d="M-20 {tunnel_y - 250} C 600 {tunnel_y - 300}, 1300 {tunnel_y - 260}, 1940 {tunnel_y - 290} L1940 {tunnel_y + 20} C 1300 {tunnel_y + 50}, 600 {tunnel_y + 30}, -20 {tunnel_y + 30} Z" fill="url(#{tg})"/>'
    out += f'<path d="M-20 {tunnel_y + 30} C 600 {tunnel_y + 30}, 1300 {tunnel_y + 50}, 1940 {tunnel_y + 20}" stroke="#8a6a4a" stroke-width="10" fill="none"/>'
    return out


def murky_river(seed=1, ground=860):
    """The muddy bottom of a river: greenish-brown water with soft light, mud, pebbles and water plants."""
    out = ocean("#8fc8a8", "#4a8a6a", "#203a2e")
    out += far_reef(ground - 120, "#3a6a54", seed, 6, 0.7)
    rr = random.Random(seed)
    for k in range(6):
        out += seaweed(rr.uniform(60, 1860), ground + 20, rr.uniform(260, 420), 0.8, rr.choice(("#4a9a5a", "#3a8a4a", "#5aa86a")))
    out += seabed(ground, "#b89a6a", "#6a5232", seed, ripples=False)
    for k in range(30):
        out += f'<ellipse cx="{rr.uniform(0, 1920):.0f}" cy="{rr.uniform(ground + 30, 1070):.0f}" rx="{rr.uniform(8, 20):.0f}" ry="{rr.uniform(5, 12):.0f}" fill="{rr.choice(("#8a7a5a", "#6a5a42", "#a89070"))}"/>'
    return out


# ================================================================ DINOSAUR COLORS (Dec 2026, what-color-were-dinosaurs quiz video)
# Reusable pieces: feathered_dino_pro() (four small feathered dinosaurs in their science-based colours: "sino"
# Sinosauropteryx - rusty with a white-banded tail, bandit mask, dark back / light belly; "anchi" Anchiornis - grey body,
# white wing and leg feathers with black tips, rusty crest, face speckles; "micro" Microraptor - four wings, black with a
# blue shimmer, tail fan; "caihong" Caihong - dark body, rainbow-shimmer neck ruff, bony snout crest), sauropod_pro()
# (a young long-necked dinosaur, plain or speckled), trex_pro() (a friendly T. rex, also as a coloring-book outline),
# melanosome_pro() (cute colour packets: sausage, meatball, pancake), feather_pro(), crayon_pro(), coloring_page_pro(),
# hummingbird_pro(), crow_pro(), chicken_pro() ("spangled" white with black tips), dino_track_pro(), bone_pro(),
# fossil_slab_pro(), fern_pro(), cycad_pro(), easel_pro(), and places prehistoric_pro() (open / forest / dusk / morning,
# lake, peaks), dig_site_pro(), lab_pro(), kids_room_pro(), museum_hall_pro(). Every animal takes palette "silhouette" (one flat colour, no face) for guessing games;
# the dinosaurs also take "fossil" (a stone imprint) and "outline" (black lines on white, to colour in).

DINO = {
    "sino": dict(light="#f2a46a", base="#c8673a", dark="#8f4320", line="#4a2412", belly="#f7e6cc", band="#fff7ec",
                 mask="#4a1f0e", leg="#d99a6a", claw="#3a2418", iris="#c8661e", wing="#c8673a", wing_light="#f2a46a",
                 tip="#8f4320", crest="#c8673a", sheen=None),
    "anchi": dict(light="#c9ced8", base="#8e94a2", dark="#5c6270", line="#2b2f3c", belly="#d9dde6", band="#ffffff",
                  mask=None, leg="#9a8f86", claw="#2b2f3c", iris="#d98a2a", wing="#f6f7fa", wing_light="#ffffff",
                  tip="#1c1d26", crest="#b8532a", sheen=None),
    "micro": dict(light="#4a64b0", base="#1e2234", dark="#0d0f18", line="#05060c", belly="#2a3048", band="#1e2234",
                  mask=None, leg="#3a3e50", claw="#05060c", iris="#ffc23a", wing="#1a1d2c", wing_light="#3d5aa8",
                  tip="#0d0f18", crest="#1e2234", sheen=("#4d7dff", "#38d0ff", "#9a6bff")),
    "caihong": dict(light="#4a4458", base="#26222f", dark="#121018", line="#08070c", belly="#3a3446", band="#26222f",
                    mask=None, leg="#4a4250", claw="#08070c", iris="#ffd23f", wing="#221e2a", wing_light="#4a4064",
                    tip="#121018", crest="#8a7f8f",
                    sheen=("#ff4fb8", "#a45bff", "#3d7dff", "#2fe0d0", "#5aff7a", "#ffd23f")),
}
DINO_ALT = {
    "fossil": dict(light="#cdbb98", base="#b5a07c", dark="#8f7a58", line="#6e5c42", belly="#c4b08c", band="#c4b08c",
                   mask=None, leg="#b5a07c", claw="#6e5c42", iris="#8f7a58", wing="#bfa984", wing_light="#cdbb98",
                   tip="#8f7a58", crest="#b5a07c", sheen=None),
    "outline": dict(light="#ffffff", base="#ffffff", dark="#ffffff", line="#1b1d3a", belly="#ffffff", band="#ffffff",
                    mask=None, leg="#ffffff", claw="#1b1d3a", iris="#7a7f99", wing="#ffffff", wing_light="#ffffff",
                    tip="#ffffff", crest="#ffffff", sheen=None),
    "green": dict(light="#a8e86a", base="#5cb83a", dark="#3a8a26", line="#1f4a16", belly="#d4f0a0", band="#5cb83a",
                  mask=None, leg="#5cb83a", claw="#1f4a16", iris="#e0a020", wing="#5cb83a", wing_light="#a8e86a",
                  tip="#3a8a26", crest="#5cb83a", sheen=None),
}


def _dino_palette(kind, palette):
    if palette == "silhouette":
        return dict(_sil(DINO["sino"]), sheen=None, mask=None), True
    if palette == "true":
        return DINO[kind], False
    return DINO_ALT[palette], False


def _leg_path(pts, w_out, w_in, col, line):
    d = "M" + " L".join(f"{px:.1f} {py:.1f}" for px, py in pts)
    return (f'<path d="{d}" stroke="{line}" stroke-width="{w_out}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{d}" stroke="{col}" stroke-width="{w_in}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')


def _feather_shape(x0, y0, ang, length, width, fill, line, tip=None, tip_frac=0.32, sw=4, op=1.0, vein=None):
    """One long feather (a leaf shape) from (x0, y0) pointing at angle ang (degrees, 0 = right, 90 = down)."""
    a = math.radians(ang)
    ux, uy = math.cos(a), math.sin(a)
    nx, ny = -uy, ux
    ex, ey = x0 + ux * length, y0 + uy * length
    c1 = (x0 + ux * length * 0.3 + nx * width, y0 + uy * length * 0.3 + ny * width)
    c2 = (x0 + ux * length * 0.85 + nx * width * 0.7, y0 + uy * length * 0.85 + ny * width * 0.7)
    c3 = (x0 + ux * length * 0.85 - nx * width * 0.7, y0 + uy * length * 0.85 - ny * width * 0.7)
    c4 = (x0 + ux * length * 0.3 - nx * width, y0 + uy * length * 0.3 - ny * width)
    d = (f"M{x0:.1f} {y0:.1f} C {c1[0]:.1f} {c1[1]:.1f}, {c2[0]:.1f} {c2[1]:.1f}, {ex:.1f} {ey:.1f} "
         f"C {c3[0]:.1f} {c3[1]:.1f}, {c4[0]:.1f} {c4[1]:.1f}, {x0:.1f} {y0:.1f} Z")
    out = f'<path d="{d}" fill="{fill}" stroke="{line}" stroke-width="{sw}" stroke-linejoin="round" opacity="{op}"/>'
    if tip:
        cid = _id("ft")
        tx, ty = x0 + ux * length * (1 - tip_frac), y0 + uy * length * (1 - tip_frac)
        out += (f'<clipPath id="{cid}"><path d="{d}"/></clipPath>'
                f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="{length * tip_frac:.1f}" fill="{tip}" clip-path="url(#{cid})"/>'
                f'<path d="{d}" fill="none" stroke="{line}" stroke-width="{sw}" stroke-linejoin="round"/>')
        del tx, ty
    if vein:
        out += (f'<path d="M{x0 + ux * length * 0.12:.1f} {y0 + uy * length * 0.12:.1f} L{x0 + ux * length * 0.8:.1f} {y0 + uy * length * 0.8:.1f}" '
                f'stroke="{vein}" stroke-width="{max(3, width * 0.32):.1f}" stroke-linecap="round" opacity="0.75"/>')
    return out


def feathered_dino_pro(x, y, s=1.0, kind="sino", palette="true", face="happy", pose="stand", flip=False, look=(0, 0),
                       shadow=True, wings="folded"):
    """An original cute small feathered dinosaur, facing right. (x, y) = the ground between its feet; ~520 px tall and
    ~950 px long (with the tail) at s=1. kind: sino (Sinosauropteryx: very long banded tail, short fuzzy arms, bandit
    mask, dark back / light belly), anchi (Anchiornis: long feathers on arms AND legs = four wings, white with black
    tips, rusty mohawk crest, speckled face), micro (Microraptor: four wings, tail fan, black with a blue shimmer),
    caihong (Caihong: bony crest on the snout, rainbow-shimmer ruff on the neck, dark body). palette: true (the colours
    scientists reconstructed), silhouette, fossil (a stone imprint), outline (to colour in), green (an old-style guess).
    pose: stand, or glide (body tilted, wings raised, legs stretched back, no shadow). wings: folded or open."""
    P, sil = _dino_palette(kind, palette)
    plain = sil or palette in ("fossil", "outline", "green")
    line = P["line"]
    sw = 8
    st = f'stroke="{line}" stroke-width="{sw}" stroke-linejoin="round"'
    bg_, bdef = _grad3(P, cx=0.45, cy=0.25, r=0.85)
    body = P["base"] if plain else f"url(#{bg_})"
    g = "" if plain else bdef
    glide = pose == "glide"
    four = kind in ("anchi", "micro")
    winged = kind != "sino"
    tail_len = {"sino": 1.25, "anchi": 0.85, "micro": 0.95, "caihong": 1.0}[kind]
    if shadow and not glide:
        g += ground_shadow(-60, 6, 520, 40, 0.3, "#2a1a10")

    # ---------------- tail (behind everything)
    L = 520 * tail_len
    if glide:
        tc = bez_pts((-95, -250), (-95 - L * 0.3, -262), (-95 - L * 0.65, -250), (-95 - L, -232), 30)
    else:
        tc = bez_pts((-95, -245), (-95 - L * 0.3, -285), (-95 - L * 0.65, -280), (-95 - L, -245), 30)
    tw = [max(10, 104 * (1 - i / 30) ** 0.85) for i in range(31)]
    tpoly = ribbon(tc, tw)
    tail_d = smooth_d(tpoly[::2] if len(tpoly) > 40 else tpoly)
    # feather fringe along the tail (feathered kinds)
    if winged:
        fr = ""
        for i in range(6, 31, 3):
            cx_, cy_ = tc[i]
            ax_, ay_ = tc[i - 1]
            ang = math.degrees(math.atan2(cy_ - ay_, cx_ - ax_))
            ln = 56 + i * 1.7
            fill = P["wing"] if not plain else P["base"]
            vn = P["sheen"][i % len(P["sheen"])] if (P.get("sheen") and not plain) else None
            fr += _feather_shape(cx_, cy_ - tw[i] * 0.2, ang - 40, ln, 22, fill, line, None, sw=4, vein=vn)
            fr += _feather_shape(cx_, cy_ + tw[i] * 0.2, ang + 40, ln, 22, fill, line, None, sw=4, vein=vn)
        if kind == "micro" and not sil:
            ex_, ey_ = tc[-1]
            for k, a in enumerate((-30, -12, 6, 24)):
                fr += _feather_shape(ex_ + 20, ey_, 180 + a, 150, 24, P["wing"], line, None, sw=4,
                                     vein=P["sheen"][k % 3] if P.get("sheen") else None)
        elif kind == "micro":
            ex_, ey_ = tc[-1]
            for a in (-30, -12, 6, 24):
                fr += _feather_shape(ex_ + 20, ey_, 180 + a, 150, 24, P["base"], line, None, sw=4)
        g += fr
    g += f'<path d="{tail_d}" fill="{body}" {st}/>'
    if not plain:
        cid = _id("tc")
        bands = ""
        if kind == "sino":
            for i in range(4, 31, 3):
                cx_, cy_ = tc[i]
                ax_, ay_ = tc[i - 1]
                a = math.atan2(cy_ - ay_, cx_ - ax_)
                nx, ny = -math.sin(a), math.cos(a)
                bands += (f'<path d="M{cx_ - nx * 80:.1f} {cy_ - ny * 80:.1f} L{cx_ + nx * 80:.1f} {cy_ + ny * 80:.1f}" '
                          f'stroke="{P["band"]}" stroke-width="{max(14, 34 * (1 - i / 44)):.1f}"/>')
        # light belly underside of the tail (countershading) and a top highlight
        under = [(px, py + tw[i] * 0.32) for i, (px, py) in enumerate(tc)]
        bands += f'<path d="{smooth_d(under, closed=False)}" stroke="{P["belly"]}" stroke-width="26" fill="none" opacity="0.55" stroke-linecap="round"/>'
        top = [(px, py - tw[i] * 0.3) for i, (px, py) in enumerate(tc[:20])]
        bands += f'<path d="{smooth_d(top, closed=False)}" stroke="{P["light"]}" stroke-width="12" fill="none" opacity="0.45" stroke-linecap="round"/>'
        g += f'<clipPath id="{cid}"><path d="{tail_d}"/></clipPath><g clip-path="url(#{cid})">{bands}</g>'
        g += f'<path d="{tail_d}" fill="none" {st}/>'

    # ---------------- legs (far leg first)
    if glide:
        legs = [((-30, -230), (-110, -205), (-190, -215), (-250, -205)), ((0, -215), (-80, -185), (-160, -185), (-225, -170))]
    else:
        legs = [((-50, -215), (-20, -140), (-50, -64), (-30, -6)), ((-10, -210), (25, -132), (0, -60), (25, -4))]
    for k, (hip, knee, ank, foot) in enumerate(legs):
        col = _shade(P["leg"], -0.25) if (k == 0 and not plain) else P["leg"]
        if sil:
            col = P["base"]
        if four:
            # long leg feathers sweeping back = the "hind wings"
            for j in range(6):
                t = j / 5
                px = knee[0] + (ank[0] - knee[0]) * t * 0.9
                py = knee[1] + (ank[1] - knee[1]) * t * 0.9
                ang = 160 - j * 6 if not glide else 175 - j * 4
                ln = 150 - j * 8 if not glide else 190 - j * 10
                fill = P["wing"] if not sil else P["base"]
                if k == 0 and not plain:
                    fill = _shade(P["wing"], -0.12)
                vn = P["sheen"][j % len(P["sheen"])] if (P.get("sheen") and not plain) else None
                g += _feather_shape(px, py, ang, ln, 22, fill, line, None if plain or kind == "micro" else P["tip"], 0.3, sw=4, vein=vn)
        g += _leg_path([knee, ank, foot], 34, 20, col, line)
        if not glide:
            for tx, ty in ((foot[0] + 56, foot[1] + 2), (foot[0] + 34, foot[1] + 10), (foot[0] - 22, foot[1] + 2)):
                g += _leg_path([foot, (tx, ty)], 20, 9, col, line)
                g += f'<circle cx="{tx}" cy="{ty}" r="5" fill="{P["claw"]}"/>'
        else:
            for tx, ty in ((foot[0] - 50, foot[1] - 8), (foot[0] - 46, foot[1] + 14), (foot[0] - 30, foot[1] + 26)):
                g += _leg_path([foot, (tx, ty)], 18, 8, col, line)
        thigh = [(hip[0] - 62, hip[1] - 10), (hip[0], hip[1] - 52), (hip[0] + 58, hip[1] - 6), (knee[0] + 22, knee[1] + 4), (knee[0] - 22, knee[1] + 8)]
        tfill = body if k == 1 else (P["dark"] if not plain else P["base"])
        if palette == "outline":
            tfill = "#ffffff"
        g += f'<path d="{fluffy(thigh, 0.18)}" fill="{tfill}" {st}/>'

    # ---------------- torso, neck and head
    rot = -8 if glide else 0
    torso = [(-115, -250), (-90, -312), (-10, -340), (80, -326), (128, -282), (118, -214), (52, -176), (-40, -178), (-98, -204)]
    neck_c = bez_pts((70, -300), (120, -330), (150, -380), (170, -432), 10)
    neck_w = [124, 118, 112, 106, 100, 96, 92, 90, 88, 86, 86]
    neck_poly = ribbon(neck_c, neck_w)
    head = [(146, -470), (164, -510), (212, -522), (258, -500), (294, -476), (300, -454), (282, -434), (236, -420), (180, -418), (146, -440)]
    tb = f'<path d="{fluffy(torso, 0.10)}" fill="{body}" {st}/>'
    nb = f'<path d="{smooth_d(neck_poly[::1])}" fill="{body}" {st}/>'
    hb = f'<path d="{smooth_d(head)}" fill="{body}" {st}/>'
    front = tb + nb
    if not plain:
        # countershading: a light belly from chin to tail base
        cid = _id("bc")
        bel = smooth_d([(-100, -205), (-40, -196), (50, -194), (112, -236), (150, -330), (176, -420), (210, -424), (196, -360), (150, -250), (60, -170), (-40, -170)])
        front += (f'<clipPath id="{cid}"><path d="{fluffy(torso, 0.10)}"/><path d="{smooth_d(neck_poly)}"/></clipPath>'
                  f'<path d="{bel}" fill="{P["belly"]}" clip-path="url(#{cid})" opacity="0.9"/>'
                  f'<path d="M-80 -300 C -30 -330, 40 -335, 90 -318" stroke="{P["light"]}" stroke-width="12" fill="none" opacity="0.4" stroke-linecap="round"/>')
        front += nb.replace(f'fill="{body}"', 'fill="none"')
        front += tb.replace(f'fill="{body}"', 'fill="none"')
    if kind == "caihong" and not plain:
        # the shaggy rainbow ruff around the neck and the back of the head
        cols = P["sheen"]
        rg, rdef = linear([(k / (len(cols) - 1), c, 1) for k, c in enumerate(cols)], x1=0, y1=1, x2=1, y2=0)
        ruff = [(40, -276), (62, -334), (94, -392), (122, -446), (158, -486), (198, -496), (222, -472), (218, -428), (204, -376), (184, -318), (160, -266), (104, -240)]
        dense = []
        for k in range(len(ruff)):
            (ax_, ay_), (bx_, by_) = ruff[k], ruff[(k + 1) % len(ruff)]
            dense += [(ax_, ay_), ((ax_ + bx_) / 2, (ay_ + by_) / 2)]
        front += rdef + f'<path d="{fluffy(dense, 0.45)}" fill="url(#{rg})" stroke="{line}" stroke-width="6" stroke-linejoin="round" opacity="0.95"/>'
        for k in range(9):
            fx_, fy_ = 90 + k * 14, -300 - k * 18
            front += f'<path d="M{fx_} {fy_} q 18 10 30 -4" stroke="#ffffff" stroke-width="5" fill="none" opacity="0.55" stroke-linecap="round"/>'
    # wings (arm feathers), drawn over the torso
    wing = ""
    if winged:
        if wings == "open" or glide:
            arm = [(40, -300), (-20, -390), (-80, -450)]
            angs = [(178 + j * 8) for j in range(8)]
        else:
            arm = [(70, -282), (118, -238), (168, -246)]
            angs = [(120 + j * 7) for j in range(8)]
        for j in range(8):
            t = j / 7
            seg = 0 if t < 0.5 else 1
            tt = t * 2 if seg == 0 else (t - 0.5) * 2
            ax_ = arm[seg][0] + (arm[seg + 1][0] - arm[seg][0]) * tt
            ay_ = arm[seg][1] + (arm[seg + 1][1] - arm[seg][1]) * tt
            ln = 150 + j * 14 if kind != "caihong" else 110 + j * 10
            if wings == "open" or glide:
                ln = 130 + j * 22
            if wings != "open" and not glide:
                ang = angs[7 - j]
            else:
                ang = angs[j]
            fill = P["wing"] if not sil else P["base"]
            vn = P["sheen"][j % len(P["sheen"])] if (P.get("sheen") and not plain) else None
            wing += _feather_shape(ax_, ay_, ang, ln, 24, fill, line, None if plain or kind in ("caihong", "micro") else P["tip"], 0.3, sw=4, vein=vn)
        wing += _leg_path(arm, 30, 18, body if not plain else P["base"], line)
        if palette == "outline":
            wing = wing
        for cx_, cy_ in (arm[2],):
            for a in (-30, 0, 30):
                ex_ = cx_ + 22 * math.cos(math.radians(a - 20))
                ey_ = cy_ + 22 * math.sin(math.radians(a - 20))
                wing += f'<path d="M{cx_} {cy_} L{ex_:.1f} {ey_:.1f}" stroke="{P["claw"]}" stroke-width="6" stroke-linecap="round"/>'
    else:
        # short fuzzy arms with three tiny claws
        arm = [(80, -268), (120, -226), (160, -232)]
        wing += _leg_path(arm, 30, 18, body if not plain else P["base"], line)
        for a in (-40, -5, 30):
            ex_ = 160 + 20 * math.cos(math.radians(a))
            ey_ = -232 + 20 * math.sin(math.radians(a))
            wing += f'<path d="M160 -232 L{ex_:.1f} {ey_:.1f}" stroke="{P["claw"]}" stroke-width="6" stroke-linecap="round"/>'
    hd = hb
    if not plain:
        cid = _id("hc")
        hd += f'<clipPath id="{cid}"><path d="{smooth_d(head)}"/></clipPath><g clip-path="url(#{cid})">'
        hd += f'<path d="M150 -436 C 200 -420, 260 -424, 316 -446 L316 -400 L140 -400 Z" fill="{P["belly"]}" opacity="0.85"/>'
        if P.get("mask"):
            hd += f'<path d="M150 -500 C 190 -486, 240 -486, 300 -472 L300 -446 C 240 -456, 190 -456, 150 -462 Z" fill="{P["mask"]}" opacity="0.92"/>'
        hd += f'<ellipse cx="220" cy="-498" rx="70" ry="16" fill="{P["light"]}" opacity="0.45"/></g>'
        hd += hb.replace(f'fill="{body}"', 'fill="none"')
    if kind == "anchi":
        cr = P["crest"] if not sil else P["base"]
        for k, (cx_, cy_, a, ln) in enumerate(((160, -496, -140, 70), (180, -510, -125, 82), (200, -516, -110, 86), (222, -514, -98, 74), (240, -506, -86, 58))):
            hd += _feather_shape(cx_, cy_, a, ln, 15, cr, line, None, sw=4)
        if not plain:
            for k, (dx_, dy_) in enumerate(((262, -446), (276, -458), (250, -458), (288, -446), (238, -444), (268, -470))):
                hd += f'<circle cx="{dx_}" cy="{dy_}" r="{5 if k % 2 else 6}" fill="{"#7a3a1a" if k % 2 else "#2b2f3c"}" opacity="0.8"/>'
    if kind == "caihong":
        cr = P["crest"] if not sil else P["base"]
        hd += f'<path d="M246 -500 C 258 -540, 288 -532, 297 -472 C 282 -478, 262 -488, 246 -500 Z" fill="{cr}" stroke="{line}" stroke-width="6" stroke-linejoin="round"/>'
        if not plain:
            hd += f'<path d="M256 -504 C 264 -524, 278 -522, 286 -494" stroke="#ffffff" stroke-width="5" fill="none" opacity="0.45" stroke-linecap="round"/>'
    if kind == "micro" and not plain:
        sh = P["sheen"]
        for k, (d, c) in enumerate((("M-60 -318 C -10 -338, 50 -336, 96 -314", sh[0]), ("M128 -352 C 138 -376, 146 -392, 156 -410", sh[1]),
                                    ("M176 -506 C 210 -518, 250 -510, 286 -486", sh[2]))):
            hd += f'<path d="{d}" stroke="{c}" stroke-width="14" fill="none" opacity="0.75" stroke-linecap="round"/>'
    if not sil:
        if palette == "fossil":
            hd += f'<circle cx="218" cy="-468" r="12" fill="none" stroke="{line}" stroke-width="5"/>'
        else:
            hd += cute_face(214, -468, 0.62, face if palette != "fossil" else "calm", line=line if palette != "micro" else "#05060c",
                            iris=P["iris"], look=look, eye_gap=30, eye_r=26, mouth=False, blush="#ff9f9f")
            hd += f'<path d="M252 -440 C 266 -430, 282 -432, 293 -446" stroke="{line}" stroke-width="5" fill="none" stroke-linecap="round"/>'
            hd += f'<ellipse cx="286" cy="-468" rx="5" ry="3.5" fill="{line}"/>'
    hd = f'<g transform="translate(172 -432) scale(1.34) translate(-172 432)">{hd}</g>'
    g += front + wing + hd if not glide else front + hd + wing
    if glide:
        g = f'<g transform="rotate({rot} 0 -260)">{g}</g>'
    if kind == "micro" and not plain:
        g += ""
    return _g(x, y, s, flip, g)


SAURO = {
    "speckled": dict(light="#b9b4a6", base="#8a8577", dark="#5e5a50", line="#2e2b26", belly="#cfc9b8", spot="#3a2a22",
                     spot2="#7a4a2a", iris="#c98a2c"),
    "gray": dict(light="#c4c8d0", base="#9aa0aa", dark="#6a707c", line="#343844", belly="#d8dbe2", spot=None, spot2=None,
                 iris="#c98a2c"),
    "green": DINO_ALT["green"] | dict(spot=None, spot2=None),
    "outline": dict(DINO_ALT["outline"], spot=None, spot2=None),
}


def sauropod_pro(x, y, s=1.0, palette="speckled", face="happy", flip=False, look=(0, 0), shadow=True, neck=0.0, seed=3):
    """An original cute young long-necked dinosaur (a young Diplodocus-like sauropod), facing right: long neck up,
    small head, four pillar legs, a long whip tail. (x, y) = the ground under its middle; ~620 px tall and ~1300 px long
    at s=1. palette: speckled (clusters of dark spots and patches on its scales - the 2025 colour-clue look), gray (the
    old plain-grey guess), green, outline, silhouette. neck: 0 = up, 1 = reaching forward and down. The long whip tail
    reaches about 1000 px behind (x, y) at s=1."""
    sil = palette == "silhouette"
    P = dict(_sil(SAURO["gray"]), spot=None, spot2=None) if sil else SAURO[palette]
    plain = sil or palette in ("outline", "green")
    line = P["line"]
    st = f'stroke="{line}" stroke-width="8" stroke-linejoin="round"'
    gid, gdef = _grad3(P, cx=0.45, cy=0.25, r=0.9)
    body = P["base"] if plain else f"url(#{gid})"
    g = "" if plain else gdef
    if shadow:
        g += ground_shadow(0, 6, 760, 46, 0.3, "#2a1a10")
    far = _shade(P["base"], -0.22) if not plain else P["base"]
    if palette == "outline":
        far = "#ffffff"
    # far legs
    for lx in (-150, 140):
        g += (f'<path d="M{lx - 44} -230 C {lx - 52} -160, {lx - 48} -80, {lx - 44} -22 Q {lx - 42} 4 {lx} 4 Q {lx + 42} 4 {lx + 44} -22 '
              f'C {lx + 48} -80, {lx + 52} -160, {lx + 44} -230 Z" fill="{far}" {st}/>')
    # tail
    tc = bez_pts((-230, -290), (-520, -300), (-760, -200), (-1000, -120), 30)
    tw = [max(6, 150 * (1 - i / 30) ** 1.25) for i in range(31)]
    tail_d = smooth_d(ribbon(tc, tw)[::2])
    g += f'<path d="{tail_d}" fill="{body}" {st}/>'
    # neck
    nx_ = 200 + 220 * neck
    ny_ = -620 + 360 * neck
    nc = bez_pts((150, -320), (230, -400), (nx_ - 60, ny_ + 120), (nx_, ny_), 16)
    nw = [170 - i * 6.5 for i in range(17)]
    neck_d = smooth_d(ribbon(nc, nw)[::2])
    # body
    torso = [(-260, -300), (-200, -400), (-40, -440), (120, -420), (230, -360), (240, -260), (150, -200), (-80, -190), (-230, -220)]
    # near legs
    for lx in (-110, 180):
        g += (f'<path d="M{lx - 54} -270 C {lx - 62} -180, {lx - 58} -90, {lx - 52} -24 Q {lx - 50} 6 {lx} 6 Q {lx + 50} 6 {lx + 52} -24 '
              f'C {lx + 58} -90, {lx + 62} -180, {lx + 54} -270 Z" fill="{body}" {st}/>')
        if not sil:
            g += "".join(f'<path d="M{lx + dx} 2 q 8 -20 16 0" stroke="{line}" stroke-width="5" fill="#f1e6d0"/>' for dx in (-38, -8, 22))
            if not plain:
                g += f'<path d="M{lx - 30} -230 C {lx - 36} -160, {lx - 34} -100, {lx - 30} -50" stroke="{P["light"]}" stroke-width="10" fill="none" opacity="0.45" stroke-linecap="round"/>'
    g += f'<path d="{neck_d}" fill="{body}" {st}/>'
    g += f'<path d="{smooth_d(torso)}" fill="{body}" {st}/>'
    if not plain:
        cid = _id("sc")
        inner = (f'<path d="M-260 -230 C -100 -200, 120 -200, 240 -250 L240 -170 L-260 -170 Z" fill="{P["belly"]}" opacity="0.8"/>'
                 f'<path d="M-180 -390 C -80 -430, 60 -436, 180 -400" stroke="{P["light"]}" stroke-width="16" fill="none" opacity="0.5" stroke-linecap="round"/>')
        # hexagon scale hints
        rr = random.Random(seed)
        for k in range(26):
            hx, hy = rr.uniform(-230, 220), rr.uniform(-420, -230)
            inner += f'<path d="{smooth_d(_hex_pts(14, 0, hx, hy))}" fill="none" stroke="{P["dark"]}" stroke-width="3" opacity="0.35"/>'
        if P.get("spot"):
            for k in range(11):
                cx_, cy_ = rr.uniform(-220, 200), rr.uniform(-420, -260)
                for j in range(rr.randint(3, 6)):
                    inner += (f'<circle cx="{cx_ + rr.uniform(-26, 26):.0f}" cy="{cy_ + rr.uniform(-18, 18):.0f}" r="{rr.uniform(6, 13):.0f}" '
                              f'fill="{P["spot"] if j % 3 else P["spot2"]}" opacity="0.85"/>')
        g += f'<clipPath id="{cid}"><path d="{smooth_d(torso)}"/></clipPath><g clip-path="url(#{cid})">{inner}</g>'
        g += f'<path d="{smooth_d(torso)}" fill="none" {st}/>'
        # spots on neck and tail too
        cid2 = _id("sn")
        inner2 = ""
        for i in range(2, 15, 2):
            px, py = nc[i]
            for j in range(3):
                inner2 += f'<circle cx="{px + rr.uniform(-30, 30):.0f}" cy="{py + rr.uniform(-20, 20):.0f}" r="{rr.uniform(5, 10):.0f}" fill="{P["spot"] or P["dark"]}" opacity="{0.8 if P.get("spot") else 0}"/>'
        for i in range(2, 26, 3):
            px, py = tc[i]
            for j in range(3):
                inner2 += f'<circle cx="{px + rr.uniform(-25, 25):.0f}" cy="{py + rr.uniform(-18, 18):.0f}" r="{rr.uniform(5, 10):.0f}" fill="{P["spot"] or P["dark"]}" opacity="{0.8 if P.get("spot") else 0}"/>'
        inner2 += f'<path d="{smooth_d([(px + 30, py) for px, py in nc], closed=False)}" stroke="{P["belly"]}" stroke-width="40" fill="none" opacity="0.5"/>'
        g += f'<clipPath id="{cid2}"><path d="{neck_d}"/><path d="{tail_d}"/></clipPath><g clip-path="url(#{cid2})">{inner2}</g>'
        g += f'<path d="{neck_d}" fill="none" {st}/><path d="{tail_d}" fill="none" {st}/>'
    # head
    hx, hy = nx_ + 30, ny_ - 20
    hsc = f'translate({hx} {hy}) scale(1.25) translate({-hx} {-hy})'
    g += f'<g transform="{hsc}">'
    hd = [(hx - 70, hy + 10), (hx - 56, hy - 40), (hx, hy - 58), (hx + 70, hy - 40), (hx + 110, hy - 6), (hx + 104, hy + 26), (hx + 40, hy + 40), (hx - 40, hy + 40)]
    g += f'<path d="{smooth_d(hd)}" fill="{body}" {st}/>'
    if not sil:
        if not plain:
            g += f'<ellipse cx="{hx + 10}" cy="{hy - 38}" rx="50" ry="10" fill="{P["light"]}" opacity="0.5"/>'
        g += cute_face(hx + 18, hy - 8, 0.7, face, line=line, iris=P["iris"], look=look, eye_gap=30, eye_r=24, mouth=False, blush="#ff9f9f")
        g += f'<path d="M{hx + 56} {hy + 20} q 22 10 44 -6" stroke="{line}" stroke-width="5" fill="none" stroke-linecap="round"/>'
        g += f'<ellipse cx="{hx + 96}" cy="{hy - 14}" rx="5" ry="4" fill="{line}"/>'
    g += '</g>'
    return _g(x, y, s, flip, g)


def trex_pro(x, y, s=1.0, palette="outline", face="happy", flip=False, look=(0, 0), shadow=True, qmarks=False):
    """An original, friendly (not scary) T. rex standing, facing right: big round head with a closed smiling mouth (no
    teeth showing), tiny arms, strong legs, long tail. (x, y) = the ground under it; ~700 px tall at s=1. palette:
    outline (black lines on white, a coloring-book page), green, silhouette, or "crayon" (outline with soft crayon
    scribbles in many colours). qmarks=True sprinkles little question marks on the body (colours unknown)."""
    sil = palette == "silhouette"
    if sil:
        P = dict(_sil(DINO_ALT["green"]))
    elif palette == "crayon":
        P = DINO_ALT["outline"]
    else:
        P = DINO_ALT[palette]
    line = P["line"]
    st = f'stroke="{line}" stroke-width="9" stroke-linejoin="round"'
    body = P["base"]
    g = ""
    if shadow:
        g += ground_shadow(-40, 6, 520, 44, 0.28, "#2a1a10")
    far = _shade(P["base"], -0.2) if palette == "green" else P["base"]
    # far leg
    g += f'<path d="M-90 -300 C -140 -220, -120 -120, -70 -60 L-90 -8 L-10 -8 L-20 -70 C -40 -160, -20 -230, 0 -280 Z" fill="{far}" {st}/>'
    # tail
    tc = bez_pts((-150, -330), (-320, -340), (-470, -290), (-600, -200), 24)
    tw = [max(10, 170 * (1 - i / 24) ** 0.9) for i in range(25)]
    tail_d = smooth_d(ribbon(tc, tw)[::2])
    g += f'<path d="{tail_d}" fill="{body}" {st}/>'
    torso = [(-170, -330), (-120, -440), (20, -500), (150, -470), (200, -380), (170, -270), (60, -210), (-80, -220), (-160, -260)]
    g += f'<path d="{smooth_d(torso)}" fill="{body}" {st}/>'
    # near leg (big thigh)
    g += (f'<path d="M-60 -360 C 40 -380, 90 -280, 60 -200 C 50 -150, 40 -100, 50 -60 L80 -8 L-10 -8 L0 -70 '
          f'C -20 -140, -90 -200, -110 -280 C -116 -330, -96 -356, -60 -360 Z" fill="{body}" {st}/>')
    if not sil:
        g += "".join(f'<path d="M{dx} -8 q 8 -18 16 0" stroke="{line}" stroke-width="5" fill="#ffffff"/>' for dx in (-4, 26, 56))
    # tiny arm
    g += f'<path d="M150 -360 Q 196 -340 210 -300" stroke="{line}" stroke-width="30" fill="none" stroke-linecap="round"/>'
    g += f'<path d="M150 -360 Q 196 -340 210 -300" stroke="{body}" stroke-width="16" fill="none" stroke-linecap="round"/>'
    g += f'<path d="M210 -300 l 14 6 M210 -300 l 6 14" stroke="{line}" stroke-width="7" stroke-linecap="round"/>'
    # head
    head = [(110, -560), (150, -660), (260, -690), (380, -650), (420, -580), (400, -520), (300, -500), (190, -490), (120, -510)]
    g += f'<path d="M110 -500 C 120 -560, 170 -560, 190 -480 L150 -440 Z" fill="{body}" {st}/>'
    g += f'<path d="{smooth_d(head)}" fill="{body}" {st}/>'
    if not sil:
        g += f'<path d="M250 -540 C 300 -520, 360 -524, 404 -556" stroke="{line}" stroke-width="7" fill="none" stroke-linecap="round"/>'
        g += f'<ellipse cx="392" cy="-628" rx="7" ry="5" fill="{line}"/>'
        g += cute_face(276, -604, 0.95, face, line=line, iris=P["iris"], look=look, eye_gap=34, eye_r=26, mouth=False, blush="#ff9fb8")
        if palette == "green":
            g += f'<path d="M-100 -440 C -20 -490, 100 -500, 180 -460" stroke="{P["light"]}" stroke-width="16" fill="none" opacity="0.5" stroke-linecap="round"/>'
    if palette == "crayon":
        rr = random.Random(7)
        cols = ("#ff5a6e", "#ffd23f", "#4dc96a", "#4d9dff", "#b98cff", "#ff9a3d")
        sc = ""
        for k in range(16):
            cx_, cy_ = rr.uniform(-140, 160), rr.uniform(-460, -260)
            c = rr.choice(cols)
            sc += (f'<path d="M{cx_:.0f} {cy_:.0f} l 40 -14 l -34 26 l 44 -12 l -36 24" stroke="{c}" stroke-width="9" fill="none" '
                   f'opacity="0.55" stroke-linecap="round" stroke-linejoin="round"/>')
        cid = _id("tr")
        g += f'<clipPath id="{cid}"><path d="{smooth_d(torso)}"/></clipPath><g clip-path="url(#{cid})">{sc}</g>'
    if qmarks:
        for k, (qx, qy, qs) in enumerate(((-60, -380, 60), (60, -420, 70), (-300, -300, 50), (40, -290, 54), (-150, -440, 46))):
            g += (f'<text x="{qx}" y="{qy}" font-family="Luckiest Guy" font-size="{qs}" fill="#ffffff" stroke="{line}" stroke-width="6" '
                  f'paint-order="stroke" text-anchor="middle" transform="rotate({(-12, 10, -6, 14, 8)[k]} {qx} {qy})">?</text>')
    return _g(x, y, s, flip, g)


MELANO = {"sausage": ("#2a2a36", "#5a5a70", "#0e0e16"), "meatball": ("#c0582a", "#ef8a52", "#7a2e12"),
          "pancake": ("#3a2a5a", "#7a6ad0", "#1a1030"), "plain": ("#b8bccb", "#e4e7f0", "#7a7f94")}


def melanosome_pro(x, y, kind="sausage", s=1.0, rot=0, color=None, face=None, look=(0, 0), shimmer=False):
    """A cute colour packet (melanosome), drawn huge: kind sausage (long - black), meatball (round - rusty red-brown),
    pancake (wide and flat - shimmering). color: one of MELANO's keys or None for the kind's own colour ("plain" = a
    grey packet whose colour is hidden, for quizzes). face: a cute_face mood or None. ~200 px long at s=1."""
    base, light, dark = MELANO[color or kind]
    line = _shade(dark, -0.3)
    gid, gdef = radial([(0, light, 1), (0.6, base, 1), (1, dark, 1)], cx=0.38, cy=0.3, r=0.8)
    if kind == "sausage":
        shape = f'<rect x="-100" y="-34" width="200" height="68" rx="34" fill="url(#{gid})" stroke="{line}" stroke-width="7"/>'
        hl = '<path d="M-70 -18 H60" stroke="#ffffff" stroke-width="10" stroke-linecap="round" opacity="0.4"/>'
        fs = 0.55
    elif kind == "meatball":
        shape = f'<circle cx="0" cy="0" r="62" fill="url(#{gid})" stroke="{line}" stroke-width="7"/>'
        hl = '<path d="M-38 -30 Q -20 -48 6 -50" stroke="#ffffff" stroke-width="10" stroke-linecap="round" fill="none" opacity="0.45"/>'
        fs = 0.6
    else:
        shape = f'<ellipse cx="0" cy="0" rx="110" ry="30" fill="url(#{gid})" stroke="{line}" stroke-width="7"/>'
        hl = '<path d="M-80 -12 H70" stroke="#ffffff" stroke-width="8" stroke-linecap="round" opacity="0.45"/>'
        fs = 0.5
    out = gdef + shape + hl
    if shimmer:
        sg, sdef = linear([(0, "#ff4fb8", 0.7), (0.35, "#3d7dff", 0.7), (0.7, "#2fe0d0", 0.7), (1, "#ffd23f", 0.7)], x1=0, y1=0, x2=1, y2=0)
        out += sdef + f'<ellipse cx="0" cy="-4" rx="96" ry="14" fill="url(#{sg})"/>'
    if face:
        out += cute_face(0, -4, fs, face, line="#ffffff" if (color or kind) in ("sausage", "pancake") else line,
                         iris="#ffd23f" if (color or kind) in ("sausage", "pancake") else "#2f7bff", look=look, eye_gap=34, eye_r=20, mouth_y=26)
    return f'<g transform="translate({x} {y}) rotate({rot}) scale({s})">{out}</g>'


def feather_pro(x, y, s=1.0, rot=0, color="#c8673a", tip=None, sheen=None, line=None, bands=None):
    """A single big feather (quill at the bottom, ~420 px tall at s=1, pointing up before rot). tip: a colour for the
    tip; sheen: a list of colours for a rainbow shimmer; bands: a colour for stripes across the vane."""
    line = line or _shade(color, -0.55)
    gid, gdef = linear([(0, _shade(color, 0.35), 1), (1, _shade(color, -0.15), 1)], x1=0, y1=0, x2=1, y2=0)
    vane = "M0 -420 C 70 -380, 90 -240, 60 -80 C 40 -40, 14 -20, 0 -10 C -14 -20, -40 -40, -60 -80 C -90 -240, -70 -380, 0 -420 Z"
    out = gdef + f'<path d="{vane}" fill="url(#{gid})" stroke="{line}" stroke-width="7" stroke-linejoin="round"/>'
    cid = _id("fv")
    inner = ""
    if bands:
        for k in range(4):
            yy = -360 + k * 80
            inner += f'<path d="M-90 {yy} Q 0 {yy - 30} 90 {yy}" stroke="{bands}" stroke-width="30" fill="none"/>'
    if tip:
        inner += f'<circle cx="0" cy="-420" r="110" fill="{tip}"/>'
    if sheen:
        sg, sdef = linear([(k / (len(sheen) - 1), c, 0.85) for k, c in enumerate(sheen)], x1=0, y1=0, x2=1, y2=1)
        inner += sdef + f'<path d="{vane}" fill="url(#{sg})"/>'
    for k in range(9):
        yy = -380 + k * 40
        inner += (f'<path d="M0 {yy + 30} L-70 {yy}" stroke="{line}" stroke-width="3" opacity="0.35"/>'
                  f'<path d="M0 {yy + 30} L70 {yy}" stroke="{line}" stroke-width="3" opacity="0.35"/>')
    out += f'<clipPath id="{cid}"><path d="{vane}"/></clipPath><g clip-path="url(#{cid})">{inner}</g>'
    out += f'<path d="{vane}" fill="none" stroke="{line}" stroke-width="7" stroke-linejoin="round"/>'
    out += f'<path d="M0 -400 L0 70" stroke="{line}" stroke-width="12" stroke-linecap="round"/><path d="M0 -380 L0 60" stroke="#fff6e0" stroke-width="5" stroke-linecap="round"/>'
    return f'<g transform="translate({x} {y}) rotate({rot}) scale({s})">{out}</g>'


def crayon_pro(x, y, s=1.0, color="#ff5a6e", rot=0, label=True):
    """A chunky wax crayon, ~360 px long at s=1, lying along +x before rot ((x, y) = its middle)."""
    line = _shade(color, -0.55)
    gid, gdef = linear([(0, _shade(color, 0.4), 1), (0.5, color, 1), (1, _shade(color, -0.3), 1)])
    out = (gdef + f'<path d="M-180 -34 H130 L190 -6 Q 200 0 190 6 L130 34 H-180 Q -192 0 -180 -34 Z" fill="url(#{gid})" stroke="{line}" stroke-width="6" stroke-linejoin="round"/>'
           f'<path d="M130 -34 L130 34" stroke="{line}" stroke-width="5"/>')
    if label:
        out += (f'<rect x="-120" y="-34" width="200" height="68" fill="#ffffff" opacity="0.9" stroke="{line}" stroke-width="5"/>'
                f'<path d="M-100 -12 H60 M-100 12 H40" stroke="{color}" stroke-width="8" stroke-linecap="round"/>')
    out += '<path d="M-170 -20 H120" stroke="#ffffff" stroke-width="6" opacity="0.35" stroke-linecap="round"/>'
    return f'<g transform="translate({x} {y}) rotate({rot}) scale({s})">{out}</g>'


def coloring_page_pro(x, y, w=760, h=560, inside="", rot=0):
    """A sheet of white paper with a soft shadow; `inside` is drawn in page coordinates ((0, 0) = page centre)."""
    sid, sdef = shadow_filter(0, 12, 12, 0.3)
    out = (sdef + f'<g filter="url(#{sid})"><rect x="{-w / 2}" y="{-h / 2}" width="{w}" height="{h}" rx="10" fill="#ffffff" stroke="#c9cfe0" stroke-width="5"/></g>'
           f'<path d="M{w / 2 - 70} {-h / 2} L{w / 2} {-h / 2 + 70} L{w / 2 - 70} {-h / 2 + 70} Z" fill="#e8ecf6" stroke="#c9cfe0" stroke-width="4"/>')
    cid = _id("pg")
    out += f'<clipPath id="{cid}"><rect x="{-w / 2}" y="{-h / 2}" width="{w}" height="{h}"/></clipPath><g clip-path="url(#{cid})">{inside}</g>'
    return f'<g transform="translate({x} {y}) rotate({rot})">{out}</g>'


BIRDS = {
    "crow": dict(light="#3d4a72", base="#1c2030", dark="#0b0d16", line="#04050a", beak="#2a2c38", iris="#ffd23f", leg="#2a2c38",
                 sheen=("#4d7dff", "#9a6bff", "#38d0ff")),
    "humming": dict(light="#8affc0", base="#1fb07a", dark="#0d6a4a", line="#063a28", beak="#2a2c38", iris="#2f2a40", leg="#2a2c38",
                    throat=("#ff4fb8", "#ff7a3d", "#ffd23f"), belly="#e8f4ec"),
}


def crow_pro(x, y, s=1.0, palette="crow", face="happy", flip=False, look=(0, 0), shadow=True):
    """An original cute crow standing, facing right, glossy black with a blue-violet shimmer. (x, y) = under its feet;
    ~360 px tall at s=1. palette: crow, silhouette."""
    sil = palette == "silhouette"
    P = dict(_sil(BIRDS["crow"]), sheen=None) if sil else BIRDS["crow"]
    line = P["line"]
    st = f'stroke="{line}" stroke-width="7" stroke-linejoin="round"'
    gid, gdef = _grad3(P, cx=0.4, cy=0.25, r=0.85)
    body = P["base"] if sil else f"url(#{gid})"
    g = "" if sil else gdef
    if shadow:
        g += ground_shadow(0, 4, 220, 26, 0.3, "#1a1a2a")
    g += f'<path d="M-60 -150 L-190 -110 L-180 -80 L-60 -110 Z" fill="{body}" {st}/>'
    for lx in (-14, 22):
        g += _leg_path([(lx, -80), (lx - 4, -10), (lx + 30, -2)], 16, 8, P["leg"], line)
        g += _leg_path([(lx - 4, -10), (lx - 30, -2)], 14, 7, P["leg"], line)
    g += f'<path d="{smooth_d([(-80, -150), (-40, -230), (40, -250), (90, -200), (80, -110), (20, -76), (-50, -90)])}" fill="{body}" {st}/>'
    g += f'<path d="{smooth_d([(-60, -170), (-10, -220), (50, -200), (40, -140), (-20, -110), (-80, -120)])}" fill="{P["dark"] if not sil else body}" {st}/>'
    g += f'<circle cx="70" cy="-270" r="62" fill="{body}" {st}/>'
    g += f'<path d="M118 -290 L190 -262 L120 -244 Z" fill="{P["beak"]}" {st}/>'
    if not sil:
        for k, (d, c) in enumerate((("M-50 -200 C -10 -226, 30 -230, 60 -214", P["sheen"][0]), ("M30 -312 C 60 -330, 96 -322, 112 -300", P["sheen"][1]),
                                    ("M-120 -118 L-60 -132", P["sheen"][2]))):
            g += f'<path d="{d}" stroke="{c}" stroke-width="10" fill="none" opacity="0.7" stroke-linecap="round"/>'
        g += cute_face(76, -276, 0.6, face, line="#000000", iris=P["iris"], look=look, eye_gap=30, eye_r=24, mouth=False, blush="#ff9f9f")
    return _g(x, y, s, flip, g)


def hummingbird_pro(x, y, s=1.0, palette="humming", face="happy", flip=False, look=(0, 0), wings=0.0):
    """An original cute hummingbird hovering, facing right: green back, a rainbow-shimmer throat, long thin beak, blurred
    wings. (x, y) = body centre; ~300 px wide at s=1. wings 0..1 changes the wing angle (for flapping layers).
    palette: humming, silhouette."""
    sil = palette == "silhouette"
    P = dict(_sil(BIRDS["humming"]), throat=None) if sil else BIRDS["humming"]
    line = P["line"]
    st = f'stroke="{line}" stroke-width="6" stroke-linejoin="round"'
    gid, gdef = _grad3(P, cx=0.4, cy=0.25, r=0.85)
    body = P["base"] if sil else f"url(#{gid})"
    g = "" if sil else gdef
    wa = -60 + wings * 50
    g += f'<g transform="rotate({wa} -10 -30)"><path d="M-10 -30 C -60 -160, -10 -230, 40 -200 C 50 -140, 30 -80, -10 -30 Z" fill="{"#d8fff0" if not sil else body}" opacity="{0.75 if not sil else 1}" {st}/></g>'
    g += f'<path d="M-60 10 L-150 40 L-140 70 L-50 40 Z" fill="{body}" {st}/>'
    g += f'<path d="{smooth_d([(-70, 20), (-20, -50), (60, -60), (100, -20), (80, 40), (0, 60), (-60, 50)])}" fill="{body}" {st}/>'
    if not sil:
        g += f'<path d="{smooth_d([(-40, 40), (20, 20), (80, 30), (60, 56), (0, 62)])}" fill="{P["belly"]}" opacity="0.9"/>'
        tg, tdef = linear([(0, P["throat"][0], 1), (0.5, P["throat"][1], 1), (1, P["throat"][2], 1)], x1=0, y1=0, x2=1, y2=1)
        g += tdef + f'<path d="M70 -20 C 110 -10, 120 20, 96 40 C 80 30, 66 10, 70 -20 Z" fill="url(#{tg})" stroke="{line}" stroke-width="4"/>'
    g += f'<circle cx="96" cy="-56" r="44" fill="{body}" {st}/>'
    g += f'<path d="M134 -60 L250 -50 L134 -44 Z" fill="{P["beak"]}" stroke="{line}" stroke-width="4" stroke-linejoin="round"/>'
    g += f'<g transform="rotate({wa + 20} 0 -20)"><path d="M0 -20 C -40 -170, 20 -240, 70 -200 C 80 -140, 50 -70, 0 -20 Z" fill="{"#eafff6" if not sil else body}" opacity="{0.85 if not sil else 1}" {st}/></g>'
    if not sil:
        g += cute_face(100, -62, 0.48, face, line=line, iris=P["iris"], look=look, eye_gap=30, eye_r=24, mouth=False, blush="#ff9fb8")
    return _g(x, y, s, flip, g)


def chicken_pro(x, y, s=1.0, palette="spangled", face="happy", flip=False, look=(0, 0), shadow=True):
    """An original cute chicken standing, facing right. palette spangled: white feathers each with a black spot at the
    tip (like some fancy chicken breeds), red comb; also silhouette. (x, y) = under its feet; ~420 px tall at s=1."""
    sil = palette == "silhouette"
    line = SIL if sil else "#2b2f3c"
    white = SIL if sil else "#f6f7fa"
    st = f'stroke="{line}" stroke-width="7" stroke-linejoin="round"'
    g = ground_shadow(0, 4, 260, 30, 0.3, "#2a1a10") if shadow else ""
    for lx in (-20, 26):
        g += _leg_path([(lx, -110), (lx, -14), (lx + 40, -4)], 18, 9, "#f2b63a" if not sil else SIL, line)
        g += _leg_path([(lx, -14), (lx - 30, -4)], 16, 8, "#f2b63a" if not sil else SIL, line)
    for k in range(7):
        g += _feather_shape(-70, -220, 200 + k * 13, 170 - abs(k - 3) * 10, 26, white, line, None if sil else "#1c1d26", 0.3, sw=5)
    g += f'<path d="{smooth_d([(-110, -190), (-70, -280), (40, -300), (120, -250), (110, -150), (30, -100), (-80, -120)])}" fill="{white}" {st}/>'
    if not sil:
        rr = random.Random(5)
        for k in range(26):
            px, py = rr.uniform(-90, 100), rr.uniform(-280, -130)
            g += f'<path d="M{px:.0f} {py:.0f} q 10 18 22 4 q -10 10 -22 -4 Z" fill="#1c1d26"/>'
    for k in range(5):
        g += _feather_shape(30 - k * 6, -230 + k * 8, 165 - k * 7, 120 - k * 6, 24, white, line, None if sil else "#1c1d26", 0.34, sw=5)
    g += f'<circle cx="90" cy="-300" r="62" fill="{white}" {st}/>'
    if not sil:
        g += (f'<path d="M50 -350 q 10 -40 30 -10 q 14 -40 32 -6 q 18 -30 28 10 Z" fill="#ff4a4a" {st}/>'
              f'<path d="M150 -300 L196 -286 L150 -270 Z" fill="#f2b63a" {st}/>'
              f'<path d="M144 -266 q 16 30 -4 40 q -16 -10 4 -40 Z" fill="#ff4a4a" stroke="{line}" stroke-width="5"/>')
        g += cute_face(104, -306, 0.6, face, line=line, iris="#c86a1e", look=look, eye_gap=30, eye_r=22, mouth=False, blush="#ff9fb8")
    return _g(x, y, s, flip, g)


def dino_track_pro(x, y, s=1.0, rot=0, color="#8a6a4a", depth=True, kind="three"):
    """A dinosaur footprint pressed in the ground (~220 px long at s=1, toes pointing up before rot). kind three: a small
    pointed heel and three long toes with claw tips, like a giant bird track (meat-eaters and feathered dinosaurs);
    round: the big round print of a long-necked dinosaur with stubby toe marks along the front."""
    line = _shade(color, -0.35)
    out = ""
    if kind == "round":
        out += f'<ellipse cx="0" cy="0" rx="92" ry="80" fill="{color}" stroke="{line}" stroke-width="7"/>'
        for a in (-50, -20, 10, 40):
            r = math.radians(a - 90)
            out += f'<ellipse cx="{math.cos(r) * 96:.0f}" cy="{math.sin(r) * 84:.0f}" rx="20" ry="16" fill="{color}" stroke="{line}" stroke-width="6"/>'
        if depth:
            out += f'<path d="M-50 -30 Q 0 -56 50 -30" stroke="#ffffff" stroke-width="6" fill="none" opacity="0.3" stroke-linecap="round"/>'
        return f'<g transform="translate({x} {y}) rotate({rot}) scale({s})">{out}</g>'
    toes = ((-30, 130), (0, 160), (30, 130))
    for a, ln in toes:
        r = math.radians(a - 90)
        ux, uy = math.cos(r), math.sin(r)
        nx, ny = -uy, ux
        bx, by = ux * 20, uy * 20
        ex, ey = ux * ln, uy * ln
        w0, w1 = 30, 14
        d = (f"M{bx + nx * w0:.0f} {by + ny * w0:.0f} L{ex + nx * w1:.0f} {ey + ny * w1:.0f} L{ex + ux * 34:.0f} {ey + uy * 34:.0f} "
             f"L{ex - nx * w1:.0f} {ey - ny * w1:.0f} L{bx - nx * w0:.0f} {by - ny * w0:.0f} Z")
        out += f'<path d="{d}" fill="{color}" stroke="{line}" stroke-width="7" stroke-linejoin="round"/>'
    out += f'<path d="M-44 0 C -44 -40, 44 -40, 44 0 C 44 30, 10 66, 0 76 C -10 66, -44 30, -44 0 Z" fill="{color}" stroke="{line}" stroke-width="7" stroke-linejoin="round"/>'
    if depth:
        out += f'<path d="M-26 -10 Q 0 -26 26 -10" stroke="#ffffff" stroke-width="6" fill="none" opacity="0.3" stroke-linecap="round"/>'
    return f'<g transform="translate({x} {y}) rotate({rot}) scale({s})">{out}</g>'


def bone_pro(x, y, s=1.0, rot=0, color="#efe2c4", kind="long"):
    """A fossil bone (~300 px long at s=1): kind long (a leg bone) or claw."""
    line = _shade(color, -0.55)
    gid, gdef = linear([(0, _shade(color, 0.3), 1), (1, _shade(color, -0.2), 1)])
    if kind == "claw":
        d = "M-60 40 C -60 -40, 0 -110, 90 -120 C 40 -80, 20 -20, 30 50 Z"
    else:
        d = ("M-150 -20 C -190 -60, -130 -90, -110 -50 C -100 -30, 100 -30, 110 -50 C 130 -90, 190 -60, 150 -20 "
             "C 190 20, 130 50, 110 20 C 100 0, -100 0, -110 20 C -130 50, -190 20, -150 -20 Z")
    out = gdef + f'<path d="{d}" fill="url(#{gid})" stroke="{line}" stroke-width="7" stroke-linejoin="round"/>'
    out += f'<path d="M-100 -36 H100" stroke="#ffffff" stroke-width="7" opacity="0.4" stroke-linecap="round"/>' if kind == "long" else ""
    return f'<g transform="translate({x} {y}) rotate({rot}) scale({s})">{out}</g>'


def fossil_slab_pro(x, y, w=760, h=520, inside="", rot=0, color="#d8c8a6"):
    """A flat slab of stone with chipped edges; `inside` is drawn in slab coordinates ((0, 0) = slab centre)
    - put a palette="fossil" dinosaur or feather on it."""
    line = _shade(color, -0.55)
    gid, gdef = linear([(0, _shade(color, 0.2), 1), (1, _shade(color, -0.18), 1)], x1=0, y1=0, x2=1, y2=1)
    pts = [(-w / 2, -h / 2 + 30), (-w / 2 + 60, -h / 2), (-w / 6, -h / 2 + 14), (w / 5, -h / 2 - 6), (w / 2 - 30, -h / 2 + 20),
           (w / 2, -h / 6), (w / 2 - 14, h / 4), (w / 2 - 40, h / 2), (w / 8, h / 2 - 10), (-w / 4, h / 2 + 4), (-w / 2 + 20, h / 2 - 20), (-w / 2 - 6, h / 8)]
    d = "M" + " L".join(f"{px:.0f} {py:.0f}" for px, py in pts) + " Z"
    sid, sdef = shadow_filter(0, 14, 10, 0.35)
    out = gdef + sdef + f'<g filter="url(#{sid})"><path d="{d}" fill="url(#{gid})" stroke="{line}" stroke-width="8" stroke-linejoin="round"/></g>'
    cid = _id("sl")
    rr = random.Random(int(w + h))
    tex = "".join(f'<circle cx="{rr.uniform(-w / 2, w / 2):.0f}" cy="{rr.uniform(-h / 2, h / 2):.0f}" r="{rr.uniform(2, 6):.0f}" fill="{line}" opacity="0.18"/>' for _ in range(50))
    tex += "".join(f'<path d="M{-w / 2} {-h / 3 + k * h / 4} C {-w / 4} {-h / 3 + k * h / 4 - 14}, {w / 4} {-h / 3 + k * h / 4 + 14}, {w / 2} {-h / 3 + k * h / 4}" stroke="{line}" stroke-width="3" fill="none" opacity="0.15"/>' for k in range(4))
    out += f'<clipPath id="{cid}"><path d="{d}"/></clipPath><g clip-path="url(#{cid})">{tex}{inside}</g>'
    return f'<g transform="translate({x} {y}) rotate({rot})">{out}</g>'


def fern_pro(x, y, s=1.0, color="#3f9a4a", n=7, seed=1, spread=1.0):
    """A clump of prehistoric fern fronds (~360 px tall at s=1)."""
    rr = random.Random(seed)
    out = ""
    for k in range(n):
        a = math.radians(-90 + (k - (n - 1) / 2) * 22 * spread + rr.uniform(-6, 6))
        ln = rr.uniform(260, 360)
        ex, ey = math.cos(a) * ln, math.sin(a) * ln
        cx_, cy_ = ex * 0.5 - math.sin(a) * 40, ey * 0.5 + math.cos(a) * 40 - 30
        c = _shade(color, rr.uniform(-0.2, 0.15))
        out += f'<path d="M0 0 Q {cx_:.0f} {cy_:.0f} {ex:.0f} {ey:.0f}" stroke="{_shade(c, -0.45)}" stroke-width="8" fill="none" stroke-linecap="round"/>'
        for j in range(1, 12):
            t = j / 12
            px = (1 - t) ** 2 * 0 + 2 * (1 - t) * t * cx_ + t * t * ex
            py = (1 - t) ** 2 * 0 + 2 * (1 - t) * t * cy_ + t * t * ey
            lf = 46 * (1 - t * 0.7)
            for sd in (-1, 1):
                aa = a + sd * 1.0
                out += f'<path d="M{px:.0f} {py:.0f} q {math.cos(aa) * lf * 0.6:.0f} {math.sin(aa) * lf * 0.6 - 10:.0f} {math.cos(aa) * lf:.0f} {math.sin(aa) * lf:.0f}" stroke="{c}" stroke-width="{12 * (1 - t * 0.5):.0f}" fill="none" stroke-linecap="round"/>'
    return f'<g transform="translate({x} {y}) scale({s})">{out}</g>'


def cycad_pro(x, y, s=1.0, color="#4aa84a", trunk="#8a6a44"):
    """A cycad: a stubby scaly trunk with a crown of stiff palm-like leaves (~420 px tall at s=1)."""
    line = _shade(trunk, -0.5)
    tg, tdef = linear([(0, _shade(trunk, 0.25), 1), (1, _shade(trunk, -0.25), 1)], x1=0, y1=0, x2=1, y2=0)
    out = tdef
    for k in range(9):
        a = math.radians(-90 + (k - 4) * 26)
        ln = 230 - abs(k - 4) * 14
        ex, ey = math.cos(a) * ln, -170 + math.sin(a) * ln * 0.8 + abs(k - 4) * 18
        c = _shade(color, -0.15 if k % 2 else 0.05)
        out += f'<path d="M0 -170 Q {ex * 0.5:.0f} {ey - 50:.0f} {ex:.0f} {ey:.0f}" stroke="{_shade(c, -0.45)}" stroke-width="30" fill="none" stroke-linecap="round"/>'
        out += f'<path d="M0 -170 Q {ex * 0.5:.0f} {ey - 50:.0f} {ex:.0f} {ey:.0f}" stroke="{c}" stroke-width="20" fill="none" stroke-linecap="round" stroke-dasharray="14 6"/>'
    out += f'<path d="M-50 0 C -56 -80, -44 -150, -30 -180 H30 C 44 -150, 56 -80, 50 0 Z" fill="url(#{tg})" stroke="{line}" stroke-width="7"/>'
    for k in range(6):
        yy = -20 - k * 28
        out += f'<path d="M-46 {yy} q 23 -14 46 0 q 23 -14 46 0" stroke="{line}" stroke-width="4" fill="none" opacity="0.6"/>'
    return f'<g transform="translate({x} {y}) scale({s})">{out}</g>'


def prehistoric_pro(seed=1, ground=820, tone="open", lake=False, peaks=False):
    """A sunny prehistoric landscape. tone: open (wide plain, bright sun, a few ferns), forest (tall conifers and tree
    ferns, soft light through the trees), dusk (warm evening), morning (pink-gold sunrise, golden grass). lake=True adds
    a calm lake in the middle distance; peaks=True adds hazy blue mountains on the horizon."""
    rr = random.Random(seed)
    sky = {"open": ("#7fd4ff", "#e6f8ff"), "forest": ("#9fe0d0", "#effff4"), "dusk": ("#ff9a7a", "#ffe6b8"),
           "morning": ("#ffb3a8", "#fff1c4")}[tone]
    gid, gdef = linear([(0, sky[0], 1), (1, sky[1], 1)])
    out = gdef + f'<rect width="1920" height="1080" fill="url(#{gid})"/>'
    if tone != "forest":
        out += sun_pro(1560, 190, 90)
        out += cloud_pro(420, 200, 380, seed=seed, tone="day") if "cloud_pro" in globals() else ""
    bid, bdef = blur_filter(5)
    far = {"open": "#9ac8a8", "forest": "#7ab8a0", "dusk": "#c89a8a", "morning": "#d8b08a"}[tone]
    if peaks:
        for li, (col, base) in enumerate((("#b8c8ec", ground - 470), ("#94aede", ground - 360))):
            pts = [(-50, ground)]
            xx = -120
            while xx < 2050:
                pk = base + rr.uniform(-50, 70)
                pts += [(xx + rr.uniform(120, 180), pk), (xx + rr.uniform(260, 340), base + 140)]
                xx += 300
            pts += [(1970, ground)]
            out += f'<path d="{"M" + " L".join(f"{a:.0f} {b:.0f}" for a, b in pts)} Z" fill="{col}" opacity="0.9"/>'
            if li == 0:
                for (a, b) in pts[1:-1:2]:
                    out += f'<path d="M{a - 50:.0f} {b + 56:.0f} L{a:.0f} {b:.0f} L{a + 50:.0f} {b + 56:.0f} Q {a:.0f} {b + 36:.0f} {a - 50:.0f} {b + 56:.0f} Z" fill="#ffffff" opacity="0.8"/>'
    out += bdef + f'<g filter="url(#{bid})" opacity="0.85">'
    pts = [(0, ground - 160)] + [(k * 160, ground - 150 - rr.uniform(0, 110)) for k in range(1, 12)] + [(1920, ground - 170)]
    out += f'<path d="{smooth_d(pts, closed=False)} L1920 {ground + 20} L0 {ground + 20} Z" fill="{far}"/>'
    if tone == "forest":
        for k in range(14):
            tx = rr.uniform(0, 1920)
            th = rr.uniform(340, 560)
            out += f'<path d="M{tx:.0f} {ground - th:.0f} L{tx - 70:.0f} {ground:.0f} L{tx + 70:.0f} {ground:.0f} Z" fill="{_shade(far, -0.15)}"/>'
    out += '</g>'
    if lake:
        lg, ldef = linear([(0, "#8ae0ff", 1), (1, "#3aa0d8", 1)])
        out += ldef + f'<ellipse cx="960" cy="{ground - 40}" rx="760" ry="70" fill="url(#{lg})"/>'
        out += "".join(f'<path d="M{rr.uniform(300, 1600):.0f} {ground - 40 + rr.uniform(-30, 30):.0f} h 80" stroke="#ffffff" stroke-width="5" opacity="0.5" stroke-linecap="round"/>' for _ in range(8))
    grd = {"open": ("#b8d86a", "#7aa83a"), "forest": ("#7ac06a", "#3f8a3a"), "dusk": ("#c8b06a", "#8a7a3a"),
           "morning": ("#e2d070", "#a8a83a")}[tone]
    gg, ggdef = linear([(0, grd[0], 1), (1, grd[1], 1)])
    out += ggdef + f'<path d="M0 {ground} C 500 {ground - 30}, 1300 {ground + 20}, 1920 {ground - 16} V1080 H0 Z" fill="url(#{gg})"/>'
    for k in range(40):
        px, py = rr.uniform(0, 1920), rr.uniform(ground + 10, 1070)
        out += f'<ellipse cx="{px:.0f}" cy="{py:.0f}" rx="{rr.uniform(10, 26):.0f}" ry="{rr.uniform(4, 9):.0f}" fill="{_shade(grd[1], -0.15)}" opacity="0.5"/>'
    if tone == "forest":
        for tx in (60, 1860, 1500, 380):
            out += pine_pro(tx, ground + 30, rr.uniform(1.2, 1.6), "#2f7a4a", snow=False)
    return out


def dig_site_pro(seed=1, surface=430):
    """A sunny fossil dig: sky, a far ridge, and a cut-away of striped rock layers (strata) with a sandy work area.
    The sandy floor is around y=820."""
    rr = random.Random(seed)
    gid, gdef = linear([(0, "#8fdcff", 1), (1, "#fff1d6", 1)])
    out = gdef + f'<rect width="1920" height="1080" fill="url(#{gid})"/>' + sun_pro(1640, 150, 80)
    cols = ("#e8b878", "#d89a5a", "#f0c890", "#c8804a", "#e6a868", "#d0905a")
    y0 = surface
    for k, c in enumerate(cols):
        h = 70 + rr.uniform(-10, 20)
        pts = [(0, y0)] + [(j * 240, y0 + rr.uniform(-14, 14)) for j in range(1, 8)] + [(1920, y0)]
        out += f'<path d="{smooth_d(pts, closed=False)} L1920 1080 L0 1080 Z" fill="{c}"/>'
        y0 += h
    out += f'<path d="M0 {surface} C 600 {surface - 30}, 1300 {surface + 10}, 1920 {surface - 20}" stroke="#a8683a" stroke-width="8" fill="none"/>'
    for k in range(18):
        out += _tuft(rr.uniform(0, 1920), surface - 4, rr.uniform(20, 40), "#8ab84a", seed * 50 + k)
    sg, sdef = linear([(0, "#ffe2b0", 1), (1, "#f2c888", 1)])
    out += sdef + f'<path d="M0 760 C 500 730, 1400 750, 1920 740 V1080 H0 Z" fill="url(#{sg})"/>'
    for k in range(30):
        out += f'<ellipse cx="{rr.uniform(0, 1920):.0f}" cy="{rr.uniform(780, 1070):.0f}" rx="{rr.uniform(6, 16):.0f}" ry="{rr.uniform(4, 9):.0f}" fill="#d8a868" opacity="0.7"/>'
    # a grid string marking the dig
    for k in range(5):
        out += f'<path d="M{300 + k * 330} 760 L{260 + k * 360} 1080" stroke="#ffffff" stroke-width="4" opacity="0.6"/>'
    out += '<path d="M0 900 H1920" stroke="#ffffff" stroke-width="4" opacity="0.6"/>'
    return out


def lab_pro(seed=1, wall="#d8ecff", desk_y=760):
    """A bright science lab: pale wall with shelves of jars and a window, and a long desk top at desk_y."""
    rr = random.Random(seed)
    gid, gdef = linear([(0, wall, 1), (1, _shade(wall, -0.08), 1)])
    out = gdef + f'<rect width="1920" height="1080" fill="url(#{gid})"/>'
    out += '<rect x="1360" y="120" width="420" height="320" rx="16" fill="#bff0ff" stroke="#7a8ab0" stroke-width="10"/>'
    out += '<path d="M1570 120 V440 M1360 280 H1780" stroke="#7a8ab0" stroke-width="8"/>'
    out += cloud_pro(1480, 210, 160, seed=2, tone="day", shadow=False) if "cloud_pro" in globals() else ""
    for sy in (230, 420):
        out += f'<rect x="120" y="{sy}" width="560" height="20" rx="6" fill="#b8865a" stroke="#6a4a2a" stroke-width="5"/>'
        for k in range(6):
            jx = 150 + k * 90
            jh = rr.uniform(60, 110)
            c = rr.choice(("#ff9ab8", "#9ae0ff", "#b8ff9a", "#ffe08a", "#c8a8ff"))
            out += (f'<rect x="{jx}" y="{sy - jh}" width="60" height="{jh}" rx="10" fill="{c}" stroke="#4a5a7a" stroke-width="5" opacity="0.9"/>'
                    f'<rect x="{jx + 8}" y="{sy - jh + 8}" width="10" height="{jh - 20}" rx="5" fill="#ffffff" opacity="0.6"/>')
    dg, ddef = linear([(0, "#f4f6ff", 1), (1, "#c9d2e8", 1)])
    out += ddef + f'<rect x="0" y="{desk_y}" width="1920" height="{1080 - desk_y}" fill="url(#{dg})"/>'
    out += f'<rect x="0" y="{desk_y}" width="1920" height="24" fill="#9aa6c8"/>'
    return out


def kids_room_pro(seed=1, wall="#ffe8c8", table_y=760):
    """A cosy kid's room: a warm wall with a window (blue sky), a little dinosaur poster frame and a wooden table top at
    table_y."""
    gid, gdef = linear([(0, wall, 1), (1, _shade(wall, -0.06), 1)])
    out = gdef + f'<rect width="1920" height="1080" fill="url(#{gid})"/>'
    out += "".join(f'<circle cx="{80 + (k % 12) * 160}" cy="{60 + (k // 12) * 160}" r="10" fill="#ffffff" opacity="0.35"/>' for k in range(48))
    out += '<rect x="1300" y="110" width="460" height="360" rx="20" fill="#9fe2ff" stroke="#b07a4a" stroke-width="16"/>'
    out += '<path d="M1530 110 V470 M1300 290 H1760" stroke="#b07a4a" stroke-width="12"/>'
    out += sun_pro(1660, 190, 46)
    tg, tdef = linear([(0, "#d9a066", 1), (1, "#a8703e", 1)])
    out += tdef + f'<rect x="0" y="{table_y}" width="1920" height="{1080 - table_y}" fill="url(#{tg})"/>'
    out += f'<rect x="0" y="{table_y}" width="1920" height="22" fill="#e8b47a"/>'
    out += "".join(f'<path d="M0 {table_y + 70 + k * 80} C 600 {table_y + 60 + k * 80}, 1300 {table_y + 80 + k * 80}, 1920 {table_y + 66 + k * 80}" stroke="#8a5a30" stroke-width="4" fill="none" opacity="0.35"/>' for k in range(4))
    return out


def easel_pro(x, y, s=1.0, inside="", wood="#c0844a", w=640, h=480):
    """A wooden art easel standing on the ground with a big sheet of paper clipped on it. (x, y) = the ground under
    the easel's middle; the paper is w x h and `inside` is drawn in paper coordinates ((0, 0) = paper centre).
    About 900 px tall at s=1."""
    line = _shade(wood, -0.55)
    lg, ldef = linear([(0, _shade(wood, 0.25), 1), (1, _shade(wood, -0.2), 1)], x1=0, y1=0, x2=1, y2=0)
    py = -900 + h / 2 + 40
    g = ldef + ground_shadow(0, 6, 420, 36, 0.28, "#2a1a10")
    g += f'<path d="M-30 -880 L-230 0 L-196 0 L4 -860 Z" fill="url(#{lg})" stroke="{line}" stroke-width="7" stroke-linejoin="round"/>'
    g += f'<path d="M30 -880 L230 0 L196 0 L-4 -860 Z" fill="url(#{lg})" stroke="{line}" stroke-width="7" stroke-linejoin="round"/>'
    g += f'<path d="M0 -860 L40 0" stroke="{line}" stroke-width="18" stroke-linecap="round"/><path d="M0 -860 L40 0" stroke="{wood}" stroke-width="10" stroke-linecap="round"/>'
    g += f'<rect x="{-w / 2 - 30}" y="{py + h / 2 + 4}" width="{w + 60}" height="30" rx="10" fill="url(#{lg})" stroke="{line}" stroke-width="7"/>'
    sid, sdef = shadow_filter(0, 10, 10, 0.3)
    g += sdef + f'<g filter="url(#{sid})"><rect x="{-w / 2}" y="{py - h / 2}" width="{w}" height="{h}" rx="8" fill="#ffffff" stroke="#c9cfe0" stroke-width="5"/></g>'
    cid = _id("ez")
    g += f'<clipPath id="{cid}"><rect x="{-w / 2}" y="{py - h / 2}" width="{w}" height="{h}"/></clipPath><g clip-path="url(#{cid})"><g transform="translate(0 {py})">{inside}</g></g>'
    g += f'<rect x="-50" y="{py - h / 2 - 22}" width="100" height="36" rx="8" fill="#9aa3c0" stroke="{line}" stroke-width="6"/>'
    return f'<g transform="translate({x} {y}) scale({s})">{g}</g>'


def museum_hall_pro(seed=1, floor=800, wall="#efe4d2"):
    """A bright museum hall: warm wall with tall arched windows and columns, soft spotlights from the ceiling, a
    polished floor from y=floor, a low display platform in the middle (top at floor-40) and a velvet rope in front."""
    rr = random.Random(seed)
    gid, gdef = linear([(0, wall, 1), (1, _shade(wall, -0.1), 1)])
    out = gdef + f'<rect width="1920" height="1080" fill="url(#{gid})"/>'
    for k, ax in enumerate((260, 960, 1660)):
        out += (f'<path d="M{ax - 150} {floor - 60} V260 A150 150 0 0 1 {ax + 150} 260 V{floor - 60} Z" fill="#bfe8ff" stroke="#b8a488" stroke-width="12"/>'
                f'<path d="M{ax} 120 V{floor - 60} M{ax - 150} 420 H{ax + 150}" stroke="#b8a488" stroke-width="8"/>')
    for cx in (610, 1310):
        cg, cdef = linear([(0, "#fffaf0", 1), (0.5, "#e6d8c0", 1), (1, "#c8b898", 1)], x1=0, y1=0, x2=1, y2=0)
        out += cdef + (f'<rect x="{cx - 50}" y="80" width="100" height="{floor - 80}" fill="url(#{cg})" stroke="#a8946e" stroke-width="6"/>'
                       f'<rect x="{cx - 70}" y="60" width="140" height="34" rx="6" fill="#e6d8c0" stroke="#a8946e" stroke-width="6"/>'
                       f'<rect x="{cx - 70}" y="{floor - 40}" width="140" height="40" rx="6" fill="#e6d8c0" stroke="#a8946e" stroke-width="6"/>')
        out += "".join(f'<path d="M{cx - 30 + j * 20} 110 V{floor - 50}" stroke="#c8b898" stroke-width="4" opacity="0.7"/>' for j in range(4))
    fg, fdef = linear([(0, "#c89a6a", 1), (1, "#8a5a34", 1)])
    out += fdef + f'<rect y="{floor}" width="1920" height="{1080 - floor}" fill="url(#{fg})"/>'
    out += "".join(f'<path d="M{k * 160 - 400} 1080 L{k * 160 + 80} {floor}" stroke="#7a4a28" stroke-width="3" opacity="0.4"/>' for k in range(16))
    out += f'<path d="M0 {floor + 60} H1920 M0 {floor + 150} H1920" stroke="#7a4a28" stroke-width="3" opacity="0.35"/>'
    for sx in (560, 960, 1360):
        sg, sdef = linear([(0, "#fff8d8", 0.55), (1, "#fff8d8", 0)])
        out += sdef + f'<path d="M{sx - 30} 0 L{sx + 30} 0 L{sx + 230} {floor} L{sx - 230} {floor} Z" fill="url(#{sg})"/>'
    pg, pdef = linear([(0, "#6a7aa0", 1), (1, "#3a4466", 1)])
    out += pdef + f'<path d="M560 {floor - 40} H1360 L1420 {floor + 30} H500 Z" fill="url(#{pg})" stroke="#262c48" stroke-width="7" stroke-linejoin="round"/>'
    out += f'<path d="M580 {floor - 32} H1340" stroke="#ffffff" stroke-width="6" opacity="0.3"/>'
    for px in (420, 1500):
        out += (f'<rect x="{px - 10}" y="{floor - 30}" width="20" height="150" rx="8" fill="#e8c46a" stroke="#6a4a1a" stroke-width="5"/>'
                f'<circle cx="{px}" cy="{floor - 36}" r="18" fill="#e8c46a" stroke="#6a4a1a" stroke-width="5"/>')
    out += f'<path d="M420 {floor - 20} Q 960 {floor + 90} 1500 {floor - 20}" stroke="#b02a4a" stroke-width="18" fill="none" stroke-linecap="round"/>'
    return out


# ================================================================ BABY LEO (Dec 2026, the baby songs-and-stories channel)
# baby_leo_pro(): Baby Leo, the channel's toddler hero (about two years old), front view: a big round head with a brown
# curl on top, huge glossy eyes, rosy cheeks, a striped T-shirt under blue overalls with a yellow star patch, chunky
# red sneakers. Poses: stand, wave, walk, jump, clap, point, sit, sing (one hand up, mouth open). Faces: any cute_face
# mood plus "sing" (an open, round singing mouth) and "laugh". Hats: straw (farm), sun (beach), beanie (snow), none.

LEO = dict(skin="light", hair="#7a4a26", shirt="#ff5a6e", stripe="#ffffff", overalls="#3f8ff0", star="#ffd23f",
           shoe="#ff4a4a", sole="#ffffff", line="#3a3058", iris="#5a3a1e")


def _leo_limb(pts, w, fill, line):
    d = "M" + " L".join(f"{px:.1f} {py:.1f}" for px, py in pts)
    return (f'<path d="{d}" stroke="{line}" stroke-width="{w + 12}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{d}" stroke="{fill}" stroke-width="{w}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')


def baby_leo_pro(x, y, s=1.0, pose="stand", face="happy", look=(0, 0), flip=False, shadow=True, hat=None,
                 backpack=False, skin=None, overalls=None, shirt=None):
    """Baby Leo, the channel's toddler hero, facing the viewer. (x, y) = the ground between his shoes; ~560 px tall
    at s=1 (jump lifts him 60 px). pose: stand, wave, walk, jump, clap, point, sit, sing. face: a cute_face mood
    (happy, joy, blink, surprised, curious, wink, calm) or "sing" / "laugh" (open mouth). hat: None, "straw", "sun",
    "beanie". backpack=True adds little backpack straps and a bag peeking out. flip mirrors him (point and wave go left)."""
    P = dict(LEO)
    if skin:
        P["skin"] = skin
    if overalls:
        P["overalls"] = overalls
    if shirt:
        P["shirt"] = shirt
    sk, skd = SKIN.get(P["skin"], SKIN["light"])
    line = P["line"]
    st = f'stroke="{line}" stroke-width="8" stroke-linejoin="round"'
    lift = -60 if pose == "jump" else (60 if pose == "sit" else 0)
    hg, hdef = radial([(0, _shade(sk, 0.35), 1), (0.65, sk, 1), (1, skd, 1)], cx=0.42, cy=0.35, r=0.75)
    og, odef = linear([(0, _shade(P["overalls"], 0.25), 1), (1, _shade(P["overalls"], -0.2), 1)])
    out = hdef + odef
    if shadow:
        out += f'<ellipse cx="0" cy="6" rx="{120 if pose != "jump" else 90}" ry="20" fill="#000000" opacity="{0.25 if pose != "jump" else 0.15}"/>'
    g = ""
    # legs and shoes
    if pose == "sit":
        legs = [[(-36, -110), (-60, -60), (-96, -40)], [(36, -110), (60, -60), (96, -40)]]
    elif pose == "walk":
        legs = [[(-34, -110), (-50, -60), (-62, -22)], [(34, -110), (40, -62), (34, -20)]]
    elif pose == "jump":
        legs = [[(-34, -110), (-60, -76), (-48, -40)], [(34, -110), (60, -76), (48, -40)]]
    else:
        legs = [[(-34, -110), (-38, -60), (-40, -22)], [(34, -110), (38, -60), (40, -22)]]
    for k, L in enumerate(legs):
        g += _leo_limb(L, 50, P["overalls"], line)
        fx, fy = L[-1]
        sd = -1 if k == 0 else 1
        g += (f'<path d="M{fx - 34 + sd * 6} {fy + 6} C {fx - 36 + sd * 6} {fy - 26}, {fx + 30 + sd * 6} {fy - 30}, {fx + 34 + sd * 10} {fy + 2} '
              f'C {fx + 40 + sd * 10} {fy + 18}, {fx - 30 + sd * 6} {fy + 22}, {fx - 34 + sd * 6} {fy + 6} Z" fill="{P["shoe"]}" {st}/>'
              f'<path d="M{fx - 32 + sd * 6} {fy + 12} H{fx + 34 + sd * 10}" stroke="{P["sole"]}" stroke-width="8" stroke-linecap="round"/>'
              f'<circle cx="{fx + sd * 4}" cy="{fy - 10}" r="5" fill="#ffffff"/>'
              f'<ellipse cx="{fx - 10 + sd * 4}" cy="{fy - 16}" rx="12" ry="5" fill="#ffffff" opacity="0.45"/>')
    # arms (behind the body for most poses)
    arms = {
        "stand": [[(-72, -225), (-98, -180), (-104, -140)], [(72, -225), (98, -180), (104, -140)]],
        "wave": [[(-72, -225), (-98, -180), (-104, -140)], [(72, -225), (120, -270), (140, -330)]],
        "walk": [[(-72, -225), (-110, -190), (-120, -160)], [(72, -225), (90, -175), (78, -140)]],
        "jump": [[(-72, -225), (-130, -280), (-150, -340)], [(72, -225), (130, -280), (150, -340)]],
        "clap": [[(-72, -225), (-70, -180), (-14, -190)], [(72, -225), (70, -180), (14, -190)]],
        "point": [[(-72, -225), (-98, -180), (-104, -140)], [(72, -225), (140, -232), (200, -240)]],
        "sit": [[(-72, -225), (-104, -190), (-112, -150)], [(72, -225), (104, -190), (112, -150)]],
        "sing": [[(-72, -225), (-130, -228), (-176, -262)], [(72, -225), (130, -228), (176, -262)]],
    }[pose]
    arm_g = ""
    for k, A in enumerate(arms):
        arm_g += _leo_limb(A, 42, P["shirt"], line)
        sx_, sy_ = A[0]
        arm_g += f'<path d="M{sx_ + (8 if k == 0 else -8)} {sy_ - 10} q {(-1 if k == 0 else 1) * 20} 12 {(-1 if k == 0 else 1) * 22} 34" stroke="{P["stripe"]}" stroke-width="7" fill="none" opacity="0.9" stroke-linecap="round"/>'
        hx, hy = A[-1]
        arm_g += f'<circle cx="{hx}" cy="{hy}" r="22" fill="url(#{hg})" {st}/>'
        arm_g += f'<path d="M{hx - 8} {hy - 12} q 6 -6 14 -2" stroke="#ffffff" stroke-width="4" fill="none" opacity="0.5" stroke-linecap="round"/>'
    if backpack:
        g += f'<rect x="-92" y="-262" width="184" height="150" rx="40" fill="#ffb238" {st}/>'
    # T-shirt (top of the torso) and overalls
    g += (f'<path d="M-84 -238 C -86 -262, -40 -270, 0 -270 C 40 -270, 86 -262, 84 -238 L90 -150 L-90 -150 Z" fill="{P["shirt"]}" {st}/>')
    for yy in (-246, -222, -198):
        g += f'<path d="M-82 {yy} H82" stroke="{P["stripe"]}" stroke-width="9" opacity="0.9"/>'
    g += (f'<path d="M-90 -190 L-60 -196 L-56 -240 L56 -240 L60 -196 L90 -190 C 100 -150, 96 -116, 80 -100 '
          f'C 40 -88, -40 -88, -80 -100 C -96 -116, -100 -150, -90 -190 Z" fill="url(#{og})" {st}/>')
    g += (f'<rect x="-40" y="-226" width="80" height="58" rx="14" fill="{_shade(P["overalls"], 0.18)}" stroke="{line}" stroke-width="5"/>'
          f'<path d="{" ".join(("M" if i == 0 else "L") + f"{20 * math.cos(math.radians(-90 + i * 36)) * (1 if i % 2 == 0 else 0.45):.1f} {-197 + 20 * math.sin(math.radians(-90 + i * 36)) * (1 if i % 2 == 0 else 0.45):.1f}" for i in range(10))} Z" '
          f'fill="{P["star"]}" stroke="{line}" stroke-width="3.5" stroke-linejoin="round"/>'
          f'<path d="M-60 -240 L-74 -268 M60 -240 L74 -268" stroke="{P["overalls"]}" stroke-width="18" stroke-linecap="round"/>'
          f'<circle cx="-56" cy="-232" r="8" fill="{P["star"]}" stroke="{line}" stroke-width="3"/><circle cx="56" cy="-232" r="8" fill="{P["star"]}" stroke="{line}" stroke-width="3"/>'
          f'<path d="M-70 -170 C -70 -130, -60 -110, -40 -104" stroke="#ffffff" stroke-width="7" fill="none" opacity="0.3" stroke-linecap="round"/>')
    if backpack:
        g += f'<path d="M-70 -262 L-66 -150 M70 -262 L66 -150" stroke="#ff8a1e" stroke-width="16" stroke-linecap="round"/>'
    front_arms = pose in ("clap", "sing", "point", "wave", "jump", "walk", "sit")
    if not front_arms:
        g = arm_g + g
    # head
    hdx, hdy = 0, -372
    head = (f'<circle cx="{hdx - 122}" cy="{hdy + 8}" r="28" fill="url(#{hg})" {st}/><circle cx="{hdx + 122}" cy="{hdy + 8}" r="28" fill="url(#{hg})" {st}/>'
            f'<circle cx="{hdx - 122}" cy="{hdy + 8}" r="12" fill="{skd}" opacity="0.5"/><circle cx="{hdx + 122}" cy="{hdy + 8}" r="12" fill="{skd}" opacity="0.5"/>'
            f'<ellipse cx="{hdx}" cy="{hdy}" rx="128" ry="122" fill="url(#{hg})" {st}/>')
    # hair: covers the whole crown (clipped to the head) with a soft swoopy fringe, plus the signature curl
    hc = P["hair"]
    cid = _id("lh")
    fringe = [(128, -34), (96, -58), (60, -50), (26, -76), (-8, -58), (-44, -72), (-84, -54), (-128, -34)]
    hd_ = f"M{hdx - 150} {hdy - 150} H{hdx + 150} V{hdy + fringe[0][1]} "
    for (ax, ay), (bx, by) in zip(fringe, fringe[1:]):
        hd_ += f"Q {hdx + (ax + bx) / 2:.0f} {hdy + min(ay, by) + 22:.0f} {hdx + bx} {hdy + by} "
    hd_ += f"L{hdx - 150} {hdy + fringe[-1][1]} Z"
    head += (f'<clipPath id="{cid}"><ellipse cx="{hdx}" cy="{hdy}" rx="128" ry="122"/></clipPath>'
             f'<g clip-path="url(#{cid})"><path d="{hd_}" fill="{hc}" stroke="{line}" stroke-width="7" stroke-linejoin="round"/>'
             f'<path d="M{hdx - 70} {hdy - 96} C {hdx - 30} {hdy - 112}, {hdx + 30} {hdy - 112}, {hdx + 70} {hdy - 96}" stroke="#ffffff" stroke-width="9" fill="none" opacity="0.25" stroke-linecap="round"/></g>'
             f'<ellipse cx="{hdx}" cy="{hdy}" rx="128" ry="122" fill="none" {st}/>')
    head += (f'<path d="M{hdx + 4} {hdy - 116} C {hdx - 30} {hdy - 170}, {hdx + 40} {hdy - 196}, {hdx + 46} {hdy - 150} C {hdx + 50} {hdy - 120}, {hdx + 14} {hdy - 124}, {hdx + 20} {hdy - 146}" '
             f'stroke="{line}" stroke-width="22" fill="none" stroke-linecap="round"/>'
             f'<path d="M{hdx + 4} {hdy - 116} C {hdx - 30} {hdy - 170}, {hdx + 40} {hdy - 196}, {hdx + 46} {hdy - 150} C {hdx + 50} {hdy - 120}, {hdx + 14} {hdy - 124}, {hdx + 20} {hdy - 146}" '
             f'stroke="{hc}" stroke-width="12" fill="none" stroke-linecap="round"/>')
    mood = face if face not in ("sing", "laugh") else ("happy" if face == "sing" else "joy")
    head += cute_face(hdx, hdy + 6, 1.15, mood, line=line, iris=P["iris"], look=look, eye_gap=46, eye_r=27, mouth_y=44,
                      mouth=face not in ("sing", "laugh"), blush="#ff8fa8")
    if face == "sing":
        head += (f'<ellipse cx="{hdx}" cy="{hdy + 66}" rx="20" ry="24" fill="#c2335e" stroke="{line}" stroke-width="6"/>'
                 f'<ellipse cx="{hdx}" cy="{hdy + 76}" rx="11" ry="9" fill="#ff8fab"/>')
    elif face == "laugh":
        head += (f'<path d="M{hdx - 34} {hdy + 52} Q {hdx} {hdy + 112} {hdx + 34} {hdy + 52} Z" fill="#c2335e" stroke="{line}" stroke-width="6" stroke-linejoin="round"/>'
                 f'<path d="M{hdx - 16} {hdy + 80} Q {hdx} {hdy + 96} {hdx + 16} {hdy + 80}" fill="#ff8fab"/>')
    # hats
    if hat == "straw":
        head += (f'<ellipse cx="{hdx}" cy="{hdy - 92}" rx="190" ry="40" fill="#f2c45a" {st}/>'
                 f'<path d="M{hdx - 100} {hdy - 96} C {hdx - 96} {hdy - 190}, {hdx + 96} {hdy - 190}, {hdx + 100} {hdy - 96} Z" fill="#f6d06e" {st}/>'
                 f'<path d="M{hdx - 98} {hdy - 112} C {hdx - 40} {hdy - 96}, {hdx + 40} {hdy - 96}, {hdx + 98} {hdy - 112} L{hdx + 100} {hdy - 96} C {hdx + 40} {hdy - 82}, {hdx - 40} {hdy - 82}, {hdx - 100} {hdy - 96} Z" fill="#ff5a6e" stroke="{line}" stroke-width="5"/>'
                 + "".join(f'<path d="M{hdx - 150 + k * 50} {hdy - 100} l 18 10" stroke="#c8963a" stroke-width="4" opacity="0.7"/>' for k in range(7)))
    elif hat == "sun":
        head += (f'<path d="M{hdx - 130} {hdy - 96} C {hdx - 120} {hdy - 200}, {hdx + 120} {hdy - 200}, {hdx + 130} {hdy - 96} Z" fill="#38c8ff" {st}/>'
                 f'<path d="M{hdx + 60} {hdy - 104} C {hdx + 130} {hdy - 112}, {hdx + 200} {hdy - 96}, {hdx + 210} {hdy - 76} C {hdx + 150} {hdy - 70}, {hdx + 90} {hdy - 80}, {hdx + 50} {hdy - 88} Z" fill="#2aa8e0" {st}/>'
                 f'<circle cx="{hdx}" cy="{hdy - 196}" r="14" fill="#ffd23f" {st}/>')
    elif hat == "beanie":
        head += (f'<path d="M{hdx - 124} {hdy - 60} C {hdx - 120} {hdy - 200}, {hdx + 120} {hdy - 200}, {hdx + 124} {hdy - 60} Z" fill="#4dc96a" {st}/>'
                 f'<rect x="{hdx - 132}" y="{hdy - 80}" width="264" height="44" rx="20" fill="#ffffff" {st}/>'
                 f'<circle cx="{hdx}" cy="{hdy - 204}" r="30" fill="#ffffff" {st}/>')
    g += head
    if front_arms:
        g += arm_g
    out += f'<g transform="translate(0 {lift})">{g}</g>'
    sx = -s if flip else s
    return f'<g transform="translate({x} {y}) scale({sx} {s})">{out}</g>'


# ================================================================ BABY LEO'S WORLD: THE FARM (Dec 2026)
# cow_pro(), pig_pro(), sheep_pro(), duckling_pro() (yellow duckling or white "mama" duck), barn_pro(), fence_pro(),
# haybale_pro(), farm_pro() (a sunny farm: hills, fields, a red barn, a fence). All cute, front/three-quarter view,
# big glossy eyes, soft gradients, outlines in each animal's own dark hue. Each animal takes face="sing" (an open
# round mouth for its sound: moo, oink, baa, quack) and palette "silhouette".

def _soft(P, cx=0.4, cy=0.3, r=0.85):
    return radial([(0, P["light"], 1), (0.6, P["base"], 1), (1, P["dark"], 1)], cx=cx, cy=cy, r=r)


def _sing_mouth(x, y, w, line, fill="#c2335e"):
    return (f'<ellipse cx="{x}" cy="{y}" rx="{w * 0.55:.1f}" ry="{w * 0.7:.1f}" fill="{fill}" stroke="{line}" stroke-width="{max(4, w * 0.2):.1f}"/>'
            f'<ellipse cx="{x}" cy="{y + w * 0.3:.1f}" rx="{w * 0.3:.1f}" ry="{w * 0.22:.1f}" fill="#ff8fab"/>')


COW = dict(light="#ffffff", base="#f6f4f0", dark="#d8d2c8", line="#3a2e2a", patch="#3a3032", snout="#ffb3c1", snout_d="#e88a9e",
           horn="#f2e2b8", hoof="#5a4a44", iris="#4a3a2a")


def cow_pro(x, y, s=1.0, face="happy", flip=False, look=(0, 0), shadow=True, palette="cow", bell=True):
    """An original cute dairy cow, standing, body to the left and head turned to the viewer on the right.
    (x, y) = the ground under its middle; ~520 px tall and ~620 px long at s=1. face="sing" opens a round "moo" mouth."""
    sil = palette == "silhouette"
    P = _sil(COW) if sil else COW
    line = P["line"]
    st = f'stroke="{line}" stroke-width="8" stroke-linejoin="round"'
    gid, gdef = _soft(P)
    body = P["base"] if sil else f"url(#{gid})"
    g = "" if sil else gdef
    if shadow:
        g += ground_shadow(0, 6, 560, 40, 0.28, "#2a1a10")
    # far legs, tail
    for lx in (-170, 90):
        g += f'<rect x="{lx}" y="-170" width="58" height="168" rx="24" fill="{_shade(P["base"], -0.12) if not sil else body}" {st}/>'
        g += f'<rect x="{lx}" y="-34" width="58" height="34" rx="12" fill="{P["hoof"]}" {st}/>'
    g += f'<path d="M-250 -300 C -300 -260, -300 -180, -282 -130" stroke="{line}" stroke-width="16" fill="none" stroke-linecap="round"/>'
    g += f'<path d="M-250 -300 C -300 -260, -300 -180, -282 -130" stroke="{P["base"]}" stroke-width="8" fill="none" stroke-linecap="round"/>'
    g += f'<path d="{smooth_d([(-282, -140), (-300, -110), (-276, -96), (-262, -120)])}" fill="{P["patch"] if not sil else body}" {st}/>'
    torso = [(-260, -260), (-230, -350), (-80, -380), (100, -370), (210, -320), (220, -220), (150, -150), (-60, -140), (-220, -160)]
    g += f'<path d="{smooth_d(torso)}" fill="{body}" {st}/>'
    if not sil:
        cid = _id("cw")
        spots = (f'<path d="{smooth_d([(-200, -330), (-120, -360), (-60, -320), (-100, -250), (-180, -250)])}" fill="{P["patch"]}"/>'
                 f'<path d="{smooth_d([(20, -300), (90, -320), (120, -260), (60, -210), (0, -240)])}" fill="{P["patch"]}"/>'
                 f'<path d="{smooth_d([(-250, -220), (-200, -210), (-210, -160), (-260, -170)])}" fill="{P["patch"]}"/>'
                 f'<ellipse cx="-20" cy="-158" rx="70" ry="26" fill="{P["snout"]}"/>')
        g += f'<clipPath id="{cid}"><path d="{smooth_d(torso)}"/></clipPath><g clip-path="url(#{cid})">{spots}</g>'
        g += f'<path d="{smooth_d(torso)}" fill="none" {st}/>'
        g += '<path d="M-180 -350 C -100 -376, 20 -376, 110 -352" stroke="#ffffff" stroke-width="12" fill="none" opacity="0.6" stroke-linecap="round"/>'
    # near legs
    for lx in (-130, 130):
        g += f'<rect x="{lx}" y="-180" width="62" height="178" rx="26" fill="{body}" {st}/>'
        g += f'<rect x="{lx}" y="-36" width="62" height="36" rx="12" fill="{P["hoof"]}" {st}/>'
    # head (turned to us)
    hx, hy = 250, -400
    g += f'<path d="M{hx - 120} {hy - 60} C {hx - 150} {hy - 100}, {hx - 200} {hy - 90}, {hx - 196} {hy - 60} C {hx - 190} {hy - 40}, {hx - 150} {hy - 36}, {hx - 116} {hy - 40} Z" fill="{body}" {st}/>'
    g += f'<path d="M{hx + 120} {hy - 60} C {hx + 150} {hy - 100}, {hx + 200} {hy - 90}, {hx + 196} {hy - 60} C {hx + 190} {hy - 40}, {hx + 150} {hy - 36}, {hx + 116} {hy - 40} Z" fill="{body}" {st}/>'
    if not sil:
        g += f'<path d="M{hx - 150} {hy - 62} q 20 -20 40 -4" stroke="{P["snout"]}" stroke-width="12" fill="none" stroke-linecap="round"/>'
        g += f'<path d="M{hx + 150} {hy - 62} q -20 -20 -40 -4" stroke="{P["snout"]}" stroke-width="12" fill="none" stroke-linecap="round"/>'
    for sd in (-1, 1):
        g += f'<path d="M{hx + sd * 50} {hy - 108} C {hx + sd * 60} {hy - 150}, {hx + sd * 84} {hy - 160}, {hx + sd * 96} {hy - 150} C {hx + sd * 86} {hy - 134}, {hx + sd * 78} {hy - 116}, {hx + sd * 80} {hy - 98} Z" fill="{P["horn"]}" {st}/>'
    g += f'<path d="{smooth_d([(hx - 120, hy - 40), (hx - 100, hy - 110), (hx, hy - 130), (hx + 100, hy - 110), (hx + 120, hy - 40), (hx + 110, hy + 40), (hx, hy + 70), (hx - 110, hy + 40)])}" fill="{body}" {st}/>'
    if not sil:
        g += f'<path d="{smooth_d([(hx - 30, hy - 128), (hx + 40, hy - 124), (hx + 50, hy - 80), (hx + 10, hy - 60), (hx - 26, hy - 84)])}" fill="{P["patch"]}"/>'
        g += cute_face(hx, hy - 30, 0.95, face if face != "sing" else "happy", line=line, iris=P["iris"], look=look, eye_gap=50, eye_r=26, mouth=False, blush="#ff9fb8")
    sg, sdef = linear([(0, P["snout"], 1), (1, P["snout_d"], 1)])
    g += sdef + f'<ellipse cx="{hx}" cy="{hy + 52}" rx="104" ry="58" fill="{P["snout"] if sil else f"url(#{sg})"}" {st}/>'
    if not sil:
        g += f'<ellipse cx="{hx - 36}" cy="{hy + 44}" rx="13" ry="17" fill="{P["snout_d"]}" stroke="{line}" stroke-width="5"/><ellipse cx="{hx + 36}" cy="{hy + 44}" rx="13" ry="17" fill="{P["snout_d"]}" stroke="{line}" stroke-width="5"/>'
        if face == "sing":
            g += _sing_mouth(hx, hy + 84, 30, line)
        else:
            g += f'<path d="M{hx - 30} {hy + 82} Q {hx} {hy + 100} {hx + 30} {hy + 82}" stroke="{line}" stroke-width="6" fill="none" stroke-linecap="round"/>'
        g += f'<ellipse cx="{hx - 50}" cy="{hy + 22}" rx="26" ry="10" fill="#ffffff" opacity="0.5"/>'
        if bell:
            g += (f'<path d="M{hx - 90} {hy + 96} Q {hx} {hy + 130} {hx + 90} {hy + 96}" stroke="#d9534f" stroke-width="14" fill="none" stroke-linecap="round"/>'
                  f'<path d="M{hx - 26} {hy + 120} Q {hx - 30} {hy + 170} {hx} {hy + 172} Q {hx + 30} {hy + 170} {hx + 26} {hy + 120} Z" fill="#ffd23f" {st}/>'
                  f'<circle cx="{hx}" cy="{hy + 168}" r="8" fill="#a36a00"/>')
    return _g(x, y, s, flip, g)


PIG = dict(light="#ffe0e8", base="#ffb3c6", dark="#e8849e", line="#7a2e48", snout="#ff9ab4", snout_d="#e8708e", iris="#4a2a3a", hoof="#c8607a")


def pig_pro(x, y, s=1.0, face="happy", flip=False, look=(0, 0), shadow=True, palette="pig", mud=False):
    """An original cute round pink pig, body to the left, head to the viewer on the right, curly tail.
    (x, y) = the ground under its middle; ~380 px tall at s=1. face="sing" opens an "oink" mouth; mud=True adds mud spots."""
    sil = palette == "silhouette"
    P = _sil(PIG) if sil else PIG
    line = P["line"]
    st = f'stroke="{line}" stroke-width="8" stroke-linejoin="round"'
    gid, gdef = _soft(P)
    body = P["base"] if sil else f"url(#{gid})"
    g = "" if sil else gdef
    if shadow:
        g += ground_shadow(0, 6, 440, 36, 0.28, "#2a1a10")
    for lx in (-140, 60):
        g += f'<rect x="{lx}" y="-110" width="52" height="108" rx="22" fill="{_shade(P["base"], -0.12) if not sil else body}" {st}/>'
    g += f'<path d="M-200 -200 c -40 -10, -60 30, -30 40 c 30 10, 20 -40, -10 -24" stroke="{line}" stroke-width="16" fill="none" stroke-linecap="round"/>'
    g += f'<path d="M-200 -200 c -40 -10, -60 30, -30 40 c 30 10, 20 -40, -10 -24" stroke="{P["base"]}" stroke-width="8" fill="none" stroke-linecap="round"/>'
    torso = [(-210, -190), (-170, -290), (-20, -320), (140, -290), (190, -200), (150, -100), (-40, -90), (-190, -110)]
    g += f'<path d="{smooth_d(torso)}" fill="{body}" {st}/>'
    if not sil:
        g += '<path d="M-150 -280 C -80 -306, 20 -308, 100 -286" stroke="#ffffff" stroke-width="12" fill="none" opacity="0.55" stroke-linecap="round"/>'
        if mud:
            g += "".join(f'<ellipse cx="{mx}" cy="{my}" rx="{r}" ry="{r * 0.7:.0f}" fill="#8a5a34" opacity="0.85"/>' for mx, my, r in ((-120, -150, 26), (-30, -130, 18), (60, -220, 22)))
    for lx in (-100, 110):
        g += f'<rect x="{lx}" y="-120" width="56" height="118" rx="24" fill="{body}" {st}/>'
        g += f'<path d="M{lx} -20 H{lx + 56}" stroke="{P["hoof"]}" stroke-width="16"/><path d="M{lx + 28} -24 V0" stroke="{line}" stroke-width="5"/>'
    hx, hy = 200, -280
    for sd in (-1, 1):
        g += f'<path d="M{hx + sd * 50} {hy - 80} L{hx + sd * 110} {hy - 140} L{hx + sd * 104} {hy - 60} Z" fill="{body}" {st}/>'
        if not sil:
            g += f'<path d="M{hx + sd * 62} {hy - 82} L{hx + sd * 100} {hy - 122} L{hx + sd * 96} {hy - 74} Z" fill="{P["dark"]}" opacity="0.6"/>'
    g += f'<circle cx="{hx}" cy="{hy}" r="112" fill="{body}" {st}/>'
    if not sil:
        g += cute_face(hx, hy - 24, 0.9, face if face != "sing" else "happy", line=line, iris=P["iris"], look=look, eye_gap=46, eye_r=24, mouth=False, blush="#ff6f96")
    sg, sdef = linear([(0, P["snout"], 1), (1, P["snout_d"], 1)])
    g += sdef + f'<ellipse cx="{hx}" cy="{hy + 38}" rx="58" ry="40" fill="{P["snout"] if sil else f"url(#{sg})"}" {st}/>'
    if not sil:
        g += f'<ellipse cx="{hx - 18}" cy="{hy + 38}" rx="10" ry="14" fill="{line}"/><ellipse cx="{hx + 18}" cy="{hy + 38}" rx="10" ry="14" fill="{line}"/>'
        g += f'<ellipse cx="{hx - 20}" cy="{hy + 22}" rx="18" ry="7" fill="#ffffff" opacity="0.55"/>'
        if face == "sing":
            g += _sing_mouth(hx, hy + 92, 22, line)
        else:
            g += f'<path d="M{hx - 26} {hy + 86} Q {hx} {hy + 102} {hx + 26} {hy + 86}" stroke="{line}" stroke-width="6" fill="none" stroke-linecap="round"/>'
    return _g(x, y, s, flip, g)


SHEEP = dict(light="#ffffff", base="#f4f2ee", dark="#d6d0c6", line="#4a4250", face="#5a4a5a", face_l="#8a7a8a", iris="#3a2a3a")


def sheep_pro(x, y, s=1.0, face="happy", flip=False, look=(0, 0), shadow=True, palette="sheep"):
    """An original cute fluffy sheep: a cloud of wool, a dark face and legs, facing the viewer a little to the right.
    (x, y) = the ground under its middle; ~420 px tall at s=1. face="sing" opens a "baa" mouth."""
    sil = palette == "silhouette"
    P = _sil(SHEEP) if sil else SHEEP
    line = P["line"]
    st = f'stroke="{line}" stroke-width="8" stroke-linejoin="round"'
    gid, gdef = _soft(P)
    wool = P["base"] if sil else f"url(#{gid})"
    g = "" if sil else gdef
    if shadow:
        g += ground_shadow(0, 6, 420, 34, 0.28, "#2a1a10")
    for lx in (-120, -40, 50, 120):
        g += f'<rect x="{lx - 18}" y="-130" width="36" height="128" rx="16" fill="{P["face"]}" {st}/>'
    cloud = [(-200, -200), (-170, -300), (-80, -350), (40, -350), (150, -310), (200, -210), (150, -120), (20, -100), (-120, -110)]
    g += f'<path d="{fluffy(cloud, 0.32)}" fill="{wool}" {st}/>'
    if not sil:
        rr = random.Random(5)
        for k in range(14):
            cx_, cy_ = rr.uniform(-150, 140), rr.uniform(-320, -140)
            g += f'<path d="M{cx_:.0f} {cy_:.0f} q 14 -14 28 0" stroke="{P["dark"]}" stroke-width="5" fill="none" opacity="0.7" stroke-linecap="round"/>'
        g += '<path d="M-130 -300 C -60 -340, 40 -340, 110 -306" stroke="#ffffff" stroke-width="14" fill="none" opacity="0.8" stroke-linecap="round"/>'
    hx, hy = 150, -260
    fg, fdef = linear([(0, P["face_l"], 1), (1, P["face"], 1)])
    for sd in (-1, 1):
        g += f'<ellipse cx="{hx + sd * 92}" cy="{hy - 10}" rx="44" ry="20" fill="{P["face"]}" {st} transform="rotate({sd * 24} {hx + sd * 92} {hy - 10})"/>'
    g += fdef + f'<path d="{smooth_d([(hx - 70, hy - 50), (hx, hy - 90), (hx + 70, hy - 50), (hx + 60, hy + 50), (hx, hy + 84), (hx - 60, hy + 50)])}" fill="{P["face"] if sil else f"url(#{fdef and fg})"}" {st}/>'
    g += f'<path d="{fluffy([(hx - 70, hy - 60), (hx - 40, hy - 110), (hx + 40, hy - 110), (hx + 70, hy - 60), (hx, hy - 50)], 0.4)}" fill="{wool}" {st}/>'
    if not sil:
        g += cute_face(hx, hy - 4, 0.75, face if face != "sing" else "happy", line="#1b1424", iris="#c88a3a", look=look, eye_gap=34, eye_r=22, mouth=False, blush="#ff8fb0")
        if face == "sing":
            g += _sing_mouth(hx, hy + 52, 20, "#1b1424")
        else:
            g += f'<path d="M{hx - 20} {hy + 46} Q {hx} {hy + 60} {hx + 20} {hy + 46}" stroke="#1b1424" stroke-width="5" fill="none" stroke-linecap="round"/>'
        g += f'<ellipse cx="{hx}" cy="{hy + 30}" rx="10" ry="6" fill="#1b1424"/>'
    return _g(x, y, s, flip, g)


DUCK = {"duckling": dict(light="#fff6a8", base="#ffd93a", dark="#f2b10e", line="#8a5a00", bill="#ff9a2e", bill_d="#e8740e", iris="#3a2a1a"),
        "mama": dict(light="#ffffff", base="#f6f6f8", dark="#d6d8e2", line="#4a4a66", bill="#ff9a2e", bill_d="#e8740e", iris="#3a2a1a")}


def duckling_pro(x, y, s=1.0, palette="duckling", face="happy", flip=False, look=(0, 0), shadow=True, splash=False):
    """An original cute duck facing right: palette duckling (a fluffy yellow baby, ~200 px tall at s=1) or mama (a white
    duck, draw it at about 1.6x the duckling's size), or silhouette. face="sing" opens the bill ("quack!").
    splash=True: it floats in a little ring of water instead of standing (no feet)."""
    sil = palette == "silhouette"
    P = _sil(DUCK["duckling"]) if sil else DUCK[palette]
    line = P["line"]
    st = f'stroke="{line}" stroke-width="7" stroke-linejoin="round"'
    gid, gdef = _soft(P)
    body = P["base"] if sil else f"url(#{gid})"
    g = "" if sil else gdef
    if shadow and not splash:
        g += ground_shadow(0, 4, 180, 22, 0.28, "#2a1a10")
    if not splash:
        for lx in (-20, 20):
            g += f'<path d="M{lx} -40 V-8 M{lx - 18} -2 L{lx} -10 L{lx + 22} -2 Z" stroke="{P["bill"]}" stroke-width="10" fill="{P["bill"]}" stroke-linejoin="round" stroke-linecap="round"/>'
    g += f'<path d="{fluffy([(-90, -80), (-60, -130), (20, -140), (80, -110), (90, -60), (40, -30), (-50, -30), (-110, -60), (-120, -100)], 0.18)}" fill="{body}" {st}/>'
    if not sil:
        g += f'<path d="M-40 -110 C -10 -90, 20 -96, 40 -80" stroke="{P["dark"]}" stroke-width="6" fill="none" stroke-linecap="round"/>'
        g += '<path d="M-60 -122 C -30 -134, 0 -136, 30 -130" stroke="#ffffff" stroke-width="8" fill="none" opacity="0.6" stroke-linecap="round"/>'
    g += f'<circle cx="50" cy="-170" r="62" fill="{body}" {st}/>'
    if palette == "duckling" and not sil:
        g += f'<path d="M40 -230 q -6 -26 10 -30 q 4 16 -2 28 q 12 -18 22 -14 q -6 16 -20 20" fill="{P["base"]}" stroke="{line}" stroke-width="5"/>'
    bg_, bdef = linear([(0, P["bill"], 1), (1, P["bill_d"], 1)])
    bill = P["bill"] if sil else f"url(#{bg_})"
    if face == "sing" and not sil:
        g += bdef + (f'<path d="M96 -168 C 130 -186, 160 -180, 168 -170 C 150 -160, 120 -158, 100 -156 Z" fill="{bill}" {st}/>'
                     f'<path d="M98 -148 C 124 -136, 150 -128, 160 -136 C 146 -150, 120 -152, 100 -152 Z" fill="{bill}" {st}/>'
                     f'<path d="M100 -156 L160 -150 L100 -150 Z" fill="#c2335e"/>')
    else:
        g += bdef + f'<path d="M96 -170 C 130 -184, 168 -176, 170 -160 C 168 -146, 130 -140, 98 -150 Z" fill="{bill}" {st}/>'
    if not sil:
        g += cute_face(50, -176, 0.6, face if face != "sing" else "joy", line=line, iris=P["iris"], look=look, eye_gap=30, eye_r=24, mouth=False, blush="#ff9f6f")
    if splash:
        g += (f'<ellipse cx="0" cy="-34" rx="150" ry="30" fill="#7fd4ff" opacity="0.85" stroke="#2a8ad0" stroke-width="5"/>'
              f'<path d="M-120 -36 q 20 -12 40 0 M40 -30 q 20 -12 40 0" stroke="#ffffff" stroke-width="6" fill="none" opacity="0.8" stroke-linecap="round"/>')
    return _g(x, y, s, flip, g)


def barn_pro(x, y, s=1.0, color="#d9433f"):
    """A big friendly red barn with white trim, X doors and a round hay-loft window. (x, y) = ground under its middle;
    ~620 px tall and ~640 px wide at s=1."""
    line = _shade(color, -0.6)
    wg, wdef = linear([(0, _shade(color, 0.15), 1), (1, _shade(color, -0.18), 1)])
    st = f'stroke="{line}" stroke-width="9" stroke-linejoin="round"'
    g = wdef + ground_shadow(0, 8, 700, 40, 0.3, "#2a1a10")
    g += f'<path d="M-300 0 V-360 L-320 -360 L0 -620 L320 -360 L300 -360 V0 Z" fill="url(#{wg})" {st}/>'
    g += "".join(f'<path d="M{-300 + k * 50} -330 V0" stroke="{line}" stroke-width="3" opacity="0.25"/>' for k in range(1, 12))
    g += f'<path d="M-330 -350 L0 -640 L330 -350" stroke="#ffffff" stroke-width="28" fill="none" stroke-linejoin="round"/>'
    g += f'<path d="M-330 -350 L0 -640 L330 -350" stroke="{line}" stroke-width="6" fill="none" stroke-linejoin="round" transform="translate(0 -14)"/>'
    g += f'<circle cx="0" cy="-440" r="64" fill="#3a2010" stroke="#ffffff" stroke-width="18"/>'
    g += f'<path d="M-64 -440 H64 M0 -504 V-376" stroke="#ffffff" stroke-width="10"/>'
    g += f'<rect x="-150" y="-280" width="300" height="280" fill="#7a2a20" stroke="#ffffff" stroke-width="18"/>'
    g += f'<path d="M-150 -280 L0 0 M0 -280 L150 0 M150 -280 L0 0 M0 -280 L-150 0 M0 -280 V0" stroke="#ffffff" stroke-width="14"/>'
    g += f'<path d="M-280 -340 V-10" stroke="#ffffff" stroke-width="16" opacity="0.9"/><path d="M280 -340 V-10" stroke="#ffffff" stroke-width="16" opacity="0.9"/>'
    g += '<path d="M-250 -380 L-40 -560" stroke="#ffffff" stroke-width="14" opacity="0.25" stroke-linecap="round"/>'
    return f'<g transform="translate({x} {y}) scale({s})">{g}</g>'


def fence_pro(x1, x2, y, h=120, color="#f4e2c4"):
    """A white-wood farm fence from x1 to x2 standing on ground y."""
    line = _shade(color, -0.55)
    out = ""
    for k in range(int((x2 - x1) / 90) + 1):
        px = x1 + k * 90
        out += f'<path d="M{px - 16} {y} V{y - h + 14} L{px} {y - h} L{px + 16} {y - h + 14} V{y} Z" fill="{color}" stroke="{line}" stroke-width="6" stroke-linejoin="round"/>'
    for yy in (y - h * 0.75, y - h * 0.35):
        out = f'<rect x="{x1 - 20}" y="{yy - 10}" width="{x2 - x1 + 40}" height="20" rx="8" fill="{color}" stroke="{line}" stroke-width="6"/>' + out
    return out


def haybale_pro(x, y, s=1.0):
    """A round golden hay bale lying on the ground (~220 px tall at s=1)."""
    g = ground_shadow(0, 6, 300, 30, 0.28, "#2a1a10")
    g += '<rect x="-150" y="-220" width="300" height="220" rx="40" fill="#f2c45a" stroke="#8a5a1a" stroke-width="8"/>'
    g += '<ellipse cx="150" cy="-110" rx="60" ry="110" fill="#f6d27a" stroke="#8a5a1a" stroke-width="8"/>'
    g += "".join(f'<path d="M{-130 + k * 40} -200 q 20 90 0 180" stroke="#c8963a" stroke-width="5" fill="none" opacity="0.7"/>' for k in range(7))
    g += '<path d="M150 -180 a 40 70 0 1 0 1 0 M150 -140 a 20 30 0 1 0 1 0" stroke="#c8963a" stroke-width="5" fill="none"/>'
    return f'<g transform="translate({x} {y}) scale({s})">{g}</g>'


def farm_pro(seed=1, ground=800, barn=True, barn_x=1500, field=True):
    """A sunny farm: bright sky with puffy clouds, rolling green hills, golden fields, a red barn on the right and a
    fence along the meadow. The grass starts at y=ground."""
    rr = random.Random(seed)
    gid, gdef = linear([(0, "#62c6ff", 1), (1, "#d8f4ff", 1)])
    out = gdef + f'<rect width="1920" height="1080" fill="url(#{gid})"/>' + sun_pro(240, 170, 80)
    out += cloud_pro(720, 190, 360, seed, tone="day") + cloud_pro(1260, 140, 300, seed + 1, tone="day")
    bid, bdef = blur_filter(4)
    out += bdef + f'<g filter="url(#{bid})">'
    out += f'<path d="M0 {ground - 200} C 400 {ground - 300}, 800 {ground - 220}, 1100 {ground - 260} C 1400 {ground - 300}, 1700 {ground - 220}, 1920 {ground - 250} V{ground} H0 Z" fill="#9ad66a"/>'
    if field:
        for k in range(6):
            out += f'<path d="M{-100 + k * 360} {ground - 120} C {k * 360 + 80} {ground - 150}, {k * 360 + 200} {ground - 140}, {k * 360 + 300} {ground - 110}" stroke="#e8c45a" stroke-width="26" fill="none" opacity="0.8"/>'
    out += '</g>'
    out += f'<path d="M0 {ground - 120} C 500 {ground - 170}, 1100 {ground - 110}, 1920 {ground - 150} V{ground + 10} H0 Z" fill="#7cc650"/>'
    if barn:
        out += barn_pro(barn_x, ground - 40, 0.62)
    out += fence_pro(-40, 1960, ground + 20, 100)
    gg, ggdef = linear([(0, "#8edb5c", 1), (1, "#4aa83a", 1)])
    out += ggdef + f'<path d="M0 {ground + 10} C 600 {ground - 10}, 1300 {ground + 20}, 1920 {ground} V1080 H0 Z" fill="url(#{gg})"/>'
    for k in range(30):
        px, py = rr.uniform(0, 1920), rr.uniform(ground + 40, 1060)
        out += _tuft(px, py, rr.uniform(18, 34), rr.choice(("#3f9a3a", "#5ab84a")), seed * 31 + k)
    for k in range(22):
        px, py = rr.uniform(0, 1920), rr.uniform(ground + 50, 1060)
        c = rr.choice(("#ffffff", "#ffd23f", "#ff9ac8"))
        out += f'<circle cx="{px:.0f}" cy="{py:.0f}" r="7" fill="{c}"/><circle cx="{px:.0f}" cy="{py:.0f}" r="3" fill="#ff9a3d"/>'
    return out


# ================================================================ BABY LEO'S WORLD: THE ZOO AND THE BEACH (Dec 2026)
# giraffe_pro(), lion_pro() (a fluffy, smiling cub-like lion, never scary), monkey_pro() (waving or hanging), zoo_pro()
# (a zoo path with a gate arch, trees and enclosure fences), crab_pro(), seagull_pro(), sea_turtle_pro(),
# sandcastle_pro(), beach_ball_pro(), beach_umbrella_pro(), bucket_pro(), beach_pro() (sea, waves, sand). Animals take
# face="sing" (open mouth) and palette "silhouette".

GIRAFFE = dict(light="#ffe7a0", base="#f6c450", dark="#d89a2a", line="#6a3e10", spot="#b8642a", horn="#8a5a2a", muzzle="#ffe6c0",
               iris="#4a2a10", hoof="#6a3e10")


def giraffe_pro(x, y, s=1.0, face="happy", flip=False, look=(0, 0), shadow=True, palette="giraffe"):
    """An original cute giraffe facing the viewer a little to the right: long spotted neck, little horns, big eyes.
    (x, y) = ground under its middle; ~900 px tall at s=1. face="sing" opens its mouth."""
    sil = palette == "silhouette"
    P = _sil(GIRAFFE) if sil else GIRAFFE
    line = P["line"]
    st = f'stroke="{line}" stroke-width="8" stroke-linejoin="round"'
    gid, gdef = _soft(P)
    body = P["base"] if sil else f"url(#{gid})"
    g = "" if sil else gdef
    if shadow:
        g += ground_shadow(0, 6, 380, 34, 0.28, "#2a1a10")
    for lx in (-110, 60):
        g += f'<rect x="{lx}" y="-300" width="44" height="298" rx="20" fill="{_shade(P["base"], -0.12) if not sil else body}" {st}/>'
    torso = [(-160, -330), (-120, -420), (40, -440), (150, -400), (170, -320), (120, -270), (-120, -270)]
    g += f'<path d="{smooth_d(torso)}" fill="{body}" {st}/>'
    neck = ribbon(bez_pts((90, -400), (120, -540), (140, -660), (150, -760), 12), [130 - k * 4 for k in range(13)])
    g += f'<path d="{smooth_d(neck[::1])}" fill="{body}" {st}/>'
    if not sil:
        cid = _id("gf")
        rr = random.Random(3)
        spots = ""
        for k in range(26):
            sx_, sy_ = rr.uniform(-150, 180), rr.uniform(-780, -280)
            r = rr.uniform(16, 30)
            spots += f'<path d="{smooth_d(_hex_pts(r, rr.uniform(0, 1), sx_, sy_))}" fill="{P["spot"]}" opacity="0.9"/>'
        g += f'<clipPath id="{cid}"><path d="{smooth_d(torso)}"/><path d="{smooth_d(neck)}"/></clipPath><g clip-path="url(#{cid})">{spots}</g>'
        g += f'<path d="{smooth_d(torso)}" fill="none" {st}/><path d="{smooth_d(neck)}" fill="none" {st}/>'
        g += "".join(f'<path d="M{60 + k * 4} {-430 - k * 60} l -26 -10" stroke="{P["horn"]}" stroke-width="16" stroke-linecap="round"/>' for k in range(5))
    for lx in (-70, 100):
        g += f'<rect x="{lx}" y="-300" width="46" height="300" rx="20" fill="{body}" {st}/>'
        g += f'<rect x="{lx}" y="-30" width="46" height="30" rx="10" fill="{P["hoof"]}" {st}/>'
    g += f'<path d="M-160 -360 C -200 -320, -200 -260, -190 -220" stroke="{line}" stroke-width="10" fill="none" stroke-linecap="round"/>'
    hx, hy = 160, -820
    for sd in (-1, 1):
        g += f'<path d="M{hx + sd * 30} {hy - 70} L{hx + sd * 36} {hy - 120}" stroke="{line}" stroke-width="22" stroke-linecap="round"/><circle cx="{hx + sd * 36}" cy="{hy - 124}" r="16" fill="{P["horn"]}" {st}/>'
        g += f'<ellipse cx="{hx + sd * 96}" cy="{hy - 40}" rx="40" ry="18" fill="{body}" {st} transform="rotate({sd * 22} {hx + sd * 96} {hy - 40})"/>'
    g += f'<path d="{smooth_d([(hx - 70, hy - 40), (hx, hy - 90), (hx + 70, hy - 40), (hx + 80, hy + 40), (hx, hy + 90), (hx - 80, hy + 40)])}" fill="{body}" {st}/>'
    g += f'<ellipse cx="{hx}" cy="{hy + 50}" rx="66" ry="44" fill="{P["muzzle"]}" {st}/>'
    if not sil:
        g += cute_face(hx, hy - 20, 0.8, face if face != "sing" else "happy", line=line, iris=P["iris"], look=look, eye_gap=40, eye_r=24, mouth=False, blush="#ff9f8f")
        g += f'<ellipse cx="{hx - 22}" cy="{hy + 38}" rx="7" ry="9" fill="{line}"/><ellipse cx="{hx + 22}" cy="{hy + 38}" rx="7" ry="9" fill="{line}"/>'
        g += _sing_mouth(hx, hy + 70, 18, line) if face == "sing" else f'<path d="M{hx - 24} {hy + 66} Q {hx} {hy + 80} {hx + 24} {hy + 66}" stroke="{line}" stroke-width="5" fill="none" stroke-linecap="round"/>'
    return _g(x, y, s, flip, g)


LION = dict(light="#ffe6a0", base="#f6c45a", dark="#d8962e", line="#6a3a10", mane="#e8843a", mane_d="#c4602a", muzzle="#fff2d6",
            nose="#8a3a2a", iris="#6a3a10")


def lion_pro(x, y, s=1.0, face="happy", flip=False, look=(0, 0), shadow=True, palette="lion", mane=True):
    """An original friendly lion sitting and facing the viewer: a big round fluffy orange mane, soft muzzle, tail tuft.
    mane=False draws a lioness or a cub (no mane, rounder ears). Cute, never scary (mouth closed or a round
    singing "roar"). (x, y) = ground under it; ~560 px tall at s=1."""
    sil = palette == "silhouette"
    mane_on = mane
    P = _sil(LION) if sil else LION
    line = P["line"]
    st = f'stroke="{line}" stroke-width="8" stroke-linejoin="round"'
    gid, gdef = _soft(P)
    body = P["base"] if sil else f"url(#{gid})"
    mg, mdef = radial([(0, P["mane"], 1), (1, P["mane_d"], 1)], cx=0.5, cy=0.45, r=0.6)
    mane = P["mane"] if sil else f"url(#{mg})"
    g = ("" if sil else gdef + mdef)
    if shadow:
        g += ground_shadow(0, 6, 380, 34, 0.28, "#2a1a10")
    g += f'<path d="M120 -60 C 220 -60, 240 -160, 200 -220" stroke="{line}" stroke-width="18" fill="none" stroke-linecap="round"/>'
    g += f'<path d="M120 -60 C 220 -60, 240 -160, 200 -220" stroke="{P["base"]}" stroke-width="9" fill="none" stroke-linecap="round"/>'
    g += f'<path d="{fluffy([(200, -220), (180, -260), (220, -270), (230, -230)], 0.4)}" fill="{mane}" {st}/>'
    g += f'<path d="{smooth_d([(-140, -10), (-150, -160), (-80, -280), (80, -280), (150, -160), (140, -10)])}" fill="{body}" {st}/>'
    if not sil:
        g += f'<path d="{smooth_d([(-60, -20), (-70, -150), (0, -200), (70, -150), (60, -20)])}" fill="{P["muzzle"]}" opacity="0.7"/>'
    for lx in (-60, 60):
        g += f'<path d="M{lx - 36} 0 V-90 Q {lx} -110 {lx + 36} -90 V0 Z" fill="{body}" {st}/>'
        g += "".join(f'<path d="M{lx + dx} -2 v -16" stroke="{line}" stroke-width="4"/>' for dx in (-12, 12))
    hx, hy = 0, -360
    ring = [(hx + 170 * math.cos(math.radians(a)), hy + 160 * math.sin(math.radians(a))) for a in range(0, 360, 24)]
    ear_x, ear_y, ear_r = (92, 92, 34) if mane_on else (84, 96, 38)
    if mane_on:
        g += f'<path d="{fluffy(ring, 0.42)}" fill="{mane}" {st}/>'
    for sd in (-1, 1):
        g += f'<circle cx="{hx + sd * ear_x}" cy="{hy - ear_y}" r="{ear_r}" fill="{body}" {st}/>'
        if not sil:
            g += f'<circle cx="{hx + sd * ear_x}" cy="{hy - ear_y}" r="{ear_r // 2}" fill="{P["dark"]}" opacity="0.6"/>'
    g += f'<circle cx="{hx}" cy="{hy}" r="118" fill="{body}" {st}/>'
    if not sil:
        g += cute_face(hx, hy - 24, 0.95, face if face != "sing" else "happy", line=line, iris=P["iris"], look=look, eye_gap=46, eye_r=26, mouth=False, blush="#ff9f8f")
        g += f'<ellipse cx="{hx - 30}" cy="{hy + 46}" rx="42" ry="32" fill="{P["muzzle"]}"/><ellipse cx="{hx + 30}" cy="{hy + 46}" rx="42" ry="32" fill="{P["muzzle"]}"/>'
        g += f'<path d="M{hx - 20} {hy + 18} Q {hx} {hy + 8} {hx + 20} {hy + 18} Q {hx} {hy + 40} {hx - 20} {hy + 18} Z" fill="{P["nose"]}" stroke="{line}" stroke-width="4"/>'
        g += "".join(f'<circle cx="{hx + sd * dx}" cy="{hy + dy}" r="4" fill="{line}" opacity="0.6"/>' for sd in (-1, 1) for dx, dy in ((40, 44), (54, 56), (34, 62)))
        g += _sing_mouth(hx, hy + 76, 24, line) if face == "sing" else f'<path d="M{hx} {hy + 36} V{hy + 54} M{hx - 26} {hy + 60} Q {hx - 12} {hy + 72} {hx} {hy + 56} Q {hx + 12} {hy + 72} {hx + 26} {hy + 60}" stroke="{line}" stroke-width="5" fill="none" stroke-linecap="round"/>'
    return _g(x, y, s, flip, g)


MONKEY = dict(light="#c89a6a", base="#9a6a3e", dark="#6a4426", line="#3a2414", face="#f6d6b0", face_d="#e0b48a", iris="#3a2414")


def monkey_pro(x, y, s=1.0, face="happy", pose="wave", flip=False, look=(0, 0), shadow=True, palette="monkey", banana=False):
    """An original cute little monkey facing the viewer: big ears, a heart-shaped face, a curly tail.
    pose: wave (standing, one arm up), hang ((x, y) is the hand holding a branch above; it hangs below). ~420 px tall
    at s=1. face="sing" opens its mouth ("ooh ooh!"); banana=True gives it a banana."""
    sil = palette == "silhouette"
    P = _sil(MONKEY) if sil else MONKEY
    line = P["line"]
    st = f'stroke="{line}" stroke-width="8" stroke-linejoin="round"'
    gid, gdef = _soft(P)
    body = P["base"] if sil else f"url(#{gid})"
    g = "" if sil else gdef
    oy = 380 if pose == "hang" else 0
    if shadow and pose != "hang":
        g += ground_shadow(0, 6, 260, 28, 0.28, "#2a1a10")
    inner = f'<path d="M60 -80 C 160 -80, 170 -200, 110 -220 C 80 -230, 70 -190, 100 -186" stroke="{line}" stroke-width="18" fill="none" stroke-linecap="round"/>'
    inner += f'<path d="M60 -80 C 160 -80, 170 -200, 110 -220 C 80 -230, 70 -190, 100 -186" stroke="{P["base"]}" stroke-width="9" fill="none" stroke-linecap="round"/>'
    for lx in (-40, 40):
        inner += _leo_limb([(lx, -90), (lx * 1.3, -40), (lx * 1.4, -14)], 30, P["base"], line)
    inner += f'<path d="{smooth_d([(-80, -90), (-90, -200), (0, -240), (90, -200), (80, -90), (0, -70)])}" fill="{body}" {st}/>'
    if not sil:
        inner += f'<ellipse cx="0" cy="-150" rx="50" ry="60" fill="{P["face"]}" opacity="0.85"/>'
    arms = {"wave": [[(-70, -200), (-120, -150), (-130, -110)], [(70, -200), (130, -260), (150, -320)]],
            "hang": [[(-70, -200), (-120, -150), (-130, -110)], [(60, -210), (40, -320), (0, -380)]]}[pose if pose in ("wave", "hang") else "wave"]
    for A in arms:
        inner += _leo_limb(A, 30, P["base"], line)
        inner += f'<circle cx="{A[-1][0]}" cy="{A[-1][1]}" r="18" fill="{P["face"]}" {st}/>'
    if banana and not sil:
        bx, by = arms[0][-1]
        inner += f'<path d="M{bx - 10} {by - 10} C {bx - 40} {by - 70}, {bx + 10} {by - 110}, {bx + 30} {by - 110} C {bx + 10} {by - 80}, {bx}, {by - 40} {bx + 14} {by - 8} Z" fill="#ffe14a" stroke="#8a6a00" stroke-width="5"/>'
    hx, hy = 0, -300
    for sd in (-1, 1):
        inner += f'<circle cx="{hx + sd * 96}" cy="{hy + 4}" r="40" fill="{body}" {st}/>'
        inner += f'<circle cx="{hx + sd * 96}" cy="{hy + 4}" r="22" fill="{P["face"]}"/>' if not sil else ""
    inner += f'<circle cx="{hx}" cy="{hy}" r="98" fill="{body}" {st}/>'
    if not sil:
        fg = (f'M{hx} {hy - 40} C {hx - 30} {hy - 80}, {hx - 90} {hy - 60}, {hx - 80} {hy} C {hx - 76} {hy + 60}, {hx - 30} {hy + 84}, {hx} {hy + 84} '
              f'C {hx + 30} {hy + 84}, {hx + 76} {hy + 60}, {hx + 80} {hy} C {hx + 90} {hy - 60}, {hx + 30} {hy - 80}, {hx} {hy - 40} Z')
        inner += f'<path d="{fg}" fill="{P["face"]}" stroke="{line}" stroke-width="5"/>'
        inner += cute_face(hx, hy - 6, 0.85, face if face != "sing" else "happy", line=line, iris=P["iris"], look=look, eye_gap=34, eye_r=24, mouth=False, blush="#ff8f8f")
        inner += f'<ellipse cx="{hx - 10}" cy="{hy + 32}" rx="5" ry="4" fill="{line}"/><ellipse cx="{hx + 10}" cy="{hy + 32}" rx="5" ry="4" fill="{line}"/>'
        inner += _sing_mouth(hx, hy + 60, 18, line) if face == "sing" else f'<path d="M{hx - 26} {hy + 50} Q {hx} {hy + 72} {hx + 26} {hy + 50}" stroke="{line}" stroke-width="5" fill="none" stroke-linecap="round"/>'
    g += f'<g transform="translate(0 {oy})">{inner}</g>'
    return _g(x, y, s, flip, g)


def zoo_pro(seed=1, ground=800, gate=True):
    """A sunny zoo: a green path between trees and rocks, wooden enclosure fences, bushes, and a colourful entrance arch
    (no words) on the left. The path/grass starts at y=ground."""
    rr = random.Random(seed)
    gid, gdef = linear([(0, "#6fd0ff", 1), (1, "#e2f8ff", 1)])
    out = gdef + f'<rect width="1920" height="1080" fill="url(#{gid})"/>' + sun_pro(1660, 160, 80)
    out += cloud_pro(560, 180, 340, seed, tone="day")
    bid, bdef = blur_filter(5)
    out += bdef + f'<g filter="url(#{bid})" opacity="0.9">'
    for k in range(9):
        tx = rr.uniform(0, 1920)
        out += f'<circle cx="{tx:.0f}" cy="{ground - 200:.0f}" r="{rr.uniform(90, 150):.0f}" fill="#5ab86a"/>'
    out += f'<rect y="{ground - 200}" width="1920" height="220" fill="#7ac870"/>'
    out += '</g>'
    for tx, ts in ((150, 1.1), (1780, 1.0), (980, 0.8)):
        out += (f'<rect x="{tx - 24 * ts:.0f}" y="{ground - 330 * ts:.0f}" width="{48 * ts:.0f}" height="{330 * ts:.0f}" fill="#8a5a34" stroke="#4a2c14" stroke-width="7"/>'
                f'<path d="{fluffy([(tx - 180 * ts, ground - 300 * ts), (tx - 120 * ts, ground - 480 * ts), (tx + 40 * ts, ground - 520 * ts), (tx + 180 * ts, ground - 400 * ts), (tx + 160 * ts, ground - 270 * ts), (tx - 40 * ts, ground - 250 * ts)], 0.35)}" fill="#3fae4a" stroke="#1f6a2a" stroke-width="7"/>')
    for k in range(int(1920 / 120) + 1):
        px = k * 120
        out += f'<rect x="{px - 12}" y="{ground - 150}" width="24" height="170" rx="6" fill="#b8865a" stroke="#5a3a1a" stroke-width="5"/>'
    out += f'<rect y="{ground - 130}" width="1920" height="18" fill="#c8966a" stroke="#5a3a1a" stroke-width="5"/><rect y="{ground - 70}" width="1920" height="18" fill="#c8966a" stroke="#5a3a1a" stroke-width="5"/>'
    pg, pdef = linear([(0, "#f2d8a8", 1), (1, "#e2b878", 1)])
    out += f'<rect y="{ground}" width="1920" height="{1080 - ground}" fill="#6ac05a"/>'
    out += pdef + f'<path d="M560 {ground} C 760 {ground + 120}, 700 1000, 520 1080 H1400 C 1220 1000, 1160 {ground + 120}, 1360 {ground} Z" fill="url(#{pg})"/>'
    for k in range(18):
        px, py = rr.uniform(0, 1920), rr.uniform(ground + 30, 1060)
        out += _tuft(px, py, rr.uniform(16, 30), "#3f9a3a", seed * 13 + k)
    if gate:
        out += (f'<rect x="200" y="{ground - 420}" width="50" height="440" fill="#ff8a3d" stroke="#6a2e10" stroke-width="7"/>'
                f'<rect x="500" y="{ground - 420}" width="50" height="440" fill="#ff8a3d" stroke="#6a2e10" stroke-width="7"/>'
                f'<path d="M180 {ground - 400} Q 375 {ground - 560} 570 {ground - 400} L570 {ground - 340} Q 375 {ground - 490} 180 {ground - 340} Z" fill="#ffd23f" stroke="#6a2e10" stroke-width="7"/>'
                + "".join(f'<circle cx="{230 + k * 58}" cy="{ground - 430 - 50 * math.sin(math.pi * k / 5):.0f}" r="12" fill="{c}" stroke="#6a2e10" stroke-width="4"/>'
                          for k, c in enumerate(("#ff5a6e", "#38c8ff", "#4dc96a", "#b98cff", "#ff9a3d", "#ff5a6e"))))
    return out


CRAB = dict(light="#ff9a8a", base="#ff5a4a", dark="#d8322a", line="#7a1a14", iris="#3a1414")


def crab_pro(x, y, s=1.0, face="happy", flip=False, look=(0, 0), shadow=True, palette="crab", wave=0.0):
    """An original cute red crab facing the viewer, eyes on little stalks, claws up. wave 0..1 lifts the right claw.
    (x, y) = sand under it; ~260 px tall, ~420 px wide at s=1. face="sing" opens its mouth."""
    sil = palette == "silhouette"
    P = _sil(CRAB) if sil else CRAB
    line = P["line"]
    st = f'stroke="{line}" stroke-width="8" stroke-linejoin="round"'
    gid, gdef = _soft(P)
    body = P["base"] if sil else f"url(#{gid})"
    g = "" if sil else gdef
    if shadow:
        g += ground_shadow(0, 4, 300, 26, 0.28, "#6a4a1a")
    for sd in (-1, 1):
        for k in range(3):
            g += _leo_limb([(sd * (60 + k * 20), -60), (sd * (120 + k * 26), -50 + k * 8), (sd * (150 + k * 24), -6)], 14, P["base"] if sil else P["dark"], line)
    for sd in (-1, 1):
        lift = wave * 60 if sd == 1 else 0
        g += _leo_limb([(sd * 80, -110), (sd * 150, -170 - lift), (sd * 160, -220 - lift)], 22, P["base"] if sil else P["base"], line)
        cx_, cy_ = sd * 170, -250 - lift
        g += (f'<path d="M{cx_ - 40} {cy_ + 20} C {cx_ - 60} {cy_ - 40}, {cx_ + 30} {cy_ - 70}, {cx_ + 46} {cy_ - 20} L{cx_ + 4} {cy_ - 10} '
              f'L{cx_ + 40} {cy_ + 10} C {cx_ + 30} {cy_ + 50}, {cx_ - 30} {cy_ + 50}, {cx_ - 40} {cy_ + 20} Z" fill="{body}" {st}/>')
    for sd in (-1, 1):
        g += f'<path d="M{sd * 34} -150 V-210" stroke="{line}" stroke-width="16" stroke-linecap="round"/><path d="M{sd * 34} -150 V-210" stroke="{P["base"]}" stroke-width="8" stroke-linecap="round"/>'
    g += f'<path d="{smooth_d([(-120, -80), (-90, -160), (0, -180), (90, -160), (120, -80), (60, -40), (-60, -40)])}" fill="{body}" {st}/>'
    if not sil:
        g += '<path d="M-70 -150 C -30 -166, 30 -166, 70 -150" stroke="#ffffff" stroke-width="10" fill="none" opacity="0.45" stroke-linecap="round"/>'
        g += cute_face(0, -226, 0.75, face if face != "sing" else "happy", line=line, iris=P["iris"], look=look, eye_gap=34, eye_r=24, mouth=False, blush="#ffb0a0")
        g += _sing_mouth(0, -96, 18, line) if face == "sing" else '<path d="M-26 -104 Q 0 -84 26 -104" stroke="#7a1a14" stroke-width="6" fill="none" stroke-linecap="round"/>'
        g += '<ellipse cx="-62" cy="-110" rx="18" ry="10" fill="#ff9aa8" opacity="0.7"/><ellipse cx="62" cy="-110" rx="18" ry="10" fill="#ff9aa8" opacity="0.7"/>'
    return _g(x, y, s, flip, g)


GULL = dict(light="#ffffff", base="#f6f8fc", dark="#d6dcea", line="#3a4466", wing="#a8b4cc", wing_d="#6a7894", beak="#ffb83a", iris="#2a2a3a")


def seagull_pro(x, y, s=1.0, face="happy", pose="stand", flip=False, look=(0, 0), shadow=True, palette="gull"):
    """An original cute seagull facing right: white body, grey wings, yellow beak. pose stand ((x, y) = feet) or fly
    ((x, y) = body centre, wings out). ~300 px tall at s=1. face="sing" opens the beak."""
    sil = palette == "silhouette"
    P = _sil(GULL) if sil else GULL
    line = P["line"]
    st = f'stroke="{line}" stroke-width="7" stroke-linejoin="round"'
    gid, gdef = _soft(P)
    body = P["base"] if sil else f"url(#{gid})"
    g = "" if sil else gdef
    fly = pose == "fly"
    if shadow and not fly:
        g += ground_shadow(0, 4, 180, 22, 0.28, "#6a4a1a")
    oy = 140 if fly else 0
    inner = ""
    if not fly:
        for lx in (-14, 20):
            inner += f'<path d="M{lx} -70 V-8 M{lx - 16} -2 L{lx} -10 L{lx + 20} -2" stroke="{P["beak"]}" stroke-width="8" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
    else:
        for sd in (-1, 1):
            inner += f'<path d="M{sd * 20} -150 C {sd * 90} -260, {sd * 180} -250, {sd * 240} -200 C {sd * 170} -190, {sd * 100} -150, {sd * 40} -120 Z" fill="{P["wing"]}" {st}/>'
            inner += f'<path d="M{sd * 200} -214 C {sd * 220} -210, {sd * 236} -206, {sd * 240} -200" stroke="{P["wing_d"]}" stroke-width="14" stroke-linecap="round"/>' if not sil else ""
    inner += f'<path d="M-60 -110 L-150 -90 L-140 -70 L-50 -80 Z" fill="{P["wing_d"] if not sil else body}" {st}/>'
    inner += f'<path d="{smooth_d([(-80, -100), (-40, -170), (60, -180), (90, -120), (50, -66), (-40, -66)])}" fill="{body}" {st}/>'
    if not fly:
        inner += f'<path d="{smooth_d([(-70, -110), (-20, -150), (40, -130), (10, -90), (-60, -84)])}" fill="{P["wing"]}" {st}/>'
    inner += f'<circle cx="60" cy="-200" r="52" fill="{body}" {st}/>'
    if face == "sing" and not sil:
        inner += (f'<path d="M100 -206 L160 -214 L104 -194 Z" fill="{P["beak"]}" {st}/><path d="M100 -188 L150 -176 L102 -180 Z" fill="{P["beak"]}" {st}/>'
                  f'<path d="M102 -194 L150 -190 L102 -184 Z" fill="#c2335e"/>')
    else:
        inner += f'<path d="M100 -208 L166 -196 L100 -182 Z" fill="{P["beak"]}" {st}/>'
        if not sil:
            inner += '<circle cx="146" cy="-192" r="5" fill="#ff5a4a"/>'
    if not sil:
        inner += cute_face(66, -206, 0.55, face if face != "sing" else "happy", line=line, iris=P["iris"], look=look, eye_gap=30, eye_r=24, mouth=False, blush="#ff9fb8")
    g += f'<g transform="translate(0 {oy})">{inner}</g>'
    return _g(x, y, s, flip, g)


TURTLE = dict(light="#b8f0a0", base="#6ccb5a", dark="#3a9a3a", line="#1f5a24", shell="#8a6a3a", shell_l="#c8a060", shell_d="#5a4020",
              iris="#1f3a1f")


def sea_turtle_pro(x, y, s=1.0, face="happy", flip=False, look=(0, 0), shadow=True, palette="turtle", swim=False):
    """An original cute sea turtle crawling on the sand (or swimming), facing right: patterned shell, flippers, smile.
    (x, y) = sand under its middle (or body centre when swim=True); ~260 px tall, ~460 px long at s=1."""
    sil = palette == "silhouette"
    P = _sil(TURTLE) if sil else TURTLE
    line = P["line"]
    st = f'stroke="{line}" stroke-width="8" stroke-linejoin="round"'
    gid, gdef = _soft(P)
    skin = P["base"] if sil else f"url(#{gid})"
    sg, sdef = radial([(0, P["shell_l"], 1), (0.7, P["shell"], 1), (1, P["shell_d"], 1)], cx=0.45, cy=0.3, r=0.75)
    shell = P["shell"] if sil else f"url(#{sg})"
    g = ("" if sil else gdef + sdef)
    if shadow and not swim:
        g += ground_shadow(0, 4, 400, 30, 0.28, "#6a4a1a")
    oy = 120 if swim else 0
    inner = ""
    for sd, (fx, fy) in ((1, (120, -40)), (-1, (-120, -40))):
        inner += f'<path d="M{fx * 0.6:.0f} {fy - 30} C {fx + sd * 20} {fy - 20}, {fx + sd * 70} {fy + 10}, {fx + sd * 80} {fy + 30} C {fx + sd * 30} {fy + 30}, {fx} {fy + 10}, {fx * 0.5:.0f} {fy}" fill="{skin}" {st}/>'
    inner += f'<path d="M-150 -60 L-200 -50 L-150 -36 Z" fill="{skin}" {st}/>'
    inner += f'<path d="{smooth_d([(-170, -50), (-130, -160), (0, -200), (130, -160), (170, -50), (0, -30)])}" fill="{shell}" {st}/>'
    if not sil:
        for k, (cx_, cy_) in enumerate(((0, -130), (-80, -100), (80, -100), (-40, -70), (40, -70))):
            inner += f'<path d="{smooth_d(_hex_pts(30 if k == 0 else 24, 0.5, cx_, cy_))}" fill="{P["shell_l"]}" stroke="{P["shell_d"]}" stroke-width="5" opacity="0.9"/>'
        inner += '<path d="M-110 -160 C -60 -186, 20 -190, 80 -170" stroke="#ffffff" stroke-width="10" fill="none" opacity="0.4" stroke-linecap="round"/>'
        inner += f'<path d="M-170 -50 C -100 -36, 100 -36, 170 -50" stroke="{P["shell_l"]}" stroke-width="14" fill="none"/>'
    inner += f'<path d="{smooth_d([(150, -60), (200, -130), (270, -140), (300, -90), (270, -50), (190, -40)])}" fill="{skin}" {st}/>'
    if not sil:
        inner += cute_face(250, -104, 0.6, face if face != "sing" else "happy", line=line, iris=P["iris"], look=look, eye_gap=28, eye_r=22, mouth=False, blush="#ff9f8f")
        inner += _sing_mouth(266, -66, 14, line) if face == "sing" else f'<path d="M240 -70 Q 266 -56 290 -74" stroke="{line}" stroke-width="5" fill="none" stroke-linecap="round"/>'
    g += f'<g transform="translate(0 {oy})">{inner}</g>'
    return _g(x, y, s, flip, g)


def sandcastle_pro(x, y, s=1.0, flag="#ff5a6e"):
    """A sandcastle with three towers, little windows, a door and a flag. (x, y) = sand under it; ~420 px tall at s=1."""
    line = "#8a5a1a"
    sg, sdef = linear([(0, "#ffe2a8", 1), (1, "#e8b86a", 1)])
    st = f'stroke="{line}" stroke-width="7" stroke-linejoin="round"'
    g = sdef + ground_shadow(0, 6, 460, 34, 0.28, "#6a4a1a")
    def tower(cx, w, h):
        out = f'<rect x="{cx - w / 2}" y="{-h}" width="{w}" height="{h}" fill="url(#{sg})" {st}/>'
        out += "".join(f'<rect x="{cx - w / 2 + k * w / 4}" y="{-h - 26}" width="{w / 8}" height="30" fill="url(#{sg})" {st}/>' for k in (0, 1.5, 3))
        out += f'<rect x="{cx - w / 2 - 6}" y="{-h - 6}" width="{w + 12}" height="18" fill="url(#{sg})" {st}/>'
        return out
    g += tower(-120, 110, 220) + tower(120, 110, 220)
    g += f'<rect x="-180" y="-150" width="360" height="150" fill="url(#{sg})" {st}/>'
    g += tower(0, 150, 320)
    g += f'<path d="M0 -346 V-420" stroke="{line}" stroke-width="6"/><path d="M0 -420 L60 -402 L0 -384 Z" fill="{flag}" stroke="#7a1a14" stroke-width="4"/>'
    g += f'<path d="M-36 0 V-70 A36 36 0 0 1 36 -70 V0 Z" fill="#c8964a" {st}/>'
    g += "".join(f'<path d="M{wx - 12} {wy} V{wy - 18} A12 12 0 0 1 {wx + 12} {wy - 18} V{wy} Z" fill="#c8964a" {st}/>' for wx, wy in ((-120, -150), (120, -150), (0, -230)))
    g += "".join(f'<circle cx="{px}" cy="{py}" r="5" fill="{line}" opacity="0.35"/>' for px, py in ((-150, -60), (150, -90), (-60, -120), (60, -40), (30, -280)))
    g += '<path d="M-160 -120 H-60" stroke="#ffffff" stroke-width="8" opacity="0.35" stroke-linecap="round"/>'
    return f'<g transform="translate({x} {y}) scale({s})">{g}</g>'


def beach_ball_pro(x, y, r=90, rot=0):
    """A glossy striped beach ball (centre x, y)."""
    cols = ("#ff5a6e", "#ffffff", "#38c8ff", "#ffffff", "#ffd23f", "#ffffff")
    out = ""
    for k, c in enumerate(cols):
        a0, a1 = math.radians(k * 60 + rot), math.radians((k + 1) * 60 + rot)
        out += (f'<path d="M0 0 L{r * math.cos(a0):.1f} {r * math.sin(a0):.1f} A{r} {r} 0 0 1 {r * math.cos(a1):.1f} {r * math.sin(a1):.1f} Z" fill="{c}"/>')
    out += f'<circle cx="0" cy="0" r="{r}" fill="none" stroke="#3a3058" stroke-width="7"/><circle cx="0" cy="0" r="{r * 0.16:.0f}" fill="#ffffff" stroke="#3a3058" stroke-width="5"/>'
    out += f'<ellipse cx="{-r * 0.35:.0f}" cy="{-r * 0.42:.0f}" rx="{r * 0.28:.0f}" ry="{r * 0.14:.0f}" fill="#ffffff" opacity="0.6" transform="rotate(-30 {-r * 0.35:.0f} {-r * 0.42:.0f})"/>'
    return f'<g transform="translate({x} {y})">{out}</g>'


def bucket_pro(x, y, s=1.0, color="#38c8ff", spade=True):
    """A little beach bucket (with a spade) standing on the sand; (x, y) = bottom centre; ~200 px tall at s=1."""
    line = _shade(color, -0.6)
    g = ground_shadow(0, 4, 180, 20, 0.28, "#6a4a1a")
    g += f'<path d="M-70 -150 L-54 0 H54 L70 -150 Z" fill="{color}" stroke="{line}" stroke-width="7" stroke-linejoin="round"/>'
    g += f'<ellipse cx="0" cy="-150" rx="70" ry="18" fill="{_shade(color, -0.3)}" stroke="{line}" stroke-width="7"/>'
    g += f'<path d="M-66 -150 C -60 -230, 60 -230, 66 -150" stroke="{line}" stroke-width="7" fill="none"/>'
    g += '<path d="M-50 -120 L-40 -20" stroke="#ffffff" stroke-width="10" opacity="0.4" stroke-linecap="round"/>'
    if spade:
        g += ('<path d="M60 -200 L120 -20" stroke="#ffd23f" stroke-width="16" stroke-linecap="round"/>'
              '<path d="M100 -60 L150 -40 L140 20 L100 10 Z" fill="#ff5a6e" stroke="#7a1a14" stroke-width="6" stroke-linejoin="round"/>')
    return f'<g transform="translate({x} {y}) scale({s})">{g}</g>'


def beach_umbrella_pro(x, y, s=1.0, colors=("#ff5a6e", "#ffffff")):
    """A striped beach umbrella stuck in the sand, a dome of six panels; (x, y) = where the pole meets the sand;
    ~600 px tall at s=1."""
    line = "#7a1a2a"
    g = ground_shadow(0, 6, 160, 22, 0.25, "#6a4a1a") + '<path d="M0 0 L-16 -560" stroke="#8a5a34" stroke-width="14" stroke-linecap="round"/>'
    ax, ay = -16, -620
    rim = [(-16 + 320 * math.cos(math.radians(180 - k * 30)), -450 + 46 * math.sin(math.radians(180 - k * 30))) for k in range(7)]
    for k in range(6):
        (x0, y0), (x1, y1) = rim[k], rim[k + 1]
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2 + 26
        cx_, cy_ = (ax + mx) / 2 + (mx - ax) * 0.1, (ay + my) / 2 - 40
        g += (f'<path d="M{ax} {ay} Q {cx_ - 30:.0f} {cy_:.0f} {x0:.0f} {y0:.0f} Q {mx:.0f} {my:.0f} {x1:.0f} {y1:.0f} Q {cx_ + 30:.0f} {cy_:.0f} {ax} {ay} Z" '
              f'fill="{colors[k % 2]}" stroke="{line}" stroke-width="6" stroke-linejoin="round"/>')
    g += f'<path d="M-250 -520 Q -150 -600 -60 -606" stroke="#ffffff" stroke-width="10" fill="none" opacity="0.45" stroke-linecap="round"/>'
    g += f'<circle cx="{ax}" cy="{ay - 6}" r="13" fill="#ffd23f" stroke="{line}" stroke-width="5"/>'
    return f'<g transform="translate({x} {y}) scale({s})">{g}</g>'


def beach_pro(seed=1, shore=640, sand_top=760):
    """A sunny beach: sky, a turquoise sea with gentle waves and sparkles, white foam on the shore line and warm sand
    from about y=sand_top down."""
    rr = random.Random(seed)
    gid, gdef = linear([(0, "#5ac8ff", 1), (1, "#d8f6ff", 1)])
    out = gdef + f'<rect width="1920" height="1080" fill="url(#{gid})"/>' + sun_pro(1620, 150, 86)
    out += cloud_pro(420, 160, 320, seed, tone="day") + cloud_pro(1040, 120, 240, seed + 2, tone="day")
    sg, sdef = linear([(0, "#38c8e8", 1), (1, "#1a8ad0", 1)])
    out += sdef + f'<rect y="{shore - 200}" width="1920" height="{sand_top - shore + 260}" fill="url(#{sg})"/>'
    out += f'<path d="M0 {shore - 200} H1920" stroke="#bff4ff" stroke-width="6" opacity="0.8"/>'
    for k in range(26):
        px, py = rr.uniform(0, 1920), rr.uniform(shore - 180, sand_top - 40)
        out += f'<path d="M{px:.0f} {py:.0f} q 20 -12 40 0 q 20 12 40 0" stroke="#ffffff" stroke-width="5" fill="none" opacity="0.6" stroke-linecap="round"/>'
    for k in range(10):
        out += sparkle(rr.uniform(0, 1920), rr.uniform(shore - 180, sand_top - 60), rr.uniform(8, 16), "#ffffff")
    wg, wdef = linear([(0, "#ffe6b0", 1), (1, "#f2c880", 1)])
    out += wdef + f'<path d="M0 {sand_top} C 400 {sand_top - 40}, 1000 {sand_top + 20}, 1920 {sand_top - 20} V1080 H0 Z" fill="url(#{wg})"/>'
    out += f'<path d="M0 {sand_top} C 400 {sand_top - 40}, 1000 {sand_top + 20}, 1920 {sand_top - 20}" stroke="#ffffff" stroke-width="22" fill="none" opacity="0.9"/>'
    out += "".join(f'<circle cx="{rr.uniform(0, 1920):.0f}" cy="{sand_top + 20 + rr.uniform(0, 30):.0f}" r="{rr.uniform(6, 14):.0f}" fill="#ffffff" opacity="0.85"/>' for _ in range(30))
    for k in range(40):
        out += f'<circle cx="{rr.uniform(0, 1920):.0f}" cy="{rr.uniform(sand_top + 40, 1070):.0f}" r="{rr.uniform(2, 5):.0f}" fill="#d8a868" opacity="0.7"/>'
    return out


def music_note_pro(x, y, s=1.0, color="#ff5a6e", rot=0, kind="eighth"):
    """A glossy cartoon music note (eighth, or two beamed notes with kind="beamed"); ~160 px tall at s=1."""
    line = _shade(color, -0.55)
    st = f'stroke="{line}" stroke-width="7" stroke-linejoin="round"'
    if kind == "beamed":
        g = (f'<ellipse cx="-40" cy="0" rx="30" ry="22" fill="{color}" {st} transform="rotate(-20 -40 0)"/>'
             f'<ellipse cx="50" cy="-20" rx="30" ry="22" fill="{color}" {st} transform="rotate(-20 50 -20)"/>'
             f'<path d="M-14 -6 V-150 L76 -170 V-26" stroke="{line}" stroke-width="16" fill="none" stroke-linejoin="round"/>'
             f'<path d="M-14 -6 V-150 L76 -170 V-26" stroke="{color}" stroke-width="7" fill="none" stroke-linejoin="round"/>'
             f'<path d="M-14 -150 L76 -170 L76 -140 L-14 -120 Z" fill="{color}" {st}/>')
    else:
        g = (f'<ellipse cx="0" cy="0" rx="32" ry="24" fill="{color}" {st} transform="rotate(-20 0 0)"/>'
             f'<path d="M26 -8 V-150 C 60 -130, 80 -110, 70 -70" stroke="{line}" stroke-width="16" fill="none" stroke-linecap="round"/>'
             f'<path d="M26 -8 V-150 C 60 -130, 80 -110, 70 -70" stroke="{color}" stroke-width="7" fill="none" stroke-linecap="round"/>')
    g += '<ellipse cx="-10" cy="-8" rx="10" ry="6" fill="#ffffff" opacity="0.6"/>'
    return f'<g transform="translate({x} {y}) rotate({rot}) scale({s})">{g}</g>'


STAR = dict(light="#ffd0a0", base="#ff9a4a", dark="#e8702a", line="#8a3a10", dot="#fff0c8", iris="#3a1a0a")


def sea_star_pro(x, y, r=160, face="happy", rot=0, look=(0, 0), palette="star", color=None, numbers=False):
    """An original cute sea star with five soft, rounded arms and a face; (x, y) = centre, r = arm length.
    face="sing" opens its mouth; numbers=True writes 1-5 on the arm tips (for counting); palette "silhouette"."""
    sil = palette == "silhouette"
    P = _sil(STAR) if sil else (dict(STAR, base=color, light=_shade(color, 0.4), dark=_shade(color, -0.2), line=_shade(color, -0.6)) if color else STAR)
    line = P["line"]
    gid, gdef = _soft(P, 0.45, 0.4, 0.75)
    pts = []
    for k in range(10):
        a = math.radians(-90 + rot + k * 36)
        rr = r if k % 2 == 0 else r * 0.46
        pts.append((math.cos(a) * rr, math.sin(a) * rr))
    out = ("" if sil else gdef) + f'<path d="{smooth_d(pts)}" fill="{P["base"] if sil else f"url(#{gid})"}" stroke="{line}" stroke-width="8" stroke-linejoin="round"/>'
    if not sil:
        for k in range(5):
            a = math.radians(-90 + rot + k * 72)
            for j in (0.45, 0.68):
                out += f'<circle cx="{math.cos(a) * r * j:.0f}" cy="{math.sin(a) * r * j:.0f}" r="{r * 0.045:.0f}" fill="{P["dot"]}"/>'
            if numbers:
                out += (f'<text x="{math.cos(a) * r * 0.8:.0f}" y="{math.sin(a) * r * 0.8 + r * 0.07:.0f}" font-family="Luckiest Guy" font-size="{r * 0.22:.0f}" '
                        f'fill="#ffffff" stroke="{line}" stroke-width="5" paint-order="stroke" text-anchor="middle">{k + 1}</text>')
        out += cute_face(0, -r * 0.08, r / 200, face if face != "sing" else "happy", line=line, iris=P["iris"], look=look, eye_gap=34, eye_r=24, mouth=face != "sing", mouth_y=36, blush="#ff6f8f")
        if face == "sing":
            out += _sing_mouth(0, r * 0.14, r * 0.1, line)
    return f'<g transform="translate({x} {y})">{out}</g>'
