"""Drawing helpers shared by the video, the Short and the thumbnail."""
from __future__ import annotations

import functools
import hashlib
import math
import os
import subprocess

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from .core import BUILD, FONTS

FONT_FILES = {
    "title": "LuckiestGuy-Regular.ttf",
    "black": "Poppins-Black.ttf",
    "bold": "Poppins-ExtraBold.ttf",
    "semi": "Poppins-SemiBold.ttf",
}

PALETTES = [  # bright, friendly, high contrast against white text with a dark outline
    {"bg1": "#2B59FF", "bg2": "#7B2FF7", "accent": "#FFD23F"},
    {"bg1": "#00B4D8", "bg2": "#0077B6", "accent": "#FFB703"},
    {"bg1": "#FF6B6B", "bg2": "#C9184A", "accent": "#FFE66D"},
    {"bg1": "#06D6A0", "bg2": "#118AB2", "accent": "#FFD166"},
    {"bg1": "#FF9F1C", "bg2": "#F3722C", "accent": "#FFFFFF"},
    {"bg1": "#9B5DE5", "bg2": "#F15BB5", "accent": "#FEE440"},
]
OPTION_COLORS = ["#3A86FF", "#FF006E", "#FB5607", "#8338EC"]
GREEN, YELLOW, INK = (34, 197, 94), (255, 210, 63), (20, 22, 40)


def hex2rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


@functools.lru_cache(maxsize=64)
def font(kind, size):
    return ImageFont.truetype(os.path.join(FONTS, FONT_FILES[kind]), int(size))


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease_out_cubic(t):
    t = clamp(t)
    return 1 - (1 - t) ** 3


def ease_out_back(t):
    t = clamp(t)
    c1 = 1.70158
    c3 = c1 + 1
    return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2


def smooth(t):
    t = clamp(t)
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ SVG

RASTER = os.path.join(BUILD, "raster")


def rasterize(svg_path, width, alpha=False):
    """SVG -> PNG at `width` pixels wide (cached on disk). rsvg-convert renders without network.
    alpha=True keeps the transparent background (animated layers)."""
    os.makedirs(RASTER, exist_ok=True)
    h = hashlib.sha1(open(svg_path, "rb").read()).hexdigest()[:16]
    out = os.path.join(RASTER, f"{h}_{width}{'_a' if alpha else ''}.png")
    if not os.path.exists(out):
        tmp = f"{out}.{os.getpid()}.part.png"  # per-process temp name: parallel workers never collide
        cmd = ["rsvg-convert", "-w", str(width)] + ([] if alpha else ["-b", "white"]) + ["-o", tmp, svg_path]
        subprocess.run(cmd, check=True, capture_output=True, timeout=240)
        os.replace(tmp, out)
    return out


@functools.lru_cache(maxsize=12)
def load_rgb(path):
    return Image.open(path).convert("RGB")


@functools.lru_cache(maxsize=12)
def load_rgba(path):
    return Image.open(path).convert("RGBA")


# ------------------------------------------------------------------ text

def wrap(text, fnt, max_w):
    """Greedy word wrap; an explicit newline in the text always starts a new line."""
    d = ImageDraw.Draw(Image.new("L", (8, 8)))
    lines = []
    for para in text.split("\n"):
        cur = ""
        for w in para.split():
            t = (cur + " " + w).strip()
            if d.textlength(t, font=fnt) <= max_w or not cur:
                cur = t
            else:
                lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
    return lines


@functools.lru_cache(maxsize=512)
def text_image(text, kind, size, fill=(255, 255, 255), stroke=0, stroke_fill=INK, max_w=None,
               align="center", line_gap=0.0, shadow=True):
    """Rendered (wrapped) text as an RGBA image with optional outline and soft drop shadow.

    Heights come from the font's ascent/descent, not the ink box, so words rendered separately
    (the karaoke captions) all sit on the same baseline."""
    fnt = font(kind, size)
    lines = wrap(text, fnt, max_w) if max_w else [text]
    d = ImageDraw.Draw(Image.new("L", (8, 8)))
    asc, desc = fnt.getmetrics()
    lh = (asc + desc) * (1 + line_gap)
    widths = [d.textlength(ln, font=fnt) for ln in lines]
    pad = 12 + stroke
    w = int(max(widths)) + 2 * pad
    h = int(asc + desc + lh * (len(lines) - 1)) + 2 * pad
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dr = ImageDraw.Draw(img)
    for i, ln in enumerate(lines):
        x = (w - widths[i]) / 2 if align == "center" else pad
        dr.text((x, pad + i * lh), ln, font=fnt, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill)
    if shadow:
        a = img.split()[3]
        sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
        sh.putalpha(a.point(lambda v: int(v * 0.45)).filter(ImageFilter.GaussianBlur(max(2, size // 18))))
        base = Image.new("RGBA", (w + 8, h + 10), (0, 0, 0, 0))
        base.alpha_composite(sh, (6, 9))
        base.alpha_composite(img, (0, 0))
        img = base
    return img


def fit_text(text, kind, max_w, max_h, start, stroke_ratio=0.0, **kw):
    """Largest size (from `start` down) whose wrapped text fits max_w x max_h."""
    size = start
    while size > 24:
        im = text_image(text, kind, size, stroke=int(size * stroke_ratio), max_w=max_w, **kw)
        if im.width <= max_w + 40 and im.height <= max_h:
            return im
        size -= 6
    return text_image(text, kind, 24, max_w=max_w, **kw)


def paste_center(dst, img, cx, cy, scale=1.0, alpha=1.0):
    if scale <= 0.01 or alpha <= 0.01:
        return
    if abs(scale - 1) > 0.005:
        img = img.resize((max(1, int(img.width * scale)), max(1, int(img.height * scale))), Image.BILINEAR)
    if alpha < 0.999:
        img = img.copy()
        img.putalpha(img.split()[3].point(lambda v: int(v * alpha)))
    x, y = int(cx - img.width / 2), int(cy - img.height / 2)
    if x >= dst.width or y >= dst.height or x + img.width <= 0 or y + img.height <= 0:
        return  # entirely off-canvas (e.g. the mascot before it flies in)
    dst.alpha_composite(img, (max(0, x), max(0, y)), (max(0, -x), max(0, -y)))


@functools.lru_cache(maxsize=32)
def rounded_panel(w, h, r, fill, outline=None, width=0, shadow=True):
    pad = 30 if shadow else 0
    img = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    if shadow:
        sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle((pad, pad + 10, pad + w, pad + h + 10), r, fill=(0, 0, 0, 90))
        img = sh.filter(ImageFilter.GaussianBlur(14))
    ImageDraw.Draw(img).rounded_rectangle((pad, pad, pad + w, pad + h), r, fill=fill, outline=outline, width=width)
    return img


def rounded_image(img, r, border=0, border_fill=(255, 255, 255)):
    w, h = img.size
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=255)
    out = Image.new("RGBA", (w + 2 * border, h + 2 * border), (0, 0, 0, 0))
    if border:
        ImageDraw.Draw(out).rounded_rectangle((0, 0, w + 2 * border - 1, h + 2 * border - 1), r + border,
                                              fill=border_fill + (255,))
    out.paste(img.convert("RGB"), (border, border), mask)
    return out


# ------------------------------------------------------------------ backgrounds

@functools.lru_cache(maxsize=12)
def gradient(w, h, c1, c2):
    a, b = np.array(hex2rgb(c1), float), np.array(hex2rgb(c2), float)
    yy, xx = np.mgrid[0:h, 0:w]
    t = (xx / w * 0.6 + yy / h * 0.4)[..., None]
    g = a * (1 - t) + b * t
    # soft vignette-ish glow in the upper middle
    d = np.sqrt((xx - w * 0.5) ** 2 + (yy - h * 0.35) ** 2) / max(w, h)
    g += (np.exp(-(d / 0.35) ** 2) * 38)[..., None]
    return Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)).convert("RGBA")


def bubbles(img, t, seed, n=9, color=(255, 255, 255)):
    """Floating translucent circles: makes a flat card feel alive without distracting."""
    rng = np.random.default_rng(seed)
    w, h = img.size
    ov = Image.new("RGBA", (w // 2, h // 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for _ in range(n):
        x0, y0 = rng.uniform(0, w // 2), rng.uniform(0, h // 2)
        r = rng.uniform(20, 90)
        sp, ph = rng.uniform(0.15, 0.45), rng.uniform(0, 6.28)
        x = x0 + math.sin(t * sp + ph) * 40
        y = (y0 - t * sp * 30) % (h // 2 + 200) - 100
        d.ellipse((x - r, y - r, x + r, y + r), fill=color + (int(rng.uniform(18, 40)),))
    img.alpha_composite(ov.resize((w, h), Image.BILINEAR))


def confetti(img, t, seed, n=60):
    rng = np.random.default_rng(seed)
    w, h = img.size
    d = ImageDraw.Draw(img)
    cols = [(255, 210, 63), (255, 0, 110), (58, 134, 255), (6, 214, 160), (255, 255, 255)]
    for _ in range(n):
        x0 = rng.uniform(0, w)
        vy, vx = rng.uniform(250, 520), rng.uniform(-60, 60)
        y = -40 + vy * t - 20
        x = x0 + vx * t + math.sin(t * 3 + x0) * 20
        s = rng.uniform(8, 18)
        c = cols[int(rng.integers(len(cols)))]
        if -20 < y < h + 20:
            d.rectangle((x, y, x + s, y + s * 0.5), fill=c + (230,))
