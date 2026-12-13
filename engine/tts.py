"""Narration. One synthesis per scene so every scene's length is exactly its voice, plus word
timings for the karaoke captions.

Provider "edge" uses Microsoft's neural voices through the edge-tts package: no key, natural
voices. It is an unofficial client, so every call retries and the stage fails loudly (and is
retried on the next run) instead of ever shipping a video with a silent or robotic track.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import time

import numpy as np

from .core import BUILD, config, check_budget, spend

SR = 48000
CACHE = os.path.join(BUILD, "tts_cache")


def _decode(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()


def _trim(audio, words):
    """Trim leading/trailing silence and shift the word timings by the same amount."""
    thr = 0.01
    idx = np.where(np.abs(audio) > thr)[0]
    if len(idx) == 0:
        return audio, words
    a = max(0, idx[0] - int(0.03 * SR))
    b = min(len(audio), idx[-1] + int(0.08 * SR))
    off = a / SR
    words = [dict(w, start=max(0.0, w["start"] - off), end=max(0.0, w["end"] - off)) for w in words]
    return audio[a:b], words


def _estimate_words(text, dur):
    toks = re.findall(r"\S+", text)
    total = sum(len(t) + 2 for t in toks) or 1
    out, t = [], 0.0
    for tok in toks:
        d = dur * (len(tok) + 2) / total
        out.append({"text": tok, "start": t, "end": t + d * 0.92})
        t += d
    return out


def voice_settings(voice=None):
    """The default voice, or a named one from config "voices" (e.g. "leo" for Baby Leo's child voice, "singer" for
    sung lines). Unknown names fall back to the default voice."""
    base = dict(config()["voice"])
    if voice:
        base.update(config().get("voices", {}).get(voice, {}))
    return base


def synth(text: str, voice: str | None = None) -> tuple[np.ndarray, list[dict]]:
    """Returns (mono float32 audio at 48 kHz, [{text,start,end}] in seconds). voice: a key of config "voices"."""
    v = voice_settings(voice)
    if v["provider"] != "edge":
        raise RuntimeError(f"voice provider {v['provider']!r} is not implemented")
    text = re.sub(r"\s+", " ", text).strip()
    key = hashlib.sha1(json.dumps([text, v["voice"], v["rate"], v["pitch"]]).encode()).hexdigest()[:16]
    os.makedirs(CACHE, exist_ok=True)
    mp3, meta = os.path.join(CACHE, key + ".mp3"), os.path.join(CACHE, key + ".json")
    if not (os.path.exists(mp3) and os.path.exists(meta)):
        check_budget("tts_chars", len(text))
        import edge_tts  # imported lazily so validation and previews work without it
        last = None
        for attempt in range(4):
            try:
                comm = edge_tts.Communicate(text, v["voice"], rate=v["rate"], pitch=v["pitch"],
                                            boundary="WordBoundary")
                words, buf = [], bytearray()
                for chunk in comm.stream_sync():
                    if chunk["type"] == "audio":
                        buf.extend(chunk["data"])
                    elif chunk["type"] == "WordBoundary":
                        s = chunk["offset"] / 1e7
                        words.append({"text": chunk["text"], "start": s, "end": s + chunk["duration"] / 1e7})
                if len(buf) < 2000:
                    raise RuntimeError("TTS returned no audio")
                tmp = mp3 + ".part"
                with open(tmp, "wb") as f:
                    f.write(buf)
                os.replace(tmp, mp3)
                with open(meta, "w") as f:
                    json.dump(words, f)
                spend("tts_chars", len(text))
                break
            except Exception as e:  # network hiccups are common; back off and retry
                last = e
                time.sleep(3 * (attempt + 1) ** 2)
        else:
            raise RuntimeError(f"text-to-speech failed after 4 attempts: {last}")
    audio = _decode(mp3)
    words = json.load(open(meta))
    if not words:
        words = _estimate_words(text, len(audio) / SR)
    audio, words = _trim(audio, words)
    peak = float(np.max(np.abs(audio))) or 1.0
    return (audio / peak * 0.89).astype(np.float32), words


def silent_synth(text: str, voice: str | None = None) -> tuple[np.ndarray, list[dict]]:
    """Offline stand-in used ONLY by `python -m engine test-render`: a quiet tone with estimated
    word timings, so the renderer can be exercised where the TTS service is unreachable. The
    production path never calls this."""
    words = len(re.findall(r"\S+", text))
    dur = max(1.2, words / 2.6)
    t = np.arange(int(dur * SR)) / SR
    audio = (0.05 * np.sin(2 * np.pi * 220 * t)).astype(np.float32)
    return audio, _estimate_words(text, dur)
