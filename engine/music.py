"""Original background music and sound effects, synthesised from scratch for every video.

Nothing here is sampled or downloaded, so there is no licence to clear and no Content ID claim to
fear. Each video gets its own key, tempo, chord progression and melody from a seed.
"""
from __future__ import annotations

import os
import subprocess

import numpy as np

SR = 48000

PROGRESSIONS = [[0, 7, 9, 5], [0, 5, 7, 5], [9, 5, 0, 7], [0, 9, 5, 7], [5, 7, 0, 0]]
MAJOR = [0, 2, 4, 5, 7, 9, 11]


def _midi(n):
    return 440.0 * 2 ** ((n - 69) / 12)


def _env(n, a=0.005, d=0.25, sustain=0.0):
    t = np.arange(n) / SR
    e = np.minimum(1.0, t / max(a, 1e-4)) * (sustain + (1 - sustain) * np.exp(-t / d))
    rel = min(n, int(0.02 * SR))
    e[-rel:] *= np.linspace(1, 0, rel)
    return e


def _pluck(freq, dur, rng, bright=0.5):
    """Karplus-Strong string: reads as a ukulele / soft guitar."""
    n = int(dur * SR)
    p = max(2, int(SR / freq))
    buf = rng.uniform(-1, 1, p)
    periods = []
    decay = 0.994
    for _ in range(n // p + 1):  # one period at a time, vectorised inside the period
        periods.append(buf)
        buf = decay * (bright * buf + (1 - bright) * np.roll(buf, -1))
    out = np.concatenate(periods)[:n]
    return out * _env(n, 0.002, dur * 0.7)


def _bell(freq, dur):
    n = int(dur * SR)
    t = np.arange(n) / SR
    s = (np.sin(2 * np.pi * freq * t) + 0.35 * np.sin(2 * np.pi * freq * 2.76 * t) * np.exp(-t * 6)
         + 0.2 * np.sin(2 * np.pi * freq * 5.4 * t) * np.exp(-t * 12))
    return s * _env(n, 0.002, 0.45)


def _pad(freqs, dur):
    n = int(dur * SR)
    t = np.arange(n) / SR
    s = np.zeros(n)
    for f in freqs:
        for det in (-0.12, 0.0, 0.12):
            s += np.sin(2 * np.pi * f * 2 ** (det / 12) * t)
    a = int(0.25 * SR)
    e = np.ones(n)
    e[:a] = np.linspace(0, 1, a)
    e[-a:] = np.linspace(1, 0, a)
    return s * e / (3 * len(freqs))


def _kick(rng):
    n = int(0.25 * SR)
    t = np.arange(n) / SR
    f = 120 * np.exp(-t * 30) + 45
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 14)


def _shaker(rng):
    n = int(0.06 * SR)
    s = rng.uniform(-1, 1, n)
    s = np.diff(s, prepend=0)  # crude high-pass
    return s * np.exp(-np.arange(n) / SR * 70) * 0.5


def song(seconds: float, seed: int) -> np.ndarray:
    """A cheerful loop long enough for `seconds`, mono float32, peak 1.0."""
    rng = np.random.default_rng(seed)
    bpm = int(rng.integers(96, 116))
    beat = 60 / bpm
    root = 48 + int(rng.choice([0, 2, 5, 7]))  # C, D, F or G
    prog = PROGRESSIONS[int(rng.integers(len(PROGRESSIONS)))]
    bars = 8
    bar_len = 4 * beat
    loop = np.zeros(int(bars * bar_len * SR) + SR)

    def put(sig, at, gain):
        i = int(at * SR)
        j = min(len(loop), i + len(sig))
        loop[i:j] += sig[: j - i] * gain

    melody_rhythm = [[1, 0.5, 0.5, 1, 1], [0.5, 0.5, 1, 2], [1.5, 0.5, 1, 1], [1, 1, 2]][int(rng.integers(4))]
    for bar in range(bars):
        deg = prog[bar % 4]
        chord_root = root + deg
        third = 3 if deg in (9, 2, 4) else 4
        chord = [chord_root, chord_root + third, chord_root + 7]
        t0 = bar * bar_len
        put(_pad([_midi(n + 12) for n in chord], bar_len + 0.3), t0, 0.22)
        # ukulele strum on 1 and 3, little ghost on the and of 2
        for k, b in enumerate([0, 1.5, 2, 3]):
            for s, n in enumerate(chord):
                put(_pluck(_midi(n + 12), beat * 1.6, rng, 0.55), t0 + b * beat + s * 0.012, 0.22 if k != 1 else 0.12)
        put(_pluck(_midi(chord_root - 12), bar_len, rng, 0.8), t0, 0.35)
        put(_pluck(_midi(chord_root - 5), beat * 2, rng, 0.8), t0 + 2 * beat, 0.25)
        for b in range(4):
            put(_kick(rng), t0 + b * beat, 0.35 if b % 2 == 0 else 0.15)
            put(_shaker(rng), t0 + (b + 0.5) * beat, 0.25)
        # melody: chord tones on strong beats, scale steps between, only every other bar pair
        if bar % 4 in (1, 3):
            t = 0.0
            for d in melody_rhythm:
                pool = chord if t in (0.0, 2.0) else [root + deg + s for s in MAJOR]
                n = int(rng.choice(pool)) + 24
                put(_bell(_midi(n), d * beat + 0.3), t0 + t * beat, 0.18)
                t += d
    loop = loop[: int(bars * bar_len * SR)]
    reps = int(np.ceil(seconds / (len(loop) / SR))) + 1
    out = np.tile(loop, reps)[: int(seconds * SR)]
    fade_in, fade_out = int(1.0 * SR), int(2.5 * SR)
    out[:fade_in] *= np.linspace(0, 1, fade_in)
    out[-fade_out:] *= np.linspace(1, 0, fade_out)
    return (out / (np.max(np.abs(out)) or 1)).astype(np.float32)


# ------------------------------------------------------------------ song mode (Baby Leo)

def _clap(rng):
    n = int(0.14 * SR)
    t = np.arange(n) / SR
    x = rng.uniform(-1, 1, n)
    x = x - np.convolve(x, np.ones(6) / 6, mode="same")
    e = np.exp(-t * 30) + 0.5 * np.exp(-np.maximum(0, t - 0.012) * 40) * (t > 0.012)
    return x * e * 0.6


def _xylo(freq, dur):
    n = int(dur * SR)
    t = np.arange(n) / SR
    s = (np.sin(2 * np.pi * freq * t) + 0.45 * np.exp(-t * 18) * np.sin(2 * np.pi * freq * 3 * t)
         + 0.18 * np.exp(-t * 30) * np.sin(2 * np.pi * freq * 6.1 * t))
    return s * _env(n, 0.002, 0.32)


def _chord(root, off):
    third = 3 if (off % 12) in (2, 4, 9) else 4
    return [root + off, root + off + third, root + off + 7]


def song_track(seconds: float, spec: dict, events: list, seed: int) -> np.ndarray:
    """The music of a Baby Leo song video, mono float32, peak 1.0. Everything is synthesised here (no samples).
    spec: {"bpm", "root" (MIDI note of the key, e.g. 60 = C), "progression" (chord offsets per bar for the story
    parts), "tunes": {name: {"chords": [offset per bar of a stanza], "phrases": [[[note, beats], ...] per line]}}}
    - note = semitones above the root, or null for a rest. events (from the timeline): where each sung stanza starts,
    which tune, how many lines and how many bars per line. Bar 0 starts at t = 0, the same grid the scenes snap to."""
    rng = np.random.default_rng(seed)
    bpm = float(spec["bpm"])
    beat = 60.0 / bpm
    bar = 4 * beat
    root = int(spec.get("root", 60)) - 12
    prog = spec.get("progression") or [0, 5, 7, 0]
    tunes = spec.get("tunes", {})
    n_bars = int(np.ceil(seconds / bar)) + 1
    out = np.zeros(int(n_bars * bar * SR) + 2 * SR)
    cache = {}

    def put(sig, at, gain):
        i = int(at * SR)
        if i >= len(out):
            return
        j = min(len(out), i + len(sig))
        out[i:j] += sig[: j - i] * gain

    def pluck(note, dur, bright):
        key = (note, round(dur, 3), bright)
        if key not in cache:
            cache[key] = _pluck(_midi(note), dur, rng, bright)
        return cache[key]

    # which chord plays in each bar: the story progression, replaced by the tune's chords while a stanza is sung
    chord_of = [prog[k % len(prog)] for k in range(n_bars)]
    melody = []
    for ev in events:
        tune = tunes.get(ev["tune"]) or next(iter(tunes.values()), None)
        if not tune:
            continue
        b0 = int(round(ev["start"] / bar))
        total = ev["lines"] * ev["bars"]
        tc = tune.get("chords") or prog
        for k in range(total):
            if b0 + k < n_bars:
                chord_of[b0 + k] = tc[k % len(tc)]
        if ev.get("notes"):  # the sung lines' own notes (engine/sing.py): the melody doubles the voice exactly
            for t, note, beats in ev["notes"]:
                melody.append((t, root + 24 + int(note), float(beats)))
            continue
        phrases = tune.get("phrases") or []
        for li in range(ev["lines"]):
            if not phrases:
                break
            t = ev["start"] + li * ev["bars"] * bar
            for note, beats in phrases[li % len(phrases)]:
                if note is not None:
                    melody.append((t, root + 24 + int(note), float(beats)))
                t += float(beats) * beat
    band = _band()
    if band:
        return _song_band(out, seconds, n_bars, bar, beat, root, chord_of, melody, events, band, put, rng)
    for b in range(n_bars):
        t0 = b * bar
        ch = _chord(root, chord_of[b])
        put(_pad([_midi(x + 12) for x in ch], bar + 0.3), t0, 0.16)
        for k, bb in enumerate((0, 1, 1.5, 2, 3, 3.5)):
            for si, x in enumerate(ch):
                put(pluck(x + 12, beat * 1.4, 0.55), t0 + bb * beat + si * 0.011, 0.2 if k in (0, 3) else 0.11)
        put(pluck(ch[0] - 12, beat * 2, 0.8), t0, 0.34)
        put(pluck(ch[0] - 5, beat * 2, 0.8), t0 + 2 * beat, 0.26)
        for q in range(4):
            put(_kick(rng), t0 + q * beat, 0.36 if q % 2 == 0 else 0.24)  # a steady beat to clap and stomp to
            if q % 2 == 1:
                put(_clap(rng), t0 + q * beat, 0.32)
            put(_shaker(rng), t0 + (q + 0.5) * beat, 0.2)
    for t, note, beats in melody:
        dur = max(0.18, beats * beat * 0.95)
        put(_xylo(_midi(note), dur + 0.25), t, 0.36)
        put(_bell(_midi(note + 12), dur + 0.2), t, 0.08)
    out = out[: int(seconds * SR)]
    fi, fo = int(0.6 * SR), int(2.5 * SR)
    out[:fi] *= np.linspace(0, 1, fi)
    out[-fo:] *= np.linspace(1, 0, fo)
    return (out / (np.max(np.abs(out)) or 1)).astype(np.float32)


# ------------------------------------------------------------------ the band: real instruments (earshot renders)

INST_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "instruments")
_BAND = {}


def _load(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float32).astype(np.float64)


def _band():
    """The sampled instruments in assets/instruments (tools/make_instruments.py), or None to use the synths."""
    if "kit" not in _BAND:
        path = os.path.join(INST_DIR, "kit.json")
        if not os.path.exists(path):
            _BAND["kit"] = None
        else:
            import json
            kit = json.load(open(path))
            notes = {inst: {m: _load(os.path.join(INST_DIR, f"{inst}_{m}.flac")) for m in ms}
                     for inst, ms in kit["pitched"].items() if ms}
            drums = {n: _load(os.path.join(INST_DIR, f"{n}.flac")) for n in kit["drums"]}
            _BAND["kit"] = {"notes": notes, "drums": drums, "cache": {}}
    return _BAND["kit"]


def _note(band, inst, midi):
    """inst playing MIDI note `midi`: the nearest recorded note, resampled (at most a semitone and a half)."""
    key = (inst, midi)
    c = band["cache"]
    if key not in c:
        bank = band["notes"].get(inst) or {}
        if not bank:
            return np.zeros(1)
        n = min(bank, key=lambda m: abs(m - midi))
        x = bank[n]
        r = 2 ** ((midi - n) / 12)
        idx = np.arange(0, len(x) - 1, r)
        c[key] = np.interp(idx, np.arange(len(x)), x)
    return c[key]


def _song_band(out, seconds, n_bars, bar, beat, root, chord_of, melody, events, band, put, rng):
    """A catchy little band: harp arpeggios, pizzicato bass, marimba melody with a glockenspiel sparkle, a real drum kit
    (kick, group claps to clap along with, shaker, tambourine and hi-hat when singing) and a snare roll into every
    sung stanza."""
    dr = band["drums"]
    sung_bars, first_bars = set(), set()
    for ev in events:
        b0 = int(round(ev["start"] / bar))
        first_bars.add(b0)
        sung_bars.update(range(b0, b0 + ev["lines"] * ev["bars"]))

    def hit(name, at, gain):
        if name in dr:
            put(dr[name], at, gain)

    for b in range(n_bars):
        t0 = b * bar
        ch = _chord(root, chord_of[b])
        sing = b in sung_bars
        put(_pad([_midi(x + 12) for x in ch], bar + 0.3), t0, 0.07)
        arp = [ch[0] + 12, ch[1] + 12, ch[2] + 12, ch[1] + 12, ch[0] + 24, ch[1] + 12, ch[2] + 12, ch[1] + 12]
        for k, m in enumerate(arp):
            put(_note(band, "harp", m), t0 + k * beat / 2, 0.2 if k % 2 == 0 else 0.13)
        for q, m in ((0, ch[0]), (1.5, ch[2] - 12), (2, ch[0]), (3, ch[2] - 12 if not sing else ch[1])):
            put(_note(band, "pizz", m), t0 + q * beat, 0.42 if q in (0, 2) else 0.3)
        for q in range(4):
            hit("kick", t0 + q * beat, 0.4 if q % 2 == 0 else 0.24)
            if q % 2 == 1:
                hit("clap", t0 + q * beat, 0.34 if sing else 0.24)
                if sing:
                    hit("tamb", t0 + q * beat, 0.2)
            hit("shaker", t0 + (q + 0.5) * beat, 0.16)
            if sing:
                hit("hat", t0 + q * beat, 0.1)
        if (b + 1) in first_bars and b + 1 < n_bars and "roll" in dr:  # build-up into the singing
            roll = dr["roll"]
            put(roll, (b + 1) * bar - min(len(roll) / SR, 2 * beat), 0.22)
    for t, note, beats in melody:
        put(_note(band, "marimba", note), t, 0.42)
        put(_note(band, "glock", note + 12), t, 0.09)
    out = out[: int(seconds * SR)]
    fi, fo = int(0.6 * SR), int(2.5 * SR)
    out[:fi] *= np.linspace(0, 1, fi)
    out[-fo:] *= np.linspace(1, 0, fo)
    return (out / (np.max(np.abs(out)) or 1)).astype(np.float32)


# ------------------------------------------------------------------ sound effects

SFX_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "sfx")
_SFX_FILES = {}


def sfx_file(name):
    """A recorded sound effect from assets/sfx (made with earshot, tools/make_sfx.py), mono float32 at SR; None if
    there is no such file."""
    if name not in _SFX_FILES:
        path = os.path.join(SFX_DIR, name + ".wav")
        if not os.path.exists(path):
            _SFX_FILES[name] = None
        else:
            raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                                 check=True, capture_output=True).stdout
            _SFX_FILES[name] = np.frombuffer(raw, dtype=np.float32).copy()
    return _SFX_FILES[name]


def sfx(kind: str, seed: int = 0) -> np.ndarray:
    rec = sfx_file(kind)
    if rec is not None:  # a real recorded take beats the synthesised placeholder below
        return rec
    rng = np.random.default_rng(seed)
    if kind == "whoosh":
        n = int(0.45 * SR)
        t = np.linspace(0, 1, n)
        noise = rng.uniform(-1, 1, n)
        # sweep a one-pole low-pass up and down
        out, y = np.empty(n), 0.0
        for i in range(n):
            a = 0.02 + 0.25 * np.sin(np.pi * t[i])
            y += a * (noise[i] - y)
            out[i] = y
        return (out * np.sin(np.pi * t) ** 2 * 1.6).astype(np.float32)
    if kind == "pop":
        n = int(0.12 * SR)
        t = np.arange(n) / SR
        f = 900 * np.exp(-t * 25) + 300
        return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 35)).astype(np.float32)
    if kind == "tick":
        n = int(0.05 * SR)
        t = np.arange(n) / SR
        return (np.sin(2 * np.pi * 1800 * t) * np.exp(-t * 120) * 0.8).astype(np.float32)
    if kind == "ding":
        out = _bell(_midi(84), 1.2) * 0.7
        b = _bell(_midi(91), 1.0) * 0.5
        i = int(0.09 * SR)
        out[i:i + len(b)] += b[: len(out) - i]
        return out.astype(np.float32)
    if kind == "sparkle":
        out = np.zeros(int(1.2 * SR))
        for k, n in enumerate([84, 88, 91, 96, 100]):
            b = _bell(_midi(n), 0.6) * 0.35
            i = int(k * 0.07 * SR)
            out[i:i + len(b)] += b[: len(out) - i]
        return out.astype(np.float32)
    raise ValueError(kind)
