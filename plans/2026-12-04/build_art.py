"""Artwork for 2026-12-04 (octopus). Run from the repo root: python3 plans/2026-12-04/build_art.py"""
import os
import sys

sys.path.insert(0, os.getcwd())
from tools.svgkit import *  # noqa: E402,F403
from tools.svgkit import _bez  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "scenes")
os.makedirs(OUT, exist_ok=True)
INK = "#1b1d3a"


def save(name, svg):
    open(os.path.join(OUT, name), "w").write(svg)


def panel(x, y, w, h, fill, r=40):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{INK}" stroke-width="8"/>'


def sea(seed=1, rays=6):
    return water_bg() + light_rays(rays, seed) + bubbles(22, seed)


def arm_pt(ox, oy, s, k, t):
    bx = -135 + k * 38.6
    side = -1 if bx < 0 else 1
    w = (k % 4) / 3.0
    p0 = (bx, 110); p1 = (bx * 1.2, 220)
    p2 = (bx * 1.9 + side * 40 * (1 + (k % 2)), 270)
    p3 = (bx * 2.05 + side * (110 + 40 * w), 330 + (k % 2) * 40 - 60 * w)
    x, y = _bez(p0, p1, p2, p3, t)
    return ox + x * s, oy + y * s


# s01 hook
save("s01.svg", scene(sea(1), sand(900), kelp(150, 930), kelp(1780, 930, 380), coral(1560, 940, 0.9),
                      octopus(960, 330, 1.25), bubble(300, 250, "3 HEARTS!", size=64), bubble(1620, 250, "BLUE BLOOD!", size=64),
                      bubble(300, 560, "ARMS THAT THINK!", size=54)))

# s02 meet the octopus: eight arms
save("s02.svg", scene(sea(2, 4), sand(880, "#f6dfae", "#dcbc7c"), coral(260, 930, 1.1, "#ff9f1c"), coral(1700, 940, 1.0, "#c77dff"),
                      kelp(620, 920, 460), kelp(1400, 930, 400), octopus(960, 300, 1.2, color="#f08a24", belly="#ffd9a0", outline="#5a2a05"),
                      label(960, 110, "AN OCTOPUS HAS 8 ARMS", 70), crab(1450, 985, 0.55),
                      arrow(430, 640, 720, 700, "#ffffff", 14), label(300, 610, "ARMS, NOT", 46), label(300, 665, "TENTACLES", 46)))

# s04 three hearts
hx, hy, hs = 960, 430, 1.2
save("s04.svg", scene(grad_rect("#0b2a5e", "#143b86"), stars(30, 4), octopus(hx, hy, hs, color="#b9d6ff", belly="#e7f1ff", outline="#274a8a", spots=False),
                      heart(hx - 80, hy - 90, 0.55, "#ff7aa2"), heart(hx + 80, hy - 90, 0.55, "#ff7aa2"), heart(hx, hy + 10, 0.8, "#ff3b5c"),
                      arrow(330, 330, hx - 130, hy - 95, "#ffd23f", 12), label(330, 290, "GILL HEART", 52, "#ffd23f"),
                      arrow(1590, 330, hx + 130, hy - 95, "#ffd23f", 12), label(1590, 290, "GILL HEART", 52, "#ffd23f"),
                      arrow(1480, 560, hx + 80, hy + 20, "#ffd23f", 12), label(1590, 600, "BODY HEART", 52, "#ff7aa2"),
                      label(960, 90, "3 HEARTS IN ONE OCTOPUS", 70)))

# s06 blue vs red blood
save("s06.svg", scene(grad_rect("#1b2a6b", "#3d2f7a"), panel(120, 170, 760, 760, "#ffe3e3"), panel(1040, 170, 760, 760, "#d6e8ff"),
                      drop(500, 520, 3.0, "#d62839"), drop(1420, 520, 3.0, "#2f7bff"),
                      label(500, 120, "YOUR BLOOD", 76, "#ffd23f"), label(1420, 120, "OCTOPUS BLOOD", 76, "#7fb2ff"),
                      label(500, 880, "IRON = RED", 60, "#ffffff"), label(1420, 880, "COPPER = BLUE", 60, "#ffffff")))

# s09 brains in the arms
neur = ""
for k in range(8):
    for t in (0.35, 0.6, 0.85):
        px, py = arm_pt(960, 330, 1.25, k, t)
        neur += f'<circle cx="{px:.0f}" cy="{py:.0f}" r="26" fill="#ffd23f" opacity="0.35"/><circle cx="{px:.0f}" cy="{py:.0f}" r="9" fill="#fff6bf"/>'
brain = ('<g transform="translate(960 250)"><path d="M-70 10 C -110 -40, -70 -90, -20 -75 C 0 -110, 60 -95, 65 -50 C 110 -40, 100 20, 55 30 '
         'C 40 60, -30 60, -70 10 Z" fill="#ff9ecb" stroke="#7a1d4d" stroke-width="9"/><path d="M-10 -60 C -25 -30, 5 -20, -5 10 M30 -60 C 15 -30, 45 -10, 35 25" '
         'stroke="#7a1d4d" stroke-width="7" fill="none" stroke-linecap="round"/></g>')
save("s09.svg", scene(sea(9), sand(920), octopus(960, 330, 1.25), brain, neur,
                      bubble(300, 230, "BIG BRAIN", size=56), bubble(1560, 640, "BRAINY ARMS!", size=56)))

# s10 tasting with the arms
cx, cy = 1450, 900
save("s10.svg", scene(sea(10, 5), sand(900), rock(1450, 930, 420, 230, "#7b88a3"), crab(cx, cy - 175, 0.7),
                      octopus(620, 330, 1.2, color="#7c5cff", belly="#d6ccff", outline="#2b1a6b", pupil=(18, 6),
                              arms_to={6: ((1330 - 620) / 1.2, (640 - 330) / 1.2), 7: ((1380 - 620) / 1.2, (600 - 330) / 1.2)}),
                      bubble(1000, 180, "YUM!", size=80), label(960, 90, "THE ARMS CAN TASTE!", 72)))

# s12 camouflage
save("s12.svg", scene(grad_rect("#1a7fb8", "#0a3a66"), light_rays(5, 12), sand(880, "#c9b58f", "#a8946e"),
                      rock(700, 930, 700, 420, "#8a8f9c"), rock(1450, 940, 600, 360, "#8a8f9c"),
                      octopus(1020, 520, 0.9, color="#8f95a3", belly="#b9bdc8", outline="#4a4f5e", pupil=(0, 0), smile=False, spots=False),
                      bubble(400, 230, "CAN YOU SEE ME?", size=60), label(960, 90, "OCTOPUS HIDING IN PLAIN SIGHT", 64)))

# s13 skin cells
dots = ""
import random
r = random.Random(13)
cols = ["#ff7a5c", "#ffd23f", "#8a4b2a", "#c1121f", "#ffb703"]
for i in range(70):
    dots += f'<circle cx="{r.uniform(160, 1760):.0f}" cy="{r.uniform(200, 900):.0f}" r="{r.uniform(26, 70):.0f}" fill="{r.choice(cols)}" opacity="0.88" stroke="#5a1d1d" stroke-width="5"/>'
save("s13.svg", scene(grad_rect("#f08fb0", "#d85d8a"), dots,
                      panel(560, 40, 800, 150, "#ffffff", 30), label(960, 140, "SKIN FULL OF COLOR BALLOONS", 52, "#1b1d3a", "#ffffff"),
                      arrow(240, 840, 520, 840, "#ffffff", 14), arrow(1680, 840, 1400, 840, "#ffffff", 14),
                      label(960, 860, "THEY GROW AND SHRINK", 60)))

# s16 squeezing through a tiny hole
save("s16.svg", scene(sea(16), sand(920), f'<rect x="900" y="100" width="260" height="820" fill="#6c7a92" stroke="#2b3550" stroke-width="10"/>',
                      '<ellipse cx="1030" cy="560" rx="70" ry="60" fill="#06182f" stroke="#2b3550" stroke-width="10"/>',
                      octopus(450, 340, 1.1, color="#ef476f", belly="#ffc2d0", outline="#4a1630", pupil=(24, 0)),
                      '<path d="M1000 560 q 90 -30 190 -10 q 130 25 220 -50" stroke="#4a1630" stroke-width="46" fill="none" stroke-linecap="round"/>'
                      '<path d="M1000 560 q 90 -30 190 -10 q 130 25 220 -50" stroke="#ef476f" stroke-width="32" fill="none" stroke-linecap="round"/>'
                      '<path d="M1000 575 q 90 20 200 40 q 120 20 200 60" stroke="#4a1630" stroke-width="46" fill="none" stroke-linecap="round"/>'
                      '<path d="M1000 575 q 90 20 200 40 q 120 20 200 60" stroke="#ef476f" stroke-width="32" fill="none" stroke-linecap="round"/>',
                      arrow(1030, 130, 1030, 480, "#ffd23f", 12), label(1030, 85, "TINY HOLE", 70, "#ffd23f"),
                      label(1520, 260, "NO BONES!", 64), label(1520, 330, "SQUISH!", 64)))

# s17 ink escape
ink = "".join(f'<circle cx="{x}" cy="{y}" r="{rr}" fill="#1c1030" opacity="0.88"/>' for x, y, rr in
              [(430, 420, 150), (330, 520, 130), (560, 560, 120), (250, 380, 90), (470, 300, 100), (640, 440, 80)])
streaks = "".join(f'<path d="M{700 + k * 20} {250 + k * 120} h 220" stroke="#ffffff" stroke-width="10" stroke-linecap="round" opacity="0.6"/>' for k in range(4))
save("s17.svg", scene(sea(17, 5), sand(930), kelp(1750, 940, 420), ink, streaks,
                      octopus(1250, 400, 1.05, color="#06d6a0", belly="#c8fff0", outline="#08493a", flip=True, pupil=(-14, 0), smile=False, arm_len=0.8),
                      bubble(960, 160, "WHOOSH!", size=84), label(960, 880, "INK CLOUD + JET ESCAPE", 56)))

# s19 recap
icons = (heart(300, 250, 0.9, "#ff3b5c") + drop(1620, 250, 0.9, "#2f7bff") + heart(300, 760, 0.0001) +
         label(300, 400, "1 THREE HEARTS", 44) + label(1620, 400, "2 BLUE BLOOD", 44) +
         label(300, 640, "3 ARM BRAINS", 44) + label(1620, 640, "4 HIDING SKILLS", 44) + label(960, 840, "5 NO BONES", 44))
save("s19.svg", scene(sea(19), sand(930), octopus(960, 270, 1.15, color="#ff8c42", belly="#ffe0b5", outline="#5a2a05", squint=True),
                      icons, kelp(110, 940, 360), kelp(1810, 940, 360)))

# thumbnail: surprised octopus + blue drop
save("thumb.svg", scene(grad_rect("#0b5fa8", "#06306b"), light_rays(5, 21, 0.14), bubbles(18, 21),
                        octopus(960, 400, 1.05, color="#ff5d8f", belly="#ffc2d6", pupil=(0, 8), smile=False, eye_r=46),
                        drop(1450, 800, 1.6, "#2f7bff")))
print("art written to", OUT)
