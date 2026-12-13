"""Render the song band's real instruments with earshot into assets/instruments/ (FLAC, mono 48 kHz).

    python tools/make_instruments.py

Pitched notes are learned from real recordings note by note (earshot: marimba, harp, pizzicato) or modelled
(glockenspiel); drums are real kit takes. engine/music.py plays them through a tiny sampler (nearest note, resampled
by at most a semitone and a half). earshot renders are free to use, commercially too.
"""
import json
import os
import subprocess

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "instruments")
NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]


def note_name(m):
    return f"{NAMES[m % 12]}{m // 12 - 1}"


PITCHED = {  # instrument: (earshot args, MIDI notes, seconds kept)
    "marimba": (["--sound", "note/marimba"], range(57, 88, 3), 1.6),
    "glock": (["--sound", "note/glockenspiel"], range(72, 97, 3), 1.6),
    "harp": (["harp", "--voice", "harp"], range(45, 76, 3), 2.2),
    "pizz": (["pizzicato", "--voice", "pizzicato"], range(33, 64, 3), 1.2),
}
DRUMS = {"kick": "kick/soft", "kick2": "kick/punch", "clap": "clap/group", "clap1": "clap/hands", "shaker": "shaker/tick",
         "tamb": "tambourine/hit", "hat": "hat/closed", "snare": "snare/brush", "roll": "stop/roll"}


def render(args, path, keep):
    tmp = path + ".wav"
    r = subprocess.run(["earshot", "make", *args, "-o", tmp, "--mono", "--seed", "3"], capture_output=True, text=True)
    if r.returncode or not os.path.exists(tmp):
        print("  failed:", (r.stderr or r.stdout)[:200])
        return False
    fade = min(0.4, keep / 3)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-t", str(keep), "-af",
                    f"afade=t=out:st={keep - fade:.2f}:d={fade:.2f}", "-ac", "1", "-ar", "48000", path], check=True)
    os.remove(tmp)
    return True


def main():
    os.makedirs(OUT, exist_ok=True)
    kit = {"pitched": {}, "drums": {}}
    for inst, (args, notes, keep) in PITCHED.items():
        kit["pitched"][inst] = []
        for m in notes:
            path = os.path.join(OUT, f"{inst}_{m}.flac")
            if render([*args, "--pitch", note_name(m)], path, keep):
                kit["pitched"][inst].append(m)
        print(inst, kit["pitched"][inst])
    for name, sound in DRUMS.items():
        if render(["--sound", sound], os.path.join(OUT, f"{name}.flac"), 1.2 if name != "roll" else 1.2):
            kit["drums"][name] = sound
    print("drums", list(kit["drums"]))
    json.dump(kit, open(os.path.join(OUT, "kit.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
