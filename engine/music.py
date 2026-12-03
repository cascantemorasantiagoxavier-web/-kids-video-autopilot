"""Original background music and sound effects, synthesised from scratch for every video.

Nothing here is sampled or downloaded, so there is no licence to clear and no Content ID claim to
fear. Each video gets its own key, tempo, chord progression and melody from a seed.
"""
from __future__ import annotations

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


# ------------------------------------------------------------------ sound effects

def sfx(kind: str, seed: int = 0) -> np.ndarray:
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
