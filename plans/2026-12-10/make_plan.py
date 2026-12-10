"""Write plans/2026-12-10/plan.json from script.py (narration) and layers.json (build_art.py).
Run from the repo root:  python3 plans/2026-12-10/build_art.py && python3 plans/2026-12-10/make_plan.py
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from script import HOOK, N  # noqa: E402


def ill(i, motion, **kw):
    d = {"id": i, "type": "illustration", "svg": i + ".svg", "motion": motion, "narration": N[i]}
    d.update(kw)
    return d


def card(i, h, sub, **kw):
    d = {"id": i, "type": "card", "heading": h, "subheading": sub, "narration": N[i], "icon_svg": i + ".svg"}
    d.update(kw)
    return d


def quiz(i, question, options, answer, countdown, **kw):
    d = {"id": i, "type": "quiz", "question": question, "options": options, "answer": answer, "countdown": countdown,
         "narration": N[i], "reveal": N[i + "r"], "svg": i + ".svg"}
    d.update(kw)
    return d


scenes = [
    ill("s01", "zoom_in", chapter="Riddle 1: what is a shooting star?", focus=[0.5, 0.42]),
    quiz("q1", "What is a shooting star, really?", ["A falling star", "A tiny bit of space rock", "A spark from an airplane"], 1, 5),
    ill("s02", "pan_right"),
    ill("s03", "zoom_in", focus=[0.5, 0.5]),
    ill("s04", "zoom_out"),
    ill("s05", "zoom_out"),
    card("c2", "Riddle #2", "Where do they come from?", chapter="Riddle 2: where do they come from?"),
    ill("s06", "zoom_in", focus=[0.45, 0.45]),
    quiz("q2", "What am I?", ["An icy comet", "A rocky asteroid", "The Moon"], 1, 5),
    ill("s07", "pan_right"),
    ill("s08", "pan_left"),
    ill("s09", "zoom_in", focus=[0.4, 0.5]),
    card("c3", "Riddle #3", "Why “Geminids”?", chapter="Riddle 3: why are they called Geminids?"),
    ill("s10", "pan_right"),
    quiz("q3", "Which group of stars am I?", ["Leo, the Lion", "Orion, the Hunter", "Gemini, the Twins"], 2, 5),
    ill("s11", "zoom_in", focus=[0.45, 0.45]),
    ill("s12", "zoom_out"),
    card("c4", "Riddle #4", "What can hide them?", chapter="Riddle 4: what can hide them?"),
    ill("s13", "pan_right"),
    quiz("q4", "What am I?", ["The Moon", "The Sun", "A cloud"], 0, 5),
    ill("s14", "zoom_out"),
    ill("s15", "zoom_in", focus=[0.5, 0.45]),
    card("c5", "Last Riddle!", "What do you need?", chapter="Riddle 5: how to watch"),
    ill("s16", "zoom_in", focus=[0.5, 0.5]),
    quiz("q5", "What am I?", ["Your mittens", "Your ears", "Your eyes"], 2, 5),
    ill("s17", "pan_left"),
    ill("s18", "pan_right"),
    quiz("q6", "Would you rather...", ["Ride Phaethon around the Sun", "Zoom like a Geminid meteor"], None, 5,
         chapter="Would you rather + all five answers"),
    ill("s19", "zoom_in", focus=[0.5, 0.45]),
    ill("s20", "zoom_out"),
]

research = {
    "summary": (
        "Meteors: 'Meteoroids are space rocks that range in size from dust grains to small asteroids'; a meteoroid that enters the "
        "atmosphere at high speed and burns up is a meteor, 'This is also when we refer to them as shooting stars'; one that survives "
        "and hits the ground is a meteorite; most meteoroids vaporize and never reach the surface; much comet debris is 'between the size "
        "of a grain of sand and a pea'; a meteor shower happens as Earth passes through a debris trail; 'Most meteor showers come from "
        "comets' (NASA Science, Meteors & Meteorites facts). Comets are 'made of ice and dust - not rock'; an asteroid is 'a small rocky "
        "body that orbits the Sun'; meteors 'are not actually stars' (NASA Space Place). Most meteors enter the air as pebbles 'about the "
        "size of a pea'; the meteor squeezes the air in front of it and that air gets hot and its molecules give off light; Geminids "
        "contain magnesium, sodium and iron (Science News Explores). Streaks 'can actually be caused by particles as small as a grain of "
        "sand' (Royal Museums Greenwich). Geminids: 22 miles (35 km) per second; about 150 per hour under perfect conditions; the first "
        "showers in the mid-1800s produced only 10 to 20 per hour; parent 3200 Phaethon, 3.17 miles (5.10 km) across, orbits the Sun in "
        "1.4 years, discovered 11 Oct 1983 by the Infrared Astronomical Satellite, possibly a 'rock comet'; Gemini, 'the Twins', only "
        "marks where they seem to come from; begins around 9 or 10 p.m.; go away from city and street lights, dress warmly, lie back and "
        "take in as much sky as possible; allow about 30 minutes for your eyes to adjust (NASA Science, Geminids). 'Most Geminids burn up "
        "30-40 miles above your head'; 'you can often catch 50 or more meteors per hour'; moonlight cuts the rates; NASA's STEREO saw 'a "
        "faint tail and rapid brightening' near the Sun (NASA Watch the Skies). 'Most meteors burn up in the mesosphere' (to about 85 km); "
        "'Commercial passenger jets fly in the lower stratosphere' (UCAR). 2026: active 4-20 Dec, peak 14 Dec, Moon a waxing crescent "
        "that sets around 9.20 pm (UK), up to 120 per hour at maximum, first observed in 1862, 'thought to be intensifying'; mainly white, "
        "some yellow, a few green, red and blue, colours 'partly caused by... traces of metals like sodium and calcium, the same effect "
        "used in fireworks'; 'no need for binoculars or a telescope'; 'the one major shower that shows good activity before midnight'; "
        "meteors appear to radiate from near Castor; the Geminids and Quadrantids are the only major showers not from a comet (Royal "
        "Museums Greenwich). Peak night Dec 13-14, 2026 with a 16%-lit waxing crescent that sets shortly after the Sun; NASA estimates "
        "40-50 per hour realistically; about 30 minutes for dark adaptation (Space.com). Peak Dec 13-14, 2026; waxing crescent about 18% "
        "lit on Dec 13; at least 50 per hour on a dark night near the peak, 120 per hour ideal; visible at lower rates from the Southern "
        "Hemisphere; 'bright and often colorful'; Phaethon 'gets very close to the sun, half of the distance of the innermost planet, "
        "Mercury', found on IRAS images on 11 Oct 1983; radiant near Castor; eyes need about 20 minutes; put electronics away, they ruin "
        "night vision (EarthSky). Castor and Pollux, the Gemini twins of Greek myth; Pollux 'brighter and more golden', Castor 'slightly "
        "fainter and white' (EarthSky, Gemini). Unlike most showers the Geminids come from an asteroid; Phaethon brightens and forms a "
        "small tail near the Sun; elements give colours (National Geographic). DESTINY+ launch changed to 2028; Phaethon flyby in fiscal "
        "2030 (JAXA); 'scheduled to launch in 2028 on a mission to the asteroid Phaethon' (DLR, May 2026). Arithmetic in the script: 22 miles "
        "at highway speed (about 65 mph) is about 20 minutes; 3+ miles at walking pace (about 3 mph) is about an hour; 50 an hour is almost "
        "one a minute; Dec 13, 2026 is a Sunday."),
    "sources": [
        {"title": "NASA Science: Meteors & Meteorites facts", "url": "https://science.nasa.gov/solar-system/meteors-meteorites/facts/"},
        {"title": "NASA Space Place: Asteroid or meteor - what's the difference?", "url": "https://spaceplace.nasa.gov/asteroid-or-meteor/en"},
        {"title": "NASA Science: Geminids", "url": "https://science.nasa.gov/solar-system/meteors-meteorites/geminids"},
        {"title": "NASA Watch the Skies: It's an asteroid! It's a comet! It's the Geminids meteor shower!", "url": "https://www.nasa.gov/blogs/watch-the-skies/2024/12/12/its-an-asteroid-its-a-comet-its-the-geminids-meteor-shower"},
        {"title": "Royal Museums Greenwich: Geminid meteor shower 2026 - dates and how to see it", "url": "https://www.rmg.co.uk/stories/topics/geminid-meteor-shower-uk-dates-how-to-see"},
        {"title": "EarthSky: Geminid meteor shower 2026", "url": "https://earthsky.org/astronomy-essentials/everything-you-need-to-know-geminid-meteor-shower/"},
        {"title": "EarthSky: Gemini, here's your constellation", "url": "https://earthsky.org/constellations/gemini-heres-your-constellation/"},
        {"title": "Space.com: The Geminid meteor shower has begun (2026)", "url": "https://space.com/stargazing/meteor-showers/the-geminid-meteor-shower-has-begun-what-to-expect-from-one-of-the-best-shooting-star-displays-of-2026"},
        {"title": "National Geographic: The Geminids are one of the best meteor showers of the year - and the weirdest", "url": "https://www.nationalgeographic.com/science/article/geminids-meteor-shower-phaethon-asteroid"},
        {"title": "Science News Explores: Understanding meteors and meteor showers", "url": "https://www.snexplores.org/article/explainer-understanding-meteors-and-meteor-showers"},
        {"title": "UCAR Center for Science Education: Layers of Earth's atmosphere", "url": "https://scied.ucar.edu/learning-zone/atmosphere/layers-earths-atmosphere"},
        {"title": "JAXA DESTINY+: Changes to launch year and rocket", "url": "https://destiny.isas.jaxa.jp/2024-10-15-15-26"},
        {"title": "DLR: DESTINY+ Dust Analyzer handed over to JAXA (May 2026)", "url": "https://www.dlr.de/en/latest/news/2026/destiny-dust-analyzer-understanding-the-formation-of-the-solar-system-through-cosmic-dust"},
    ],
}

TITLES = [l.strip() for l in open(os.path.join(HERE, "titles.txt")) if l.strip()]
HOOKS = [l.strip() for l in open(os.path.join(HERE, "hooks.txt")) if l.strip()]

plan = {
    "date": "2026-12-10",
    "format": "riddles",
    "topic": "The Geminid meteor shower as five shooting-star riddles: a shooting star is a tiny space rock that makes the air glow "
             "(22 miles a second, more than 30 miles up, colours like fireworks, meteoroid/meteor/meteorite); the Geminids come from the "
             "rocky asteroid Phaethon, not a comet; they seem to fly out of Gemini, the Twins (Castor and Pollux); in 2026 a thin crescent "
             "Moon sets early on the best night (Sun Dec 13 into Mon Dec 14); your eyes need 20-30 minutes in the dark; how to watch "
             "with a grown-up",
    "topic_key": "geminid-meteor-shower-riddles",
    "research": research,
    "hooks": HOOKS,
    "hook": HOOK,
    "titles": TITLES,
    "title": "Geminid Meteor Shower for Kids: 5 Shooting Star Riddles",
    "thumbnail_text": "WHAT AM I?",
    "thumbnail": {"svg": "thumb.svg", "text_side": "left", "zoom": 1.0},
    "description": ("Geminid meteor shower for kids! What is a shooting star, really? Solve 5 shooting star riddles and find out.\n"
                    "Learn where the Geminids come from, how they got their name, and how to watch the 2026 meteor shower "
                    "with a grown-up: the best night is Sunday, December 13, into Monday morning. "
                    "Plus quizzes and a would-you-rather."),
    "tags": ["geminid meteor shower for kids", "geminids 2026", "what is a shooting star", "shooting stars for kids",
             "meteor shower for kids", "space riddles for kids", "riddles for kids", "phaethon asteroid", "gemini constellation for kids",
             "meteor vs meteorite for kids", "shooting star riddles for kids", "how to watch a meteor shower", "space facts for kids", "astronomy for kids"],
    "search_queries": ["geminid meteor shower for kids", "what is a shooting star", "shooting star riddles for kids"],
    "palette": {"bg1": "#2a3a9a", "bg2": "#070d33", "accent": "#FFD23F"},
    "scenes": scenes,
    "outro": {"heading": "See you tomorrow!", "subheading": "Stay curious!",
              "narration": "That's all for today. Stay curious, and see you tomorrow on Zoomy Facts!"},
    "short": {
        "title": "Shooting stars aren't stars! #shorts",
        "description": "What is a shooting star, really? A tiny bit of space rock that makes the air glow! The Geminid meteor shower "
                       "comes from a rocky asteroid named Phaethon, and in 2026 the best night is Sunday, December 13. True space facts for kids.",
        "hook_text": "Shooting stars aren't stars!",
        "scenes": [
            {"from": "s01", "layers": "SHORT:s01",
             "narration": "You've never seen a star fall. So what is a shooting star, really?"},
            {"from": "s02", "layers": "SHORT:s02",
             "narration": "It's a tiny bit of space rock, often no bigger than a pea!"},
            {"from": "s03", "layers": "SHORT:s03",
             "narration": "A Geminid zooms into our air at about 22 miles every second. It squishes the air in front of it, and that air gets so hot it glows!"},
            {"from": "s07", "layers": "SHORT:s07",
             "narration": "December's Geminids come from a rocky asteroid named Phaethon. Every year, Earth zooms through its trail of rocky bits."},
            {"from": "s14", "layers": "SHORT:s14",
             "narration": "In 2026, the best night is Sunday, December 13th. So when someone says, look, a falling star, you'll know it isn't a star at all!"},
        ],
    },
}

LAY = json.load(open(os.path.join(HERE, "layers.json")))
for sc in scenes:
    if sc["type"] == "illustration" and sc["id"] in LAY:
        sc.update({k: v for k, v in LAY[sc["id"]].items() if v})
# Short scenes keep only the layers that matter for their line
KEEP = {"s01": ("s01_m1.svg", "s01_m2.svg", "s01_m3.svg", "s01_m4.svg", "s01_m5.svg", "s01_kb.svg", "s01_ka.svg", "s01_zoomy.svg"),
        "s02": ("s02_drift.svg", "s02_pea.svg"),
        "s03": ("s03_rock.svg", "s03_fast.svg", "s03_streak.svg", "s03_hot.svg"),
        "s07": ("s07_ph.svg", "s07_name.svg", "s07_most.svg"),
        "s14": ("s14_cal.svg", "s14_moon.svg", "s14_stars.svg")}
for sc in plan["short"]["scenes"]:
    if str(sc.get("layers", "")).startswith("SHORT:"):
        sid = sc["layers"].split(":")[1]
        sc["layers"] = [dict(L) for L in LAY[sid]["layers"] if L["svg"] in KEEP[sid]]
        sc["ambient"] = LAY[sid]["ambient"]
json.dump(plan, open(os.path.join(HERE, "plan.json"), "w"), indent=1, ensure_ascii=False)
words = sum(len(s["narration"].split()) + len(s.get("reveal", "").split()) for s in scenes)
print("scenes", len(scenes), "words", words)
