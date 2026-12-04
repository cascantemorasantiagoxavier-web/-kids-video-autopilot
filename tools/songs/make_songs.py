"""Three original sample jingles for Zoomy: a xylophone melody, bass, kick/clap/hat and small sound effects.
Everything is synthesised with numpy, so nothing is sampled or licensed. No singing voice: melody demo only."""
import os
import subprocess
import sys
import wave

import numpy as np

SR = 44100
OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(11)


def mtof(n):
    return 440.0 * 2 ** ((n - 69) / 12)


def env(n, a=0.003, d=0.3):
    t = np.arange(n) / SR
    e = np.minimum(1, t / a) * np.exp(-t / d)
    r = min(n, int(0.012 * SR))
    e[-r:] *= np.linspace(1, 0, r)
    return e


def xylo(f, dur):
    n = int(dur * SR)
    t = np.arange(n) / SR
    s = (np.sin(2 * np.pi * f * t) + 0.45 * np.exp(-t * 18) * np.sin(2 * np.pi * f * 3 * t)
         + 0.2 * np.exp(-t * 30) * np.sin(2 * np.pi * f * 6 * t))
    return s * env(n, 0.002, 0.3)


def bass(f, dur):
    n = int(dur * SR)
    t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 2 * t)
    return s * env(n, 0.01, 0.5)


def kick():
    n = int(0.25 * SR)
    t = np.arange(n) / SR
    f = 48 + 120 * np.exp(-t * 28)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t * 13)


def clap():
    n = int(0.13 * SR)
    t = np.arange(n) / SR
    x = rng.uniform(-1, 1, n)
    x = x - np.convolve(x, np.ones(6) / 6, mode="same")  # roughly high-passed
    return x * np.exp(-t * 32)


def hat():
    n = int(0.05 * SR)
    t = np.arange(n) / SR
    x = rng.uniform(-1, 1, n)
    x = np.diff(x, prepend=0)
    return x * np.exp(-t * 90)


def crash():
    n = int(1.2 * SR)
    t = np.arange(n) / SR
    x = np.diff(rng.uniform(-1, 1, n), prepend=0)
    return x * np.exp(-t * 3.5)


def vroom(dur=0.9):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = 70 + 330 * (t / dur) ** 1.6
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = np.sign(np.sin(ph)) * 0.35 + np.sin(ph) * 0.5
    return s * np.minimum(1, t / 0.05) * np.minimum(1, (dur - t) / 0.12)


def click():
    out = np.zeros(int(0.14 * SR))
    for i, f in enumerate((1900, 2500)):
        n = int(0.025 * SR)
        t = np.arange(n) / SR
        s = np.sign(np.sin(2 * np.pi * f * t)) * np.exp(-t * 120)
        o = int(i * 0.055 * SR)
        out[o:o + n] += s
    return out


def swish():
    n = int(0.45 * SR)
    t = np.arange(n) / SR
    x = rng.uniform(-1, 1, n)
    x = x - np.convolve(x, np.ones(10) / 10, mode="same")
    return x * np.sin(np.pi * t / 0.45) ** 2


def place(buf, snd, at, gain=1.0):
    i = int(at * SR)
    if i >= len(buf):
        return
    j = min(len(buf), i + len(snd))
    buf[i:j] += snd[:j - i] * gain


# melody: (midi in C major, beats); None = rest.  Bars are 4 beats.
SONGS = {
    "Song 1 Zoom Zoom Buckle Up": dict(
        bpm=112, shift=0, sfx="click",
        melody=[(72, 1), (76, 1), (79, 1), (81, 1),
                (79, .5), (76, .5), (79, 1), (None, 2),
                (81, .5), (79, .5), (76, 1), (79, .5), (81, .5), (79, .5), (76, .5),
                (79, 1), (79, 1), (76, .5), (74, .5), (72, 1)],
        click_at=(1, 2.0),  # bar index within chorus, beat
        roots=[48, 48, 41, 43]),
    "Song 2 Sparkle Smile": dict(
        bpm=104, shift=-5, sfx="swish",
        melody=[(76, 1), (76, 1), (79, 1), (81, .5), (79, .5),
                (72, .5), (74, .5), (76, 1), (79, .5), (76, .5), (74, 1),
                (76, 1), (76, 1), (79, .5), (81, .5), (84, 1),
                (81, .5), (79, .5), (76, .5), (79, .5), (81, .5), (79, .5), (72, 1)],
        click_at=(0, 0.0),
        roots=[48, 48, 41, 43]),
    "Song 3 Three Hearts": dict(
        bpm=100, shift=2, sfx="thump",
        melody=[(72, 1), (74, 1), (76, 2),
                (79, .5), (79, .5), (79, .5), (81, .5), (79, 1), (76, 1),
                (76, 1), (76, 1), (74, 1), (74, 1),
                (76, 1), (74, 1), (72, 2)],
        click_at=(0, 0.0),
        roots=[48, 48, 41, 43]),
}

for name, s in SONGS.items():
    beat = 60.0 / s["bpm"]
    bar = 4 * beat
    shift = s["shift"]
    total_bars = 1 + 4 + 4 + 1
    buf = np.zeros(int((total_bars * bar + 1.5) * SR))
    # drums over bars 0..8
    for b in range(total_bars - 1):
        t0 = b * bar
        for k in range(8):
            place(buf, hat(), t0 + k * beat / 2, 0.16 if k % 2 == 0 else 0.1)
        if b >= 1:
            place(buf, kick(), t0, 0.8)
            place(buf, kick(), t0 + 2 * beat, 0.7)
            place(buf, clap(), t0 + beat, 0.32)
            place(buf, clap(), t0 + 3 * beat, 0.32)
    # intro effect
    if s["sfx"] == "click":
        place(buf, vroom(), 0.2, 0.55)
    elif s["sfx"] == "swish":
        place(buf, swish(), 0.4, 0.4)
    else:
        for k in range(4):
            place(buf, kick(), k * beat, 0.9)
    # two choruses
    for rep in range(2):
        t = (1 + rep * 4) * bar
        for (m, d) in s["melody"]:
            if m is not None:
                f = mtof(m + shift)
                place(buf, xylo(f, d * beat * 1.05), t, 0.42)
                if rep == 1:
                    place(buf, xylo(f * 2, d * beat * 1.05), t, 0.16)
            t += d * beat
        for b in range(4):
            tb = (1 + rep * 4 + b) * bar
            r = s["roots"][b] + shift
            place(buf, bass(mtof(r), 1.6 * beat), tb, 0.5)
            place(buf, bass(mtof(r + 7), 1.6 * beat), tb + 2 * beat, 0.4)
        if s["sfx"] == "click":
            place(buf, click(), (1 + rep * 4 + s["click_at"][0]) * bar + s["click_at"][1] * beat, 0.5)
    # ending hit
    te = 9 * bar
    for m in (72, 76, 79):
        place(buf, xylo(mtof(m + shift), 1.4), te, 0.3)
    place(buf, bass(mtof(48 + shift), 1.6), te, 0.55)
    place(buf, kick(), te, 0.8)
    place(buf, crash(), te, 0.18)
    # master: soft limiter, trim tail, normalise
    buf = np.tanh(buf * 1.1)
    end = int((te + 1.8) * SR)
    buf = buf[:end]
    fade = int(0.4 * SR)
    buf[-fade:] *= np.linspace(1, 0, fade)
    buf = buf / max(1e-6, np.abs(buf).max()) * 0.89
    wav = os.path.join(OUT, name + ".wav")
    pcm = (buf * 32767).astype(np.int16)
    with wave.open(wav, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    mp3 = os.path.join(OUT, name + ".mp3")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-b:a", "192k", mp3], check=True)
    os.remove(wav)
    print(name, round(len(buf) / SR, 1), "s")
