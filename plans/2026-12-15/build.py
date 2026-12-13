"""Baby Leo #3 - "Splash at the Beach!" (song_story). Run from the repo root:  python3 plans/2026-12-15/build.py
Writes scenes/*.svg and plan.json. Original lyrics and melodies; art from tools/svgkit.py (BABY LEO + BEACH sections).
"""
import math
import os
import sys

sys.path.insert(0, os.getcwd())
from tools.svgkit import *  # noqa: E402,F403
from tools.svgkit import _shade  # noqa: E402
from tools.leo import Episode, sung, talk  # noqa: E402

DATE = "2026-12-15"
BPM = 100
ep = Episode(DATE, BPM)
B = ep.beat
GOLD, PINK, SKY = "#ffd23f", "#ff9ac8", "#9fe0ff"
NOTES = ("#ff5a6e", "#38c8ff", "#ffd23f", "#4dc96a", "#b98cff")


def notes(k=0, xs=(240, 1680, 380, 1540), ys=(260, 300, 520, 560)):
    return "".join(music_note_pro(x, y, 0.55, NOTES[(i + k) % 5], (-14, 12, 8, -10)[i % 4], "beamed" if (i + k) % 2 else "eighth")
                   for i, (x, y) in enumerate(zip(xs, ys)))


def leo(x, y, s, pose, hat="sun", flip=False, look=(0, 0)):
    return lambda f: baby_leo_pro(x, y, s, pose, f, hat=hat, flip=flip, look=look)


def splash(x, y, s=1.0):
    return "".join(f'<path d="M{x + dx * s:.0f} {y} q {dx * 0.3 * s:.0f} {-h * s:.0f} {dx * 0.7 * s:.0f} {-h * 0.6 * s:.0f}" stroke="#ffffff" stroke-width="{10 * s:.0f}" '
                   f'fill="none" stroke-linecap="round" opacity="0.9"/>' for dx, h in ((-80, 60), (-40, 90), (40, 90), (80, 60))) + \
        "".join(f'<circle cx="{x + dx * s:.0f}" cy="{y - dy * s:.0f}" r="{r * s:.0f}" fill="#bff4ff" stroke="#2a8ad0" stroke-width="4"/>'
                for dx, dy, r in ((-60, 120, 12), (10, 150, 10), (70, 110, 9)))


def arrows(x, y, color="#ffffff"):
    return (f'<path d="M{x - 60} {y} H{x - 200} M{x - 170} {y - 30} L{x - 205} {y} L{x - 170} {y + 30}" stroke="#1b1d3a" stroke-width="22" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="M{x - 60} {y} H{x - 200} M{x - 170} {y - 30} L{x - 205} {y} L{x - 170} {y + 30}" stroke="{color}" stroke-width="12" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="M{x + 60} {y} H{x + 200} M{x + 170} {y - 30} L{x + 205} {y} L{x + 170} {y + 30}" stroke="#1b1d3a" stroke-width="22" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="M{x + 60} {y} H{x + 200} M{x + 170} {y - 30} L{x + 205} {y} L{x + 170} {y + 30}" stroke="{color}" stroke-width="12" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')


def nest(x, y):
    """A turtle nest: a little sand mound with a cut-away window showing the eggs buried under the sand."""
    out = f'<path d="M{x - 230} {y + 10} C {x - 150} {y - 60}, {x + 150} {y - 60}, {x + 230} {y + 10} Z" fill="#f2c98a" stroke="#c89a50" stroke-width="6"/>'
    out += f'<ellipse cx="{x}" cy="{y + 60}" rx="175" ry="72" fill="#c8964a" stroke="#8a5a1a" stroke-width="6" stroke-dasharray="18 12"/>'
    for dx, dy in ((-100, 60), (-50, 40), (0, 66), (50, 40), (100, 62), (-30, 92), (40, 92), (-75, 92)):
        out += f'<ellipse cx="{x + dx}" cy="{y + dy}" rx="26" ry="22" fill="#fffaf0" stroke="#b8a888" stroke-width="4"/>'
    return out


def sunset():
    gid, gdef = linear([(0, "#ff9a5a", 0.55), (0.6, "#ffcf8a", 0.25), (1, "#ffcf8a", 0)])
    return gdef + f'<rect width="1920" height="1080" fill="url(#{gid})"/>'


SONG = {
    "bpm": BPM, "root": 56, "progression": [0, 5, 7, 0],
    "tunes": {
        "chorus": {"chords": [0, 0, 7, 7, 5, 5, 7, 0],
                   "phrases": [[[7, 1], [7, 1], [7, 1], [9, 1], [7, 1], [4, 1], [0, 2]],
                               [[2, 1], [2, 1], [4, 1], [5, 1], [7, 1], [5, 1], [2, 2]],
                               [[9, 0.5], [9, 0.5], [9, 1], [12, 1], [9, 1], [5, 1], [5, 1], [5, 2]],
                               [[7, 1], [7, 1], [4, 1], [2, 1], [0, 1], [0, 1], [0, 2]]]},
        "verse": {"chords": [0, 5, 0, 7, 0, 5, 7, 0],
                  "phrases": [[[0, 1], [4, 1], [7, 1], [4, 1], [9, 1], [9, 1], [9, 2]],
                              [[7, 1], [7, 1], [4, 1], [4, 1], [2, 1], [2, 1], [2, 2]],
                              [[0, 1], [0, 1], [4, 1], [4, 1], [5, 1], [5, 1], [9, 2]],
                              [[7, 1], [5, 1], [4, 1], [2, 1], [0, 3], [None, 1]]]},
    },
}
CHORUS = ["Splash, splash, splash, at the beach today!",
          "Sun and sand, it's time to play!",
          "Wiggle your toes and jump, jump, jump!",
          "Baby Leo splashes, splash, splash, splash!"]
HOOK = "Splash! Before you meet 4 sea friends, guess who walks sideways!"

# ---------------------------------------------------------------- s01 hook
ep.bg("s01", beach_pro(1), beach_umbrella_pro(320, 900, 0.85), bucket_pro(560, 990, 0.55))
ep.char("s01", "leo", leo(860, 1000, 0.86, "wave", look=(3, -2)), "happy", bob=6, period=1.6)
row = (crab_pro(-280, 0, 0.32, palette="silhouette", shadow=False) + seagull_pro(-80, 0, 0.4, palette="silhouette", shadow=False)
       + sea_turtle_pro(140, 0, 0.3, palette="silhouette", shadow=False) + sea_star_pro(330, -60, 60, palette="silhouette"))
ep.lay("s01", "four", f'<rect x="1110" y="560" width="690" height="250" rx="40" fill="#ffffff" opacity="0.85" stroke="#3a3058" stroke-width="7"/>'
       f'<g transform="translate(1455 790) scale(0.9)">{row}</g>' + badge(1455, 560, "4 SEA FRIENDS", 44, GOLD, w=460), on_word="friends", bob=3)
ep.lay("s01", "splash", pro_bubble(1400, 330, "SPLASH!", 80), on_word="splash", bob=5)
ep.lay("s01", "hi", pro_bubble(520, 470, "HELLO, BEACH!", 54, tail="right"), on_word="hello", bob=4)
ep.ambient("s01", "sparkles")

# ---------------------------------------------------------------- s02 chorus: splashing in the waves
ep.bg("s02", beach_pro(2, shore=700, sand_top=820))
ep.char("s02", "leo", leo(860, 1000, 0.86, "jump"), "laugh", bob=16, period=B)
ep.lay("s02", "splash", splash(860, 960, 1.4), bob=8, period=B)
ep.lay("s02", "notes", notes(0), bob=12, period=B, sway=6, anchor=[0.5, 0.4])
ep.lay("s02", "wiggle", pro_label(1400, 560, "WIGGLE! JUMP!", 72, PINK), on_word="wiggle", bob=6, period=B)
ep.lay("s02", "sun", pro_label(1360, 330, "SUN AND SAND!", 80, GOLD), on_word="sun", bob=6, period=B)
ep.ambient("s02", "sparkles")

# ---------------------------------------------------------------- s03 verse: the crab
ep.bg("s03", beach_pro(3), sandcastle_pro(1560, 980, 0.8))
ep.char("s03", "crab", lambda f: crab_pro(1080, 900, 0.85, face=f, wave=1.0, look=(-4, 0)), "sing", bob=8, period=B, move=[-60, 0])
ep.char("s03", "leo", leo(480, 1010, 0.82, "walk"), "sing", bob=10, period=B, phase=B / 2, move=[60, 0])
ep.lay("s03", "click", pro_label(1100, 420, "CLICK, CLICK!", 84, "#ffffff"), on_word="click", bob=6, period=B)
ep.lay("s03", "side", pro_label(560, 330, "SIDE TO SIDE!", 76, GOLD), on_word="side", bob=6, period=B)

# ---------------------------------------------------------------- s04 most crabs walk sideways
ep.bg("s04", beach_pro(4), beach_ball_pro(260, 960, 70))
ep.char("s04", "crab", lambda f: crab_pro(1000, 990, 1.05, face=f, look=(0, 0)), "happy", bob=4, period=2.4, move=[160, 0])
ep.lay("s04", "arrows", arrows(1000, 760), on_word="sideways", bob=0)
ep.lay("s04", "side", badge(1000, 380, "SIDEWAYS!", 70, GOLD, w=420), on_word="sideways", bob=4)
ep.char("s04", "leo", leo(1480, 1010, 0.76, "clap", look=(-5, 0)), "joy", bob=5, period=2.4)

# ---------------------------------------------------------------- s05 verse: the seagulls
ep.bg("s05", beach_pro(5, shore=620, sand_top=760), beach_umbrella_pro(1700, 880, 0.7, ("#38c8ff", "#ffffff")))
ep.char("s05", "gull1", lambda f: seagull_pro(1100, 320, 0.75, face=f, pose="fly"), "sing", bob=14, period=B, move=[120, 0])
ep.char("s05", "gull2", lambda f: seagull_pro(1340, 900, 0.7, face=f, flip=True), "sing", bob=8, period=B, phase=B / 2)
ep.char("s05", "leo", leo(560, 1010, 0.82, "sing"), "sing", bob=10, period=B)
ep.lay("s05", "squawk", pro_label(1220, 680, "SQUAWK!", 90, "#ffffff"), on_word="squawk", bob=6, period=B)
ep.lay("s05", "high", pro_label(560, 300, "UP HIGH!", 76, GOLD), on_word="high", bob=6, period=B)

# ---------------------------------------------------------------- s06 flap like a seagull
ep.bg("s06", beach_pro(6), sandcastle_pro(300, 990, 0.55))
ep.char("s06", "leo", leo(960, 1010, 0.86, "sing", look=(0, -4)), "laugh", bob=10, period=1.4)
for k, (gx, gy, sc) in enumerate(((560, 300, 0.5), (1360, 260, 0.55), (1640, 420, 0.42))):
    ep.char("s06", f"gull{k}", lambda f, gx=gx, gy=gy, sc=sc, k=k: seagull_pro(gx, gy, sc, face=f, pose="fly", flip=k % 2 == 1), "happy",
            bob=14, period=1.4, phase=0.3 * k)
ep.lay("s06", "flap", pro_label(960, 560, "FLAP, FLAP!", 90, GOLD), on_word="flap", bob=6)

# ---------------------------------------------------------------- s07 chorus again: dancing by the sandcastle
ep.bg("s07", beach_pro(7), sandcastle_pro(960, 960, 0.75), beach_umbrella_pro(1760, 900, 0.6))
ep.char("s07", "crab", lambda f: crab_pro(1420, 1000, 0.6, face=f, wave=1.0), "sing", bob=10, period=B)
ep.char("s07", "gull", lambda f: seagull_pro(1640, 990, 0.55, face=f, flip=True), "sing", bob=10, period=B, phase=B / 2)
ep.char("s07", "leo", leo(520, 1010, 0.84, "jump"), "laugh", bob=16, period=B)
ep.lay("s07", "notes", notes(2, xs=(260, 1640, 760, 1180), ys=(300, 300, 220, 200)), bob=12, period=B, sway=6)
ep.ambient("s07", "sparkles")

# ---------------------------------------------------------------- s08 verse: the sea turtle
ep.bg("s08", beach_pro(8, shore=640, sand_top=780))
ep.char("s08", "turtle", lambda f: sea_turtle_pro(1180, 950, 0.95, face=f, look=(2, 0)), "sing", bob=6, period=B, move=[140, -40])
ep.char("s08", "leo", leo(560, 1010, 0.8, "walk"), "sing", bob=8, period=B, phase=B / 2)
ep.lay("s08", "slow", pro_label(1100, 380, "SLOW, SLOW, SLOW!", 80, GOLD), on_word="slow", bob=6, period=B)
for k, (w, px) in enumerate((("one", 340), ("two", 460), ("three", 580))):
    ep.lay("s08", f"n{k}", badge(px, 420, str(k + 1), 56, "#ffffff", w=100), on_word=w, bob=4)

# ---------------------------------------------------------------- s09 mama turtles lay eggs in the warm sand; babies crawl to the sea
ep.bg("s09", beach_pro(9, shore=600, sand_top=740), nest(640, 800))
ep.char("s09", "mama", lambda f: sea_turtle_pro(300, 790, 0.55, face=f, flip=True, look=(-2, -3)), "happy", bob=3, period=3.2)
for k, (bx, by) in enumerate(((1020, 880), (1200, 840), (1380, 800))):
    ep.char("s09", f"baby{k}", lambda f, bx=bx, by=by: sea_turtle_pro(bx, by, 0.3, face=f, look=(3, -2)), "happy",
            on_word="hatch", delay=0.25 * k, bob=4, period=1.6, move=[90, -70])
ep.lay("s09", "eggs", badge(640, 560, "EGGS IN THE SAND", 48, GOLD, w=500), on_word="eggs", bob=4)
ep.lay("s09", "sea", badge(1330, 520, "TO THE SEA!", 56, SKY, w=420), on_word="crawl", bob=4)
ep.char("s09", "leo", leo(1660, 1010, 0.62, "clap", flip=True, look=(-5, -2)), "joy", bob=5, period=2.0)

# ---------------------------------------------------------------- s10 verse: the sea star (count its arms)
ep.bg("s10", beach_pro(10), bucket_pro(1700, 990, 0.6, "#ff5a6e"))
ep.char("s10", "star", lambda f: sea_star_pro(1180, 700, 280, face=f), "sing", bob=6, period=B)
ep.char("s10", "leo", leo(500, 1010, 0.82, "wave"), "joy", bob=10, period=B)
for k, w in enumerate(("one", "two", "three", "four", "five#2")):
    a = math.radians(-90 + k * 72)
    ep.lay("s10", f"n{k}", badge(1180 + 165 * math.cos(a), 700 + 165 * math.sin(a), str(k + 1), 46, "#ffffff", w=80), on_word=w, bob=6, period=B)
ep.lay("s10", "hi5", pro_label(500, 330, "HIGH FIVE!", 80, GOLD), on_word="high", bob=6, period=B)

# ---------------------------------------------------------------- s11 a sea star is not a fish
shallow = (f'<path d="M0 760 C 500 720, 1200 780, 1920 740 V900 C 1300 930, 600 880, 0 910 Z" fill="#7fd8f0" opacity="0.8"/>')
ep.bg("s11", beach_pro(11, shore=600, sand_top=760), shallow)
ep.char("s11", "star", lambda f: sea_star_pro(700, 830, 150, face=f, rot=12), "happy", bob=3, period=3.0)
ep.lay("s11", "fish", fish(1080, 790, 0.9, "#ffd23f") + fish(1270, 870, 0.7, "#ff9a3d"), bob=8, period=2.0, move=[80, 0])
ep.lay("s11", "notfish", badge(700, 520, "NOT A FISH!", 64, PINK, w=440), on_word="not", bob=4)
ep.char("s11", "leo", leo(1540, 1010, 0.76, "point", flip=True, look=(-5, 0)), "surprised", bob=5, period=2.2)

# ---------------------------------------------------------------- s12 chorus finale: everybody together
ep.bg("s12", beach_pro(12), sandcastle_pro(1720, 960, 0.6))
ep.char("s12", "crab", lambda f: crab_pro(330, 900, 0.6, face=f, wave=1.0), "sing", bob=10, period=B)
ep.char("s12", "turtle", lambda f: sea_turtle_pro(640, 890, 0.5, face=f), "sing", bob=8, period=B, phase=B / 2)
ep.char("s12", "star", lambda f: sea_star_pro(1290, 800, 100, face=f), "sing", bob=10, period=B)
ep.char("s12", "gull", lambda f: seagull_pro(1520, 900, 0.6, face=f, flip=True), "sing", bob=10, period=B, phase=B / 2)
ep.char("s12", "leo", leo(960, 1010, 0.82, "jump"), "laugh", bob=16, period=B)
ep.lay("s12", "notes", notes(3, xs=(260, 1660, 620, 1300), ys=(240, 280, 300, 300)), bob=12, period=B, sway=6)
ep.lay("s12", "splash", pro_label(960, 140, "SPLASH, SPLASH!", 96, PINK), on_word="splash", bob=6, period=B)
ep.ambient("s12", "sparkles")

# ---------------------------------------------------------------- s13 bye-bye, beach friends
ep.bg("s13", beach_pro(13), sunset(), beach_umbrella_pro(260, 900, 0.7))
ep.char("s13", "leo", leo(720, 1010, 0.86, "wave", look=(3, -2)), "joy", bob=5, period=2.4)
ep.char("s13", "crab", lambda f: crab_pro(1120, 900, 0.48, face=f), "happy", on_word="crab", bob=4, period=2.4)
ep.char("s13", "gull", lambda f: seagull_pro(1340, 900, 0.5, face=f, flip=True), "happy", on_word="seagull", bob=4, period=2.4)
ep.char("s13", "turtle", lambda f: sea_turtle_pro(1560, 890, 0.4, face=f), "happy", on_word="turtle", bob=4, period=2.6)
ep.char("s13", "star", lambda f: sea_star_pro(1770, 820, 80, face=f), "happy", on_word="star", bob=4, period=2.2)
ep.lay("s13", "bye", pro_label(1000, 320, "BYE-BYE!", 110, GOLD), on_word="bye", bob=5)

# ---------------------------------------------------------------- thumbnail: Leo jumping in a splash, a crab waving (text goes left)
ep.bg("thumb", beach_pro(15, shore=700, sand_top=820), splash(560, 980, 1.6),
      baby_leo_pro(560, 1000, 1.0, "jump", "laugh", hat="sun"),
      crab_pro(1050, 1020, 0.95, face="sing", wave=1.0, look=(-4, 0)),
      music_note_pro(1200, 240, 0.8, "#ff5a6e", 10), music_note_pro(820, 200, 0.7, "#38c8ff", -10, "beamed"))

scenes = [
    talk("s01", "s01.svg", [(None, HOOK + " Today, Baby Leo is going to the beach!"), ("leo", "Hello, beach!")], "zoom_out",
         chapter="Splash at the beach!"),
    sung("s02", "s02.svg", "chorus", CHORUS, "zoom_in", focus=[0.48, 0.6]),
    sung("s03", "s03.svg", "verse", ["Who walks sideways? Click, click, click!", "A little crab says hi to you!",
                                     "Side to side, and side to side,", "Baby Leo walks like a crab, side to side!"], "pan_right",
         chapter="Click! The crab"),
    talk("s04", "s04.svg", [(None, "Most crabs walk sideways! Can you walk sideways too?"), ("leo", "Side, side, side!")], "zoom_in",
         focus=[0.55, 0.6]),
    sung("s05", "s05.svg", "verse", ["Who flies in the sky? Squawk, squawk, squawk!", "A seagull says hi to you!",
                                     "Flap, flap, flap your wings up high,", "Baby Leo waves up at the sky!"], "pan_left",
         chapter="Squawk! The seagulls"),
    talk("s06", "s06.svg", [(None, "The seagulls want to play! Flap your arms like wings."), ("leo", "Flap, flap!"), ("sfx", "wings")], "zoom_out"),
    sung("s07", "s07.svg", "chorus", CHORUS, "zoom_out"),
    sung("s08", "s08.svg", "verse", ["Who is on the sand? Slow, slow, slow!", "A sea turtle says hi to you!",
                                     "Crawl, crawl, crawl to the big blue sea,", "Baby Leo crawls, one, two, three!"], "pan_right",
         chapter="Slow! The sea turtle"),
    talk("s09", "s09.svg", [(None, "Mama sea turtles dig nests in the warm sand. They lay their eggs there. "
                                   "When the babies hatch, they crawl to the sea!"), ("leo", "Go, babies, go!"), ("sfx", "splash")], "zoom_in", focus=[0.5, 0.6]),
    sung("s10", "s10.svg", "verse", ["Who looks like a star? Let's count to five!", "A sea star says hi to you!",
                                     "Count its arms, one, two, three, four, five,", "Baby Leo counts and gives a high five!"], "zoom_in",
         focus=[0.55, 0.55], chapter="Count! The sea star"),
    talk("s11", "s11.svg", [(None, "A sea star is also called a starfish. But it is not a fish!"), ("leo", "Not a fish!")], "pan_left"),
    sung("s12", "s12.svg", "chorus", CHORUS, "zoom_in", focus=[0.5, 0.55], chapter="Sing along!"),
    talk("s13", "s13.svg", [(None, "What a fun day at the beach! Bye-bye, crab! Bye-bye, seagull! Bye-bye, sea turtle! Bye-bye, sea star!"),
                            ("leo", "Bye-bye, beach!")], "zoom_out"),
]
SHORT2 = scenes[7]["sung"]["lines"][:2] + ["Who walks sideways? Click, click, click!"]

plan = {
    "date": DATE,
    "format": "song_story",
    "series": "Baby Leo",
    "hold_for_review": True,
    "topic": "Baby Leo goes to the beach: a sing-along story with an original song - a crab (most crabs walk sideways), "
             "seagulls (flap like a bird), a sea turtle (mama turtles lay eggs in nests in the warm sand; the babies crawl "
             "to the sea) and a sea star (count its five arms; a starfish is not a fish)",
    "topic_key": "baby-leo-beach-song",
    "research": {
        "summary": ("Crabs: of more than 7,900 species of true crabs 'the vast majority move sideways' (UT Marine Science "
                    "Institute, Science and the Sea) - so the script says 'most crabs'. Sea turtles: 'Using her back flippers, "
                    "the reptile digs a nest in the sand'; she 'lays up to 100 eggs, which incubate in the warm sand'; 'Once "
                    "hatched, the turtles find their way to the ocean' (NOAA Ocean Service). Sea stars: 'Sea stars, commonly "
                    "called starfish, are not fish'; not all have five arms (NOAA Ocean Service) - so the song counts the arms "
                    "of THIS sea star. Seagull lines make no factual claim; 'click, click' (crab) and 'squawk' are playful kids' sound words. Lyrics and melodies are original."),
        "sources": [
            {"title": "UT Marine Science Institute: Why crabs scuttle sideways", "url": "https://utmsi.utexas.edu/science-and-the-sea/print-article/why-crabs-scuttle-sideways/"},
            {"title": "NOAA Ocean Service: How do sea turtles hatch?", "url": "https://oceanservice.noaa.gov/facts/turtle-hatch.html"},
            {"title": "NOAA Ocean Service: Is a starfish a fish?", "url": "https://oceanservice.noaa.gov/facts/starfish.html"},
        ],
    },
    "hooks": [l.strip() for l in open(os.path.join("plans", DATE, "hooks.txt")) if l.strip()],
    "hook": HOOK,
    "titles": [l.strip() for l in open(os.path.join("plans", DATE, "titles.txt")) if l.strip()],
    "title": "Beach Song for Kids: 4 Sea Friends",
    "thumbnail_text": "SPLASH!",
    "thumbnail": {"svg": "thumb.svg", "text_side": "left", "zoom": 1.0},
    "description": ("A beach song for kids with Baby Leo! Sing along and meet 4 sea friends: a crab, the seagulls, a sea turtle and a sea star.\n"
                    "A sea animals song for toddlers and preschoolers with easy true facts, flapping, crawling and counting to five."),
    "tags": ["beach song for kids", "sea animals for kids", "ocean song for toddlers", "baby leo", "kids songs", "toddler songs",
             "crab song for kids", "sea turtle for kids", "starfish for kids", "counting to five song", "songs for preschoolers",
             "summer songs for kids", "sing along songs for kids", "learn animals for kids", "beach animals for kids"],
    "search_queries": ["beach song for kids", "sea animals for kids", "ocean song for toddlers"],
    "palette": {"bg1": "#38c8ff", "bg2": "#0e4a8a", "accent": "#FFD23F"},
    "song": SONG,
    "scenes": scenes,
    "outro": {"heading": "Bye-bye!", "subheading": "See you soon with Baby Leo!",
              "narration": "That's all for today. See you next time with Baby Leo!"},
    "short": {
        "title": "Click, click! Slow, slow! Baby Leo beach song #shorts",
        "description": "Who says click, click? Who goes slow, slow, slow? Sing along with Baby Leo at the beach! A beach song for kids.",
        "hook_text": "CLICK, CLICK! SLOW, SLOW!",
        "scenes": [
            {"from": "s03", "fit": "tall", "keep": ["crab", "leo", "click"], "narration": " ".join(scenes[2]["sung"]["lines"]),
             "sung": scenes[2]["sung"]},
            {"from": "s08", "fit": "tall", "keep": ["turtle", "leo", "slow"], "narration": " ".join(SHORT2),
             "sung": dict(scenes[7]["sung"], lines=SHORT2)},
        ],
    },
}
ep.write_plan(plan)
print("scenes", len(scenes), "files", len(os.listdir(ep.out)))
