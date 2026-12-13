"""Baby Leo #2 - "Hello, Zoo!" (song_story). Run from the repo root:  python3 plans/2026-12-14/build.py
Writes scenes/*.svg and plan.json. Original lyrics and melodies; art from tools/svgkit.py (BABY LEO + ZOO sections).
"""
import os
import sys

sys.path.insert(0, os.getcwd())
from tools.svgkit import *  # noqa: E402,F403
from tools.svgkit import _shade  # noqa: E402
from tools.leo import Episode, sung, talk  # noqa: E402

DATE = "2026-12-14"
BPM = 110
ep = Episode(DATE, BPM)
B = ep.beat
GOLD, PINK, SKY = "#ffd23f", "#ff9ac8", "#9fe0ff"
NOTES = ("#ff5a6e", "#38c8ff", "#ffd23f", "#4dc96a", "#b98cff")


def notes(k=0, xs=(240, 1680, 380, 1540), ys=(260, 300, 520, 560)):
    return "".join(music_note_pro(x, y, 0.55, NOTES[(i + k) % 5], (-14, 12, 8, -10)[i % 4], "beamed" if (i + k) % 2 else "eighth")
                   for i, (x, y) in enumerate(zip(xs, ys)))


def leo(x, y, s, pose, hat="sun", flip=False, look=(0, 0)):
    return lambda f: baby_leo_pro(x, y, s, pose, f, hat=hat, flip=flip, look=look)


def rock(x, y, w=520, h=260, color="#9aa0b4"):
    d = smooth_d([(x - w / 2, y), (x - w / 2 + 30, y - h * 0.7), (x - w / 6, y - h), (x + w / 4, y - h * 0.9), (x + w / 2, y - h * 0.4), (x + w / 2 - 10, y)])
    return (f'<path d="{d}" fill="{color}" stroke="{_shade(color, -0.55)}" stroke-width="8" stroke-linejoin="round"/>'
            f'<path d="M{x - w / 3} {y - h * 0.7} C {x - w / 6} {y - h * 0.9}, {x + w / 8} {y - h * 0.92}, {x + w / 4} {y - h * 0.82}" stroke="#ffffff" stroke-width="10" fill="none" opacity="0.3" stroke-linecap="round"/>')


def tree(x, y, s=1.0, leaf="#3fae4a"):
    return (f'<rect x="{x - 40 * s:.0f}" y="{y - 600 * s:.0f}" width="{80 * s:.0f}" height="{600 * s:.0f}" fill="#8a5a34" stroke="#4a2c14" stroke-width="8"/>'
            f'<path d="{fluffy([(x - 300 * s, y - 560 * s), (x - 200 * s, y - 840 * s), (x + 60 * s, y - 900 * s), (x + 300 * s, y - 720 * s), (x + 260 * s, y - 520 * s), (x - 60 * s, y - 480 * s)], 0.35)}" '
            f'fill="{leaf}" stroke="#1f6a2a" stroke-width="8"/>')


def water(x, y, w=600, h=120):
    return (f'<ellipse cx="{x}" cy="{y}" rx="{w / 2}" ry="{h / 2}" fill="#5ac8f0" stroke="#2a8ad0" stroke-width="8"/>'
            f'<path d="M{x - w * 0.25} {y - 6} q 30 -14 60 0 M{x + w * 0.05} {y + 16} q 30 -14 60 0" stroke="#ffffff" stroke-width="6" fill="none" opacity="0.7" stroke-linecap="round"/>')


def sunset():
    gid, gdef = linear([(0, "#ff9a5a", 0.55), (0.6, "#ffcf8a", 0.25), (1, "#ffcf8a", 0)])
    return gdef + f'<rect width="1920" height="1080" fill="url(#{gid})"/>'


SONG = {
    "bpm": BPM, "root": 57, "progression": [0, 9, 5, 7],
    "tunes": {
        "chorus": {"chords": [0, 0, 5, 7, 0, 5, 7, 0],
                   "phrases": [[[4, 1], [7, 1], [12, 2], [4, 1], [7, 1], [12, 2]],
                               [[9, 1], [9, 1], [7, 1], [7, 1], [5, 1], [4, 1], [2, 2]],
                               [[0, 0.5], [0, 0.5], [4, 1], [4, 1], [7, 1], [7, 0.5], [7, 0.5], [9, 1], [7, 2]],
                               [[5, 1], [5, 1], [4, 1], [2, 1], [7, 1], [11, 1], [12, 2]]]},
        "verse": {"chords": [0, 9, 5, 7, 0, 9, 7, 0],
                  "phrases": [[[12, 1], [12, 1], [9, 1], [12, 1], [7, 1], [7, 1], [7, 2]],
                              [[5, 1], [5, 1], [5, 1], [4, 1], [2, 1], [4, 1], [7, 2]],
                              [[4, 1], [4, 1], [4, 1], [7, 1], [9, 1], [9, 1], [9, 2]],
                              [[7, 1], [5, 1], [4, 1], [2, 1], [0, 3], [None, 1]]]},
    },
}
CHORUS = ["Hello, zoo! Hello, zoo!",
          "Lots of friends are waiting for you!",
          "Stomp like an elephant, roar like a lion,",
          "Baby Leo's at the zoo, hello, zoo!"]
HOOK = "Roar! Before you meet 4 zoo friends, guess who says roar!"

# ---------------------------------------------------------------- s01 hook
ep.bg("s01", zoo_pro(1, 800))
ep.char("s01", "leo", leo(900, 1000, 0.86, "wave", look=(3, -2)), "happy", bob=6, period=1.6)
ep.lay("s01", "roar", pro_bubble(1450, 360, "ROAR?", 80), on_word="roar", bob=5)
row = (elephant_pro(-300, 0, 0.2, "silhouette", shadow=False) + lion_pro(-80, 0, 0.28, palette="silhouette", shadow=False)
       + monkey_pro(120, 0, 0.32, palette="silhouette", shadow=False) + giraffe_pro(300, 0, 0.17, palette="silhouette", shadow=False))
ep.lay("s01", "four", f'<rect x="1100" y="560" width="690" height="250" rx="40" fill="#ffffff" opacity="0.85" stroke="#3a3058" stroke-width="7"/>'
       f'<g transform="translate(1450 790) scale(0.9)">{row}</g>' + badge(1445, 560, "4 ZOO FRIENDS", 44, GOLD, w=420), on_word="friends", bob=3)
ep.lay("s01", "hi", pro_bubble(560, 520, "HELLO, ZOO!", 54, tail="right"), on_word="hello", bob=4)
ep.ambient("s01", "sparkles")

# ---------------------------------------------------------------- s02 chorus
ep.bg("s02", zoo_pro(2, 820, gate=False))
ep.char("s02", "leo", leo(620, 1010, 0.86, "walk"), "sing", bob=10, period=B, move=[220, 0])
ep.lay("s02", "notes", notes(0), bob=12, period=B, sway=6, anchor=[0.5, 0.4])
ep.lay("s02", "hello", pro_label(1260, 330, "HELLO, ZOO!", 96, GOLD), on_word="hello", bob=6, period=B)
ep.lay("s02", "stomp", pro_label(1260, 560, "STOMP! ROAR!", 72, PINK), on_word="stomp", bob=6, period=B)
ep.ambient("s02", "sparkles")

# ---------------------------------------------------------------- s03 who is big and gray? (a trunk behind a rock)
ep.bg("s03", zoo_pro(3, 830, gate=False))
ep.lay("s03", "ele", elephant_pro(1280, 980, 0.75, trunk="up", look=(-3, 0)), bob=2, period=3.0)
ep.lay("s03", "rock", rock(1240, 990, 900, 420, "#c8a070"), bob=0)
ep.char("s03", "leo", leo(430, 1010, 0.86, "point", look=(5, -3)), "curious", bob=5, period=1.8)
ep.lay("s03", "q", pro_label(1000, 330, "?", 200, GOLD) + pro_label(1560, 260, "?", 150, GOLD), on_word="who", bob=8, period=2.4, sway=4)
ep.lay("s03", "big", badge(1240, 160, "BIG AND GRAY!", 56, "#e6e9f0", w=480), on_word="gray", bob=4)

# ---------------------------------------------------------------- s04 verse: the elephant
ep.bg("s04", zoo_pro(4, 820, gate=False), water(1500, 920, 500, 110))
ep.char("s04", "ele", lambda f: elephant_pro(1180, 990, 0.82, face=f, trunk="up", look=(-3, 0)), "happy", bob=8, period=B)
ep.char("s04", "leo", leo(430, 1010, 0.82, "jump"), "laugh", bob=14, period=B, phase=B / 2)
ep.lay("s04", "toot", pro_label(1300, 300, "TOOT, TOOT!", 80, "#ffffff") + pro_label(800, 300, "TOOT!", 76, GOLD), on_word="toot", bob=6, period=B)
ep.lay("s04", "thump", pro_label(430, 400, "THUMP! THUMP!", 64, PINK), on_word="thump", bob=6, period=B)
ep.ambient("s04", "sparkles")

# ---------------------------------------------------------------- s05 elephants drink with their trunks; a baby elephant is a calf
ep.bg("s05", zoo_pro(5, 820, gate=False), water(1000, 960, 900, 150))
ep.char("s05", "ele", lambda f: elephant_pro(760, 980, 0.8, face=f, trunk="ground", look=(3, 1)), "happy", bob=3, period=3.2)
ep.char("s05", "calf", lambda f: elephant_pro(1440, 990, 0.42, face=f, flip=True, look=(-3, 0)), "happy", on_word="calf", bob=5, period=2.4)
ep.lay("s05", "slurp", pro_label(1000, 420, "SLURP!", 100, SKY) + "".join(glossy_drop(x, y, 0.35) for x, y in ((1040, 860), (1100, 820), (980, 800))),
       on_word="drink", bob=6)
ep.lay("s05", "calf_l", badge(1440, 560, "CALF", 70, GOLD, w=280), on_word="calf", bob=4)
ep.char("s05", "leo", leo(320, 1010, 0.66, "clap", look=(5, -2)), "joy", bob=5, period=2.2)

# ---------------------------------------------------------------- s06 verse: the lion
ep.bg("s06", zoo_pro(6, 830, gate=False), rock(1250, 980, 620, 200, "#c8a070"))
ep.char("s06", "lion", lambda f: lion_pro(1250, 840, 0.95, face=f, look=(-4, 0)), "sing", bob=8, period=B)
ep.char("s06", "leo", leo(460, 1010, 0.82, "sing"), "sing", bob=10, period=B, phase=B / 2)
ep.lay("s06", "roar", pro_label(1390, 280, "ROAR!", 100, GOLD) + pro_label(780, 300, "ROAR!", 76, "#ffffff"), on_word="roar", bob=6, period=B)
ep.lay("s06", "notes", notes(1, xs=(240, 1720, 320), ys=(240, 620, 560)), bob=12, period=B, sway=6)

# ---------------------------------------------------------------- s07 lions live in prides; a roar carries far
ep.bg("s07", zoo_pro(7, 820, gate=False), rock(960, 1000, 1300, 230, "#c8a070"))
ep.char("s07", "lion1", lambda f: lion_pro(620, 830, 0.8, face=f, look=(3, 0)), "happy", bob=3, period=3.2)
ep.char("s07", "lion2", lambda f: lion_pro(1240, 830, 0.8, face=f, look=(-3, 0), mane=False), "happy", bob=3, period=3.4, phase=1)
ep.char("s07", "cub", lambda f: lion_pro(930, 850, 0.45, face=f, mane=False), "happy", bob=6, period=2.0)
ep.char("s07", "leo", leo(1660, 1010, 0.66, "sing", flip=True, look=(-5, -2)), "sing", bob=6, period=2.2)
ep.lay("s07", "pride", badge(960, 200, "A PRIDE = A LION GROUP", 52, GOLD, w=680), on_word="prides", bob=4)
ep.lay("s07", "far", sound_waves(1440, 420, 4, 60, 50, 0, 60, "#ffffff", 12) + pro_label(1560, 330, "FAR, FAR!", 64, "#ffffff"), on_word="far", bob=4)

# ---------------------------------------------------------------- s08 chorus again: dancing with the elephant and the lion
ep.bg("s08", zoo_pro(8, 820, gate=True))
ep.char("s08", "ele", lambda f: elephant_pro(1440, 990, 0.62, face=f, trunk="up", flip=True), "happy", bob=10, period=B)
ep.char("s08", "lion", lambda f: lion_pro(500, 1000, 0.62, face=f), "sing", bob=10, period=B, phase=B / 2)
ep.char("s08", "leo", leo(960, 1010, 0.84, "jump"), "laugh", bob=16, period=B)
ep.lay("s08", "notes", notes(2, xs=(700, 1220, 260, 1700), ys=(240, 220, 320, 300)), bob=12, period=B, sway=6)
ep.ambient("s08", "sparkles")

# ---------------------------------------------------------------- s09 verse: the monkeys
ep.bg("s09", zoo_pro(9, 840, gate=False), tree(1400, 900, 1.0), branch_pro(1100, 420, 1720, 380, 40, leaves=4, seed=9))
ep.char("s09", "mk1", lambda f: monkey_pro(1300, 410, 0.8, face=f, pose="hang"), "sing", bob=10, period=B, sway=6, anchor=[0.68, 0.38])
ep.char("s09", "mk2", lambda f: monkey_pro(1570, 990, 0.75, face=f, pose="wave", flip=True, banana=True), "sing", bob=10, period=B, phase=B / 2)
ep.char("s09", "leo", leo(520, 1010, 0.82, "jump"), "laugh", bob=14, period=B)
ep.lay("s09", "ooh", pro_label(700, 300, "OOH OOH, AH AH!", 80, GOLD), on_word="ooh", bob=6, period=B)
for k, (w, px) in enumerate((("one", 380), ("two", 520), ("three", 660))):
    ep.lay("s09", f"n{k}", badge(px, 410, str(k + 1), 56, "#ffffff", w=100), on_word=w, bob=4)

# ---------------------------------------------------------------- s10 some monkeys hold on with their tails
mk_tail = (f'<path d="M944 550 C 910 490, 1000 440, 994 400" stroke="#3a2414" stroke-width="22" fill="none" stroke-linecap="round"/>'
           f'<path d="M944 550 C 910 490, 1000 440, 994 400" stroke="#9a6a3e" stroke-width="12" fill="none" stroke-linecap="round"/>'
           f'<path d="M994 400 c 40 -10, 50 -50, 10 -56 c -30 -4, -40 30, -14 36" stroke="#3a2414" stroke-width="20" fill="none" stroke-linecap="round"/>'
           f'<path d="M994 400 c 40 -10, 50 -50, 10 -56 c -30 -4, -40 30, -14 36" stroke="#9a6a3e" stroke-width="10" fill="none" stroke-linecap="round"/>'
           f'<g transform="rotate(180 980 510)">{monkey_pro(980, 510, 0.9, pose="wave", look=(0, 3))}</g>')
ep.bg("s10", zoo_pro(10, 840, gate=False), tree(400, 900, 0.9), branch_pro(380, 380, 1500, 360, 46, leaves=5, seed=10))
ep.lay("s10", "mk", mk_tail, sway=5, anchor=[0.52, 0.34], period=2.6)
ep.char("s10", "leo", leo(1500, 1010, 0.8, "point", flip=True, look=(-5, -3)), "surprised", bob=5, period=2.2)
ep.lay("s10", "tail", badge(1420, 440, "TAIL = EXTRA HAND!", 50, GOLD, w=560)
       + '<path d="M1140 440 Q 1080 400 1016 392" stroke="#1b1d3a" stroke-width="16" fill="none" stroke-linecap="round"/>'
       + '<path d="M1140 440 Q 1080 400 1016 392" stroke="#ffffff" stroke-width="9" fill="none" stroke-linecap="round"/>'
       + '<circle cx="1016" cy="392" r="14" fill="#ffffff" stroke="#1b1d3a" stroke-width="6"/>', on_word="tails", bob=4)

# ---------------------------------------------------------------- s11 verse: the giraffe
ep.bg("s11", zoo_pro(11, 840, gate=False), tree(1560, 940, 1.15, "#4ab84a"))
ep.char("s11", "gir", lambda f: giraffe_pro(1200, 1000, 0.85, face=f, look=(3, -3)), "sing", bob=8, period=B)
ep.char("s11", "leo", leo(500, 1010, 0.82, "jump", look=(4, -4)), "laugh", bob=14, period=B, phase=B / 2)
ep.lay("s11", "up", pro_label(520, 320, "UP, UP, UP!", 90, GOLD), on_word="up", bob=6, period=B)
ep.lay("s11", "munch", pro_label(1640, 200, "MUNCH!", 70, "#ffffff"), on_word="munch", bob=6, period=B)

# ---------------------------------------------------------------- s12 giraffes are the tallest land animals; long dark tongues
ep.bg("s12", zoo_pro(12, 840, gate=False), tree(1450, 960, 1.2, "#4ab84a"))
ep.char("s12", "gir", lambda f: giraffe_pro(1060, 1000, 0.88, face=f, look=(4, -3)), "happy", bob=3, period=3.2)
ep.lay("s12", "tongue", leaf_pro(1372, 236, 0.9, "#4fb84a", 30) + '<path d="M1232 334 C 1292 348, 1342 310, 1356 266" stroke="#3a2a5a" stroke-width="24" fill="none" stroke-linecap="round"/>'
       '<path d="M1232 334 C 1292 348, 1342 310, 1356 266" stroke="#6a4a9a" stroke-width="14" fill="none" stroke-linecap="round"/>', on_word="tongues", bob=3, period=3.2)
ep.char("s12", "leo", leo(420, 1010, 0.78, "point", look=(5, -5)), "surprised", bob=5, period=2.2)
ep.lay("s12", "tall", badge(560, 300, "TALLEST ON LAND!", 56, GOLD, w=560), on_word="tallest", bob=4)

# ---------------------------------------------------------------- s13 chorus finale: everybody together
ep.bg("s13", zoo_pro(13, 830, gate=True))
ep.char("s13", "gir", lambda f: giraffe_pro(1620, 1000, 0.62, face=f, flip=True), "sing", bob=8, period=B)
ep.char("s13", "ele", lambda f: elephant_pro(360, 930, 0.5, face=f, trunk="up"), "happy", bob=10, period=B, phase=B / 2)
ep.char("s13", "lion", lambda f: lion_pro(1260, 900, 0.5, face=f), "sing", bob=10, period=B)
ep.char("s13", "mk", lambda f: monkey_pro(690, 900, 0.55, face=f), "sing", bob=12, period=B, phase=B / 2)
ep.char("s13", "leo", leo(960, 1010, 0.82, "jump"), "laugh", bob=16, period=B)
ep.lay("s13", "notes", notes(3, xs=(260, 1660, 620, 1300), ys=(240, 280, 300, 300)), bob=12, period=B, sway=6)
ep.lay("s13", "hello", pro_label(960, 140, "HELLO, ZOO!", 100, PINK), on_word="hello", bob=6, period=B)
ep.ambient("s13", "sparkles")

# ---------------------------------------------------------------- s14 bye-bye, zoo friends
ep.bg("s14", zoo_pro(14, 820, gate=True), sunset())
ep.char("s14", "leo", leo(860, 1010, 0.86, "wave", look=(3, -2)), "joy", bob=5, period=2.4)
ep.char("s14", "ele", lambda f: elephant_pro(1200, 900, 0.36, face=f, flip=True), "happy", on_word="elephant", bob=4, period=2.6)
ep.char("s14", "lion", lambda f: lion_pro(1430, 900, 0.38, face=f), "happy", on_word="lion", bob=4, period=2.6)
ep.char("s14", "mk", lambda f: monkey_pro(1610, 900, 0.42, face=f, flip=True), "happy", on_word="monkey", bob=5, period=2.2)
ep.char("s14", "gir", lambda f: giraffe_pro(1770, 900, 0.32, face=f, flip=True), "happy", on_word="giraffe", bob=4, period=2.6)
ep.lay("s14", "bye", pro_label(1000, 320, "BYE-BYE!", 110, GOLD), on_word="bye", bob=5)

# ---------------------------------------------------------------- thumbnail: Leo and a friendly lion (text goes left)
ep.bg("thumb", zoo_pro(15, 820, gate=False),
      lion_pro(980, 1010, 1.05, face="sing", look=(-4, 0)), baby_leo_pro(460, 1030, 0.95, "jump", "laugh", hat="sun"),
      music_note_pro(1300, 230, 0.8, "#ff5a6e", 10), music_note_pro(700, 200, 0.7, "#38c8ff", -10, "beamed"))

scenes = [
    talk("s01", "s01.svg", [(None, HOOK + " Today, Baby Leo is going to the zoo!"), ("leo", "Hello, zoo!")], "zoom_out",
         chapter="Hello, zoo!"),
    sung("s02", "s02.svg", "chorus", CHORUS, "pan_right"),
    talk("s03", "s03.svg", [(None, "Look, Leo! Who is behind that rock? Somebody big and gray!"), ("leo", "Who? Who?"), ("sfx", "elephant_toot")], "zoom_in",
         focus=[0.6, 0.5]),
    sung("s04", "s04.svg", "verse", ["Who is big and gray? Toot, toot, toot!", "An elephant says hi to you!",
                                     "Swing, swing, swing your long, long trunk,", "Baby Leo stomps, thump, thump, thump!"], "zoom_in",
         chapter="Toot! The elephant"),
    talk("s05", "s05.svg", [(None, "Elephants drink with their trunks. They suck up water, then pour it into their mouths!"),
                            ("leo", "Slurp!"), (None, "And a baby elephant is called a calf.")], "pan_right"),
    sung("s06", "s06.svg", "verse", ["Who has a big mane? Roar, roar, roar!", "A friendly lion says hi to you!",
                                     "Shake, shake, shake your fluffy mane,", "Baby Leo roars, and roars again!"], "zoom_in",
         chapter="Roar! The lion"),
    talk("s07", "s07.svg", [(None, "Lions live together in groups called prides. And a lion's roar can be heard far, far away!"),
                            ("leo", "Roar!")], "zoom_out"),
    sung("s08", "s08.svg", "chorus", CHORUS, "zoom_out"),
    sung("s09", "s09.svg", "verse", ["Who swings in the trees? Ooh, ooh, ah, ah!", "A silly monkey says hi to you!",
                                     "Swing, swing, swing from tree to tree,", "Baby Leo jumps, one, two, three!"], "pan_left",
         chapter="Ooh ooh! The monkeys"),
    talk("s10", "s10.svg", [(None, "Look! Some monkeys hold on with their tails, like an extra hand!"),
                            ("leo", "Wow!"), ("sfx", "monkey_ooh")], "zoom_in", focus=[0.5, 0.45]),
    sung("s11", "s11.svg", "verse", ["Who is very tall? Up, up, up!", "A tall giraffe says hi to you!",
                                     "Munch, munch leaves at the very top,", "Baby Leo stretches, up, up, stop!"], "pan_right",
         chapter="Up, up! The giraffe"),
    talk("s12", "s12.svg", [(None, "Giraffes are the tallest animals on land. And they have long, dark tongues!"),
                            ("leo", "So tall!")], "zoom_in", focus=[0.5, 0.4]),
    sung("s13", "s13.svg", "chorus", CHORUS, "zoom_in", focus=[0.5, 0.55], chapter="Sing along!"),
    talk("s14", "s14.svg", [(None, "What a fun day at the zoo! Bye-bye, elephant! Bye-bye, lion! Bye-bye, monkey! Bye-bye, giraffe!"),
                            ("leo", "Bye-bye, zoo!")], "zoom_out"),
]
SHORT2 = scenes[5]["sung"]["lines"][:2] + ["Who has a big mane? Roar, roar, roar!"]

plan = {
    "date": DATE,
    "format": "song_story",
    "series": "Baby Leo",
    "hold_for_review": True,
    "topic": "Baby Leo goes to the zoo: a sing-along story with an original song - an elephant (toot; elephants drink with "
             "their trunks; a baby elephant is a calf), a lion (roar; lions live in prides; a roar carries far), monkeys "
             "(ooh ooh ah ah; some monkeys hold branches with their tails) and a giraffe (the tallest land animal; long dark tongue)",
    "topic_key": "baby-leo-zoo-song",
    "research": {
        "summary": ("Elephants: 'the elephant sucks water only part way up the trunk, curls it toward its mouth, tilts its head "
                    "up' and lets it pour into its mouth; 'a baby elephant, called a calf' (San Diego Zoo, Elephant). Lions: "
                    "'They usually live in groups of 15 or more animals called prides'; a roar 'can carry for as far as five "
                    "miles' (National Geographic Kids, Lion). Spider monkeys: the prehensile tail 'can be used like a fifth limb "
                    "to grab trees' (National Geographic Kids, Spider monkey) - so the script says 'some monkeys'. Giraffes: "
                    "'Giraffes are the tallest land animals'; an '18-inch (46-centimeter) tongue'; the dark tongue may protect "
                    "against sunburn (San Diego Zoo, Giraffe). Elephant 'toot' and monkey 'ooh ooh ah ah' are playful kids' "
                    "sound words. Lyrics and melodies are original."),
        "sources": [
            {"title": "San Diego Zoo Wildlife Explorers: Elephant", "url": "https://animals.sandiegozoo.org/animals/elephant"},
            {"title": "National Geographic Kids: Lion", "url": "https://kids.nationalgeographic.com/animals/mammals/lion/"},
            {"title": "National Geographic Kids: Spider monkey", "url": "https://kids.nationalgeographic.com/animals/mammals/spider-monkey/"},
            {"title": "San Diego Zoo Wildlife Explorers: Giraffe", "url": "https://animals.sandiegozoo.org/node/66"},
        ],
    },
    "hooks": [l.strip() for l in open(os.path.join("plans", DATE, "hooks.txt")) if l.strip()],
    "hook": HOOK,
    "titles": [l.strip() for l in open(os.path.join("plans", DATE, "titles.txt")) if l.strip()],
    "title": "Zoo Song for Kids: 4 Animal Friends",
    "thumbnail_text": "ROAR!",
    "thumbnail": {"svg": "thumb.svg", "text_side": "left", "zoom": 1.0},
    "description": ("A zoo song for kids with Baby Leo! Sing along and meet 4 zoo animals: an elephant, a lion, the monkeys and a giraffe.\n"
                    "A zoo animals song for toddlers and preschoolers with animal sounds, easy true facts and counting to three."),
    "tags": ["zoo song for kids", "zoo animals for kids", "animal song for toddlers", "baby leo", "kids songs", "toddler songs",
             "zoo animals song", "elephant song for kids", "lion roar for kids", "monkey song for kids", "giraffe for kids",
             "songs for preschoolers", "learn animals for kids", "sing along songs for kids", "animal sounds for kids"],
    "search_queries": ["zoo song for kids", "zoo animals for kids", "animal song for toddlers"],
    "palette": {"bg1": "#ff9a3d", "bg2": "#8a3a10", "accent": "#FFD23F"},
    "song": SONG,
    "scenes": scenes,
    "outro": {"heading": "Bye-bye!", "subheading": "See you soon with Baby Leo!",
              "narration": "That's all for today. See you next time with Baby Leo!"},
    "short": {
        "title": "Who says TOOT and ROAR? Baby Leo zoo song #shorts",
        "description": "Who is big and gray? Who has a big mane? Sing along with Baby Leo at the zoo! A zoo song for kids.",
        "hook_text": "Who says TOOT and ROAR?",
        "scenes": [
            {"from": "s04", "fit": "tall", "keep": ["ele", "leo", "toot"], "narration": " ".join(scenes[3]["sung"]["lines"]),
             "sung": scenes[3]["sung"]},
            {"from": "s06", "fit": "tall", "keep": ["lion", "leo", "roar"], "narration": " ".join(SHORT2),
             "sung": dict(scenes[5]["sung"], lines=SHORT2)},
        ],
    },
}
ep.write_plan(plan)
print("scenes", len(scenes), "files", len(os.listdir(ep.out)))
