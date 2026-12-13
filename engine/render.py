"""Turns a validated plan into a finished video: voice, timeline, animated scenes, karaoke captions,
original music, transitions, loudness, thumbnail, chapters, captions file and the vertical Short.

Every frame is a pure function of time, so the video is rendered in parallel slices (one encoded
file per slice, same encoder settings) and joined with the concat demuxer without re-encoding.
"""
from __future__ import annotations

import json
import math
import multiprocessing as mp
import os
import re
import subprocess
import time

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

from . import anim as A
from . import sing
from . import draw as D
from . import music
from .core import BUILD, config, log, progress
from .plan import plan_dir

SR = 48000


# ================================================================== timeline

def _phrases(words, offset, max_chars, max_words=7, max_gap=0.35):
    out, cur = [], []
    for i, w in enumerate(words):
        cur.append({"text": w["text"], "start": w["start"] + offset, "end": w["end"] + offset})
        text = " ".join(x["text"] for x in cur)
        nxt = words[i + 1] if i + 1 < len(words) else None
        gap = (nxt["start"] - w["end"]) if nxt else 9
        nxt_len = len(text) + 1 + len(nxt["text"]) if nxt else 0
        if (not nxt or (max_gap < 5 and re.search(r"[.!?;:,]$", w["text"])) or gap > max_gap or len(cur) >= max_words
                or nxt_len > max_chars):
            out.append({"start": cur[0]["start"], "end": cur[-1]["end"], "words": cur})
            cur = []
    return out


class Timeline:
    """Scenes with absolute start/end, voice clips, sound effects and caption phrases."""

    def __init__(self, W, H, fps, vertical=False):
        self.W, self.H, self.fps, self.vertical = W, H, fps, vertical
        self.scenes, self.voice, self.sfx, self.phrases = [], [], [], []
        self.T = config()["video"]["transition_seconds"] if not vertical else 0.35
        self.duration = 0.0
        self.song_spec, self.song_events, self.bar = None, [], None  # song mode (plan["song"])
        self.soundtrack = None  # a finished song file (plan["soundtrack"])

    def add_voice(self, at, audio, words, sung=False):
        self.voice.append((at, audio))
        big = bool(self.song_spec and sung)  # sing-along: a whole sung line on screen at once
        self.phrases += _phrases(words, at, (26 if big else 22) if self.vertical else (46 if big else 34),
                                 (6 if big else 5) if self.vertical else (9 if big else 7), 9.0 if sung else 0.35)


def _fit(audio, words, seconds):
    """Speed a sung line up (pitch kept, at most 1.35x) so it fits its slot on the bar grid."""
    dur = len(audio) / SR
    if dur <= seconds or dur <= 0:
        return audio, words
    f = min(1.35, dur / seconds)
    pcm = audio.astype(np.float32).tobytes()
    out = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                          "-filter:a", f"atempo={f:.4f}", "-f", "f32le", "-"], input=pcm, capture_output=True, check=True).stdout
    a = np.frombuffer(out, dtype=np.float32).copy()
    return a, [dict(w, start=w["start"] / f, end=w["end"] / f) for w in words]


def _sync_layers(s, words, lead, vertical=False):
    """A layer with "on_word": "hearts" pops in when the narrator says that word (falls back to its pop time);
    "three#2" waits for the second time the word is said. In a Short the narration is different, so word-timed
    layers simply pop in one after another at the start."""
    k = 0
    for L in s.get("layers") or []:
        target = (L.get("on_word") or "").lower().strip()
        if not target:
            continue
        if vertical:
            L["pop"] = round(0.25 + 0.12 * k, 3)
            k += 1
            continue
        target, _, nth = target.partition("#")
        nth = int(nth) if nth.isdigit() else 1
        for wd in words:
            if re.sub(r"[^a-z0-9']", "", wd["text"].lower()).startswith(target):
                nth -= 1
                if nth == 0:
                    L["pop"] = round(lead + wd["start"] + float(L.get("delay", 0)), 3)
                    break


def _build_soundtrack(plan, date_iso, vertical=False):
    """A finished song made elsewhere (e.g. ElevenLabs Music): the plan's "soundtrack" is the whole audio, every
    scene says when it starts and ends in it ("t0"/"t1"), and the sung words come from "lines": [[t0, t1, text]]
    (timings from the Listen workflow's speech recogniser), spread over each line by syllables for the captions."""
    cfg = config()
    st = plan["soundtrack"]
    d = plan_dir(date_iso)
    W, H = (1080, 1920) if vertical else (cfg["video"]["width"], cfg["video"]["height"])
    tl = Timeline(W, H, cfg["video"]["fps"], vertical=vertical)
    tl.soundtrack = os.path.join(d, st["file"])
    beat = 60.0 / float(st.get("bpm", 100))
    words = []
    for t0, t1, text in st.get("lines", []):
        toks = text.split()
        weights = [max(1, sing._syllables(re.sub(r"[^\w']", "", w) or "a")) for w in toks]
        tot, acc = float(sum(weights)), 0.0
        for w, k in zip(toks, weights):
            a_ = t0 + (t1 - t0) * acc / tot
            acc += k
            words.append({"text": w, "start": round(a_, 3), "end": round(t0 + (t1 - t0) * acc / tot - 0.02, 3)})
    tl.phrases = []
    for t0, t1, text in st.get("lines", []):
        lw = [w for w in words if t0 - 1e-6 <= w["start"] < t1]
        tl.phrases += _phrases(lw, 0.0, 22 if vertical else 34, 5 if vertical else 7)
    base_pal = D.PALETTES[len(plan.get("topic", "")) % len(D.PALETTES)]
    for i, s in enumerate(plan["scenes"]):
        s = dict(s)
        s["index"] = i
        s["palette"] = {**base_pal, **(plan.get("palette") or {})}
        s["svg_path"] = os.path.join(d, "scenes", s["svg"])
        if s.get("layers"):
            s["layers"] = [dict(L, svg_path=os.path.join(d, "scenes", L["svg"]),
                                blink_path=os.path.join(d, "scenes", L["blink"]) if L.get("blink") else None)
                           for L in s["layers"]]
        s["start"], s["end"] = float(s["t0"]), float(s["t1"])
        s["beat"] = beat
        if s.get("chorus"):
            amb = s.get("ambient") or []
            s["ambient"] = ([amb] if isinstance(amb, str) else list(amb)) + ["confetti"]
        rel = [dict(w, start=w["start"] - s["start"], end=w["end"] - s["start"]) for w in words
               if s["start"] <= w["start"] < s["end"]]
        _sync_layers(s, rel, 0.0, vertical)
        if i > 0:
            tl.sfx.append((max(0.0, s["start"] - 0.12), "whoosh", 0.08))
        tl.scenes.append(s)
    tl.song_spec = {"soundtrack": True}
    tl.duration = float(st.get("seconds") or tl.scenes[-1]["end"])
    return tl


def build(plan, date_iso, synth, vertical=False):
    if plan.get("soundtrack"):
        return _build_soundtrack(plan, date_iso, vertical)
    cfg = config()
    d = plan_dir(date_iso)
    pal_plan = plan.get("palette")
    if vertical:
        tl = Timeline(1080, 1920, cfg["video"]["fps"], vertical=True)
        main = {s["id"]: s for s in plan["scenes"]}
        src = []
        for s in plan["short"]["scenes"]:
            svg = s.get("svg") or main[s["from"]].get("svg")
            m = main.get(s.get("from"), {}) if not s.get("svg") else {}
            src.append({"type": "illustration", "svg": svg, "narration": s["narration"],
                        "motion": s.get("motion") or m.get("motion") or "zoom_in",
                        "layers": s.get("layers") or m.get("layers"), "ambient": s.get("ambient") or m.get("ambient"),
                        "focus": s.get("focus") or m.get("focus"), "fit": s.get("fit"),
                        "sung": s.get("sung"), "dialogue": s.get("dialogue")})
    else:
        tl = Timeline(cfg["video"]["width"], cfg["video"]["height"], cfg["video"]["fps"])
        src = [dict(s) for s in plan["scenes"]]
        if cfg["video"].get("intro_bumper") and len(src) > 1:
            src.insert(1, {"type": "intro", "id": "_intro"})
        o = plan.get("outro") or {}
        src.append({"type": "card", "id": "_outro", "heading": o.get("heading", "See you tomorrow!"),
                    "subheading": o.get("subheading", "Keep wondering!"),
                    "narration": o.get("narration", "That's all for today. See you tomorrow for another adventure!"),
                    "outro": True})
    song = plan.get("song")
    bar = 240.0 / float(song["bpm"]) if song else None
    tl.song_spec, tl.bar = song, bar

    def snap(x):  # song mode: every scene starts on a bar line, so the music and the sung lines stay in time
        return math.ceil(x / bar - 1e-6) * bar if song else x

    sing_hz = {}  # each singing voice's own pitch, measured once so every line is sung in the same octave
    song_center = None
    if song:
        allnotes = [n for tu in (song.get("tunes") or {}).values() for ph in tu.get("phrases") or [] for n, _ in ph
                    if n is not None]
        song_center = float(np.mean(allnotes)) if allnotes else None
    t = 0.0
    prev_sung = False
    for i, s in enumerate(src):
        s = dict(s)
        s["index"] = i
        base_pal = D.PALETTES[(i + len(plan.get("topic", ""))) % len(D.PALETTES)]
        s["palette"] = {**base_pal, **(pal_plan or {}), **(s.get("palette") or {})}
        for key in ("svg", "icon_svg"):
            if s.get(key):
                s[key + "_path"] = os.path.join(d, "scenes", s[key])
        if s.get("layers"):
            s["layers"] = [dict(L, svg_path=os.path.join(d, "scenes", L["svg"]),
                                blink_path=os.path.join(d, "scenes", L["blink"]) if L.get("blink") else None)
                           for L in s["layers"]]
        s["start"] = t
        if i > 0:
            tl.sfx.append((max(0.0, t - 0.12), "whoosh", 0.16))
        lead = 0.12 if i == 0 else 0.4
        if s["type"] == "intro":
            s["end"] = t + 2.6
            tl.sfx.append((t + 0.05, "sparkle", 0.3))
        elif s.get("sung") and song:
            # a sung verse or chorus: one line every `bars` bars, each line starting on a downbeat, over the tune
            sg = s["sung"]
            bpl = int(sg.get("bars", 2))
            # lines start on a downbeat so the tune's chords line up: one bar of music in after a spoken
            # scene, straight in after another sung one
            pick = float(sg.get("pickup", 0.0 if prev_sung else 1.0))
            first = t + pick * bar
            words_rel, line_notes = [], []
            voice = sg.get("voice", "singer")
            phrases = ((song.get("tunes") or {}).get(sg.get("tune", "chorus")) or {}).get("phrases") or []
            sung_mode = song.get("vocal", "sung") == "sung" and phrases
            for k, line in enumerate(sg["lines"]):
                at = first + k * bpl * bar
                a, w = synth(line, voice)
                if sung_mode:
                    # every word on the beat and on the tune's note (engine/sing.py)
                    if voice not in sing_hz:
                        sing_hz[voice] = sing.median_f0(a) or 220.0
                    ph = phrases[k % len(phrases)]
                    a, w, notes = sing.sing_line(a, w, line, ph, bar / 4, int(song.get("root", 60)),
                                                 bpl * 4, voice_hz=sing_hz[voice], center=song_center)
                    dbl = song.get("double", "choir")
                    if dbl:
                        # a second voice sings the same notes in unison, a little softer: a warmer, "group" sound
                        a2, w2 = synth(line, dbl)
                        if dbl not in sing_hz:
                            sing_hz[dbl] = sing.median_f0(a2) or 220.0
                        a2, w2_, _ = sing.sing_line(a2, w2, line, ph, bar / 4, int(song.get("root", 60)), bpl * 4,
                                                    voice_hz=sing_hz[voice], center=song_center)
                        if len(w2_) == len(w):
                            m = min(len(a), len(a2))
                            lag = int(0.012 * SR)  # 12 ms apart, like two singers
                            mix = a.copy()
                            mix[lag:m] += 0.6 * a2[:m - lag]
                            a = (mix / (np.max(np.abs(mix)) or 1) * 0.89).astype(np.float32)
                    line_notes += [(at + nt, n, nb) for nt, n, nb in notes]
                else:
                    at += 0.04
                    a, w = _fit(a, w, bpl * bar - 0.25)
                tl.add_voice(at, a, w, sung=True)
                words_rel += [dict(x, start=x["start"] + at - t, end=x["end"] + at - t) for x in w]
            s["beat"] = bar / 4
            if not vertical and song.get("shots", True):
                s["line_times"] = [first - t + k * bpl * bar for k in range(len(sg["lines"]))]
            if sg.get("tune") == "chorus":
                amb = s.get("ambient") or []
                amb = [amb] if isinstance(amb, str) else list(amb)
                s["ambient"] = amb + (["confetti"] if "confetti" not in amb else [])
            tl.song_events.append({"start": first, "tune": sg.get("tune", "chorus"), "lines": len(sg["lines"]), "bars": bpl,
                                   "notes": line_notes})
            s["end"] = first + len(sg["lines"]) * bpl * bar + 0.5 * bar
            _sync_layers(s, words_rel, 0.0, vertical)
        elif s.get("dialogue"):
            # story lines in several voices (the narrator, Baby Leo...), one after another
            at = t + lead
            words_rel = []
            for k, ln in enumerate(s["dialogue"]):
                if ln.get("sound"):
                    # a real sound in the story (the cow's own moo after "Shh, listen..."): it plays, then the
                    # next line starts (at most `hold` seconds later, so a long tail can ring under it)
                    rec = music.sfx_file(ln["sound"])
                    if rec is not None:
                        tl.sfx.append((at, ln["sound"], float(ln.get("gain", 0.5))))
                        at += min(len(rec) / SR, float(ln.get("hold", 1.8))) + float(ln.get("pause", 0.15))
                    continue
                a, w = synth(ln["text"], ln.get("voice"))
                tl.add_voice(at, a, w)
                words_rel += [dict(x, start=x["start"] + at - t, end=x["end"] + at - t) for x in w]
                at += len(a) / SR + float(ln.get("pause", 0.3))
            s["end"] = at + (0.35 if vertical else 0.5)
            _sync_layers(s, words_rel, 0.0, vertical)
            if s.get("caption_title") or s["type"] == "card":
                tl.sfx.append((t + 0.45, "pop", 0.22))
        elif s["type"] == "quiz":
            a, w = synth(s["narration"])
            tl.add_voice(t + lead, a, w)
            cd_start = t + lead + len(a) / SR + 0.35
            n = int(s.get("countdown", 5))
            s["q_end"], s["cd_start"], s["cd_end"] = t + lead + len(a) / SR, cd_start, cd_start + n
            for k in range(n):
                tl.sfx.append((cd_start + k, "tick", 0.32))
            s["reveal_at"] = cd_start + n + 0.15
            tl.sfx.append((s["reveal_at"], "ding" if s.get("answer") is not None else "pop", 0.32))
            end = s["reveal_at"] + 0.4
            if s.get("reveal"):
                a2, w2 = synth(s["reveal"])
                tl.add_voice(end, a2, w2)
                end += len(a2) / SR
            s["end"] = end + 0.7
        else:
            a, w = synth(s["narration"])
            tl.add_voice(t + lead, a, w)
            s["end"] = t + lead + len(a) / SR + (0.35 if vertical else 0.6)
            _sync_layers(s, w, lead, vertical)
            if s.get("caption_title") or s["type"] == "card":
                tl.sfx.append((t + 0.45, "pop", 0.22))
        if song:
            s["end"] = snap(s["end"])
        for k in ("start", "end"):
            s[k] = round(s[k], 3)
        tl.scenes.append(s)
        prev_sung = bool(s.get("sung") and song)
        t = s["end"]
    tl.duration = t + (0.4 if vertical else 1.2)
    if song:
        tl.duration = snap(t) + 2 * bar
    return tl


# ================================================================== scene drawing

def _illustration_source(s, W):
    return D.load_rgb(D.rasterize(s["svg_path"], W * 2))


def _camera(motion, p):
    """(scale, cx, cy) in 0..1 image coordinates for progress p (0..1, already eased)."""
    z = 0.12
    return {
        "zoom_in": (1.0 + z * p, 0.5, 0.5),
        "zoom_out": (1.0 + z * (1 - p), 0.5, 0.5),
        "pan_left": (1.12, 0.56 - 0.12 * p, 0.5),
        "pan_right": (1.12, 0.44 + 0.12 * p, 0.5),
        "pan_up": (1.12, 0.5, 0.56 - 0.12 * p),
        "pan_down": (1.12, 0.5, 0.44 + 0.12 * p),
        "still": (1.0 + 0.03 * p, 0.5, 0.5),
    }.get(motion, (1.0 + z * p, 0.5, 0.5))


def _kenburns(src, out_w, out_h, motion, p, focus=None, camera=None):
    sw, sh = src.size
    scale, cx, cy = (camera or _camera)(motion, p)
    if focus:
        cx = cx + (focus[0] - 0.5) * (1 - 1 / scale)
        cy = cy + (focus[1] - 0.5) * (1 - 1 / scale)
    # view size in 0..1 source units, keeping the output's aspect ratio (no stretching)
    if out_w / out_h >= sw / sh:
        vw = 1 / scale
        vh = vw * (sw / sh) / (out_w / out_h)
    else:
        vh = 1 / scale
        vw = vh * (sh / sw) * (out_w / out_h)
    cx = D.clamp(cx, vw / 2, 1 - vw / 2)
    cy = D.clamp(cy, vh / 2, 1 - vh / 2)
    x0, y0 = (cx - vw / 2) * sw, (cy - vh / 2) * sh
    a = vw * sw / out_w
    e = vh * sh / out_h
    return src.transform((out_w, out_h), Image.AFFINE, (a, 0, x0, 0, e, y0), Image.BICUBIC)


def _shot(s, lt, out_w):
    """Sung scenes are cut like a music video: a new shot on every sung line (wide, then close on Baby Leo, then close
    on the animal, then a two-shot), each with a slow push in. Returns (scale, cx, cy) or None."""
    starts = s.get("line_times")
    if not starts:
        return None
    k = 0
    for i, t0 in enumerate(starts):
        if lt >= t0 - 0.05:
            k = i
    t_in = lt - (starts[k] if lt >= starts[k] - 0.05 else 0)
    chars = []
    for L in s.get("layers") or []:
        if L.get("blink") or "_leo" in L["svg"]:
            li = A.layer_image(L["svg_path"], A.layer_width(out_w))
            if li:
                src, ox, oy, kk = li
                chars.append(("leo" in L["svg"], (ox + src.width / 2) / kk / A.DW, (oy + src.height * 0.38) / kk / A.DH))
    leo = next((c for c in chars if c[0]), None)
    pal = next((c for c in chars if not c[0]), None)
    push = 0.035 * min(1.0, max(0.0, t_in) / 4.0)
    kind = k % 4
    if kind == 1 and leo:
        return (1.55 + push, leo[1], leo[2])
    if kind == 2 and pal:
        return (1.5 + push, pal[1], pal[2])
    if kind == 3 and leo and pal:
        return (1.22 + push, (leo[1] + pal[1]) / 2, (leo[2] + pal[2]) / 2 + 0.04)
    return (1.04 + push, 0.5, 0.5)


def _animate(img, s, lt, dur, p, w, h, camera=None):
    """Light shafts, the scene's moving layers, then floating particles in front (engine/anim.py)."""
    A.draw_ambient(img, s, lt, w, h, front=False)
    A.draw_layers(img, s, lt, dur, p, w, h, camera or _camera)
    A.draw_ambient(img, s, lt, w, h, front=True)


def draw_illustration(tl, s, lt):
    W, H = tl.W, tl.H
    dur = (s["end"] - s["start"]) + tl.T
    p = D.smooth(lt / dur)
    src = _illustration_source(s, W)
    shot = _shot(s, lt, W)
    if shot:
        cam = lambda motion, p_, shot=shot: shot  # noqa: E731
        s_ = dict(s, focus=None)
        img = _kenburns(src, W, H, "still", p, None, camera=cam).convert("RGBA")
        _animate(img, s_, lt, dur, p, W, H, camera=cam)
    else:
        img = _kenburns(src, W, H, s.get("motion", "zoom_in"), p, s.get("focus")).convert("RGBA")
        _animate(img, s, lt, dur, p, W, H)
    if s.get("caption_title"):
        k = D.ease_out_back((lt - 0.45) / 0.45)
        if k > 0.01:
            pill = D.text_image(s["caption_title"], "title", 74, fill=D.YELLOW, stroke=7, max_w=1200)
            panel = D.rounded_panel(pill.width + 50, pill.height + 10, 44, (20, 22, 40, 215))
            x = 80 + panel.width / 2 - 30
            D.paste_center(img, panel, x, 120, k)
            D.paste_center(img, pill, x, 118, k)
    return img


def _card_bg(tl, s, lt):
    p = s["palette"]
    img = D.gradient(tl.W, tl.H, p["bg1"], p["bg2"]).copy()
    D.bubbles(img, lt + s["index"] * 7, seed=s["index"] + 3)
    return img


def draw_card(tl, s, lt):
    W, H = tl.W, tl.H
    img = _card_bg(tl, s, lt)
    has_icon = bool(s.get("icon_svg_path"))
    head_y = H * (0.62 if has_icon else 0.42)
    if has_icon:
        icon = D.load_rgb(D.rasterize(s["icon_svg_path"], 900))
        r = min(W * 0.42 / icon.width, H * 0.4 / icon.height)
        icon = icon.resize((int(icon.width * r), int(icon.height * r)), Image.BICUBIC)
        k = D.ease_out_back((lt - 0.15) / 0.5)
        D.paste_center(img, D.rounded_image(icon, 36, 10), W / 2, H * 0.27 + math.sin(lt * 2.2) * 8, k)
    k = D.ease_out_back((lt - 0.3) / 0.5)
    head = D.fit_text(s["heading"], "title", W * 0.85, H * (0.3 if has_icon else 0.42), 170 if not has_icon else 120,
                      stroke_ratio=0.07, fill=(255, 255, 255))
    D.paste_center(img, head, W / 2, head_y + math.sin(lt * 1.8) * 5, k)
    if s.get("subheading"):
        a = D.ease_out_cubic((lt - 0.7) / 0.5)
        sub = D.text_image(s["subheading"], "bold", 58, fill=D.hex2rgb(s["palette"]["accent"]), stroke=5,
                           max_w=int(W * 0.8))
        D.paste_center(img, sub, W / 2, head_y + head.height / 2 + 70 + (1 - a) * 30, 1.0, a)
    if s.get("outro"):
        D.confetti(img, max(0.0, lt - 0.2), seed=11)
    return img


MASCOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "brand", "mascot.png")


def _mascot(width):
    im = D.load_rgba(MASCOT)
    r = width / im.width
    return im.resize((int(im.width * r), int(im.height * r)), Image.BICUBIC)


def draw_intro(tl, s, lt, plan):
    W, H = tl.W, tl.H
    img = _card_bg(tl, s, lt)
    D.confetti(img, lt, seed=5, n=80)
    name = config()["channel"].get("name") or ""
    if name:
        a = D.ease_out_back(lt / 0.45)
        D.paste_center(img, D.text_image(name.upper(), "title", 84, fill=(255, 255, 255), stroke=7), W / 2, H * 0.2, a)
    if os.path.exists(MASCOT):  # Zoomy flies across the screen, low, under the title
        m = _mascot(int(W * 0.24))
        p = D.smooth(lt / 2.6)
        x = -m.width + (W + 2 * m.width) * p
        D.paste_center(img, m, x, H * 0.8 - math.sin(p * math.pi) * H * 0.06)
    k = D.ease_out_back((lt - 0.15) / 0.55)
    title = plan["title"].replace(": ", ":\n", 1)  # "Farm Song for Kids:" / "4 Animal Sounds" - no orphaned word
    t = D.fit_text(title, "title", W * 0.82, H * 0.4, 130, stroke_ratio=0.07, fill=D.YELLOW)
    D.paste_center(img, t, W / 2, H * 0.47, k * (1 + 0.02 * math.sin(lt * 6)))
    return img


def _option_layout(n, W, H, has_img):
    if has_img:
        x0, x1, y0, y1 = int(W * 0.47), int(W * 0.95), int(H * 0.27), int(H * 0.84)
        gap = 22
        h = min(150, (y1 - y0 - gap * (n - 1)) // n)
        return [(x0, y0 + i * (h + gap), x1 - x0, h) for i in range(n)]
    if n == 2:
        w, h = int(W * 0.39), int(H * 0.36)
        y = int(H * 0.33)
        return [(int(W * 0.08), y, w, h), (int(W * 0.53), y, w, h)]
    cols = 2
    rows = math.ceil(n / cols)
    w, h, gx, gy = int(W * 0.41), 160, int(W * 0.04), 30
    y0 = int(H * 0.33)
    out = []
    for i in range(n):
        r, c = divmod(i, cols)
        x = int(W / 2 - w - gx / 2) + c * (w + gx)
        if n == 3 and i == 2:
            x = int(W / 2 - w / 2)
        out.append((x, y0 + r * (h + gy), w, h))
    return out


def draw_quiz(tl, s, lt):
    W, H = tl.W, tl.H
    img = _card_bg(tl, s, lt)
    t_abs = s["start"] + lt
    q = D.fit_text(s["question"], "black", W * 0.78, H * 0.22, 76, stroke_ratio=0.06, fill=(255, 255, 255))
    D.paste_center(img, q, W / 2 - 70, H * 0.13, D.ease_out_back(lt / 0.45))
    has_img = bool(s.get("svg_path"))
    if has_img:
        pic = D.load_rgb(D.rasterize(s["svg_path"], 900))
        box_w, box_h = int(W * 0.38), int(H * 0.52)
        r = min(box_w / pic.width, box_h / pic.height)
        pic = pic.resize((int(pic.width * r), int(pic.height * r)), Image.BICUBIC)
        D.paste_center(img, D.rounded_image(pic, 30, 10), W * 0.25, H * 0.56, D.ease_out_back((lt - 0.2) / 0.5))
    opts = s["options"]
    lay = _option_layout(len(opts), W, H, has_img)
    revealed = t_abs >= s["reveal_at"]
    ans = s.get("answer")
    for i, (x, y, w, h) in enumerate(lay):
        k = D.ease_out_back((t_abs - s["start"] - 0.5 - 0.18 * i) / 0.45)
        col = D.hex2rgb(D.OPTION_COLORS[i % 4])
        alpha, scale = 1.0, 1.0
        if revealed and ans is not None:
            if i == ans:
                col = D.GREEN
                scale = 1.0 + 0.06 * math.sin(min(1.0, (t_abs - s["reveal_at"]) / 0.35) * math.pi)
            else:
                alpha = 0.4
        panel = D.rounded_panel(w, h, 36, col + (255,), (255, 255, 255, 255), 6)
        tick = revealed and ans == i
        txt = D.fit_text(f"{opts[i]}", "bold", w - 170, h - 20, 74 if h > 250 else 58, stroke_ratio=0.0,
                         fill=(255, 255, 255), shadow=True)
        tile = panel.copy()
        badge_r = min(52, h // 2 - 12)
        bd = ImageDraw.Draw(tile)
        bx, by = 30 + 26 + badge_r, 30 + h // 2
        bd.ellipse((bx - badge_r, by - badge_r, bx + badge_r, by + badge_r), fill=(255, 255, 255, 255))
        if tick:
            q_ = badge_r * 0.5
            bd.line([(bx - q_, by), (bx - q_ * 0.25, by + q_ * 0.7), (bx + q_, by - q_ * 0.6)], fill=col, width=12,
                    joint="curve")
        else:
            D.paste_center(tile, D.text_image("ABCD"[i], "black", int(badge_r * 1.1), fill=col, shadow=False), bx, by + 2)
        D.paste_center(tile, txt, 30 + 26 + 2 * badge_r + 20 + (w - 2 * badge_r - 60) / 2, 30 + h / 2)
        D.paste_center(img, tile, x + w / 2, y + h / 2, k * scale, alpha)
    # countdown ring
    if s["cd_start"] - 0.3 <= t_abs < s["cd_end"] + 0.4:
        remaining = max(0.0, s["cd_end"] - t_abs)
        frac = remaining / max(1, s["cd_end"] - s["cd_start"])
        cx, cy, r = W - 130, H * 0.13, 74
        ring = Image.new("RGBA", (2 * r + 40, 2 * r + 40), (0, 0, 0, 0))
        rd = ImageDraw.Draw(ring)
        rd.ellipse((20, 20, 20 + 2 * r, 20 + 2 * r), fill=(20, 22, 40, 230))
        rd.arc((26, 26, 14 + 2 * r, 14 + 2 * r), -90, -90 + 360 * frac, fill=D.YELLOW + (255,), width=14)
        num = D.text_image(str(math.ceil(remaining)) if remaining > 0 else "!", "title", 80, fill=(255, 255, 255),
                           shadow=False)
        D.paste_center(ring, num, r + 20, r + 26)
        pulse = 1 + 0.08 * max(0.0, 1 - ((t_abs - s["cd_start"]) % 1) / 0.25)
        D.paste_center(img, ring, cx, cy, pulse)
    return img


VCARD = (1040, 800)  # a Short scene with "fit": "tall" shows a 4:3 crop; the default keeps the whole 16:9 picture


def draw_vertical(tl, s, lt, plan):
    W, H = tl.W, tl.H
    key = s["svg_path"]
    bgp = D.rasterize(key, 1400)
    bg = _vertical_bg(bgp, W, H)
    img = bg.copy()
    src = D.load_rgb(D.rasterize(key, 2160))
    dur = (s["end"] - s["start"]) + tl.T
    p = D.smooth(lt / dur)
    cw, ch = VCARD if s.get("fit") == "tall" else (1040, 585)  # "tall": a single centred subject fills more phone
    card = _kenburns(src, cw, ch, s.get("motion", "zoom_in"), p, s.get("focus")).convert("RGBA")
    _animate(card, s, lt, dur, p, cw, ch)
    card = card.convert("RGB")
    D.paste_center(img, D.rounded_image(card, 40, 10), W / 2, 935)
    if plan["short"].get("hook_text"):
        hook = D.fit_text(plan["short"]["hook_text"].upper(), "title", 980, 420, 112, stroke_ratio=0.08, fill=D.YELLOW)
        if s["index"] == 0:  # the on-screen hook pops in big for the first scene ...
            D.paste_center(img, hook, W / 2, 400, D.ease_out_back(lt / 0.4))
        else:                # ... then stays as a smaller header so the top never goes empty
            D.paste_center(img, hook, W / 2, 400, 0.78)
    return img


_VBG = {}


def _vertical_bg(path, W, H):
    if path not in _VBG:
        im = D.load_rgb(path)
        r = max(W / im.width, H / im.height)
        im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1), Image.BICUBIC)
        x, y = (im.width - W) // 2, (im.height - H) // 2
        im = im.crop((x, y, x + W, y + H)).filter(ImageFilter.GaussianBlur(28))
        im = ImageEnhance.Brightness(im).enhance(0.55)
        _VBG.clear()
        _VBG[path] = im.convert("RGBA")
    return _VBG[path]


def draw_scene(tl, s, lt, plan):
    if tl.vertical:
        return draw_vertical(tl, s, lt, plan)
    typ = s["type"]
    if typ == "illustration":
        img = draw_illustration(tl, s, lt)
        return A.finish(img) if tl.song_spec else img
    if typ == "quiz":
        return draw_quiz(tl, s, lt)
    if typ == "intro":
        return draw_intro(tl, s, lt, plan)
    return draw_card(tl, s, lt)


# ================================================================== captions

def draw_captions(tl, img, t):
    ph = None
    for i, p in enumerate(tl.phrases):
        nxt = tl.phrases[i + 1]["start"] if i + 1 < len(tl.phrases) else 1e9
        if p["start"] - 0.05 <= t < min(p["end"] + 0.3, nxt - 0.02):
            ph = p
            break
    if not ph:
        return
    size = 76 if tl.vertical else 56
    cy = 1440 if tl.vertical else tl.H - 100
    tiles = []
    for j, w in enumerate(ph["words"]):
        nxt = ph["words"][j + 1]["start"] if j + 1 < len(ph["words"]) else w["end"] + 0.3
        on = w["start"] <= t < nxt
        if tl.song_spec:  # sing-along lyrics: big rounded letters, pink with a white rim, the sung word turns green
            tiles.append(D.text_image(w["text"], "title", size * 1.3, fill=(92, 214, 110) if on else (255, 92, 168),
                                      stroke=max(6, size // 6), stroke_fill=(255, 255, 255), shadow=True))
        else:
            tiles.append(D.text_image(w["text"], "bold", size, fill=D.YELLOW if on else (255, 255, 255),
                                      stroke=max(3, size // 14), shadow=False))
    space = size * 0.18
    total = sum(x.width for x in tiles) + space * (len(tiles) - 1)
    maxw = tl.W * 0.9
    sc = min(1.0, maxw / total)
    if not tl.song_spec:
        box = D.rounded_panel(int(total * sc + 50), int(tiles[0].height * sc + 6), 28, (10, 12, 30, 150), shadow=False)
        D.paste_center(img, box, tl.W / 2, cy)
    x = tl.W / 2 - total * sc / 2
    for tile in tiles:
        D.paste_center(img, tile, x + tile.width * sc / 2, cy, sc)
        x += (tile.width + space) * sc


# ================================================================== frames

def frame(tl, plan, t):
    sc = tl.scenes
    i = 0
    while i + 1 < len(sc) and t >= sc[i + 1]["start"]:
        i += 1
    s = sc[i]
    img = draw_scene(tl, s, t - s["start"], plan)
    lt = t - s["start"]
    if i > 0 and lt < tl.T:
        prev = sc[i - 1]
        a = draw_scene(tl, prev, t - prev["start"], plan)
        k = D.smooth(lt / tl.T)
        kind = (i if not tl.vertical else 0) % 3
        if kind == 1:  # push left
            off = int(tl.W * k)
            canvas = Image.new("RGBA", (tl.W, tl.H))
            if off < tl.W:
                canvas.paste(a.crop((off, 0, tl.W, tl.H)), (0, 0))
            if off > 0:
                canvas.paste(img.crop((0, 0, off, tl.H)), (tl.W - off, 0))
            img = canvas
        elif kind == 2:  # circle reveal
            mask = Image.new("L", (tl.W, tl.H), 0)
            r = k * math.hypot(tl.W, tl.H) / 2
            ImageDraw.Draw(mask).ellipse((tl.W / 2 - r, tl.H / 2 - r, tl.W / 2 + r, tl.H / 2 + r), fill=255)
            img = Image.composite(img, a, mask)
        else:
            img = Image.blend(a, img, k)
    draw_captions(tl, img, t)
    return img.convert("RGB")


_JOB = {}


def _render_slice(args):
    f0, f1, path = args
    tl, plan, crf = _JOB["tl"], _JOB["plan"], _JOB["crf"]
    tmp = path[:-4] + ".part.mp4"
    proc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                             "-s", f"{tl.W}x{tl.H}", "-r", str(tl.fps), "-i", "-", "-c:v", "libx264",
                             "-preset", "veryfast", "-crf", str(crf), "-pix_fmt", "yuv420p", "-g", str(tl.fps * 2),
                             "-movflags", "+faststart", tmp], stdin=subprocess.PIPE)
    for f in range(f0, f1):
        proc.stdin.write(frame(tl, plan, f / tl.fps).tobytes())
    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError(f"ffmpeg failed on frames {f0}-{f1}")
    os.replace(tmp, path)
    return path


def render_video(tl, plan, out_dir, name, date_iso=None):
    os.makedirs(out_dir, exist_ok=True)
    n = int(math.ceil(tl.duration * tl.fps))
    workers = max(1, min(8, os.cpu_count() or 1))
    slices = max(workers * 2, 4)
    step = int(math.ceil(n / slices))
    jobs = [(a, min(n, a + step), os.path.join(out_dir, f"{name}_slice{k:03d}.mp4"))
            for k, a in enumerate(range(0, n, step))]
    # rasterise every picture once, before the workers start, so they only ever read finished files
    for s in tl.scenes:
        if s.get("svg_path"):
            for w in ((1400, 2160) if tl.vertical else (tl.W * 2, 900)):
                D.rasterize(s["svg_path"], w)
        if s.get("icon_svg_path"):
            D.rasterize(s["icon_svg_path"], 900)
        for path in A.svgs(s):
            D.rasterize(path, A.layer_width(VCARD[0] if tl.vertical else tl.W), alpha=True)
    _JOB.update(tl=tl, plan=plan, crf=config()["video"]["crf"])
    t0 = time.time()
    ctx = mp.get_context("fork")
    with ctx.Pool(workers) as pool:
        for k, _ in enumerate(pool.imap_unordered(_render_slice, jobs)):
            print(f"  render {name}: {k + 1}/{len(jobs)} slices ({time.time() - t0:.0f}s)", flush=True)
            if date_iso:
                progress(date_iso, "edit" if name == "main" else "short", 100 * (k + 1) / len(jobs),
                         f"rendering {'video' if name == 'main' else 'Short'}: {k + 1}/{len(jobs)} parts")
    lst = os.path.join(out_dir, f"{name}_list.txt")
    with open(lst, "w") as f:
        for _, _, p in jobs:
            f.write(f"file '{os.path.abspath(p)}'\n")
    silent = os.path.join(out_dir, f"{name}_silent.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", silent],
                   check=True)
    for _, _, p in jobs:
        os.remove(p)
    return silent, time.time() - t0


# ================================================================== audio

def _sung_reverb(voice, tl):
    """Reverb tail for the sung stanzas only: decaying filtered noise as the room, FFT convolution per stanza."""
    rng = np.random.default_rng(7)
    L = int(0.9 * SR)
    t = np.arange(L) / SR
    ir = rng.standard_normal(L) * np.exp(-t / 0.22)
    ir = np.convolve(ir, np.ones(6) / 6, "same")  # darker
    ir[: int(0.012 * SR)] = 0                       # a short pre-delay keeps the words clear
    ir /= np.sqrt(np.sum(ir ** 2)) or 1
    wet = np.zeros_like(voice)
    for ev in tl.song_events:
        a = int(ev["start"] * SR)
        b = min(len(voice), int((ev["start"] + ev["lines"] * ev["bars"] * tl.bar + 0.5) * SR))
        if b <= a:
            continue
        seg = voice[a:b].astype(np.float64)
        nfft = 1 << int(np.ceil(np.log2(len(seg) + L)))
        y = np.fft.irfft(np.fft.rfft(seg, nfft) * np.fft.rfft(ir, nfft), nfft)[: len(seg) + L]
        e = min(len(wet), a + len(y))
        wet[a:e] += y[: e - a].astype(np.float32)
    return wet


def mix_audio(tl, seed):
    n = int(tl.duration * SR) + SR
    if getattr(tl, "soundtrack", None):  # the finished song is the audio; only the soft transitions go on top
        song = music._load(tl.soundtrack).astype(np.float32)
        out = np.zeros(n, np.float32)
        out[:min(n, len(song))] = song[:n]
        for at, kind, g in tl.sfx:
            x = music.sfx(kind, seed=int(at * 10))
            i = int(at * SR)
            out[i:i + len(x)] += x[: max(0, n - i)] * g
        peak = float(np.max(np.abs(out))) or 1.0
        return out / peak * 0.95 if peak > 0.97 else out
    voice = np.zeros(n, np.float32)
    for at, a in tl.voice:
        i = int(at * SR)
        voice[i:i + len(a)] += a[: n - i]
    fx = np.zeros(n, np.float32)
    for at, kind, g in tl.sfx:
        s = music.sfx(kind, seed=int(at * 10))
        i = int(at * SR)
        fx[i:i + len(s)] += s[: n - i] * g
    out = voice + fx
    mcfg = config()["music"]
    if tl.song_spec and tl.song_events:
        # a little room on the sung lines (not on the spoken story): a short, soft reverb, so the voice sits in the song
        out = out + _sung_reverb(voice, tl) * float(10 ** (mcfg.get("song_reverb_db", -14) / 20))
    if mcfg["enabled"] and tl.song_spec:
        # song mode: the tune itself (accompaniment all the way, melody under every sung line), louder while singing
        bed = music.song_track(n / SR, tl.song_spec, tl.song_events, seed)
        block = int(0.01 * SR)
        nb = n // block
        act = (np.sqrt(np.mean(voice[: nb * block].reshape(nb, block) ** 2, axis=1)) > 0.01).astype(float)
        act = np.clip(np.convolve(act, np.ones(25), "same"), 0, 1)
        sm = np.convolve(act, np.ones(30) / 30, "same")
        sung = np.zeros(nb)
        for ev in tl.song_events:
            a_ = int(ev["start"] / 0.01)
            b_ = int((ev["start"] + ev["lines"] * ev["bars"] * tl.bar) / 0.01)
            sung[max(0, a_):min(nb, b_)] = 1.0
        sung = np.convolve(sung, np.ones(40) / 40, "same")
        under = mcfg.get("song_db_under_voice", -9) * sung + mcfg["bed_db_under_voice"] * (1 - sung)
        gain_db = mcfg.get("song_db_alone", -5) + (under - mcfg.get("song_db_alone", -5)) * sm
        g = np.repeat(10 ** (gain_db / 20), block)
        g = np.pad(g, (0, n - len(g)), mode="edge")
        out = out + bed * g.astype(np.float32)
    elif mcfg["enabled"]:
        bed = music.song(n / SR, seed)
        block = int(0.01 * SR)
        nb = n // block
        act = (np.sqrt(np.mean(voice[: nb * block].reshape(nb, block) ** 2, axis=1)) > 0.01).astype(float)
        k = np.ones(25)  # 0.25 s dilation so the bed does not pump between words
        act = np.clip(np.convolve(act, k, "same"), 0, 1)
        sm = np.convolve(act, np.ones(30) / 30, "same")
        gain_db = mcfg["bed_db_alone"] + (mcfg["bed_db_under_voice"] - mcfg["bed_db_alone"]) * sm
        g = np.repeat(10 ** (gain_db / 20), block)
        g = np.pad(g, (0, n - len(g)), mode="edge")
        out = out + bed * g.astype(np.float32)
    peak = float(np.max(np.abs(out))) or 1.0
    if peak > 0.97:
        out = out / peak * 0.97
    return out[: int(tl.duration * SR)]


def write_wav(path, mono):
    pcm = (np.clip(mono, -1, 1) * 32767).astype(np.int16)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", "-",
                    "-ac", "2", path], input=pcm.tobytes(), check=True)


def mux(silent, wav, out):
    tmp = out[:-4] + ".part.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", silent, "-i", wav, "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "aac",
                    "-b:a", "192k", "-movflags", "+faststart", "-shortest", tmp], check=True)
    os.replace(tmp, out)


# ================================================================== extras

def srt(tl, path):
    def ts(x):
        ms = int(round(x * 1000))
        h, ms = divmod(ms, 3600000)
        m, ms = divmod(ms, 60000)
        s, ms = divmod(ms, 1000)
        return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
    with open(path, "w", encoding="utf-8") as f:
        for i, p in enumerate(tl.phrases, 1):
            f.write(f"{i}\n{ts(p['start'])} --> {ts(p['end'] + 0.2)}\n{' '.join(w['text'] for w in p['words'])}\n\n")


def chapters(tl):
    """Chapters from the plan's own section breaks, checked against yt-chapters' rules:
    first entry 0:00, at least three, every chapter at least 10 seconds."""
    marks = []
    for s in tl.scenes:
        if s.get("chapter"):
            marks.append([0.0 if not marks else s["start"], s["chapter"]])
    if marks and marks[0][0] != 0.0:
        marks.insert(0, [0.0, "Start"])
    marks.sort()
    clean = []
    for t, title in marks:
        if clean and t - clean[-1][0] < 10:
            continue
        clean.append([t, title])
    if clean and tl.duration - clean[-1][0] < 10:
        clean.pop()
    ok = len(clean) >= 3 and clean[0][0] == 0.0
    fmt = lambda x: f"{int(x) // 60}:{int(x) % 60:02d}"
    return ok, [f"{fmt(t)} {title}" for t, title in clean]


def thumbnail(plan, date_iso, out_path):
    """1280x720: the picture pushed to one side, at most three words on the other (yt-package)."""
    d = plan_dir(date_iso)
    th = plan.get("thumbnail") or {}
    svg = th.get("svg") or next(s["svg"] for s in plan["scenes"] if s["id"] == th.get("scene"))
    base = D.load_rgb(D.rasterize(os.path.join(d, "scenes", svg), 2560))
    W, H = 1280, 720
    side = th.get("text_side", "left")
    bg = base.resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(22))
    bg = ImageEnhance.Brightness(bg).enhance(0.6).convert("RGBA")
    zoom = float(th.get("zoom", 1.12))
    fg = _kenburns(base, W, H, "zoom_in", (zoom - 1) / 0.12 if zoom > 1 else 0.0, th.get("focus")).convert("RGBA")
    shift = int(W * 0.24) * (1 if side == "left" else -1)
    ramp = np.clip(np.linspace(0, 1, 220), 0, 1)
    alpha = np.ones(W)
    if side == "left":
        alpha[:220] = ramp
    else:
        alpha[-220:] = ramp[::-1]
    fg.putalpha(Image.fromarray((np.tile(alpha, (H, 1)) * 255).astype(np.uint8)))
    bg.alpha_composite(fg, (max(0, shift), 0), (max(0, -shift), 0))
    img = ImageEnhance.Color(bg.convert("RGB")).enhance(1.25)
    img = ImageEnhance.Contrast(img).enhance(1.08).convert("RGBA")
    txt = D.fit_text(plan["thumbnail_text"].upper(), "title", 560, 600, 190, stroke_ratio=0.09, fill=D.YELLOW)
    txt = txt.rotate(4 if side == "left" else -4, expand=True, resample=Image.BICUBIC)
    cx = 30 + txt.width / 2 if side == "left" else W - 30 - txt.width / 2
    D.paste_center(img, txt, cx, H / 2)
    rgb = img.convert("RGB")
    rgb.save(out_path, "JPEG", quality=90, optimize=True)
    if os.path.getsize(out_path) > 1_900_000:
        rgb.save(out_path, "JPEG", quality=80, optimize=True)
    return out_path


def contact_sheet(tl, plan, out_path, n=8):
    times = np.linspace(0.6, tl.duration - 1.0, n)
    tw, th = (480, 270) if not tl.vertical else (270, 480)
    cols = 4
    sheet = Image.new("RGB", (cols * tw, math.ceil(n / cols) * th), (0, 0, 0))
    for k, t in enumerate(times):
        im = frame(tl, plan, float(t)).resize((tw, th), Image.BILINEAR)
        sheet.paste(im, ((k % cols) * tw, (k // cols) * th))
    sheet.save(out_path, "JPEG", quality=85)
    return out_path


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,width,height",
                          "-of", "json", path], capture_output=True, text=True, check=True).stdout
    j = json.loads(out)
    streams = j.get("streams", [])
    v = next((s for s in streams if s.get("codec_type") == "video"), {})
    return {"duration": float(j["format"]["duration"]), "width": v.get("width"), "height": v.get("height"),
            "has_audio": any(s.get("codec_type") == "audio" for s in streams)}


def loudness(path):
    r = subprocess.run(["ffmpeg", "-v", "info", "-i", path, "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True)
    m = re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)
    return float(m[-1]) if m else None


# ================================================================== top level

def produce(plan, date_iso, synth, out_dir=None):
    """Render everything for one day. Returns a dict of produced files and a QA report."""
    out_dir = out_dir or os.path.join(BUILD, date_iso)
    os.makedirs(out_dir, exist_ok=True)
    seed = sum(map(ord, plan["topic_key"])) % 10_000
    res = {"files": {}, "qa": {}}
    log("info", f"{date_iso}: building the timeline (voice for {len(plan['scenes'])} scenes)")
    progress(date_iso, "voice", None, f"narrating {len(plan['scenes'])} scenes")
    tl = build(plan, date_iso, synth)
    progress(date_iso, "edit", 0, f"{tl.duration:.0f}s timeline, {len(tl.scenes)} scenes, {len(tl.phrases)} caption lines")
    silent, secs = render_video(tl, plan, out_dir, "main", date_iso)
    progress(date_iso, "mix", None, "music, sound effects and loudness")
    wav = os.path.join(out_dir, "main.wav")
    write_wav(wav, mix_audio(tl, seed))
    video = os.path.join(out_dir, "video.mp4")
    mux(silent, wav, video)
    os.remove(silent)
    res["files"]["video"] = video
    res["render_seconds"] = round(secs)
    srt(tl, os.path.join(out_dir, "captions.srt"))
    res["files"]["captions"] = os.path.join(out_dir, "captions.srt")
    ok, ch = chapters(tl)
    res["chapters"] = ch if ok else []
    progress(date_iso, "thumbnail", None, "thumbnail and contact sheet")
    res["files"]["thumb"] = thumbnail(plan, date_iso, os.path.join(out_dir, "thumb.jpg"))
    res["files"]["contact"] = contact_sheet(tl, plan, os.path.join(out_dir, "contact.jpg"))
    res["timeline"] = [{"id": s.get("id"), "type": s["type"], "start": s["start"], "end": s["end"]} for s in tl.scenes]
    if plan.get("short") and config()["shorts"]["enabled"]:
        log("info", f"{date_iso}: rendering the vertical Short")
        st = build(plan, date_iso, synth, vertical=True)
        s_silent, _ = render_video(st, plan, out_dir, "short", date_iso)
        s_wav = os.path.join(out_dir, "short.wav")
        write_wav(s_wav, mix_audio(st, seed + 1))
        short = os.path.join(out_dir, "short.mp4")
        mux(s_silent, s_wav, short)
        os.remove(s_silent)
        res["files"]["short"] = short
        res["short_duration"] = round(st.duration, 1)
    progress(date_iso, "qa", None, "final quality check")
    res["qa"] = final_qa(res)
    with open(os.path.join(out_dir, "render.json"), "w") as f:
        json.dump({k: v for k, v in res.items() if k != "files"}, f, indent=1)
    res["files"]["report"] = os.path.join(out_dir, "render.json")
    return res


def final_qa(res):
    """Checks on the finished files - the 'review final quality' step before anything is uploaded."""
    cfg = config()
    errors, info = [], {}
    p = probe(res["files"]["video"])
    info["video"] = p
    if (p["width"], p["height"]) != (cfg["video"]["width"], cfg["video"]["height"]):
        errors.append(f"video is {p['width']}x{p['height']}")
    if not p["has_audio"]:
        errors.append("video has no audio track")
    if not cfg["video"]["min_seconds"] <= p["duration"] <= cfg["video"]["max_seconds"] + 60:
        errors.append(f"video runs {p['duration']:.0f}s, outside {cfg['video']['min_seconds']}-{cfg['video']['max_seconds']}s")
    lu = loudness(res["files"]["video"])
    info["loudness_lufs"] = lu
    if lu is None or not -18 <= lu <= -10:
        errors.append(f"loudness {lu} LUFS is outside -18..-10")
    if "short" in res["files"]:
        sp = probe(res["files"]["short"])
        info["short"] = sp
        if (sp["width"], sp["height"]) != (1080, 1920) or sp["duration"] > cfg["shorts"]["max_seconds"] + 1:
            errors.append(f"short is {sp['width']}x{sp['height']}, {sp['duration']:.0f}s - must be 1080x1920 and under a minute")
    th = res["files"]["thumb"]
    if os.path.getsize(th) > 2_000_000:
        errors.append("thumbnail is over YouTube's 2 MB limit")
    return {"ok": not errors, "errors": errors, **info}
