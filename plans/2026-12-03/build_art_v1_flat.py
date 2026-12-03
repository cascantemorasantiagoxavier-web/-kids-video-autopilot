# Superseded by build_art.py (pro style, Dec 3). Kept for history; running it overwrites the new art.
"""Artwork for 2026-12-03 (reindeer superpowers). Run from the repo root:
    python3 plans/2026-12-03/build_art.py
"""
import os
import sys

sys.path.insert(0, os.getcwd())
from tools.svgkit import *  # noqa: E402,F403

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "scenes")
os.makedirs(OUT, exist_ok=True)


def save(name, svg):
    with open(os.path.join(OUT, name), "w") as f:
        f.write(svg)


def panel(x, y, w, h, fill, r=40):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="#1b1d3a" stroke-width="8"/>'


# s01 - hook: Arctic night, a reindeer with glowing blue winter eyes
save("s01.svg", scene(night_sky(), stars(110, 1), aurora(), moon(), hills(780, "#3b4f9a"), snow_ground(840),
                      pine(200, 870, 0.9), pine(1740, 880, 1.1), pine(1560, 860, 0.7),
                      reindeer(860, 965, 1.4, eye_color="blue", glow=True), calf(1330, 965, 0.62), snowflakes(40, 3)))

# s02 - summer sun all day vs winter dark all day
left = (f'<clipPath id="L"><rect width="960" height="1080"/></clipPath><clipPath id="R"><rect x="960" width="960" height="1080"/></clipPath>'
        f'<g clip-path="url(#L)">{day_sky()}{sun(480, 230, 100)}{hills(760, "#7bc47f")}'
        f'<path d="M0 840 C 300 800 600 860 960 830 V1080 H0Z" fill="#5aa469"/>{reindeer(470, 980, 0.95)}</g>'
        f'<g clip-path="url(#R)">{night_sky()}{stars(70, 4)}{moon(1440, 200, 60)}{hills(780, "#3b4f9a")}{snow_ground(850)}'
        f'{reindeer(1450, 985, 0.95, eye_color="blue")}</g>'
        f'<rect x="952" y="0" width="16" height="1080" fill="#ffffff"/>')
save("s02.svg", scene(left, label(480, 120, "SUMMER: SUN ALL DAY", 70), label(1440, 120, "WINTER: DARK ALL DAY", 70)))

# s04 - the eye's mirror: gold in summer, blue in winter
def big_eye(cx, cy, color):
    return (f'<circle cx="{cx}" cy="{cy}" r="250" fill="{EYES[color]}" opacity="0.25"/>' + eye(cx, cy, 190, color))


save("s04.svg", scene(grad_rect("#1b2a6b", "#3d2f7a"), stars(50, 7),
                      panel(120, 170, 760, 760, "#ffe9a8"), panel(1040, 170, 760, 760, "#bcd4ff"),
                      big_eye(500, 560, "gold"), big_eye(1420, 560, "blue"),
                      arrow(890, 560, 1030, 560, "#ffffff", 16),
                      label(500, 140, "SUMMER", 84, "#ffd23f"), label(1420, 140, "WINTER", 84, "#7fb2ff")))

# s05 - why blue: seeing in the long winter twilight
rays = "".join(f'<path d="M1090 520 L{1500 + k * 60} {760 + k * 40} L{1560 + k * 60} {720 + k * 40} Z" fill="#7fb2ff" opacity="0.18"/>'
               for k in range(4))
save("s05.svg", scene(twilight_sky(), stars(60, 9, 500), aurora(300, ("#7fb2ff", "#a18cd1")), hills(790, "#4d4a9e"),
                      snow_ground(860, "#e7ecff", "#c8d0f3"), rays, lichen(1640, 930, 1.3), lichen(1780, 990, 1.0),
                      reindeer(820, 975, 1.25, eye_color="blue", glow=True), pine(220, 880, 0.9)))

# s07 - clicking herd in the fog
save("s07.svg", scene(grad_rect("#9fb3cf", "#dfe7f2"), hills(760, "#b8c6dc"), snow_ground(850, "#f4f7fc", "#dbe4f1"),
                      reindeer(380, 930, 0.75, walk=1, coat="#7a5232"), reindeer(1500, 940, 0.8, walk=-1),
                      fog(560, 0.6), reindeer(940, 990, 1.05, walk=1),
                      fog(760, 0.5), bubble(470, 330, "CLICK!", size=70), bubble(1180, 260, "CLICK!", size=70),
                      bubble(1640, 420, "CLICK!", size=60)))

# s10 - hooves: soft summer pads vs hard winter rims
def hoof(cx, cy, pad, rim, pad_scale):
    halves = ""
    for dx in (-85, 85):
        halves += (f'<g transform="translate({cx + dx} {cy})"><path d="M0 -190 C 95 -170 110 40 60 170 C 30 210 -30 210 -60 170 '
                   f'C -110 40 -95 -170 0 -190 Z" fill="{rim}" stroke="#1b1d3a" stroke-width="8"/>'
                   f'<g transform="scale({pad_scale})"><path d="M0 -150 C 70 -130 85 30 45 130 C 20 160 -20 160 -45 130 '
                   f'C -85 30 -70 -130 0 -150 Z" fill="{pad}"/></g></g>')
    return halves


save("s10.svg", scene(grad_rect("#1f3c88", "#5aa9e6"), snowflakes(40, 11),
                      panel(120, 180, 760, 760, "#c9f2c7"), panel(1040, 180, 760, 760, "#e8f1ff"),
                      hoof(500, 600, "#f2c9a0", "#8a6a50", 0.92), hoof(1420, 600, "#d6b08a", "#2b1d16", 0.62),
                      label(500, 150, "SUMMER: SOFT", 78, "#7ff07a"), label(1420, 150, "WINTER: SHARP", 78, "#ffffff"),
                      lichen(1680, 870, 0.9)))

# s13 - mom keeps her antlers to protect the food patch; dad has dropped his
crater = '<ellipse cx="1180" cy="960" rx="220" ry="60" fill="#c9d6ee"/>'
save("s13.svg", scene(day_sky(), cloud(400, 200, 1.0), cloud(1400, 160, 0.8), hills(780, "#cfe0f7"),
                      snow_ground(850), crater, lichen(1120, 950, 1.1), lichen(1240, 960, 0.9),
                      reindeer(330, 930, 0.8, antler=0.0, flip=False, coat="#7a5232"),
                      reindeer(980, 990, 1.15, flip=False), calf(1500, 990, 0.6, flip=True),
                      bubble(980, 230, "MOM!", size=70)))

# s15 - hollow hairs: a warm coat that also floats
river = ('<path d="M0 640 C 400 600 800 700 1200 640 S 1700 600 1920 640 V 1080 H 0 Z" fill="#3aa0ff"/>'
         '<path d="M0 700 C 400 660 800 760 1200 700 S 1700 660 1920 700" stroke="#9ad0ff" stroke-width="10" fill="none"/>')
zoom = ('<circle cx="1500" cy="330" r="230" fill="#fff6e6" stroke="#1b1d3a" stroke-width="10"/>'
        + "".join(f'<rect x="{1350 + k * 75}" y="190" width="46" height="280" rx="23" fill="#c89a6a" stroke="#1b1d3a" stroke-width="5"/>'
                  f'<rect x="{1362 + k * 75}" y="205" width="22" height="250" rx="11" fill="#e9f6ff"/>'
                  for k in range(4))
        + "".join(f'<circle cx="{1373 + k * 75}" cy="{250 + j * 70}" r="8" fill="#9ad0ff"/>' for k in range(4) for j in range(3)))
save("s15.svg", scene(day_sky(), cloud(300, 170, 0.9), hills(600, "#8fbf8f"), river,
                      reindeer(720, 900, 1.05, swim=True), zoom, arrow(1270, 420, 900, 640, "#1b1d3a", 10),
                      label(1500, 640, "AIR INSIDE!", 64, "#ffd23f")))

# s17 - recap: the herd under the northern lights
save("s17.svg", scene(night_sky(), stars(120, 21), aurora(240), moon(260, 170, 60), hills(790, "#3b4f9a"),
                      snow_ground(850), pine(1800, 880, 1.0),
                      reindeer(420, 960, 0.85, eye_color="blue"), reindeer(980, 990, 1.1, eye_color="blue"),
                      reindeer(1640, 960, 0.8, eye_color="blue", flip=True), calf(1330, 1000, 0.55), snowflakes(30, 5)))

# thumbnail - close-up of the blue winter eye
save("thumb.svg", scene(night_sky(), stars(80, 31), aurora(300), reindeer(420, 1290, 2.6, eye_color="blue", glow=True)))
print("art written to", OUT)
