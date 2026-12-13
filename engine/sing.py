"""Sung lines that sound like a song: every word lands on the beat and is tuned to the tune's note.

The voice service speaks a whole line (natural pronunciation, word timings). This module then
  1. gives each word a rhythm on an eighth-note grid inside the line's bars (stressed words on the beat, little words
     as quick eighths, a breath after a comma, the last word held),
  2. takes each word's pitch from the tune at the moment the word starts,
  3. moves each word to its slot, stretching its vowels (not its consonants) to the note's length, and re-pitches it
     with TD-PSOLA (pitch-synchronous overlap-add: the voice's formants stay put, so it still sounds like the same
     voice, just singing), keeping a little of the spoken intonation and adding a soft vibrato so it does not sound
     robotic.
Returns the sung line, the new word timings (for the karaoke captions and word-timed pop-ins) and the notes, so the
music can play the same melody under the voice. Pure numpy; no extra dependencies.
"""
from __future__ import annotations

import re

import numpy as np

SR = 48000

# words that are sung as quick eighth notes between the stressed words
LIGHT = {"a", "an", "the", "to", "in", "on", "at", "of", "and", "is", "it", "its", "it's", "we", "you", "your", "my",
         "me", "he", "she", "her", "his", "so", "for", "with", "as", "are", "be", "by", "or", "but", "from", "this",
         "that", "can", "has", "have", "do", "did", "was", "were", "if", "then"}


# ------------------------------------------------------------------ pitch tracking

def f0_track(x, sr=SR, hop=0.005, fmin=75.0, fmax=520.0):
    """Fundamental frequency per hop (0 = unvoiced), by normalised autocorrelation of 40 ms frames."""
    H, W = int(sr * hop), int(sr * 0.04)
    if len(x) < W + H:
        return np.zeros(max(1, len(x) // H)), H
    n = (len(x) - W) // H + 1
    idx = np.arange(W)[None, :] + H * np.arange(n)[:, None]
    fr = x[idx] * np.hanning(W)[None, :]
    nfft = 1 << int(np.ceil(np.log2(2 * W)))
    spec = np.fft.rfft(fr, nfft)
    ac = np.fft.irfft(np.abs(spec) ** 2, nfft)[:, :W]
    e0 = ac[:, :1] + 1e-12
    r = ac / e0
    lo, hi = int(sr / fmax), min(W - 1, int(sr / fmin))
    seg = r[:, lo:hi]
    best = seg.max(axis=1)
    # first peak close to the best one (avoids picking the octave below)
    thr = best[:, None] * 0.86
    first = np.argmax(seg >= thr, axis=1) + lo
    rms = np.sqrt(np.mean(fr ** 2, axis=1))
    loud = rms > max(1e-4, 0.06 * np.percentile(rms, 95))
    voiced = (best > 0.5) & loud
    f0 = np.where(voiced, sr / np.maximum(first, 1), 0.0)
    # 5-point median over voiced runs removes single-frame jumps
    out = f0.copy()
    for i in range(2, n - 2):
        if f0[i] > 0:
            w = f0[i - 2:i + 3]
            w = w[w > 0]
            out[i] = np.median(w)
    return out, H


def median_f0(x, sr=SR):
    f0, _ = f0_track(x, sr)
    v = f0[f0 > 0]
    return float(np.median(v)) if len(v) else 0.0


# ------------------------------------------------------------------ TD-PSOLA

def _marks(x, f0, H, sr=SR):
    """Analysis marks: one per pitch period in voiced parts (snapped to the waveform peak), every 5 ms elsewhere.
    Returns positions, local periods (samples) and voiced flags."""
    pos, per, vo = [], [], []
    n = len(x)
    t = 0
    unv = int(0.005 * sr)
    while t < n:
        k = min(len(f0) - 1, t // H) if len(f0) else 0
        f = f0[k] if len(f0) else 0.0
        if f > 0:
            P = int(sr / f)
            a, b = max(0, t - P // 4), min(n, t + P // 4 + 1)
            if b > a:
                t = a + int(np.argmax(x[a:b]))
            pos.append(t), per.append(P), vo.append(True)
            t += max(P, 1)
        else:
            pos.append(t), per.append(unv), vo.append(False)
            t += unv
    return np.array(pos), np.array(per), np.array(vo)


def psola(x, out_len, target_hz, keep=0.3, vibrato=0.18, sr=SR):
    """Re-time x to out_len samples and sing it at target_hz.
    keep: how much of the spoken intonation survives (0 = flat note, 1 = spoken); vibrato: depth in semitones."""
    out_len = max(1, int(out_len))
    if len(x) < 64:
        return np.zeros(out_len, np.float32)
    f0, H = f0_track(x, sr)
    pos, per, vo = _marks(x, f0, H, sr)
    if not len(pos):
        return np.zeros(out_len, np.float32)
    vf = f0[f0 > 0]
    med = float(np.median(vf)) if len(vf) else target_hz
    # time map: consonants (unvoiced) keep their natural length when they can, vowels absorb the stretch
    fv = np.repeat(f0 > 0, H)[: len(x)]
    if len(fv) < len(x):
        fv = np.concatenate([fv, np.zeros(len(x) - len(fv), bool)])
    Lv, Lu = float(fv.sum()), float(len(x) - fv.sum())
    if Lv < 1:
        su = sv = out_len / len(x)
    else:
        su = 1.0
        sv = (out_len - Lu * su) / Lv
        if sv < 0.55:
            sv = 0.55
            su = max(0.45, (out_len - Lv * sv) / max(Lu, 1))
    rate = np.where(fv, sv, su)
    cum = np.concatenate([[0.0], np.cumsum(rate)])
    cum *= out_len / max(cum[-1], 1e-9)
    in_at = lambda tau: np.interp(tau, cum, np.arange(len(cum)))  # noqa: E731
    maxP = int(per.max()) + 2
    y = np.zeros(out_len + 2 * maxP)
    ws = np.zeros_like(y)
    tau = 0.0
    while tau < out_len:
        t = in_at(tau)
        i = int(np.clip(np.searchsorted(pos, t), 0, len(pos) - 1))
        if i > 0 and abs(pos[i - 1] - t) < abs(pos[i] - t):
            i -= 1
        P = int(per[i])
        a = pos[i] - P
        g = np.zeros(2 * P)
        s0, s1 = max(0, a), min(len(x), a + 2 * P)
        if s1 > s0:
            g[s0 - a:s1 - a] = x[s0:s1]
        w = np.hanning(2 * P)
        o = int(tau) - P + maxP
        if o >= 0:
            y[o:o + 2 * P] += g * w
            ws[o:o + 2 * P] += w
        if vo[i]:
            k = min(len(f0) - 1, int(t) // H)
            spoken = f0[k] if f0[k] > 0 else med
            hz = target_hz * (spoken / med) ** keep
            ts = tau / sr
            if ts > 0.12:  # vibrato only on held notes, after the attack
                hz *= 2 ** (vibrato / 12 * np.sin(2 * np.pi * 5.5 * ts) * min(1.0, (ts - 0.12) / 0.15))
            tau += sr / hz
        else:
            tau += P
    y = y[maxP:maxP + out_len] / np.maximum(ws[maxP:maxP + out_len], 1.0)
    return y.astype(np.float32)


# ------------------------------------------------------------------ rhythm

def _tokens(lyric):
    """Lyric words with 'breath after' flags (a comma or a question mark inside the line):
    'Moo, moo, moo!' -> [('moo', True), ('moo', True), ('moo', False)]."""
    out = []
    for tok in lyric.split():
        core = re.sub(r"[^\w']", "", tok.lower())
        if core:
            out.append((core, bool(re.search(r"[,;:?!.]$", tok))))
    return out


def _syllables(word):
    w = word.lower().strip("'")
    groups = re.findall(r"[aeiouy]+", w)
    n = len(groups)
    if w.endswith("e") and n > 1 and not w.endswith(("le", "ee")):
        n -= 1
    return max(1, n)


def rhythm(tokens, eighths=16, hold=4):
    """Durations in eighth notes for each word, summing to `eighths`: stressed words start on a beat, little words are
    quick eighths, a comma earns a breath, the last word is held for `hold` eighths."""
    n = len(tokens)
    if n == 0:
        return []
    if n == 1:
        return [eighths]
    hold = min(hold, max(1, eighths - (n - 1)))
    room = eighths - hold
    INF = 1e9
    # best[i][p]: cost of placing words i.. starting at eighth p, filling exactly `room`
    best = [[INF] * (room + 1) for _ in range(n)]
    pick = [[0] * (room + 1) for _ in range(n)]
    best_last = [INF] * (room + 1)
    for p in range(room + 1):
        best_last[p] = 0.0 if p == room else INF
    for i in range(n - 2, -1, -1):
        word, comma = tokens[i]
        light = word in LIGHT
        for p in range(room + 1):
            for d in range(1, 7):
                q = p + d
                if q > room:
                    break
                nxt = best_last[q] if i == n - 2 else best[i + 1][q]
                if nxt >= INF:
                    continue
                c = 0.0
                if not light and p % 2:
                    c += 3.0                      # stressed word off the beat
                if light and d >= 2:
                    c += 2.0 + (d - 2)            # little words are quick
                if not light and d == 1:
                    c += 2.0                      # stressed words get at least a quarter note
                need = min(_syllables(word), 3)
                if d < need:
                    c += 1.5 * (need - d)         # "el-e-phant" needs room for its syllables
                if comma and d < 3:
                    c += 0.7                      # a comma wants a breath
                if d >= 5:
                    c += 3.0
                elif d == 4:
                    c += 1.0
                if c + nxt < best[i][p]:
                    best[i][p], pick[i][p] = c + nxt, d
        if all(b >= INF for b in best[i]):
            # too many words for the room: every word an eighth, the line just runs a little over
            return [1] * (n - 1) + [max(1, eighths - (n - 1))]
    if best[0][0] >= INF:
        return [1] * (n - 1) + [max(1, eighths - (n - 1))]
    out, p = [], 0
    for i in range(n - 1):
        d = pick[i][p]
        out.append(d)
        p += d
    out.append(hold)
    return out


def _note_at(phrase, beat_pos):
    t, last = 0.0, None
    for note, beats in phrase:
        if note is not None:
            last = note
        if t <= beat_pos < t + float(beats) and note is not None:
            return note
        t += float(beats)
    return last if last is not None else 0


def _hz(midi):
    return 440.0 * 2 ** ((midi - 69) / 12)


def _align(tokens, words):
    """Pair lyric tokens with the voice service's words (same order); returns comma flags per spoken word."""
    flags = []
    j = 0
    for w in words:
        core = re.sub(r"[^\w']", "", w["text"].lower())
        flag = False
        while j < len(tokens):
            tk, cm = tokens[j]
            j += 1
            if tk == core or tk.startswith(core) or core.startswith(tk):
                flag = cm
                break
        flags.append(flag)
    return flags


def stretch(x, n_out, sr=SR):
    """Time-stretch x to n_out samples with ffmpeg's rubberband (formants preserved), pitch unchanged."""
    n_out = max(64, int(n_out))
    if len(x) < 256:
        return np.pad(x, (0, max(0, n_out - len(x))))[:n_out]
    tempo = len(x) / n_out
    if abs(tempo - 1) < 0.02:
        y = x
    else:
        import subprocess
        try:
            out = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "-",
                                  "-af", f"rubberband=tempo={tempo:.5f}:formant=preserved:pitchq=quality:window=standard",
                                  "-f", "f32le", "-"], input=x.astype(np.float32).tobytes(), capture_output=True,
                                 check=True).stdout
            y = np.frombuffer(out, dtype=np.float32).astype(np.float64)
        except Exception:  # no rubberband in this ffmpeg: PSOLA does the stretch too
            return psola(x, n_out, median_f0(x) or 220.0, keep=1.0, vibrato=0.0, sr=sr).astype(np.float64)
    if len(y) >= n_out:
        return y[:n_out]
    return np.pad(y, (0, n_out - len(y)))


def sing_line(audio, words, lyric, phrase, beat, root, beats=8, voice_hz=None, center=None):
    """audio/words: the spoken line from tts.synth. phrase: [[note, beats], ...] (semitones above root, None = rest).
    voice_hz: the singer's speaking pitch (the same for the whole song, so every line is in the same octave);
    center: the song's average note. Returns (sung audio starting at the line's downbeat, words with new times,
    notes [(t, note, beats)])."""
    if not words:
        return audio, words, []
    tokens = [(re.sub(r"[^\w']", "", w["text"].lower()), False) for w in words]
    flags = _align(_tokens(lyric), words)
    tokens = [(t, f) for (t, _), f in zip(tokens, flags)]
    durs = rhythm(tokens, eighths=int(round(beats * 2)))
    e = beat / 2
    # the singer's octave: the tune's notes moved to sit closest to the voice's own pitch
    vh = voice_hz or median_f0(audio) or 220.0
    vm = 69 + 12 * np.log2(vh / 440.0)
    onsets = np.concatenate([[0], np.cumsum(durs)[:-1]])
    notes_rel = [_note_at(phrase, on / 2) for on in onsets]
    mean_rel = center if center is not None else (float(np.mean(notes_rel)) if notes_rel else 0)
    octave = int(np.round((vm + 1.5 - (root + mean_rel)) / 12))  # the closest octave, leaning a little higher
    # word segments: from a little before each word to the next word (consonants at the end are kept)
    n = len(audio)
    cuts = []
    for k, w in enumerate(words):
        s = max(0, int((w["start"] - 0.02) * SR))
        nxt = int(words[k + 1]["start"] * SR) - int(0.005 * SR) if k + 1 < len(words) else n
        end = min(nxt, int((w["end"] + 0.12) * SR), n)
        cuts.append((s, max(s + 64, end)))
    total = int((beats * beat + 0.6) * SR)
    out = np.zeros(total, np.float32)
    new_words, notes = [], []
    for k, (w, (s, en)) in enumerate(zip(words, cuts)):
        seg = audio[s:en].astype(np.float64)
        slot = durs[k] * e
        last = k == len(words) - 1
        want = slot * (0.92 if not last else 0.85)
        natural = len(seg) / SR
        L = int(SR * float(np.clip(want, natural * 0.55, natural * 2.4)))
        target = root + notes_rel[k] + 12 * octave
        # length first with rubberband (formants kept, clean on long vowels), then the note with PSOLA at the same
        # length (no grain repeats, so no buzz); a little of the spoken melody stays so it sounds like a person
        stretched = stretch(seg, L)
        sung = psola(stretched, len(stretched), _hz(target), keep=0.4 if not last else 0.3, vibrato=0.12)
        # gentle edges, then cut at the next word's onset so the rhythm stays crisp
        f = min(len(sung) // 4, int(0.012 * SR))
        if f > 1:
            sung[:f] *= np.linspace(0, 1, f)
            sung[-f:] *= np.linspace(1, 0, f)
        at = int(onsets[k] * e * SR)
        lim = int((onsets[k] + durs[k]) * e * SR) + int(0.03 * SR) if not last else total
        seg_end = min(at + len(sung), lim, total)
        if seg_end - at > 8:
            piece = sung[:seg_end - at].copy()
            ff = min(len(piece) // 4, int(0.02 * SR))
            if at + len(sung) > lim and ff > 1:
                piece[-ff:] *= np.linspace(1, 0, ff)
            out[at:seg_end] += piece
        t0 = onsets[k] * e
        new_words.append(dict(w, start=round(t0, 3), end=round(t0 + min(L / SR, slot), 3)))
        notes.append((t0, notes_rel[k], durs[k] / 2))
    peak = float(np.max(np.abs(out))) or 1.0
    out = out / peak * 0.89
    return out.astype(np.float32), new_words, notes
