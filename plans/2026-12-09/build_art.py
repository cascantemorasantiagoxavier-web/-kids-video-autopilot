"""Artwork for 2026-12-09 (story: the glow detectives - animals that glow under UV light), pro style with animated layers.
Run from the repo root:  python3 plans/2026-12-09/build_art.py
Writes scenes/*.svg and layers.json (the moving parts of each scene, merged into plan.json by make_plan.py).
New reusable svgkit pieces used here (GLOW WORLD section): squirrel_pro (flying, gray, fox, red; sit or glide; palettes
day / uv / dim / silhouette), platypus_pro (walk or swim), puffin_pro (optional tiny sunglasses), tree_frog_pro,
dwarf_porcupine_pro (sit or climb, feet_glow), uv_flashlight_pro + uv_beam, firefly_pro, bumblebee_pro, night_forest_pro,
bird_feeder_pro, specimen_cabinet_pro and neon() for a fluorescent glow on any fragment.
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
PINK = "#ff7ad9"
TEAL = "#3ce8c6"
LIME = "#7dff5a"
UVC = "#c9a6ff"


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


def question(x, y, size=220, fill="#ffd23f"):
    return pro_label(x, y, "?", size, fill)


def icon_disc(x, y, r, inner, fill="#1d1f4a", ring="#ffd23f"):
    cid = f"ic{x}{y}{r}"
    return (f'<circle cx="{x}" cy="{y + 8}" r="{r}" fill="#000000" opacity="0.25"/>'
            f'<clipPath id="{cid}"><circle cx="{x}" cy="{y}" r="{r}"/></clipPath>'
            f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"/><g clip-path="url(#{cid})">{inner}</g>'
            f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{ring}" stroke-width="10"/>'
            f'<circle cx="{x}" cy="{y}" r="{r + 6}" fill="none" stroke="{INK}" stroke-width="5"/>')


def uv_room(c1="#3a1a7a", c2="#0e0626", spot=(0.5, 0.35)):
    """A dark room lit only by a UV light: deep violet with a soft glow."""
    return rect_fill(radial([(0, c1, 1), (1, c2, 1)], cx=spot[0], cy=spot[1], r=0.9))


def violet_sky(seed=1, n=90):
    return rect_fill(linear([(0, "#120a3a", 1), (0.6, "#2a1a6a", 1), (1, "#3a2a8a", 1)])) + glow_stars(n, seed, 1000)


def wave_arrow(x1, y1, x2, y2, color, width=12, amp=18, n=5, dashed=False, head=True):
    """A wavy arrow (a ray of light) from (x1, y1) to (x2, y2)."""
    L = math.hypot(x2 - x1, y2 - y1)
    ang = math.degrees(math.atan2(y2 - y1, x2 - x1))
    seg = (L - 40) / n
    d = "M0 0"
    for k in range(n):
        d += f" q {seg / 2:.1f} {-amp if k % 2 == 0 else amp} {seg:.1f} 0"
    dash = ' stroke-dasharray="14 12"' if dashed else ""
    hd = f'<path d="M{L - 44:.0f} -22 L{L:.0f} 0 L{L - 44:.0f} 22 Z" fill="{color}"/>' if head else ""
    return (f'<g transform="translate({x1} {y1}) rotate({ang:.1f})"><path d="{d}" stroke="{color}" stroke-width="{width}" fill="none" '
            f'stroke-linecap="round"{dash}/>{hd}</g>')


def hand_flashlight(x, y, rot=-20, on=True, beam=900, sleeve="#3a7a5a"):
    """A grown-up's hand and sleeve coming in from the bottom-left corner, holding a UV flashlight (lens at x, y)."""
    a = math.radians(rot)
    hx, hy = x - math.cos(a) * 250, y - math.sin(a) * 250
    out = uv_flashlight_pro(x, y, 1.0, rot, on, beam)
    out += (f'<path d="M-60 1140 L{hx - 70:.0f} {hy + 40:.0f} L{hx + 10:.0f} {hy + 90:.0f} L80 1160 Z" fill="{sleeve}" stroke="{INK}" stroke-width="8" stroke-linejoin="round"/>'
            f'<path d="M-20 1100 L{hx - 50:.0f} {hy + 60:.0f}" stroke="#ffffff" stroke-width="10" opacity="0.25" stroke-linecap="round"/>'
            f'<g transform="translate({hx:.0f} {hy:.0f}) rotate({rot})">'
            f'<rect x="-46" y="-46" width="92" height="96" rx="38" fill="#e0a882" stroke="{INK}" stroke-width="7"/>'
            f'<path d="M-30 -40 C -10 -64, 30 -64, 44 -40" stroke="{INK}" stroke-width="6" fill="#e9b892"/>'
            + "".join(f'<path d="M{-30 + k * 22} 46 V20" stroke="{INK}" stroke-width="5" stroke-linecap="round" opacity="0.6"/>' for k in range(4))
            + '</g>')
    return out


def skin_specimen(x, y, s=1.0, color="#a08e7c", glow=None, rot=0, tag="#fff6dc"):
    """A museum study skin, drawn simply: a soft furry shape with a tail and a paper tag (no face)."""
    r = random.Random(int(x * 7 + y))
    pts = [(-90, 0), (-70, -26), (-20, -34), (40, -30), (80, -16), (96, 0), (80, 16), (40, 28), (-20, 32), (-70, 26)]
    g = (f'<path d="M-90 0 C -130 -10, -170 -4, -196 10 C -170 24, -130 22, -90 12 Z" fill="{_shade(color, -0.1)}" stroke="#3a2a2a" stroke-width="4"/>'
         f'<path d="{fluffy(pts, 0.2)}" fill="{color}" stroke="#3a2a2a" stroke-width="5"/>'
         f'<path d="M-50 -14 C -10 -24, 30 -22, 60 -12" stroke="#ffffff" stroke-width="6" opacity="0.3" fill="none" stroke-linecap="round"/>'
         f'<path d="M96 0 L130 18" stroke="#8a7a5a" stroke-width="3"/><rect x="128" y="10" width="44" height="24" rx="4" fill="{tag}" stroke="#3a2a2a" stroke-width="3"/>'
         f'<path d="M136 20 h 26 M136 27 h 18" stroke="#8a7a5a" stroke-width="2"/>')
    g = f'<g transform="translate({x} {y}) rotate({rot}) scale({s})">{g}</g>'
    return neon(g, glow, 10, 0.8) if glow else g


def paper_clip(x, y, s=1.0, rot=0, color="#c9d2e8"):
    d = "M0 -120 V60 A40 40 0 0 0 80 60 V-140 A60 60 0 0 0 -40 -140 V80 A20 20 0 0 0 0 80"
    d = "M-30 100 V-110 A50 50 0 0 1 70 -110 V90 A30 30 0 0 1 10 90 V-90 A10 10 0 0 1 30 -90 V70"
    return (f'<g transform="translate({x} {y}) rotate({rot}) scale({s})">'
            f'<path d="{d}" stroke="#4a5070" stroke-width="22" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{d}" stroke="{color}" stroke-width="12" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="M-30 60 V-100" stroke="#ffffff" stroke-width="4" opacity="0.7" stroke-linecap="round"/></g>')


def branch(x1, y1, x2, y2, w=46, color="#7a5232", leaves=True, seed=1):
    r = random.Random(seed)
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2 - 20
    d = f"M{x1} {y1} Q {mx} {my} {x2} {y2}"
    out = (f'<path d="{d}" stroke="{_shade(color, -0.45)}" stroke-width="{w + 12}" fill="none" stroke-linecap="round"/>'
           f'<path d="{d}" stroke="{color}" stroke-width="{w}" fill="none" stroke-linecap="round"/>'
           f'<path d="M{x1} {y1 - w * 0.25} Q {mx} {my - w * 0.25} {x2} {y2 - w * 0.25}" stroke="#ffffff" stroke-width="{w * 0.18:.0f}" fill="none" opacity="0.25" stroke-linecap="round"/>')
    if leaves:
        for k in range(6):
            t = r.uniform(0.1, 0.95)
            lx, ly = (1 - t) ** 2 * x1 + 2 * (1 - t) * t * mx + t * t * x2, (1 - t) ** 2 * y1 + 2 * (1 - t) * t * my + t * t * y2
            out += big_leaf(lx, ly - 10, r.uniform(0.35, 0.55), r.uniform(-160, -20), "#3aa05a")
    return out


def big_leaf(x, y, s=1.0, rot=0, color="#3aa05a"):
    """A broad tropical leaf with a midrib. (x, y) = its stem end."""
    lg, ldef = linear([(0, _shade(color, 0.3), 1), (1, _shade(color, -0.25), 1)], x1=0, y1=0, x2=1, y2=1)
    g = (f'<path d="M0 0 C 60 -90, 220 -110, 320 0 C 220 110, 60 90, 0 0 Z" fill="url(#{lg})" stroke="{_shade(color, -0.55)}" stroke-width="7" stroke-linejoin="round"/>'
         f'<path d="M0 0 C 100 -6, 220 -4, 310 0" stroke="{_shade(color, 0.45)}" stroke-width="7" fill="none" stroke-linecap="round"/>'
         + "".join(f'<path d="M{60 + k * 55} -2 q 20 -30 40 -44 M{60 + k * 55} 2 q 20 30 40 44" stroke="{_shade(color, 0.3)}" stroke-width="4" fill="none" opacity="0.7"/>' for k in range(4)))
    return ldef + f'<g transform="translate({x} {y}) rotate({rot}) scale({s})">{g}</g>'


def card_icon(bg1, bg2, *parts):
    return scene(rect_fill(radial([(0, bg1, 1), (1, bg2, 1)], cx=0.5, cy=0.42, r=0.75)), *parts,
                 sparkle(330, 240, 40), sparkle(1600, 280, 34), sparkle(1560, 820, 26), sparkle(300, 820, 22))


def museum_hall():
    out = rect_fill(linear([(0, "#f6e6c8", 1), (1, "#e2c49a", 1)]))
    for cx in (140, 1780):
        out += (f'<rect x="{cx - 60}" y="80" width="120" height="820" fill="#fff4e0" stroke="#b08a5a" stroke-width="6"/>'
                f'<rect x="{cx - 80}" y="60" width="160" height="40" fill="#f0dcb8" stroke="#b08a5a" stroke-width="6"/>'
                + "".join(f'<path d="M{cx - 40 + k * 26} 110 V880" stroke="#e8d2aa" stroke-width="8"/>' for k in range(4)))
    out += '<rect x="0" y="880" width="1920" height="200" fill="#b0784a"/>'
    out += "".join(f'<path d="M{k * 160} 880 L{k * 160 - 120} 1080" stroke="#9a6438" stroke-width="5"/>' for k in range(14))
    out += '<path d="M0 880 H1920" stroke="#7a4a2a" stroke-width="8"/>'
    return out


# ================================================================ s01 hook: a flying squirrel on a bird feeder; one special light makes it glow pink
s01_bg = night_forest_pro(1, 900, "night") + bird_feeder_pro(1200, 500, 1.1, rope=500)
save("s01.svg", scene(s01_bg))
char("s01", "s01_sq.svg", lambda f: squirrel_pro(1130, 486, 0.62, "flying", "day", f, shadow=False, look=(-4, 2)), "happy", bob=3, period=3.4)
lay("s01", "s01_light.svg", hand_flashlight(520, 790, -22, True, 820), on_word="light", bob=3, period=4.0)
char("s01", "s01_glow.svg", lambda f: squirrel_pro(1130, 486, 0.62, "flying", "uv", f, shadow=False, look=(-4, 2)), "happy",
     on_word="light", delay=0.35, bob=3, period=3.4, anchor=[1130 / 1920, 0.36])
lay("s01", "s01_pink.svg", pro_label(1600, 300, "PINK!", 120, PINK), on_word="light", delay=0.8, bob=5)
SILS = [platypus_pro(0, 40, 0.24, "silhouette", shadow=False), puffin_pro(0, 70, 0.3, "silhouette", shadow=False),
        tree_frog_pro(0, 50, 0.34, "silhouette", shadow=False), dwarf_porcupine_pro(-10, 60, 0.3, "silhouette", shadow=False)]
for k, sil_ in enumerate(SILS):
    x_ = 270 + k * 190
    lay("s01", f"s01_who{k + 1}.svg", icon_disc(x_, 240, 85, f'<rect x="{x_ - 90}" y="150" width="180" height="180" fill="#cfd8ff"/>'
                                                 f'<g transform="translate({x_} 240)">{sil_}</g>', fill="#cfd8ff", ring=UVC)
        + pro_label(x_ + 58, 318, "?", 60, "#ffd23f"), on_word="more", delay=0.25 * k, bob=5, phase=0.4 * k)
ambient("s01", "motes")

# ================================================================ s02 meet the flying squirrel: it glides with a furry flap, big eyes for the dark
s02_bg = night_forest_pro(2, 900, "dusk", moon=True)
save("s02.svg", scene(s02_bg))
char("s02", "s02_glide.svg", lambda f: squirrel_pro(560, 380, 0.62, "flying", "day", f, pose="glide", look=(4, 4)), "joy",
     move=[700, 140], bob=10, period=2.8, sway=3)
lay("s02", "s02_glides.svg", pro_label(960, 215, "IT GLIDES!", 110, "#ffd23f"), on_word="glides", bob=4)
lay("s02", "s02_cape.svg", badge(560, 700, "A FURRY FLAP, LIKE A CAPE", 42, "#ffffff", w=640), on_word="cape", bob=4)
char("s02", "s02_sit.svg", lambda f: squirrel_pro(1500, 880, 0.55, "flying", "day", f, look=(-6, 0)), "happy", on_word="night", bob=3)
lay("s02", "s02_eyes.svg", badge(1500, 330, "BIG EYES FOR THE DARK", 40, "#ffd23f", w=520), on_word="eyes", bob=4, phase=1)
ambient("s02", "motes")

# ================================================================ s03 the true story: Wisconsin, a chirp at the bird feeder, bubble-gum pink
# (mirrored from s01 and a wider look: feeder on the left, the light comes from the right, glowing lichens on a trunk)
def mirror(frag):
    return f'<g transform="translate(1920 0) scale(-1 1)">{frag}</g>'


s03_bg = night_forest_pro(3, 900, "night", moon=False) + moon_pro(1500, 150, 60)
s03_bg += "".join(big_leaf(x_, 900, 0.5, a_, "#2f6a4a") for x_, a_ in ((260, -40), (1000, -150), (1500, -30)))
s03_bg += "".join(neon(lichen_pro(x_, y_, 0.55), "#9dff6a", 8, 0.7) for x_, y_ in ((560, 420), (590, 560), (540, 700)))
s03_bg += bird_feeder_pro(820, 470, 1.0, rope=450)
s03_bg += mirror(hand_flashlight(560, 800, -27, False, sleeve="#4a5aa8"))
save("s03.svg", scene(s03_bg))
lay("s03", "s03_place.svg", badge(1460, 400, "WISCONSIN, USA", 46, "#ffffff", w=430), on_word="wisconsin", bob=4)
lay("s03", "s03_jon.svg", badge(1460, 500, "SCIENTIST JON MARTIN", 40, "#ffd23f", w=500), on_word="jon", bob=4, phase=1)
lay("s03", "s03_lichen.svg", badge(470, 300, "GLOWING LICHENS", 34, "#9dff6a", w=380), on_word="lichens", bob=4)
char("s03", "s03_sq.svg", lambda f: squirrel_pro(880, 456, 0.56, "flying", "day", f, shadow=False, look=(5, 2)), "curious", bob=3, period=3.2)
lay("s03", "s03_chirp.svg", pro_bubble(1150, 230, "CHIRP!", 60), on_word="chirp", bob=6)
lay("s03", "s03_on.svg", mirror(hand_flashlight(560, 800, -27, True, 900, sleeve="#4a5aa8")), on_word="pointed", bob=2, period=4.0)
char("s03", "s03_glow.svg", lambda f: squirrel_pro(880, 456, 0.56, "flying", "uv", f, shadow=False, look=(5, 2)), "joy",
     on_word="pink", bob=3, period=3.2, anchor=[880 / 1920, 0.35])
lay("s03", "s03_pink.svg", pro_label(900, 770, "BUBBLE-GUM PINK!", 84, PINK), on_word="pink", delay=0.4, bob=5)
ambient("s03", "motes")

# ================================================================ card icons (no quiz answer is shown before its quiz)
save("c1.svg", card_icon("#5a2aa8", "#12062e", uv_flashlight_pro(1080, 600, 1.5, -18, True, 700), question(1450, 400, 260)))
c2_inner = "".join(neon(frag, "#ffffff", 10, 0.7) for frag in (
    puffin_pro(560, 760, 0.8, "silhouette", shadow=False), tree_frog_pro(960, 760, 0.8, "silhouette", shadow=False),
    dwarf_porcupine_pro(1380, 760, 0.8, "silhouette", shadow=False)))
c2_path = '<path d="M300 880 C 600 700, 900 960, 1200 820 S 1600 700, 1700 800" stroke="#ffd23f" stroke-width="12" fill="none" stroke-dasharray="4 30" stroke-linecap="round"/>'
save("c2.svg", card_icon("#3a2a8a", "#0e0626", c2_path, c2_inner, question(560, 330, 150), question(960, 300, 150), question(1380, 330, 150)))

# ================================================================ s04 UV light: invisible to people, bumblebees can see it, sunlight has it
s04_bg = rect_fill(linear([(0, "#7fc8ff", 1), (1, "#d8f0ff", 1)])) + sun_pro(230, 190, 100)
s04_bg += cloud_pro(1500, 180, 420, 3, "day", shadow=False)
s04_bg += (f'<path d="M-20 820 C 500 780, 1300 830, 1940 790 V1100 H-20 Z" fill="#7fd06a"/>'
           f'<path d="M-20 880 C 600 860, 1200 890, 1940 870 V1100 H-20 Z" fill="#5cb85a"/>')
for k, (fx, fc) in enumerate(((300, "#ff7ab0"), (520, "#ffd23f"), (1180, "#b98cff"), (1640, "#ff8a5a"), (1780, "#ffffff"))):
    s04_bg += (f'<path d="M{fx} 880 V780" stroke="#3a8a3a" stroke-width="8"/>'
               + "".join(f'<circle cx="{fx + 22 * math.cos(a):.0f}" cy="{770 + 22 * math.sin(a):.0f}" r="16" fill="{fc}" stroke="#7a4a6a" stroke-width="3"/>'
                         for a in [i * 2 * math.pi / 5 for i in range(5)]) + f'<circle cx="{fx}" cy="770" r="13" fill="#ffd23f"/>')
save("s04.svg", scene(s04_bg))
RAIN = ["#ff4d4d", "#ff9a3d", "#ffe14d", "#5ad65a", "#4da6ff", "#8a5cf0"]
band = "".join(f'<rect x="{360 + k * 140}" y="380" width="140" height="150" fill="{c}"/>' for k, c in enumerate(RAIN))
band = (f'<rect x="356" y="376" width="848" height="158" rx="20" fill="#ffffff" stroke="{INK}" stroke-width="8"/>'
        f'<clipPath id="bandc"><rect x="360" y="380" width="840" height="150" rx="16"/></clipPath><g clip-path="url(#bandc)">{band}'
        f'<rect x="360" y="380" width="840" height="40" fill="#ffffff" opacity="0.25"/></g>')
lay("s04", "s04_band.svg", band + badge(700, 610, "LIGHT WE CAN SEE", 40, "#ffffff", w=440), on_word="light", bob=3)
uv = (f'<rect x="1220" y="380" width="300" height="150" rx="20" fill="#b98cff" opacity="0.25" stroke="#6a3fd0" stroke-width="8" stroke-dasharray="20 14"/>'
      + pro_label(1370, 490, "UV", 92, "#e8dcff"))
lay("s04", "s04_uv.svg", uv + badge(1370, 300, "ULTRAVIOLET", 40, UVC, w=340), on_word="ultraviolet", bob=3, phase=1)
lay("s04", "s04_inv.svg", badge(1300, 610, "INVISIBLE TO US!", 40, "#ffd23f", w=430), on_word="invisible", bob=4)
lay("s04", "s04_sun.svg", wave_arrow(300, 300, 470, 372, "#ffd23f", 10, 10, 3) + wave_arrow(330, 250, 1300, 372, "#c9a6ff", 8, 12, 7, dashed=True),
    on_word="sunlight", bob=2)
lay("s04", "s04_bee.svg", bumblebee_pro(1700, 560, 0.85, "joy", rot=-8), on_word="bumblebees", bob=12, period=2.0, sway=4)
lay("s04", "s04_bees.svg", badge(1570, 760, "BEES CAN SEE UV!", 40, "#ffd23f", w=430), on_word="bumblebees", delay=0.3, bob=4)
ambient("s04", "sparkles")

# ================================================================ s05 the UV flashlight (black light): invisible light in, a glowing colour out = fluorescence
s05_bg = uv_room("#3a1a7a", "#0e0626", (0.55, 0.45))
s05_bg += (f'<rect x="0" y="860" width="1920" height="220" fill="#2a1450"/><path d="M0 860 H1920" stroke="#6a4ab0" stroke-width="6"/>')
s05_bg += ground_shadow(1240, 866, 380, 40, 0.4, "#000000")
save("s05.svg", scene(s05_bg))
lay("s05", "s05_torch.svg", uv_flashlight_pro(560, 640, 1.0, 0, True, 640), bob=2, period=4)
lay("s05", "s05_black.svg", badge(380, 500, "UV FLASHLIGHT", 40, UVC, w=380) + badge(380, 780, "BLACK LIGHT", 40, "#ffffff", w=330),
    on_word="black", bob=4)
char("s05", "s05_sq.svg", lambda f: squirrel_pro(1240, 860, 0.72, "flying", "uv", f, look=(-6, 0)), "happy", bob=3, period=3.2)
ins = "".join(wave_arrow(640, y_, 1040, y_ + 30, "#c9a6ff", 9, 12, 5, dashed=True) for y_ in (560, 640))
lay("s05", "s05_in.svg", ins + badge(820, 470, "INVISIBLE UV IN", 36, "#e8dcff", w=380), on_word="invisible", bob=3)
outs = "".join(wave_arrow(1380, 520, 1380 + 300 * math.cos(a), 520 + 300 * math.sin(a), PINK, 11, 14, 4)
               for a in (math.radians(-60), math.radians(-30), math.radians(0)))
lay("s05", "s05_out.svg", neon(outs, PINK, 8, 0.7) + badge(1640, 190, "COLOR OUT!", 44, PINK, w=320), on_word="soak", delay=0.5, bob=3)
lay("s05", "s05_word.svg", pro_label(960, 215, "FLUORESCENCE", 104, "#ffd23f"), on_word="fluorescence", bob=4)
ambient("s05", "motes")

# ================================================================ q1 quiz picture: the squirrel glows now; what if the switch goes OFF? (no answer shown)
def toggle(x, y, s=1.0):
    """A big ON/OFF switch, still ON, with an arrow showing it about to flip."""
    g = (f'<rect x="-150" y="-70" width="300" height="140" rx="70" fill="#2a2e48" stroke="{INK}" stroke-width="10"/>'
         f'<circle cx="70" cy="0" r="54" fill="#7dff9a" stroke="{INK}" stroke-width="8"/>'
         f'<ellipse cx="56" cy="-18" rx="20" ry="11" fill="#ffffff" opacity="0.6"/>'
         f'<text x="-62" y="16" font-family="Luckiest Guy" font-size="46" fill="#ffffff" text-anchor="middle">ON</text>'
         f'<path d="M80 100 Q 0 150 -80 100" stroke="#ffd23f" stroke-width="14" fill="none" stroke-linecap="round"/>'
         f'<path d="M-104 74 L-80 100 L-112 116" stroke="#ffd23f" stroke-width="14" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')
    return f'<g transform="translate({x} {y}) scale({s})">{g}</g>'


q1_bg = uv_room("#4a1a8a", "#0e0626", (0.65, 0.5)) + glow_stars(40, 21, 700)
q1_bg += f'<path d="M1040 880 C 1100 760, 1300 700, 1500 700 L1960 690" stroke="#3a2450" stroke-width="44" fill="none" stroke-linecap="round"/>'
save("q1.svg", scene(q1_bg, hand_flashlight(840, 560, 4, True, 640), squirrel_pro(1460, 700, 0.75, "flying", "uv", "curious", shadow=False, flip=True),
                     toggle(420, 330, 1.1), pro_label(420, 200, "OFF?", 120, "#ff5a6e"), question(1700, 300, 220)))

# ================================================================ s06 a firefly makes its own light; the squirrel only glows when UV light shines on it
s06_left = (rect_fill(linear([(0, "#0d1240", 1), (1, "#1f2a6a", 1)])) + glow_stars(60, 61, 700)
            + '<path d="M-20 800 C 300 770, 700 790, 980 780 V1100 H-20 Z" fill="#143a3a"/>'
            + "".join(f'<path d="M{x_} 800 q 6 -40 -4 -70 M{x_ + 14} 800 q 4 -30 14 -54" stroke="#2a6a5a" stroke-width="6" fill="none"/>' for x_ in range(40, 960, 70)))
s06_right = night_forest_pro(62, 900, "night", moon=False)
s06_bg = ('<clipPath id="L6"><rect width="960" height="1080"/></clipPath><clipPath id="R6"><rect x="960" width="960" height="1080"/></clipPath>'
          f'<g clip-path="url(#L6)">{s06_left}</g><g clip-path="url(#R6)">{s06_right}</g>'
          '<rect x="952" y="0" width="16" height="1080" fill="#ffffff"/>')
s06_bg += "".join(firefly_pro(x_, y_, s_, True, "joy", r_) for x_, y_, s_, r_ in ((180, 300, 0.35, 10), (760, 420, 0.3, -12), (300, 640, 0.28, 6)))
s06_bg += f'<path d="M1180 900 C 1220 760, 1300 700, 1420 690 L1700 690" stroke="#5a3a24" stroke-width="40" fill="none" stroke-linecap="round"/>'
save("s06.svg", scene(s06_bg))
char("s06", "s06_fly.svg", lambda f: firefly_pro(500, 470, 1.15, True, f, -6), "happy", bob=14, period=2.2, sway=3)
lay("s06", "s06_own.svg", badge(480, 160, "MAKES ITS OWN LIGHT", 42, "#eaff6a", w=520), on_word="makes", bob=4)
char("s06", "s06_sq.svg", lambda f: squirrel_pro(1500, 690, 0.6, "flying", "dim", f, shadow=False), "calm", bob=3)
lay("s06", "s06_beam.svg", uv_flashlight_pro(1180, 1010, 0.7, -40, True, 520), on_word="only", bob=2)
char("s06", "s06_glow.svg", lambda f: squirrel_pro(1500, 690, 0.6, "flying", "uv", f, shadow=False), "joy", on_word="shines",
     bob=3, anchor=[1500 / 1920, 0.5])
lay("s06", "s06_needs.svg", badge(1440, 160, "GLOWS ONLY IN UV LIGHT", 40, PINK, w=560), on_word="only", delay=0.2, bob=4, phase=1)
ambient("s06", "motes")

# ================================================================ s07 the museum hunt: drawers of animal skins in Chicago and Minnesota, 100+ years old
inside7 = "".join(skin_specimen(x_, y_, 0.62, c_, rot=r_) for x_, y_, c_, r_ in
                  ((-90, -20, "#a08e7c", 0), (40, -20, "#9a8a7a", 0), (-90, 22, "#8f7d6c", 0), (40, 22, "#a89684", 0)))
s07_bg = museum_hall()
s07_bg += specimen_cabinet_pro(560, 900, 0.95, inside=inside7, open_row=2) + specimen_cabinet_pro(1360, 900, 0.95, inside=inside7, open_row=1)
save("s07.svg", scene(s07_bg))
lay("s07", "s07_chi.svg", badge(560, 140, "CHICAGO", 50, "#ffd23f", w=300), on_word="chicago", bob=4)
lay("s07", "s07_min.svg", badge(1360, 140, "MINNESOTA", 50, "#7fd8ff", w=340), on_word="minnesota", bob=4, phase=1)
lay("s07", "s07_drawers.svg", pro_bubble(960, 330, "DRAWERS OF ANIMAL SKINS!", 48), on_word="drawers", bob=6)
lay("s07", "s07_old.svg", calendar_pro(960, 640, 0.62, "100+", "YEARS OLD", "#c0703a"), on_word="hundred", bob=5)
ambient("s07", "motes")

# ================================================================ s08 135 skins: flying squirrels glow pink (all but one); day squirrels don't
night8 = uv_room("#4a1a8a", "#12062e", (0.3, 0.4)) + glow_stars(40, 81, 500) + uv_beam(-60, 160, 28, 1100, 12, 200, "#b98cff", 0.3)
day8 = (rect_fill(linear([(0, "#8fd0ff", 1), (1, "#e0f4ff", 1)])) + sun_pro(1720, 170, 80)
        + '<path d="M940 860 C 1300 840, 1600 860, 1940 840 V1100 H940 Z" fill="#7fd06a"/>')
s08_bg = ('<clipPath id="L8"><rect width="960" height="1080"/></clipPath><clipPath id="R8"><rect x="960" width="960" height="1080"/></clipPath>'
          f'<g clip-path="url(#L8)">{night8}<rect x="0" y="860" width="960" height="220" fill="#24104a"/></g>'
          f'<g clip-path="url(#R8)">{day8}</g><rect x="952" y="0" width="16" height="1080" fill="#ffffff"/>')
save("s08.svg", scene(s08_bg))
lay("s08", "s08_count.svg", badge(960, 130, "135 SQUIRREL SKINS CHECKED", 46, "#ffd23f", w=760), on_word="135", bob=4)
char("s08", "s08_f1.svg", lambda f: squirrel_pro(300, 860, 0.5, "flying", "uv", f), "happy", on_word="flying", bob=4)
char("s08", "s08_f2.svg", lambda f: squirrel_pro(565, 860, 0.56, "flying", "uv", f), "joy", on_word="flying", delay=0.2, bob=4, phase=0.7)
char("s08", "s08_f3.svg", lambda f: squirrel_pro(820, 860, 0.46, "flying", "uv", f), "happy", on_word="flying", delay=0.4, bob=4, phase=1.4)
lay("s08", "s08_pink.svg", badge(500, 290, "FLYING SQUIRRELS: ALL BUT 1 GLOWED", 34, PINK, w=660), on_word="one", bob=4)
char("s08", "s08_g.svg", lambda f: squirrel_pro(1150, 860, 0.5, "gray", "day", f, flip=True), "happy", on_word="gray", bob=3)
char("s08", "s08_x.svg", lambda f: squirrel_pro(1440, 860, 0.5, "fox", "day", f, flip=True), "happy", on_word="fox", bob=3, phase=0.8)
char("s08", "s08_r.svg", lambda f: squirrel_pro(1730, 860, 0.46, "red", "day", f, flip=True), "happy", on_word="red", bob=3, phase=1.6)
lay("s08", "s08_no.svg", badge(1440, 290, "DAYTIME SQUIRRELS: NO GLOW", 38, "#ffffff", w=620), on_word="didn't", bob=4, phase=1)
ambient("s08", "sparkles")

# ================================================================ q2 quiz picture: a platypus at the museum, the UV light not on yet (colour hidden)
q2_bg = museum_hall() + (f'<rect x="560" y="700" width="800" height="60" rx="12" fill="#8a5a32" stroke="#3a2010" stroke-width="8"/>'
                         f'<rect x="600" y="760" width="40" height="140" fill="#7a4a2a" stroke="#3a2010" stroke-width="6"/>'
                         f'<rect x="1280" y="760" width="40" height="140" fill="#7a4a2a" stroke="#3a2010" stroke-width="6"/>')
save("q2.svg", scene(q2_bg, platypus_pro(940, 704, 0.95, "day", "curious", shadow=False),
                     question(1560, 330, 240), pro_label(560, 220, "WHAT COLOR?", 100, "#ffd23f")))

# ================================================================ s09 the platypus: rivers in Australia, a duck-like bill, eggs, eyes closed when diving - and a blue-green glow
s09_bg = rect_fill(linear([(0, "#0d1240", 1), (0.4, "#1a2a6a", 1), (0.41, "#0a3a5a", 1), (1, "#041a2e", 1)])) + glow_stars(50, 91, 380)
s09_bg += moon_pro(1060, 120, 52)
for tx, th in ((180, 300), (360, 240), (1480, 280), (1760, 320)):
    s09_bg += (f'<path d="M{tx} 442 C {tx - 6} {442 - th * 0.5}, {tx + 10} {442 - th * 0.8}, {tx} {442 - th}" stroke="#1a2040" stroke-width="22" fill="none"/>'
               f'<ellipse cx="{tx}" cy="{442 - th}" rx="110" ry="60" fill="#1a2a48"/><ellipse cx="{tx + 70}" cy="{442 - th + 30}" rx="80" ry="44" fill="#1a2a48"/>')
s09_bg += '<path d="M0 442 H1920" stroke="#7fd8ff" stroke-width="6" opacity="0.6"/>'
s09_bg += "".join(f'<path d="M{x_} {y_} h 120" stroke="#7fd8ff" stroke-width="4" opacity="0.3" stroke-linecap="round"/>' for x_, y_ in ((300, 500), (1100, 560), (1500, 520), (700, 600)))
s09_bg += uv_beam(-60, 330, 24, 1300, 10, 180, "#b98cff", 0.35)
s09_bg += '<path d="M-20 980 C 400 940, 1200 990, 1940 950 V1100 H-20 Z" fill="#06121e"/>'
save("s09.svg", scene(s09_bg))
lay("s09", "s09_aus.svg", badge(600, 140, "RIVERS + LAKES IN AUSTRALIA", 38, "#ffffff", w=640), on_word="australia", bob=4)
lay("s09", "s09_pl.svg", platypus_pro(880, 790, 0.95, "uv", "joy", pose="swim"), bob=10, period=3.0, move=[120, -20])
lay("s09", "s09_bill.svg", badge(1450, 600, "A BILL LIKE A DUCK", 40, "#ffd23f", w=460), on_word="bill", bob=4)
eg, egdef = radial([(0, "#fffdf4", 1), (0.7, "#f6e8c8", 1), (1, "#d8c098", 1)], cx=0.4, cy=0.35, r=0.7)
nest = ('<rect x="1450" y="190" width="220" height="220" fill="#ffe2a8"/>'
        '<ellipse cx="1560" cy="350" rx="105" ry="44" fill="#a8743a" stroke="#6a4420" stroke-width="5"/>'
        + "".join(f'<path d="M{1470 + k * 18} {336 + (k % 3) * 8} q 20 -14 40 0" stroke="#d8a85a" stroke-width="5" fill="none" stroke-linecap="round"/>' for k in range(10)))
eggs_in = egdef + "".join(f'<ellipse cx="{x_}" cy="{y_}" rx="30" ry="22" fill="url(#{eg})" stroke="#8a6a44" stroke-width="5" transform="rotate({r_} {x_} {y_})"/>'
                          for x_, y_, r_ in ((1525, 318, -20), (1595, 322, 15)))
eggs = icon_disc(1560, 300, 110, nest + eggs_in, fill="#ffe2a8", ring="#ffd23f")
lay("s09", "s09_eggs.svg", eggs + badge(1560, 450, "LAYS EGGS", 36, "#ffd23f", w=280), on_word="eggs", bob=4, phase=1)
lay("s09", "s09_eyes.svg", badge(620, 560, "EYES CLOSED WHEN IT DIVES!", 36, "#7fd8ff", w=600), on_word="closes", bob=4)
lay("s09", "s09_glows.svg", pro_label(960, 300, "IT GLOWS, TOO!", 96, TEAL), on_word="glows", bob=5)
ambient("s09", "bubbles")


# ================================================================ s10 the Atlantic puffin: a bright bill; under UV light two yellow ridges light up
def sea_cliff(seed=1, sky=("#8fd0ff", "#e8f6ff")):
    out = rect_fill(linear([(0, sky[0], 1), (1, sky[1], 1)])) + cloud_pro(400, 200, 420, seed, "day", shadow=False)
    out += rect_fill(linear([(0, "#3a8ad8", 1), (1, "#1a4a9a", 1)])).replace('width="1920" height="1080"', 'y="560" width="1920" height="520"')
    out += "".join(f'<path d="M{x_} {y_} q 30 -10 60 0" stroke="#ffffff" stroke-width="5" fill="none" opacity="0.5"/>' for x_, y_ in ((200, 620), (900, 600), (1500, 650), (1200, 700)))
    out += ('<path d="M-20 740 C 300 700, 700 720, 1000 760 C 1100 790, 1150 900, 1200 1100 H-20 Z" fill="#6a6a7a"/>'
            '<path d="M-20 740 C 300 700, 700 720, 1000 760 C 1040 770, 1060 790, 1080 820 C 800 790, 400 780, -20 800 Z" fill="#5cb85a"/>')
    return out


s10_bg = sea_cliff(5)
save("s10.svg", scene(s10_bg))
char("s10", "s10_pf.svg", lambda f: puffin_pro(620, 820, 1.15, "day", f, look=(4, 0)), "happy", bob=3, period=3.2)
lay("s10", "s10_name.svg", badge(620, 140, "ATLANTIC PUFFIN", 46, "#ffffff", w=440), on_word="puffin", bob=4)
lay("s10", "s10_jamie.svg", badge(1400, 140, "SCIENTIST JAMIE DUNNING, UK", 36, "#ffd23f", w=640), on_word="jamie", bob=4, phase=1)
zoom10 = icon_disc(1400, 470, 250, '<rect x="1150" y="220" width="500" height="500" fill="#160a30"/>'
                   + f'<g transform="translate(1400 470) scale(2.1) translate(-770 380)">{puffin_pro(700, 0, 1.0, "uv", "happy", shadow=False)}</g>',
                   fill="#160a30", ring=UVC)
lay("s10", "s10_zoom.svg", zoom10 + badge(1400, 250, "UNDER UV LIGHT", 40, UVC, w=400), on_word="shined", delay=0.3, bob=4)
lay("s10", "s10_ridges.svg", pro_label(1400, 830, "2 YELLOW RIDGES LIT UP!", 58, "#7dffd2"), on_word="lit", bob=3)
ambient("s10", "sparkles")


# ================================================================ s11 live puffins on an island in Maine get tiny sunglasses; puffins can probably see UV
def island():
    out = rect_fill(linear([(0, "#ffd9a8", 1), (0.5, "#ffb8c8", 1), (1, "#c8d8ff", 1)])) + sun_pro(1700, 220, 80)
    out += rect_fill(linear([(0, "#5a8ad8", 1), (1, "#2a4a9a", 1)])).replace('width="1920" height="1080"', 'y="600" width="1920" height="480"')
    out += ('<path d="M200 900 C 300 700, 600 640, 960 650 C 1300 660, 1600 720, 1720 900 Z" fill="#7a7a8a"/>'
            '<path d="M260 760 C 400 680, 700 650, 960 656 C 1250 662, 1500 700, 1640 780 C 1300 740, 700 730, 260 760 Z" fill="#6ac46a"/>')
    out += ('<path d="M-20 900 C 400 880, 1400 890, 1940 880 V1100 H-20 Z" fill="#3a5aa8"/>')
    return out


save("s11.svg", scene(island()))
lay("s11", "s11_maine.svg", badge(560, 150, "AN ISLAND IN MAINE, USA", 40, "#ffffff", w=560), on_word="maine", bob=4)
char("s11", "s11_p1.svg", lambda f: puffin_pro(780, 760, 0.95, "day", f, sunglasses=True), "happy", on_word="sunglasses", bob=4)
lay("s11", "s11_glasses.svg", pro_bubble(800, 250, "TINY SUNGLASSES!", 56), on_word="sunglasses", delay=0.3, bob=6)
char("s11", "s11_p2.svg", lambda f: puffin_pro(1320, 760, 0.85, "day", f, flip=True, look=(-6, 0)), "curious", bob=3, phase=1)
lay("s11", "s11_see.svg", badge(1340, 150, "PUFFINS CAN PROBABLY SEE UV", 36, UVC, w=640), on_word="probably", bob=4, phase=0.5)
shine = "".join(sparkle(x_, y_, r_, "#fff6a6") for x_, y_, r_ in ((900, 420, 26), (960, 480, 18), (870, 520, 14)))
lay("s11", "s11_shine.svg", shine, on_word="shine", twinkle=0.5)
ambient("s11", "sparkles")

# ================================================================ s12 the polka-dot tree frog: paper-clip long, green with red dots; the first glowing frog (2017)
jungle = (rect_fill(linear([(0, "#bff0c8", 1), (1, "#5cb88a", 1)]))
          + "".join(big_leaf(x_, y_, s_, a_, c_) for x_, y_, s_, a_, c_ in
                    ((-40, 300, 1.2, -20, "#3a9a5a"), (1960, 200, 1.1, 200, "#4aa86a"), (-40, 760, 1.0, 10, "#2f8a4a"), (300, 1100, 1.2, -70, "#3a9a5a"))))
uvside = (uv_room("#2a1060", "#0a0420", (0.5, 0.5))
          + "".join(big_leaf(x_, y_, s_, a_, "#2a2060") for x_, y_, s_, a_ in ((1960, 400, 1.0, 190), (1100, 1100, 1.0, -60)))
          + uv_beam(1980, 120, 152, 1000, 10, 160, "#b98cff", 0.35))
s12_bg = ('<clipPath id="L12"><rect width="980" height="1080"/></clipPath><clipPath id="R12"><rect x="980" width="940" height="1080"/></clipPath>'
          f'<g clip-path="url(#L12)">{jungle}</g><g clip-path="url(#R12)">{uvside}</g><rect x="972" y="0" width="16" height="1080" fill="#ffffff"/>')
s12_bg += big_leaf(250, 820, 1.4, -6, "#3aa05a") + big_leaf(1180, 830, 1.4, -6, "#2a2a6a")
save("s12.svg", scene(s12_bg))
lay("s12", "s12_sa.svg", badge(480, 130, "SOUTH AMERICA", 44, "#ffffff", w=400), on_word="south", bob=4)
char("s12", "s12_frog.svg", lambda f: tree_frog_pro(560, 800, 0.9, "polka", f), "happy", bob=4, period=3.0)
lay("s12", "s12_clip.svg", paper_clip(840, 640, 1.3, 10) + badge(520, 250, "ABOUT AS LONG AS A PAPER CLIP", 32, "#ffd23f", w=600),
    on_word="paper", bob=3)
lay("s12", "s12_year.svg", calendar_pro(1660, 280, 0.6, "2017", "ARGENTINA", "#38a0ff"), on_word="2017", bob=5)
char("s12", "s12_glow.svg", lambda f: tree_frog_pro(1330, 800, 0.9, "uv", f), "joy", on_word="glowed", bob=4, period=3.0,
     anchor=[1330 / 1920, 0.62])
lay("s12", "s12_first.svg", badge(1400, 470, "THE FIRST GLOWING FROG FOUND!", 34, LIME, w=620), on_word="first", bob=4, phase=1)
ambient("s12", "motes")


# ================================================================ s13 brand-new news (Nov 2026): the Mexican hairy dwarf porcupine - shy, in trees, out at night
def mx_forest(tone="dusk"):
    out = rect_fill(linear([(0, "#3a3a9a", 1), (0.6, "#c88aa8", 1), (1, "#ffc890", 1)])) if tone == "dusk" else uv_room("#2a1060", "#0a0420", (0.5, 0.3))
    out += glow_stars(30, 131, 300) if tone == "dusk" else glow_stars(50, 132, 600)
    trunk = "#4a2e3a" if tone == "dusk" else "#1e1440"
    out += (f'<path d="M160 1100 C 180 700, 150 400, 200 -20 L330 -20 C 300 400, 330 700, 320 1100 Z" fill="{trunk}"/>'
            f'<path d="M1620 1100 C 1640 700, 1600 400, 1660 -20 L1790 -20 C 1760 400, 1790 700, 1780 1100 Z" fill="{trunk}"/>')
    return out


s13_bg = mx_forest("dusk") + branch(250, 700, 1720, 640, 54, "#7a5232", True, 13)
save("s13.svg", scene(s13_bg))
lay("s13", "s13_new.svg", badge(960, 120, "BRAND-NEW: NOVEMBER 2026!", 44, "#ffd23f", w=680), on_word="november", bob=4)
char("s13", "s13_pc.svg", lambda f: dwarf_porcupine_pro(860, 650, 1.15, "day", f, pose="climb"), "happy", bob=3, period=3.4)
lay("s13", "s13_shy.svg", badge(330, 300, "SHY", 44, "#ffffff", w=150), on_word="shy", bob=4)
lay("s13", "s13_trees.svg", badge(330, 400, "LIVES IN TREES", 40, "#b9f6ca", w=360), on_word="lives", bob=4, phase=0.5)
lay("s13", "s13_night.svg", badge(330, 500, "OUT AT NIGHT", 40, "#c9d2ff", w=330), on_word="comes", bob=4, phase=1)
lay("s13", "s13_mex.svg", badge(1440, 820, "MEXICO: RESCUED PORCUPINES", 36, "#ffffff", w=640), on_word="mexico", bob=4)
idea = (pro_bubble(1430, 560, "IDEA: SHINE A UV LIGHT!", 46)
        + f'<circle cx="1730" cy="500" r="40" fill="#fff6a6" stroke="{INK}" stroke-width="6"/><rect x="1715" y="536" width="30" height="26" rx="6" fill="#b8bfd8" stroke="{INK}" stroke-width="5"/>')
lay("s13", "s13_idea.svg", idea, on_word="idea", bob=6)
ambient("s13", "motes")

# ================================================================ s14 every porcupine glowed: head greenish blue, quills green with blue tips (yellow feet still hidden)
s14_bg = uv_room("#3a1a8a", "#0a0420", (0.5, 0.4)) + f'<rect x="0" y="880" width="1920" height="200" fill="#1e0e40"/><path d="M0 880 H1920" stroke="#5a3aa0" stroke-width="6"/>'
s14_bg += uv_beam(-40, 120, 24, 1300, 14, 200, "#b98cff", 0.35)
save("s14.svg", scene(s14_bg))
char("s14", "s14_pc.svg", lambda f: dwarf_porcupine_pro(860, 880, 1.25, "uv", f, feet_glow=False), "happy", bob=3, period=3.4)
lay("s14", "s14_every.svg", pro_label(960, 210, "EVERY ONE GLOWED!", 96, "#ffd23f"), on_word="every", bob=4)
lay("s14", "s14_head.svg", badge(1430, 330, "HEAD: GREENISH BLUE", 40, TEAL, w=480), on_word="heads", bob=4)
q_day = '<path d="M0 0 L120 0" stroke="#f2e08a" stroke-width="16" stroke-linecap="round"/><path d="M120 0 L170 0" stroke="#8a5a2a" stroke-width="14" stroke-linecap="round"/>'
q_uv = neon('<path d="M0 0 L120 0" stroke="#9dff6a" stroke-width="16" stroke-linecap="round"/><path d="M120 0 L170 0" stroke="#5ab8ff" stroke-width="14" stroke-linecap="round"/>', "#6dff8a", 10, 0.9)
quills = (f'<rect x="1260" y="470" width="420" height="300" rx="30" fill="#ffffff" opacity="0.12" stroke="#ffffff" stroke-width="4"/>'
          f'<g transform="translate(1300 560) rotate(-10)">{q_day}</g><g transform="translate(1300 700) rotate(-10)">{q_uv}</g>'
          + badge(1580, 545, "DAYLIGHT", 30, "#f2e08a", w=180) + badge(1580, 685, "UV LIGHT", 30, "#9dff6a", w=180))
lay("s14", "s14_quills.svg", quills + badge(1470, 830 - 20, "QUILLS: GREEN + BLUE TIPS", 36, "#9dff6a", w=560), on_word="quills", bob=3, phase=1)
ambient("s14", "motes")

# ================================================================ q3 quiz picture: which part glowed yellow? (porcupine in daylight colours, nothing glowing)
q3_bg = mx_forest("dusk") + (f'<path d="M-20 880 C 500 850, 1300 870, 1940 860 V1100 H-20 Z" fill="#6a8a4a"/>'
                             + "".join(leaf_pro(x_, y_, 0.6, c_, r_) for x_, y_, c_, r_ in ((300, 900, "#e0782c", 20), (1500, 910, "#c8a03a", -30), (1700, 890, "#e0782c", 60))))
save("q3.svg", scene(q3_bg, dwarf_porcupine_pro(900, 880, 1.15, "day", "curious", look=(-4, -2)), question(1520, 360, 240),
                     pro_label(560, 220, "WHICH PART?", 100, "#fff04a")))

# ================================================================ s15 night walks with a UV flashlight: wild porcupines glowing in the treetops, found 20 times
s15_bg = night_forest_pro(15, 920, "uv", moon=True)
s15_bg += branch(200, 380, 820, 330, 38, "#3a2a5a", False, 151) + branch(1100, 300, 1760, 360, 38, "#3a2a5a", False, 152) + branch(700, 640, 1300, 600, 34, "#3a2a5a", False, 153)
save("s15.svg", scene(s15_bg))
lay("s15", "s15_walk.svg", badge(330, 540, "NIGHT WALKS", 46, UVC, w=340), on_word="night", bob=4)
lay("s15", "s15_beam.svg", uv_flashlight_pro(300, 1000, 0.8, -55, True, 900) + uv_flashlight_pro(1640, 1000, 0.8, -125, True, 900),
    on_word="flashlight", bob=2, period=4)
lay("s15", "s15_p1.svg", dwarf_porcupine_pro(520, 360, 0.42, "uv", "happy", pose="climb"), on_word="glowing", bob=3)
lay("s15", "s15_p2.svg", dwarf_porcupine_pro(1420, 330, 0.42, "uv", "joy", pose="climb", flip=True), on_word="glowing", delay=0.3, bob=3, phase=0.8)
lay("s15", "s15_p3.svg", dwarf_porcupine_pro(1000, 620, 0.36, "uv", "happy", pose="climb"), on_word="glowing", delay=0.6, bob=3, phase=1.6)
lay("s15", "s15_feet.svg", badge(1000, 760, "YELLOW HANDS + FEET!", 40, "#fff04a", w=520), on_word="treetops", bob=4)
lay("s15", "s15_20.svg", pro_label(960, 260, "FOUND 20 TIMES!", 84, "#ffd23f"), on_word="twenty", bob=4)
ambient("s15", "motes")

# ================================================================ s16 why do they glow? Scientists don't know yet: see each other? hide? no job at all?
s16_bg = violet_sky(161, 120)
save("s16.svg", scene(s16_bg))
lay("s16", "s16_q.svg", question(960, 520, 360, "#ffd23f"), pulse=0.05, pulse_period=1.6, anchor=[0.5, 0.42])
lay("s16", "s16_know.svg", pro_label(960, 210, "SCIENTISTS DON'T KNOW YET!", 84, "#ffffff"), on_word="know", bob=4)
see = icon_disc(380, 470, 170, '<rect x="210" y="300" width="340" height="340" fill="#1a0c3a"/>'
                + squirrel_pro(300, 600, 0.36, "flying", "uv", "happy") + squirrel_pro(470, 600, 0.36, "flying", "uv", "joy", flip=True)
                + glossy_heart(385, 400, 0.35), fill="#1a0c3a", ring=PINK)
lay("s16", "s16_see.svg", see + badge(380, 700, "SEE EACH OTHER?", 36, PINK, w=380), on_word="spot", bob=5)
hide = icon_disc(1540, 470, 170, '<rect x="1370" y="300" width="340" height="340" fill="#0e2a1a"/>'
                 + tree_frog_pro(1540, 590, 0.5, "uv", "wink") + big_leaf(1380, 640, 0.9, -30, "#1f6a3a") + big_leaf(1710, 620, 0.8, 210, "#1f6a3a"),
                 fill="#0e2a1a", ring=LIME)
lay("s16", "s16_hide.svg", hide + badge(1540, 700, "HIDE?", 36, LIME, w=180), on_word="hide", bob=5, phase=1)
nojob = icon_disc(960, 820 - 40, 120, '<rect x="840" y="660" width="240" height="240" fill="#0a2a3a"/>'
                  + platypus_pro(950, 840, 0.3, "uv", "calm", shadow=False), fill="#0a2a3a", ring=TEAL)
lay("s16", "s16_nojob.svg", nojob + badge(1250, 780, "NO JOB AT ALL?", 36, TEAL, w=340), on_word="job", bob=4, phase=0.5)
lay("s16", "s16_zoomy.svg", zoomy_pro(1700, 860 - 60, 0.42, rot=-16, face="joy"), on_word="kid", bob=10, period=2.4)
ambient("s16", "sparkles")

# ================================================================ q4 would you rather: glow pink like a flying squirrel, or yellow hands and feet like the porcupine?
q4_left = uv_room("#6a1a8a", "#12062e", (0.5, 0.5)) + glow_stars(30, 171, 900)
q4_right = uv_room("#1a4a6a", "#061a26", (0.5, 0.5)) + glow_stars(30, 172, 900)
save("q4.svg", scene('<clipPath id="L"><rect width="960" height="1080"/></clipPath><clipPath id="R"><rect x="960" width="960" height="1080"/></clipPath>'
                     f'<g clip-path="url(#L)">{q4_left}{squirrel_pro(500, 860, 0.95, "flying", "uv", "joy")}</g>'
                     f'<g clip-path="url(#R)">{q4_right}{dwarf_porcupine_pro(1400, 860, 1.05, "uv", "joy")}</g>'
                     '<rect x="952" y="0" width="16" height="1080" fill="#ffffff"/>',
                     pro_label(480, 170, "GLOW PINK", 96, PINK), pro_label(1440, 170, "YELLOW HANDS + FEET", 66, "#fff04a")))

# ================================================================ s18 recap: light them all up one more time
s18_bg = violet_sky(181, 110)
save("s18.svg", scene(s18_bg))
RECAP = [
    ("squirrel", "#2a0a3a", PINK, squirrel_pro(0, 110, 0.42, "flying", "uv", "joy"), "PINK"),
    ("platypus", "#062a3a", TEAL, platypus_pro(-20, 40, 0.3, "uv", "joy", shadow=False), "BLUE-GREEN"),
    ("puffin", "#160a30", "#7dffd2", f'<g transform="scale(1.5) translate(-40 165)">{puffin_pro(0, 0, 0.5, "uv", "happy", shadow=False)}</g>', "GLOWING BILL"),
    ("frog", "#0e2a1a", LIME, tree_frog_pro(0, 80, 0.48, "uv", "joy", shadow=False), "GREEN"),
    ("porcupine", "#0a1a3a", "#fff04a", dwarf_porcupine_pro(-30, 100, 0.42, "uv", "joy", shadow=False), "GREEN, BLUE + YELLOW"),
]
for k, (word, fillc, ring, inner, lab) in enumerate(RECAP):
    x = 350 + k * 305
    y = 490 + (60 if k % 2 else 0)
    lay("s18", f"s18_i{k + 1}.svg", icon_disc(x, y, 140, f'<rect x="{x - 160}" y="{y - 160}" width="320" height="320" fill="{fillc}"/>'
                                              f'<g transform="translate({x} {y})">{inner}</g>', fill=fillc, ring=ring)
        + badge(x + (30 if k == 4 else 0), y + 200, lab, 30 if len(lab) < 14 else 26, ring, w=max(190, len(lab) * 20)), on_word=word, bob=5, period=3.0, phase=k * 0.4)
lay("s18", "s18_title.svg", pro_label(960, 210, "GLOW CHECK!", 100, "#ffd23f"), bob=4)
ambient("s18", "sparkles")

# ================================================================ s19 goodbye: everyone glowing on a hill at night, waiting for the right light
s19_bg = violet_sky(191, 120) + moon_pro(1650, 170, 70)
s19_bg += ('<path d="M-20 820 C 400 700, 1400 700, 1940 820 V1100 H-20 Z" fill="#1e3a4a"/>'
           '<path d="M-20 900 C 600 860, 1300 870, 1940 900 V1100 H-20 Z" fill="#14283a"/>')
s19_bg += uv_beam(-60, 120, 26, 1600, 10, 240, "#b98cff", 0.3)
save("s19.svg", scene(s19_bg))
lay("s19", "s19_a.svg", squirrel_pro(330, 800, 0.5, "flying", "uv", "joy"), bob=4)
lay("s19", "s19_b.svg", platypus_pro(700, 790, 0.42, "uv", "happy"), bob=4, phase=0.6)
lay("s19", "s19_c.svg", puffin_pro(1000, 770, 0.55, "uv", "joy"), bob=4, phase=1.2)
lay("s19", "s19_d.svg", tree_frog_pro(1260, 780, 0.5, "uv", "joy"), bob=4, phase=1.8)
lay("s19", "s19_e.svg", dwarf_porcupine_pro(1580, 800, 0.5, "uv", "joy"), bob=4, phase=2.4)
lay("s19", "s19_zoomy.svg", zoomy_pro(430, 330, 0.5, rot=-12, face="joy"), move=[300, -60], bob=8, period=2.6)
lay("s19", "s19_right.svg", pro_label(1060, 260, "HIDDEN COLORS!", 96, "#ffd23f"), on_word="hiding", bob=4)
ambient("s19", "sparkles")

# ================================================================ thumbnail: a flying squirrel glowing pink in a UV beam (text goes on the left)
tb = night_forest_pro(201, 920, "uv", moon=False) + uv_beam(-80, 980, -24, 1400, 16, 260, "#c9a6ff", 0.55)
save("thumb.svg", scene(tb, tree_frog_pro(1260, 900, 0.55, "uv", "joy"), squirrel_pro(860, 900, 1.2, "flying", "uv", "happy", look=(-4, 2)),
                        sparkle(1250, 300, 36), sparkle(520, 260, 28), sparkle(1350, 640, 24)))

with open(os.path.join(HERE, "layers.json"), "w") as f:
    json.dump(LAYERS, f, indent=1)
print("art written:", len(os.listdir(OUT)), "files")
