"""Render the channel's sound effects with earshot (https://github.com/Leonxlnx/earshot) into assets/sfx/.

    pip install "earshot @ git+https://github.com/Leonxlnx/earshot"   # no model, no network needed to make sounds
    python tools/make_sfx.py

earshot renders new takes of designs learned from public-domain recordings; rendered sounds belong to whoever renders
them and are free to use, commercially too (earshot README). Each file is mono 48 kHz WAV, loudness-normalised.
The engine (engine/music.py sfx) plays these instead of its synthesised placeholders when they exist.
Nothing scary: no lion roar, no screech at full length.
"""
import json
import os
import subprocess

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "sfx")

# name: (earshot design id, extra args)  - transitions first, then the animals and places
KIT = {
    "whoosh": ("whoosh/airy", ["--dur", "0.45", "--lufs", "-20"]),
    "pop": ("pop/mouth", ["--lufs", "-18"]),
    "sparkle": ("gem/sparkle", ["--lufs", "-20"]),
    "ding": ("success/triad", ["--lufs", "-18"]),
    "tick": ("like/twinkle", ["--lufs", "-22"]),
    "boing": ("jump/spring", ["--lufs", "-18"]),
    "cow_moo": ("cow/moo", ["--lufs", "-16"]),
    "pig_oink": ("pig/oink", ["--lufs", "-16"]),
    "sheep_baa": ("sheep/bleat", ["--lufs", "-16"]),
    "duck_quack": ("duck/quack", ["--lufs", "-16"]),
    "rooster": ("rooster/crow", ["--lufs", "-18"]),
    "elephant_toot": ("elephant/trumpet", ["--lufs", "-18"]),
    "monkey_ooh": ("monkey/screech", ["--dur", "1.6", "--lufs", "-20"]),
    "bird_chirp": ("chirp/robin", ["--lufs", "-20"]),
    "wings": ("wings/flap", ["--lufs", "-18"]),
    "splash": ("splash/small", ["--lufs", "-17"]),
    "applause": ("applause/audience", ["--lufs", "-20"]),
}


def main():
    os.makedirs(OUT, exist_ok=True)
    made = {}
    for name, (sound, extra) in KIT.items():
        path = os.path.join(OUT, name + ".wav")
        r = subprocess.run(["earshot", "make", "--sound", sound, "-o", path, "--mono", "--seed", "7", *extra],
                           capture_output=True, text=True)
        line = (r.stdout or r.stderr).strip().splitlines()[0] if (r.stdout or r.stderr).strip() else ""
        print(f"{name:14s} {line}")
        if r.returncode == 0 and os.path.exists(path):
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-ac", "1", "-ar", "48000", path + ".tmp.wav"], check=True)
            os.replace(path + ".tmp.wav", path)
            made[name] = sound
    with open(os.path.join(OUT, "CREDITS.json"), "w") as f:
        json.dump({"made_with": "earshot make (https://github.com/Leonxlnx/earshot, MIT) - rendered takes, free to use",
                   "sounds": made}, f, indent=1)


if __name__ == "__main__":
    main()
