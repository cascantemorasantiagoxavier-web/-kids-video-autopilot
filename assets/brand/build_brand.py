"""Zoomy Facts brand kit: mascot, profile picture, banner and watermark (all original artwork).

Run from the repo root:  python3 assets/brand/build_brand.py
Writes SVG sources and the PNG/JPG files YouTube asks for into assets/brand/.
"""
import os
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
INK = "#1b1d3a"


def rocket(cx, cy, s=1.0, rot=-35):
    """Zoomy, the channel's mascot: a cheerful little rocket with a rainbow trail."""
    trail = "".join(
        f'<path d="M-40 {dy} C -170 {dy - 10}, -260 {dy + 40}, -420 {dy + 25}" stroke="{c}" stroke-width="34" '
        f'fill="none" stroke-linecap="round"/>' for dy, c in ((-40, "#ffd23f"), (0, "#ff4d8d"), (40, "#38e8ff")))
    flame = ('<path d="M-118 -38 C -190 -30, -215 0, -190 0 C -215 0, -190 30, -118 38 Z" fill="#ff9f1c" '
             f'stroke="{INK}" stroke-width="8" stroke-linejoin="round"/>'
             '<path d="M-118 -20 C -160 -15, -170 0, -158 0 C -170 0, -160 15, -118 20 Z" fill="#ffe066"/>')
    fins = (f'<path d="M-70 -62 L-130 -125 L-150 -118 L-118 -40 Z" fill="#06d6a0" stroke="{INK}" stroke-width="9" stroke-linejoin="round"/>'
            f'<path d="M-70 62 L-130 125 L-150 118 L-118 40 Z" fill="#06d6a0" stroke="{INK}" stroke-width="9" stroke-linejoin="round"/>')
    body = (f'<path d="M-130 -70 C -40 -95, 90 -95, 160 -30 C 185 -10, 185 10, 160 30 C 90 95, -40 95, -130 70 Z" '
            f'fill="#ffffff" stroke="{INK}" stroke-width="10" stroke-linejoin="round"/>'
            f'<path d="M110 -66 C 140 -55, 160 -40, 172 -20 C 182 0, 182 0, 172 20 C 160 40, 140 55, 110 66 '
            f'C 125 30, 125 -30, 110 -66 Z" fill="#ff4d6d" stroke="{INK}" stroke-width="8" stroke-linejoin="round"/>'
            f'<path d="M-112 -52 C -60 -66, 0 -68, 40 -60" stroke="#e8eefc" stroke-width="10" fill="none" stroke-linecap="round"/>')
    face = (f'<ellipse cx="18" cy="-18" rx="24" ry="28" fill="#ffffff" stroke="{INK}" stroke-width="7"/>'
            f'<ellipse cx="68" cy="-18" rx="22" ry="26" fill="#ffffff" stroke="{INK}" stroke-width="7"/>'
            f'<circle cx="26" cy="-14" r="12" fill="{INK}"/><circle cx="74" cy="-14" r="11" fill="{INK}"/>'
            '<circle cx="31" cy="-20" r="4.5" fill="#fff"/><circle cx="79" cy="-20" r="4" fill="#fff"/>'
            f'<path d="M20 24 C 35 48, 70 48, 84 22" stroke="{INK}" stroke-width="8" fill="#ff7aa2" stroke-linecap="round" stroke-linejoin="round"/>'
            '<ellipse cx="0" cy="18" rx="14" ry="8" fill="#ffb3c7"/><ellipse cx="98" cy="16" rx="12" ry="7" fill="#ffb3c7"/>')
    return (f'<g transform="translate({cx} {cy}) rotate({rot}) scale({s})">{trail}{flame}{fins}{body}{face}</g>')


def sparkle(x, y, r, c="#ffffff"):
    return (f'<path d="M{x} {y - r} Q {x + r * 0.18} {y - r * 0.18} {x + r} {y} Q {x + r * 0.18} {y + r * 0.18} {x} {y + r} '
            f'Q {x - r * 0.18} {y + r * 0.18} {x - r} {y} Q {x - r * 0.18} {y - r * 0.18} {x} {y - r} Z" fill="{c}"/>')


def svg(w, h, body, defs=""):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}"><defs>{defs}</defs>{body}</svg>'


GRAD = ('<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#2b59ff"/>'
        '<stop offset="1" stop-color="#7b2ff7"/></linearGradient>'
        '<radialGradient id="glow" cx="0.5" cy="0.4" r="0.6"><stop offset="0" stop-color="#ffffff" stop-opacity="0.35"/>'
        '<stop offset="1" stop-color="#ffffff" stop-opacity="0"/></radialGradient>')


def write(name, content):
    p = os.path.join(HERE, name)
    with open(p, "w") as f:
        f.write(content)
    return p


def render(src, out, w):
    subprocess.run(["rsvg-convert", "-w", str(w), "-o", out, src], check=True)


# mascot on transparent background (used by the video intro and by Claude in artwork)
mascot = write("mascot.svg", svg(900, 600, rocket(560, 300, 1.15, -18)))

# profile picture 800x800: YouTube crops it to a circle, so everything stays inside the middle
logo_body = ('<rect width="800" height="800" fill="url(#bg)"/><circle cx="400" cy="380" r="380" fill="url(#glow)"/>'
             + sparkle(170, 190, 30) + sparkle(640, 170, 22, "#ffd23f") + sparkle(660, 600, 26) + sparkle(150, 590, 18, "#38e8ff")
             + rocket(440, 410, 1.45, -30))
logo = write("logo.svg", svg(800, 800, logo_body, GRAD))

# banner 2560x1440: everything important inside the 1546x423 safe area in the middle
stars = "".join(sparkle(x, y, r, c) for x, y, r, c in [
    (520, 470, 22, "#fff"), (760, 980, 18, "#ffd23f"), (1980, 480, 26, "#fff"), (2080, 930, 20, "#38e8ff"),
    (1180, 520, 14, "#fff"), (1500, 940, 16, "#fff"), (300, 760, 30, "#ffd23f"), (2300, 700, 28, "#fff")])
planets = ('<circle cx="2240" cy="560" r="70" fill="#ffd23f" stroke="#1b1d3a" stroke-width="8"/>'
           '<ellipse cx="2240" cy="560" rx="120" ry="26" fill="none" stroke="#ff4d8d" stroke-width="12" transform="rotate(-15 2240 560)"/>'
           '<circle cx="330" cy="560" r="46" fill="#06d6a0" stroke="#1b1d3a" stroke-width="8"/>')
title = ('<text x="1420" y="740" text-anchor="middle" font-family="Luckiest Guy" font-size="190" fill="#ffd23f" '
         'stroke="#1b1d3a" stroke-width="22" paint-order="stroke">ZOOMY FACTS</text>'
         '<text x="1420" y="835" text-anchor="middle" font-family="Poppins" font-weight="800" font-size="64" fill="#ffffff" '
         'stroke="#1b1d3a" stroke-width="10" paint-order="stroke">New fun facts for curious kids!</text>')
banner_body = ('<rect width="2560" height="1440" fill="url(#bg)"/><ellipse cx="1280" cy="700" rx="1100" ry="520" fill="url(#glow)"/>'
               + stars + planets + rocket(600, 690, 0.95, -20) + title)
banner = write("banner.svg", svg(2560, 1440, banner_body, GRAD))

# watermark 150x150 (YouTube shows it in the corner of every video)
wm = write("watermark.svg", svg(300, 300, '<g clip-path="url(#c)"><circle cx="150" cy="150" r="146" fill="url(#bg)"/>'
          + rocket(165, 160, 0.62, -30) + '</g>', GRAD + '<clipPath id="c"><circle cx="150" cy="150" r="146"/></clipPath>'))

render(mascot, os.path.join(HERE, "mascot.png"), 900)
render(logo, os.path.join(HERE, "Zoomy Facts profile picture.png"), 800)
render(banner, os.path.join(HERE, "Zoomy Facts banner.png"), 2560)
render(wm, os.path.join(HERE, "Zoomy Facts watermark.png"), 150)
print("brand kit written to", HERE)
