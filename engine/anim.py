"""Living pictures: animated layers and ambient effects on top of an illustration scene.

A scene's `svg` is the background. Optional `layers` are extra SVGs on the same 1920x1080 canvas with a
transparent background (a character, a speech bubble, a glowing heart). Each layer moves on its own,
so a picture never feels like a still slide:

    "layers": [{"svg": "s01_octo.svg", "bob": 14, "period": 3.4, "sway": 1.5, "anchor": [0.5, 0.45],
                "blink": "s01_octo_blink.svg", "depth": 1.1}]

Layer keys (all optional except svg):
  bob      px up/down (design px)          period  seconds per bob (default 3.2)
  sway     degrees of gentle rocking       anchor  [x, y] 0..1 centre for sway/scale/pulse
  breathe  0.2 = smooth 20 % grow/shrink each period
  pulse    0.05 = 5 % heartbeat            pulse_period  seconds (default 0.9)
  grow     [s0, s1] scale over the scene   move    [dx, dy] design px over the scene
  fade     [a0, a1] opacity over the scene, or [a0, a1, from, to] with from/to in 0..1 of the scene
  twinkle  0..1 opacity flicker (twinkle_period, default 1.1 s)            pop     seconds: pops in (springy) at that time
  on_word  pops in when the narrator says this word (+ delay seconds); "three#2" = its 2nd time
  blink    svg shown for 0.14 s every ~3.7 s (closed eyes)
  depth    parallax against the camera (1 = glued to the background, 1.15 = closer)
  phase    seconds, offsets the cycles so two layers never move in lockstep

`ambient`: a list (or one name) of "bubbles", "rays", "motes", "snow", "sparkles", "confetti".
In a sung scene (s["beat"] set) characters (layers with a blink and a bob) hop on every beat with squash and stretch.
Everything is a pure function of time, so parallel render workers agree frame for frame.
"""
from __future__ import annotations

import functools
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from . import draw as D

DW, DH = 1920, 1080


def layer_width(out_w):
    return 2880 if out_w > 1500 else 2160


@functools.lru_cache(maxsize=24)
def layer_image(path, width):
    """Rasterise a transparent layer, crop it to its visible pixels, return (premultiplied image, ox, oy, k)."""
    im = Image.open(D.rasterize(path, width, alpha=True)).convert("RGBA")
    bbox = im.getchannel("A").getbbox()
    if not bbox:
        return None
    pad = 6
    bbox = (max(0, bbox[0] - pad), max(0, bbox[1] - pad), min(im.width, bbox[2] + pad), min(im.height, bbox[3] + pad))
    return im.crop(bbox).convert("RGBa"), bbox[0], bbox[1], im.width / DW


def view(motion, p, focus, out_w, out_h, camera, depth=1.0):
    """The camera window in 0..1 design units: (left, top, vw, vh). Same maths as render._kenburns."""
    scale, cx, cy = camera(motion, p)
    if focus:
        cx = cx + (focus[0] - 0.5) * (1 - 1 / scale)
        cy = cy + (focus[1] - 0.5) * (1 - 1 / scale)
    if out_w / out_h >= DW / DH:
        vw = 1 / scale
        vh = vw * (DW / DH) / (out_w / out_h)
    else:
        vh = 1 / scale
        vw = vh * (DH / DW) * (out_w / out_h)
    cx = D.clamp(cx, vw / 2, 1 - vw / 2)
    cy = D.clamp(cy, vh / 2, 1 - vh / 2)
    if depth != 1.0:
        f = scale ** (depth - 1.0)
        cx = 0.5 + (cx - 0.5) * depth
        cy = 0.5 + (cy - 0.5) * depth
        vw, vh = vw / f, vh / f
    return cx - vw / 2, cy - vh / 2, vw, vh


def _beat(x):
    """Heartbeat curve 0..1: a quick double thump, then rest."""
    x = x % 1.0
    return max(math.exp(-((x - 0.08) / 0.05) ** 2), 0.6 * math.exp(-((x - 0.28) / 0.05) ** 2))


def layer_state(L, lt, dur):
    """(dx, dy, angle_deg, scale, alpha, use_blink) for a layer at local time lt."""
    ph = float(L.get("phase", 0.0))
    period = float(L.get("period", 3.2))
    p = D.smooth(D.clamp(lt / max(dur, 0.1)))
    dx, dy = 0.0, 0.0
    if L.get("bob"):
        dy += float(L["bob"]) * math.sin(2 * math.pi * (lt + ph) / period)
        dx += float(L["bob"]) * 0.35 * math.sin(2 * math.pi * (lt + ph) / (period * 1.7))
    ang = float(L.get("sway", 0.0)) * math.sin(2 * math.pi * (lt + ph) / (period * 1.3))
    sc = 1.0
    if L.get("pulse"):
        sc *= 1.0 + float(L["pulse"]) * _beat((lt + ph) / float(L.get("pulse_period", 0.9)))
    if L.get("breathe"):
        sc *= 1.0 + float(L["breathe"]) * math.sin(2 * math.pi * (lt + ph) / period)
    if L.get("grow"):
        g0, g1 = L["grow"]
        sc *= g0 + (g1 - g0) * p
    if L.get("move"):
        mx, my = L["move"]
        dx += mx * p
        dy += my * p
    alpha = 1.0
    if L.get("fade"):
        f = L["fade"]
        a0, a1 = f[0], f[1]
        t0, t1 = (f[2], f[3]) if len(f) >= 4 else (0.0, 1.0)
        q = D.smooth(D.clamp((lt / max(dur, 0.1) - t0) / max(t1 - t0, 1e-3)))
        alpha = a0 + (a1 - a0) * q
    if L.get("twinkle"):
        alpha *= 1.0 - float(L["twinkle"]) * (0.5 + 0.5 * math.sin(2 * math.pi * (lt + ph) / float(L.get("twinkle_period", 1.1))))
    if L.get("pop") is not None:
        k = D.ease_out_back((lt - float(L["pop"])) / 0.45)
        if lt < float(L["pop"]):
            return dx, dy, ang, 0.0, 0.0, False
        sc *= max(0.0, k)
    blink = False
    if L.get("blink_path"):
        every = 3.7 + (ph % 1.3)
        blink = ((lt + ph + 1.1) % every) < 0.14
    return dx, dy, ang, sc, D.clamp(alpha), blink


def draw_layers(img, s, lt, dur, p, out_w, out_h, camera):
    beat = s.get("beat")
    for L in s.get("layers") or []:
        dance = bool(beat and (L.get("blink") or "_leo" in L.get("svg", "")) and L.get("bob"))
        if dance:  # characters hop on every beat of the song instead of floating
            dx, dy, ang, sc, alpha, blink = layer_state(dict(L, bob=0), lt, dur)
        else:
            dx, dy, ang, sc, alpha, blink = layer_state(L, lt, dur)
        if sc <= 0.01 or alpha <= 0.01:
            continue
        sx = sy = 1.0
        if dance:
            u = (lt / beat) % 1.0  # everyone on the beat
            hop = math.sin(math.pi * u)
            dy -= float(L["bob"]) * 1.5 * hop
            land = max(0.0, 1 - u / 0.18) if u < 0.18 else 0.0       # squash just after landing
            stretch = hop * 0.035                                       # stretch in the air
            sy = 1 - 0.07 * land + stretch
            sx = 1 + 0.06 * land - stretch * 0.6
        path = L["blink_path"] if blink else L["svg_path"]
        li = layer_image(path, layer_width(out_w))
        if not li:
            continue
        src, ox, oy, k = li
        left, top, vw, vh = view(s.get("motion", "zoom_in"), p, s.get("focus"), out_w, out_h, camera,
                                 float(L.get("depth", 1.0)))
        if dance:  # squash and stretch around the feet
            ax, ay = (ox + src.width / 2) / k, (oy + src.height) / k
        elif L.get("anchor"):
            ax, ay = L["anchor"][0] * DW, L["anchor"][1] * DH
        else:  # no anchor: grow, pop and sway around the layer's own centre
            ax, ay = (ox + src.width / 2) / k, (oy + src.height / 2) / k
        N = np.array([[1 / k, 0, ox / k], [0, 1 / k, oy / k], [0, 0, 1.0]])
        c, si = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        Lm = (np.array([[1, 0, ax + dx], [0, 1, ay + dy], [0, 0, 1.0]]) @
              np.array([[c * sc * sx, -si * sc * sy, 0], [si * sc * sx, c * sc * sy, 0], [0, 0, 1.0]]) @
              np.array([[1, 0, -ax], [0, 1, -ay], [0, 0, 1.0]]))
        C = np.array([[out_w / (vw * DW), 0, -left * out_w / vw], [0, out_h / (vh * DH), -top * out_h / vh], [0, 0, 1.0]])
        F = C @ Lm @ N
        w, h = src.size
        corners = F @ np.array([[0, w, 0, w], [0, 0, h, h], [1, 1, 1, 1.0]])
        x0, y0 = max(0, int(math.floor(corners[0].min()))), max(0, int(math.floor(corners[1].min())))
        x1, y1 = min(out_w, int(math.ceil(corners[0].max()))), min(out_h, int(math.ceil(corners[1].max())))
        if x1 - x0 < 2 or y1 - y0 < 2:
            continue
        inv = np.linalg.inv(F) @ np.array([[1, 0, x0], [0, 1, y0], [0, 0, 1.0]])
        piece = src.transform((x1 - x0, y1 - y0), Image.AFFINE, tuple(inv[:2].reshape(-1)), Image.BICUBIC)
        piece = piece.convert("RGBA")
        if alpha < 0.999:
            a = piece.getchannel("A").point(lambda v, f=alpha: int(v * f))
            piece.putalpha(a)
        img.alpha_composite(piece, (x0, y0))


# ------------------------------------------------------------------ ambient effects

def _names(s):
    a = s.get("ambient") or []
    return [a] if isinstance(a, str) else list(a)


@functools.lru_cache(maxsize=8)
def _ray_masks(seed, w, h):
    rng = np.random.default_rng(seed)
    out = []
    for _ in range(2):
        m = Image.new("L", (w // 4, h // 4), 0)
        d = ImageDraw.Draw(m)
        for _ in range(4):
            x = rng.uniform(-0.1, 1.0) * w / 4
            bw = rng.uniform(0.03, 0.08) * w / 4
            sk = rng.uniform(0.15, 0.35) * w / 4
            d.polygon([(x, 0), (x + bw, 0), (x + bw + sk, h / 4), (x + sk - bw * 0.6, h / 4)], fill=int(rng.uniform(40, 70)))
        m = m.filter(ImageFilter.GaussianBlur(w / 160))
        # fade the shafts out towards the bottom
        grad = Image.linear_gradient("L").resize(m.size)
        m = Image.composite(Image.new("L", m.size, 0), m, grad)
        out.append(m.resize((w, h), Image.BILINEAR))
    return out


def draw_ambient(img, s, lt, out_w, out_h, front=True):
    """Back pass: light shafts behind the characters. Front pass: bubbles, motes, snow, sparkles."""
    names = _names(s)
    if not names:
        return
    if not front:
        names = [n for n in names if n == "rays"]
    else:
        names = [n for n in names if n != "rays"]
    f = out_w / DW
    seed = int(s.get("index", 0)) * 17 + 5
    if "rays" in names:
        for i, m in enumerate(_ray_masks(seed, out_w, out_h)):
            k = 0.55 + 0.45 * math.sin(lt * 0.9 + i * math.pi)
            a = m.point(lambda v, k=k: int(v * k))
            layer = Image.new("RGBA", (out_w, out_h), (255, 255, 240, 0))
            layer.putalpha(a)
            img.alpha_composite(layer)
    ov = None

    def overlay():
        nonlocal ov
        if ov is None:
            ov = Image.new("RGBA", (out_w, out_h), (0, 0, 0, 0))
        return ov

    rng = np.random.default_rng(seed)
    if "bubbles" in names:
        d = ImageDraw.Draw(overlay())
        for _ in range(16):
            x0, y0 = rng.uniform(40, DW - 40), rng.uniform(0, DH + 200)
            r = rng.uniform(5, 19)
            sp = rng.uniform(55, 120) * (0.6 + r / 25)
            ph = rng.uniform(0, 6.28)
            y = (y0 - lt * sp) % (DH + 200) - 100
            x = x0 + 14 * math.sin(lt * 1.6 + ph)
            X, Y, R = x * f, y * f, r * f
            d.ellipse((X - R, Y - R, X + R, Y + R), fill=(255, 255, 255, 38), outline=(255, 255, 255, 150),
                      width=max(1, int(2.5 * f)))
            d.ellipse((X - R * 0.5, Y - R * 0.55, X - R * 0.1, Y - R * 0.15), fill=(255, 255, 255, 190))
    if "motes" in names:
        d = ImageDraw.Draw(overlay())
        for _ in range(38):
            x0, y0 = rng.uniform(0, DW), rng.uniform(0, DH)
            sp, ph = rng.uniform(6, 18), rng.uniform(0, 6.28)
            r = rng.uniform(1.6, 3.6)
            x = (x0 + lt * sp) % DW
            y = y0 + 10 * math.sin(lt * 0.7 + ph)
            a = int(60 + 120 * (0.5 + 0.5 * math.sin(lt * 2.2 + ph)))
            X, Y, R = x * f, y * f, r * f
            d.ellipse((X - R, Y - R, X + R, Y + R), fill=(255, 255, 230, a))
    if "snow" in names:
        d = ImageDraw.Draw(overlay())
        for _ in range(70):
            x0, y0 = rng.uniform(0, DW), rng.uniform(0, DH + 60)
            r = rng.uniform(2.5, 8)
            sp, ph = rng.uniform(40, 90) * (r / 5), rng.uniform(0, 6.28)
            y = (y0 + lt * sp) % (DH + 60) - 30
            x = x0 + 22 * math.sin(lt * 0.9 + ph)
            X, Y, R = x * f, y * f, r * f
            d.ellipse((X - R, Y - R, X + R, Y + R), fill=(255, 255, 255, int(150 + r * 10)))
    if "confetti" in names:
        d = ImageDraw.Draw(overlay())
        cols = [(255, 90, 110), (255, 210, 63), (56, 200, 255), (120, 220, 120), (190, 130, 255), (255, 150, 60)]
        for i in range(34):
            x0, y0 = rng.uniform(0, DW), rng.uniform(-200, DH)
            sp, ph = rng.uniform(70, 140), rng.uniform(0, 6.28)
            y = (y0 + lt * sp) % (DH + 200) - 100
            x = x0 + 30 * math.sin(lt * 1.3 + ph)
            ang = lt * rng.uniform(2, 5) + ph
            w_, h_ = 13 * f, 24 * f * abs(math.cos(ang * 0.7))
            X, Y = x * f, y * f
            c_, s_ = math.cos(ang), math.sin(ang)
            pts = [(X + c_ * px - s_ * py, Y + s_ * px + c_ * py) for px, py in
                   ((-w_, -h_ / 2 - 1), (w_, -h_ / 2 - 1), (w_, h_ / 2 + 1), (-w_, h_ / 2 + 1))]
            d.polygon(pts, fill=cols[i % len(cols)] + (230,))
    if "sparkles" in names:
        d = ImageDraw.Draw(overlay())
        for _ in range(14):
            x, y = rng.uniform(80, DW - 80), rng.uniform(60, DH - 260)
            ph, per = rng.uniform(0, 6.28), rng.uniform(1.4, 2.6)
            k = max(0.0, math.sin(2 * math.pi * lt / per + ph)) ** 3
            if k < 0.05:
                continue
            R = (10 + 16 * k) * f
            X, Y = x * f, y * f
            col = (255, 250, 200, int(230 * k))
            d.polygon([(X, Y - R), (X + R * 0.22, Y - R * 0.22), (X + R, Y), (X + R * 0.22, Y + R * 0.22),
                       (X, Y + R), (X - R * 0.22, Y + R * 0.22), (X - R, Y), (X - R * 0.22, Y - R * 0.22)], fill=col)
    if ov is not None:
        img.alpha_composite(ov)


def svgs(s):
    """Every extra SVG path a scene's layers need (for pre-rasterising before the render workers fork)."""
    out = []
    for L in s.get("layers") or []:
        for k in ("svg_path", "blink_path"):
            if L.get(k):
                out.append(L[k])
    return out


# ------------------------------------------------------------------ the storybook finish

@functools.lru_cache(maxsize=4)
def _finish_overlay(w, h):
    """A warm vignette and a fixed paper grain: the picture reads as a printed picture book, not a flat screen."""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)
    vig = np.clip((r - 0.62) / 0.75, 0, 1) ** 1.6 * 70
    rng = np.random.default_rng(11)
    grain = rng.normal(0, 1, (h // 2 + 1, w // 2 + 1)).repeat(2, 0).repeat(2, 1)[:h, :w]
    a = np.clip(vig + np.abs(grain) * 2.2, 0, 255).astype(np.uint8)
    rgb = np.empty((h, w, 3), np.uint8)
    rgb[..., 0], rgb[..., 1], rgb[..., 2] = 70, 40, 30          # warm brown edges
    light = grain > 2.6                                            # a few light paper fibres
    rgb[light] = (255, 250, 235)
    return Image.fromarray(np.dstack([rgb, a]), "RGBA")


def finish(img):
    w, h = img.size
    img.alpha_composite(_finish_overlay(w, h))
    return img
