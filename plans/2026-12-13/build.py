"""Baby Leo #1 - "Let's Go to the Farm!" (song_story). Run from the repo root:  python3 plans/2026-12-13/build.py
Writes scenes/*.svg and plan.json. Original lyrics and melodies; art from tools/svgkit.py (BABY LEO + FARM sections).
"""
import os
import sys

sys.path.insert(0, os.getcwd())
from tools.svgkit import *  # noqa: E402,F403
from tools.leo import Episode, sung, talk  # noqa: E402

DATE = "2026-12-13"
BPM = 104
ep = Episode(DATE, BPM)
B = ep.beat
GOLD, PINK, SKY = "#ffd23f", "#ff9ac8", "#9fe0ff"
NOTES = ("#ff5a6e", "#38c8ff", "#ffd23f", "#4dc96a", "#b98cff")


def notes(k=0, xs=(240, 1680, 380, 1540), ys=(260, 300, 520, 560)):
    return "".join(music_note_pro(x, y, 0.55, NOTES[(i + k) % 5], (-14, 12, 8, -10)[i % 4], "beamed" if (i + k) % 2 else "eighth")
                   for i, (x, y) in enumerate(zip(xs, ys)))


def leo(x, y, s, pose, hat="straw", flip=False, look=(0, 0)):
    return lambda f: baby_leo_pro(x, y, s, pose, f, hat=hat, flip=flip, look=look)


def puddle(x, y, w=520, h=110):
    return (f'<ellipse cx="{x}" cy="{y}" rx="{w / 2}" ry="{h / 2}" fill="#8a5a34" stroke="#4a2c14" stroke-width="7"/>'
            f'<ellipse cx="{x - w * 0.12}" cy="{y - h * 0.12}" rx="{w * 0.22}" ry="{h * 0.16}" fill="#a8744a" opacity="0.8"/>')


def pond(x, y, w=760, h=170):
    return (f'<ellipse cx="{x}" cy="{y}" rx="{w / 2}" ry="{h / 2}" fill="#5ac8f0" stroke="#2a8ad0" stroke-width="8"/>'
            f'<path d="M{x - w * 0.3} {y - 10} q 30 -14 60 0 M{x + w * 0.1} {y + 20} q 30 -14 60 0" stroke="#ffffff" stroke-width="6" fill="none" opacity="0.7" stroke-linecap="round"/>')


def sunset():
    gid, gdef = linear([(0, "#ff9a5a", 0.55), (0.6, "#ffcf8a", 0.25), (1, "#ffcf8a", 0)])
    return gdef + f'<rect width="1920" height="1080" fill="url(#{gid})"/>'


# ---------------------------------------------------------------- the song
SONG = {
    "bpm": BPM, "root": 60, "progression": [0, 5, 7, 0],
    "tunes": {
        "chorus": {"chords": [0, 0, 5, 7, 0, 0, 7, 0],
                   "phrases": [[[7, 1], [7, 1], [4, 1], [7, 1], [9, 1], [7, 1], [4, 2]],
                               [[5, 1], [5, 1], [4, 1], [5, 1], [7, 1], [5, 1], [2, 2]],
                               [[0, 1], [2, 1], [4, 1], [5, 1], [7, 1], [7, 1], [7, 2]],
                               [[9, 1], [7, 1], [5, 1], [4, 1], [2, 1], [2, 1], [0, 2]]]},
        "verse": {"chords": [0, 0, 5, 7, 0, 0, 7, 0],
                  "phrases": [[[0, 1], [0, 1], [4, 1], [4, 1], [7, 1], [7, 1], [7, 2]],
                              [[9, 1], [9, 1], [9, 1], [5, 1], [7, 1], [7, 1], [7, 2]],
                              [[12, 1], [12, 1], [9, 1], [7, 1], [4, 1], [4, 1], [4, 2]],
                              [[5, 1], [5, 1], [4, 1], [2, 1], [0, 3], [None, 1]]]},
    },
}
CHORUS = ["Let's go, let's go, to the farm we go!",
          "Hello, hello, to the friends we know!",
          "Stomp your feet and clap, clap, clap!",
          "Baby Leo says hooray, let's go!"]
HOOK = "Moo! Before you meet 4 farm friends, guess who says moo!"

# ---------------------------------------------------------------- s01 hook: who says moo?
FARM1 = farm_pro(1, 800, barn_x=1520)
ep.bg("s01", FARM1)
ep.char("s01", "leo", leo(760, 1000, 0.86, "wave", look=(4, -2)), "happy", bob=6, period=1.6)
ep.lay("s01", "moo", pro_bubble(1520, 330, "MOO?", 80), on_word="moo", bob=5)
row = (cow_pro(-260, 0, 0.26, palette="silhouette", shadow=False) + pig_pro(-40, 0, 0.3, palette="silhouette", shadow=False)
       + sheep_pro(150, 0, 0.3, palette="silhouette", shadow=False) + duckling_pro(330, 0, 0.5, palette="silhouette", shadow=False))
ep.lay("s01", "four", f'<rect x="300" y="140" width="820" height="230" rx="40" fill="#ffffff" opacity="0.85" stroke="#3a3058" stroke-width="7"/>'
       f'<g transform="translate(700 330)">{row}</g>' + badge(710, 140, "4 FARM FRIENDS", 44, GOLD, w=440), on_word="friends", bob=3)
ep.lay("s01", "hi", pro_bubble(1160, 640, "HELLO, FARM!", 54, tail="left"), on_word="hello", bob=4)
ep.ambient("s01", "sparkles")

# ---------------------------------------------------------------- s02 chorus: let's go to the farm
ep.bg("s02", farm_pro(2, 820, barn=False), haybale_pro(1700, 840, 0.5))
ep.char("s02", "leo", leo(560, 1010, 0.86, "walk"), "sing", bob=10, period=B, move=[240, 0])
ep.lay("s02", "notes", notes(0), bob=12, period=B, sway=6, anchor=[0.5, 0.4])
ep.lay("s02", "clap", pro_label(1260, 560, "CLAP, CLAP, CLAP!", 72, GOLD), on_word="clap", bob=6, period=B)
ep.lay("s02", "hooray", pro_label(1240, 330, "HOORAY!", 90, PINK), on_word="hooray", bob=6, period=B)
ep.ambient("s02", "sparkles")

# ---------------------------------------------------------------- s03 who is in the big red barn?
ep.bg("s03", farm_pro(3, 830, barn=False, field=False), barn_pro(1150, 900, 1.2))
ep.char("s03", "leo", leo(380, 1010, 0.86, "point", look=(5, -3)), "curious", bob=5, period=1.8)
ep.lay("s03", "q", pro_label(980, 360, "?", 200, GOLD) + pro_label(1340, 300, "?", 150, GOLD), on_word="who", bob=8, period=2.4, sway=4)
ep.lay("s03", "moo", sound_waves(1150, 720, 3, 60, 46, 180, 50, "#ffffff", 12) + pro_label(1460, 760, "MOO!", 90, "#ffffff"), on_word="listen", delay=1.2, bob=4)

# ---------------------------------------------------------------- s04 verse: the cow
ep.bg("s04", farm_pro(4, 820, barn_x=1700))
ep.char("s04", "cow", lambda f: cow_pro(1180, 990, 0.95, face=f, look=(-4, 0)), "sing", bob=8, period=B)
ep.char("s04", "leo", leo(470, 1010, 0.82, "sing"), "sing", bob=10, period=B, phase=B / 2)
ep.lay("s04", "moo", pro_label(1450, 360, "MOO!", 100, "#ffffff") + pro_label(840, 300, "MOO!", 80, GOLD), on_word="moo", bob=6, period=B)
ep.lay("s04", "notes", notes(1, xs=(250, 1720, 330), ys=(260, 640, 560)), bob=12, period=B, sway=6)
ep.ambient("s04", "sparkles")

# ---------------------------------------------------------------- s05 a baby cow is a calf
ep.bg("s05", farm_pro(5, 820, barn=False), haybale_pro(260, 840, 0.6))
ep.char("s05", "cow", lambda f: cow_pro(1060, 980, 0.9, face=f, look=(-3, 1)), "happy", bob=3, period=3.4)
ep.char("s05", "calf", lambda f: cow_pro(1440, 1000, 0.5, face=f, bell=False, look=(-5, 0)), "happy", bob=5, period=2.6)
ep.char("s05", "leo", leo(430, 1010, 0.8, "clap", look=(5, -1)), "joy", bob=5, period=2.4)
ep.lay("s05", "calf_l", badge(1580, 610, "CALF", 70, GOLD, w=280), on_word="calf", bob=4)

# ---------------------------------------------------------------- s06 verse: the pig
ep.bg("s06", farm_pro(6, 830, barn_x=380, field=False), puddle(1150, 930, 700, 140))
ep.char("s06", "pig", lambda f: pig_pro(1200, 950, 0.95, face=f, mud=True, look=(-4, 0)), "sing", bob=8, period=B)
ep.char("s06", "leo", leo(560, 1010, 0.8, "jump"), "laugh", bob=14, period=B, phase=B / 2)
ep.lay("s06", "oink", pro_label(1450, 380, "OINK!", 100, PINK) + pro_label(880, 300, "OINK!", 76, "#ffffff"), on_word="oink", bob=6, period=B)
ep.lay("s06", "splash", "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#a8744a" stroke="#4a2c14" stroke-width="5"/>'
       for x, y, r in ((860, 860, 18), (900, 820, 12), (1460, 850, 16), (1500, 810, 10), (1420, 800, 8))), on_word="splish", bob=10, period=B)

# ---------------------------------------------------------------- s07 pigs roll in mud to cool off; piglets
ep.bg("s07", farm_pro(7, 820, barn=False), puddle(900, 940, 1100, 170))
ep.char("s07", "mama", lambda f: pig_pro(640, 960, 0.9, face=f, mud=True, look=(4, 0)), "happy", bob=3, period=3.2)
for k, (px, sc) in enumerate(((1060, 0.45), (1235, 0.42), (1410, 0.45))):
    ep.char("s07", f"piglet{k}", lambda f, px=px, sc=sc: pig_pro(px, 935, sc, face=f, flip=True, look=(-3, 0)), "happy",
            on_word="piglets", delay=0.2 * k, bob=6, period=2.0, phase=0.3 * k)
ep.lay("s07", "cool", badge(660, 420, "COOL OFF!", 60, SKY, w=380), on_word="cool", bob=4)
ep.char("s07", "leo", leo(1585, 1010, 0.64, "clap", flip=True, look=(-5, -1)), "joy", bob=5, period=2.2)
ep.lay("s07", "piglets_l", badge(1235, 560, "PIGLETS", 64, PINK, w=340), on_word="piglets", bob=4)

# ---------------------------------------------------------------- s08 chorus again: dance in the barnyard
ep.bg("s08", farm_pro(8, 820, barn_x=960, field=False))
ep.char("s08", "cow", lambda f: cow_pro(460, 990, 0.7, face=f), "sing", bob=10, period=B)
ep.char("s08", "pig", lambda f: pig_pro(1500, 990, 0.72, face=f, flip=True), "sing", bob=10, period=B, phase=B / 2)
ep.char("s08", "leo", leo(960, 1010, 0.84, "jump"), "laugh", bob=16, period=B)
ep.lay("s08", "notes", notes(2, xs=(250, 1680, 700, 1220), ys=(300, 320, 220, 200)), bob=12, period=B, sway=6)
ep.lay("s08", "stomp", pro_label(960, 130, "STOMP! CLAP!", 80, GOLD), on_word="stomp", bob=6, period=B)
ep.ambient("s08", "sparkles")

# ---------------------------------------------------------------- s09 verse: the sheep on the hill
hill = (f'<path d="M-40 1080 L-40 780 C 300 640, 900 620, 1300 700 C 1600 760, 1800 800, 1960 790 L1960 1080 Z" fill="#8edb5c" stroke="#4aa83a" stroke-width="8"/>')
ep.bg("s09", farm_pro(9, 820, barn_x=1700), hill)
ep.char("s09", "sheep", lambda f: sheep_pro(1080, 900, 1.0, face=f, look=(-4, 0)), "sing", bob=8, period=B)
ep.char("s09", "leo", leo(470, 950, 0.82, "sing"), "sing", bob=10, period=B, phase=B / 2)
ep.lay("s09", "baa", pro_label(1500, 520, "BAA!", 100, "#ffffff") + pro_label(800, 320, "BAA!", 80, GOLD), on_word="baa", bob=6, period=B)
ep.lay("s09", "cloud", cloud_pro(1520, 300, 220, 4, tone="day", face="happy"), on_word="cloud", bob=6)

# ---------------------------------------------------------------- s10 a baby sheep is a lamb
ep.bg("s10", farm_pro(10, 820, barn=False), fence_pro(-40, 1960, 900, 110))
ep.char("s10", "sheep", lambda f: sheep_pro(900, 990, 0.95, face=f, look=(4, 0)), "happy", bob=3, period=3.4)
ep.char("s10", "lamb", lambda f: sheep_pro(1400, 1000, 0.55, face=f, look=(-4, 0)), "happy", bob=6, period=2.2)
ep.char("s10", "leo", leo(380, 1010, 0.78, "wave", look=(5, -1)), "joy", bob=5, period=2.4)
ep.lay("s10", "lamb_l", badge(1400, 640, "LAMB", 70, GOLD, w=260), on_word="lamb", bob=4)

# ---------------------------------------------------------------- s11 verse: three little ducks in the pond
ep.bg("s11", farm_pro(11, 800, barn_x=1680), pond(820, 900, 1100, 200))
ep.char("s11", "mama", lambda f: duckling_pro(520, 905, 1.0, "mama", face=f, splash=True), "sing", bob=6, period=B)
for k, px in enumerate((760, 940, 1120)):
    ep.char("s11", f"duck{k}", lambda f, px=px: duckling_pro(px, 912, 0.62, face=f, splash=True), "sing", bob=8, period=B, phase=0.15 * k)
ep.char("s11", "leo", leo(1500, 1010, 0.8, "walk", flip=True), "sing", bob=10, period=B)
ep.lay("s11", "quack", pro_label(960, 300, "QUACK! QUACK!", 90, GOLD), on_word="quack", bob=6, period=B)
for k, (w, px) in enumerate((("one", 760), ("two", 940), ("three#2", 1120))):
    ep.lay("s11", f"n{k}", badge(px, 650, str(k + 1), 60, "#ffffff", w=110), on_word=w, bob=4)

# ---------------------------------------------------------------- s12 ducklings follow their mama: count them
ep.bg("s12", farm_pro(12, 780, barn=False, field=False))
ep.char("s12", "mama", lambda f: duckling_pro(1560, 930, 1.4, "mama", face=f, look=(3, 0)), "happy", bob=4, period=2.4)
ep.char("s12", "leo", leo(240, 1010, 0.7, "point", look=(5, -1)), "joy", bob=5, period=2.2)
for k, px in enumerate((620, 870, 1120)):
    ep.char("s12", f"duck{k}", lambda f, px=px: duckling_pro(px, 930, 0.95, face=f, look=(3, 0)), "happy", bob=6, period=1.8, phase=0.25 * k)
for k, (w, px) in enumerate((("one", 620), ("two", 870), ("three", 1120))):
    ep.lay("s12", f"n{k}", badge(px, 560, str(k + 1), 70, GOLD, w=130), on_word=w, bob=4)
ep.lay("s12", "follow", pro_label(1080, 260, "FOLLOW MAMA!", 80, "#ffffff"), on_word="follow", bob=4)

# ---------------------------------------------------------------- s13 chorus finale: everybody together
ep.bg("s13", farm_pro(13, 820, barn_x=960))
ep.char("s13", "cow", lambda f: cow_pro(330, 990, 0.62, face=f), "sing", bob=10, period=B)
ep.char("s13", "sheep", lambda f: sheep_pro(1580, 1000, 0.7, face=f, flip=True), "sing", bob=10, period=B, phase=B / 2)
ep.char("s13", "pig", lambda f: pig_pro(1300, 950, 0.55, face=f, flip=True), "sing", bob=10, period=B)
ep.char("s13", "ducks", lambda f: duckling_pro(585, 930, 0.5, face=f) + duckling_pro(695, 915, 0.5, face=f) + duckling_pro(805, 930, 0.5, face=f), "sing", bob=10, period=B, phase=B / 2)
ep.char("s13", "leo", leo(960, 1010, 0.82, "jump"), "laugh", bob=16, period=B)
ep.lay("s13", "notes", notes(3, xs=(250, 1680, 620, 1300), ys=(260, 280, 300, 300)), bob=12, period=B, sway=6)
ep.lay("s13", "hooray", pro_label(960, 140, "HOORAY!", 100, PINK), on_word="hooray", bob=6, period=B)
ep.ambient("s13", "sparkles")

# ---------------------------------------------------------------- s14 bye-bye, farm friends
ep.bg("s14", farm_pro(14, 820, barn_x=1500), sunset())
ep.char("s14", "leo", leo(620, 1010, 0.86, "wave", look=(3, -2)), "joy", bob=5, period=2.4)
ep.char("s14", "cow", lambda f: cow_pro(1190, 900, 0.36, face=f, bell=False), "happy", on_word="cow", bob=4, period=2.6)
ep.char("s14", "pig", lambda f: pig_pro(1420, 905, 0.4, face=f, flip=True), "happy", on_word="pig", bob=4, period=2.6)
ep.char("s14", "sheep", lambda f: sheep_pro(1700, 910, 0.38, face=f, flip=True), "happy", on_word="sheep", bob=4, period=2.6)
ep.char("s14", "ducks", lambda f: duckling_pro(930, 905, 0.42, face=f) + duckling_pro(1000, 910, 0.4, face=f) + duckling_pro(1070, 905, 0.42, face=f), "happy", on_word="ducks", bob=5, period=2.2)
ep.lay("s14", "bye", pro_label(760, 320, "BYE-BYE!", 110, GOLD), on_word="bye", bob=5)

# ---------------------------------------------------------------- thumbnail: Leo and a singing cow (text goes left)
ep.bg("thumb", farm_pro(15, 820, barn_x=1640),
      cow_pro(1120, 1020, 0.95, face="sing", look=(-4, 0)), baby_leo_pro(620, 1030, 0.92, "wave", "joy", hat="straw"),
      music_note_pro(1300, 230, 0.8, "#ff5a6e", 10), music_note_pro(820, 200, 0.7, "#38c8ff", -10, "beamed"))

# ---------------------------------------------------------------- the plan
scenes = [
    talk("s01", "s01.svg", [(None, HOOK + " Today, Baby Leo is going to the farm!"), ("leo", "Hello, farm!")], "zoom_out",
         chapter="Let's go to the farm!"),
    sung("s02", "s02.svg", "chorus", CHORUS, "pan_right"),
    talk("s03", "s03.svg", [(None, "Look, Leo! A big red barn! Who is inside?"), ("leo", "Who? Who?"), (None, "Shh, listen..."), ("sfx", "cow_moo")], "zoom_in",
         focus=[0.58, 0.55]),
    sung("s04", "s04.svg", "verse", ["Who is in the barn? Moo, moo, moo!", "A happy cow says hi to you!",
                                     "Swish, swish, swish goes her tail so long,", "Baby Leo sings a mooing song!"], "zoom_in",
         chapter="Moo! The cow"),
    talk("s05", "s05.svg", [(None, "A baby cow is called a calf. Can you say calf?"), ("leo", "Calf!"), ("sfx", "cow_moo")], "pan_right"),
    sung("s06", "s06.svg", "verse", ["Who is in the mud? Oink, oink, oink!", "A happy pig says hi to you!",
                                     "Splish, splash, splish in the mud so brown,", "Baby Leo oinks and jumps around!"], "zoom_in",
         chapter="Oink! The pig"),
    talk("s07", "s07.svg", [(None, "Pigs roll in the mud to cool off. And baby pigs are called piglets!"), ("leo", "Piglets!"), ("sfx", "pig_oink")], "pan_left"),
    sung("s08", "s08.svg", "chorus", CHORUS, "zoom_out"),
    sung("s09", "s09.svg", "verse", ["Who is on the hill? Baa, baa, baa!", "A fluffy sheep says hi to you!",
                                     "Soft, soft wool, like a fluffy cloud,", "Baby Leo baas so very loud!"], "pan_right",
         chapter="Baa! The sheep"),
    talk("s10", "s10.svg", [(None, "A baby sheep is called a lamb. Baa!"), ("leo", "Lamb! Baa!"), ("sfx", "sheep_baa")], "zoom_in", focus=[0.6, 0.6]),
    sung("s11", "s11.svg", "verse", ["Who is in the pond? Quack, quack, quack!", "Three little ducks say hi to you!",
                                     "Waddle, waddle, one, two, three,", "Baby Leo waddles, follow me!"], "pan_left",
         chapter="Quack! The ducks"),
    talk("s12", "s12.svg", [(None, "Baby ducks are called ducklings. They follow their mama! Let's count them. One, two, three!"),
                            ("leo", "Three ducklings!"), ("sfx", "duck_quack")], "zoom_out"),
    sung("s13", "s13.svg", "chorus", CHORUS, "zoom_in", focus=[0.5, 0.55], chapter="Sing along!"),
    talk("s14", "s14.svg", [(None, "What a fun day at the farm! Bye-bye, cow! Bye-bye, pig! Bye-bye, sheep! Bye-bye, ducks!"),
                            ("leo", "Bye-bye, farm!")], "zoom_out"),
]

SHORT2 = scenes[5]["sung"]["lines"][:2] + ["Who is in the barn? Moo, moo, moo!"]

plan = {
    "date": DATE,
    "format": "song_story",
    "series": "Baby Leo",
    "hold_for_review": True,
    "topic": "Baby Leo goes to the farm: a sing-along story with an original song - a cow (moo; a baby cow is a calf), a pig "
             "(oink; pigs roll in mud to cool off; piglets), a sheep (baa; a baby sheep is a lamb) and three ducklings that "
             "follow their mama (quack; counting to three)",
    "topic_key": "baby-leo-farm-song",
    "research": {
        "summary": ("A calf is 'the young of the domestic cow' (Merriam-Webster, calf). Pigs: 'rolling in mud to cool off'; "
                    "'Sows give birth to a litter of young called piglets' (National Geographic Kids, Pig). Sheep: baby sheep are "
                    "called lambs; most people know sheep as farm animals that say 'Baa' (Live Science, Sheep facts). Ducklings: "
                    "'When ducklings are hatched, the first moving object they see is usually their mother... They proceed to "
                    "follow her' (Scientific American, Imprinting in animals). Animal sounds (moo, oink, baa, quack) are the "
                    "standard English words for these calls. Lyrics and melodies are original; no traditional song is quoted."),
        "sources": [
            {"title": "National Geographic Kids: Pig", "url": "https://kids.nationalgeographic.com/animals/mammals/pig/"},
            {"title": "Live Science: Facts about sheep", "url": "https://www.livescience.com/52755-sheep-facts.html"},
            {"title": "Scientific American: Imprinting in animals", "url": "https://www.scientificamerican.com/article/imprinting-in-animals/"},
            {"title": "Merriam-Webster: calf", "url": "https://www.merriam-webster.com/dictionary/calf"},
        ],
    },
    "hooks": [l.strip() for l in open(os.path.join("plans", DATE, "hooks.txt")) if l.strip()],
    "hook": HOOK,
    "titles": [l.strip() for l in open(os.path.join("plans", DATE, "titles.txt")) if l.strip()],
    "title": "Farm Song for Kids: 4 Animal Sounds",
    "thumbnail_text": "MOO!",
    "thumbnail": {"svg": "thumb.svg", "text_side": "left", "zoom": 1.0},
    "description": ("A farm song for kids with Baby Leo! Sing along and learn 4 farm animal sounds: moo, oink, baa and quack.\n"
                    "An animal sounds song for toddlers and preschoolers: meet a cow, a pig, a sheep and three little ducklings, "
                    "learn baby animal names (calf, piglets, lamb, ducklings) and count to three."),
    "tags": ["farm song for kids", "animal sounds song", "farm animals for kids", "animal sounds for toddlers", "baby leo",
             "kids songs", "toddler songs", "nursery songs", "farm animal sounds", "songs for preschoolers", "cow says moo",
             "learn animals for kids", "counting song for kids", "baby animal names", "sing along songs for kids"],
    "search_queries": ["farm song for kids", "animal sounds song", "farm animals for kids"],
    "palette": {"bg1": "#4dc96a", "bg2": "#1f6a3a", "accent": "#FFD23F"},
    "song": SONG,
    "scenes": scenes,
    "outro": {"heading": "Bye-bye!", "subheading": "See you soon with Baby Leo!",
              "narration": "That's all for today. See you next time with Baby Leo!"},
    "short": {
        "title": "Who says MOO and OINK? Baby Leo farm song #shorts",
        "description": "Who is in the barn? Sing along with Baby Leo: a happy cow says moo and a pig says oink! A farm song for kids.",
        "hook_text": "Who says MOO and OINK?",
        "scenes": [
            {"from": "s04", "fit": "tall", "keep": ["cow", "leo", "moo"], "narration": " ".join(scenes[3]["sung"]["lines"]),
             "sung": scenes[3]["sung"]},
            {"from": "s06", "fit": "tall", "keep": ["pig", "leo", "oink"], "narration": " ".join(SHORT2),
             "sung": dict(scenes[5]["sung"], lines=SHORT2)},
        ],
    },
}
ep.write_plan(plan)
print("scenes", len(scenes), "files", len(os.listdir(ep.out)))
