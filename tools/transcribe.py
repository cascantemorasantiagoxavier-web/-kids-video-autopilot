"""Speech recognition for the Listen workflow: are the sung words understandable, and when are they heard?

    python tools/transcribe.py FILE OUT.json [--start S] [--end E]

Writes {"text", "words": [{"w", "start", "end", "p"}]} using faster-whisper (small.en, CPU, int8). If the words a
child would hear differ from the lyrics, the singing needs work.
"""
import argparse
import json
import subprocess
import tempfile


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("out")
    ap.add_argument("--start", type=float, default=None)
    ap.add_argument("--end", type=float, default=None)
    ap.add_argument("--prompt", default=None, help="the expected words (lyrics), to help the recogniser")
    a = ap.parse_args()
    from faster_whisper import WhisperModel
    with tempfile.NamedTemporaryFile(suffix=".wav") as tmp:
        cmd = ["ffmpeg", "-v", "error", "-y"]
        if a.start is not None:
            cmd += ["-ss", str(a.start)]
        cmd += ["-i", a.file]
        if a.end is not None:
            cmd += ["-t", str(a.end - (a.start or 0))]
        cmd += ["-ac", "1", "-ar", "16000", tmp.name]
        subprocess.run(cmd, check=True)
        import numpy as np
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", tmp.name, "-f", "f32le", "-"], check=True,
                             capture_output=True).stdout
        audio = np.frombuffer(raw, dtype=np.float32).copy()  # decoded here: no PyAV version trouble
        model = WhisperModel("small.en", device="cpu", compute_type="int8")
        segs, _ = model.transcribe(audio, word_timestamps=True, vad_filter=False, beam_size=5, initial_prompt=a.prompt)
        off = a.start or 0.0
        words, text = [], []
        for s in segs:
            text.append(s.text.strip())
            for w in s.words or []:
                words.append({"w": w.word.strip(), "start": round(w.start + off, 2), "end": round(w.end + off, 2),
                              "p": round(w.probability, 2)})
    json.dump({"text": " ".join(text), "words": words}, open(a.out, "w"), indent=1)
    print(" ".join(text))


if __name__ == "__main__":
    main()
