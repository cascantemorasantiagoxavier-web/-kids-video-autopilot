"""Write plans/2026-12-07/plan.json from script.py (narration) and layers.json (build_art.py).
Run from the repo root:  python3 plans/2026-12-07/build_art.py && python3 plans/2026-12-07/make_plan.py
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
    ill("s01", "zoom_in", chapter="Let's go to the Moon", focus=[0.5, 0.45]),
    ill("s02", "still"),
    ill("s03", "pan_up", chapter="Blast off"),
    quiz("q1", "How long does a rocket take to get to the Moon?", ["About 3 hours", "About 3 days", "About 3 years"], 1, 5),
    ill("s05", "pan_right"),
    ill("s06", "zoom_out"),
    card("c1", "Surprise #1", "Look up!", chapter="Surprise 1: The sky"),
    ill("s08", "zoom_in", focus=[0.5, 0.55]),
    quiz("q2", "What color is the sky on the Moon in the daytime?", ["Blue", "Pink", "Black"], 2, 5),
    ill("s10", "zoom_out"),
    ill("s11", "zoom_in", focus=[0.62, 0.4]),
    card("c2", "Surprise #2", "Heavy or light?", chapter="Surprise 2: Bouncy"),
    quiz("q3", "On the Moon, would you weigh more, less, or the same?", ["More", "Less", "The same"], 1, 5),
    ill("s13", "still"),
    ill("s14", "pan_up"),
    card("c3", "Surprise #3", "Shhh!", chapter="Surprise 3: Silence"),
    ill("s16", "zoom_in", focus=[0.5, 0.5]),
    ill("s17", "zoom_out"),
    card("c4", "Surprise #4", "Day and night", chapter="Surprise 4: Long days"),
    ill("s19", "pan_right"),
    ill("s20", "zoom_out"),
    quiz("q5", "Would you rather have...", ["A 2-week day", "A 2-week night"], None, 5),
    card("c5", "Surprise #5", "Leave your mark", chapter="Surprise 5: Footprints"),
    ill("s23", "zoom_in", focus=[0.55, 0.7]),
    ill("s24", "pan_left"),
    ill("s25", "zoom_out", chapter="Flying home"),
    ill("s26", "zoom_in", focus=[0.62, 0.4]),
]

research = {
    "summary": (
        "Distance: the Moon is an average of 238,855 miles (384,400 km) away, 'about 239,000 miles' (NASA Moon facts; Royal Museums "
        "Greenwich). Trip: 'Apollo missions took about three days to reach the Moon' (ESA); 'on average it would take three days' (RMG). "
        "Car: RMG gives the drive at 40 mph (its figure reads 5,791 hours; 238,855 miles / 40 mph = 5,971 hours, about 249 days); either way it is 'about eight months'. "
        "Artemis II: launched April 1, 2026, four astronauts, lunar flyby on April 6, splashdown April 10; 'farthest distance from Earth' "
        "of 252,756 miles, beating the Apollo 13 record (NASA release); NASA Moon page: 'carried its crew farther from Earth ... than any human'. "
        "Air and spacesuit: the Moon's exosphere 'is not breathable' (NASA Moon facts); spacesuits 'give astronauts oxygen to breathe' and "
        "'protect astronauts from getting too hot or cold' (NASA for kids, What is a spacesuit). Surface: 'powdery dust' called regolith "
        "(NASA Moon facts). Black sky: NASA weather on the Moon: 'the pitch-black sky'; Astronomy magazine: the Moon owes its black sky to "
        "not having an atmosphere that can scatter light, even from the Sun; on Earth, sunlight 'is scattered in all directions by all the "
        "gases and particles in the air' and blue is scattered most (NASA Space Place). Earth from the Moon: Earth will 'always remain in "
        "about the same spot in the sky' and goes through phases, full Earth to new Earth (NASA StarChild). Gravity: 'the gravity on the "
        "surface of the Moon is one-sixth of Earth's' (NASA Moon facts); 'a person would weigh six times less' and low gravity 'made it easier "
        "for the astronauts to move around and even jump' (Caltech IPAC Cool Cosmos); 60 lb / 6 = 10 lb; 'you'd be able to jump six times as "
        "high there' (Keele University, Curious Kids). Sound: 'sound actually can't travel through empty space ... on the moon, where there "
        "is no air, astronauts have to use radios to talk with each other' (Washington State University, Ask Dr. Universe). Day length: "
        "'about two weeks of day and two weeks of night' (ESA). Temperature: near the equator 'over 250 F (121 C) in daylight' and "
        "'-208 F (-133 C)' after nightfall (NASA, Weather on the Moon), said as 'hotter than 250' and 'colder than 200 below zero'; water "
        "boils at 212 F at sea level (Britannica); a freezer should be at 0 F (US FDA), so -208 F is much colder than a home freezer. Footprints: still there because there is no wind to disturb them or rain to erode them "
        "(BBC Science Focus); 'probably be there a long, long time' (Space.com). Twelve men walked on the Moon between July 1969 and December "
        "1972 (RMG). Supermoon: full Moon peaks 8:28 p.m. EST Dec 23 = 01:28 GMT Dec 24, 2026, 'the closest supermoon of 2026', about "
        "221,667 miles away, up to 14% larger and 30% brighter than a micromoon (Space.com); closest since 2018 (National Geographic)."),
    "sources": [
        {"title": "NASA Science: Moon facts", "url": "https://science.nasa.gov/moon/facts/"},
        {"title": "NASA Science: Weather on the Moon", "url": "https://science.nasa.gov/moon/sun-and-weather-overview/weather-on-the-moon/"},
        {"title": "NASA Science: Earth's Moon", "url": "https://science.nasa.gov/moon/"},
        {"title": "NASA: NASA welcomes record-setting Artemis II moonfarers back to Earth", "url": "https://www.nasa.gov/news-release/nasa-welcomes-record-setting-artemis-ii-moonfarers-back-to-earth/"},
        {"title": "NASA for kids: What is a spacesuit? (grades K-4)", "url": "https://www.nasa.gov/learning-resources/for-kids-and-students/what-is-a-spacesuit-grades-k-4/"},
        {"title": "NASA Space Place: Why is the sky blue?", "url": "https://spaceplace.nasa.gov/blue-sky/"},
        {"title": "NASA StarChild: Earth seen from the Moon", "url": "https://starchild.gsfc.nasa.gov/docs/StarChild/questions/question58.html"},
        {"title": "ESA: Ten things you didn't know about the Moon - travel time", "url": "https://esa.int/ESA_Multimedia/Images/2021/09/Ten_things_you_didn_t_know_about_the_Moon_-_Travel_time"},
        {"title": "ESA: Moon facts - a day on the Moon", "url": "https://www.esa.int/ESA_Multimedia/Images/2021/09/Moon_facts_A_day_on_the_Moon"},
        {"title": "Royal Museums Greenwich: How far away is the Moon?", "url": "https://www.rmg.co.uk/stories/space-astronomy/how-far-away-moon"},
        {"title": "Royal Museums Greenwich: How many people have walked on the Moon?", "url": "https://www.rmg.co.uk/stories/space-astronomy/how-many-people-have-walked-on-moon"},
        {"title": "Caltech IPAC Cool Cosmos: How much would I weigh on the Moon?", "url": "https://coolcosmos.ipac.caltech.edu/ask/171-How-much-would-I-weigh-on-the-Moon-"},
        {"title": "Keele University, Curious Kids: How high could I jump on the Moon?", "url": "https://www.keele.ac.uk/about/news/2019/august/curious-kids/jump-moon.php"},
        {"title": "Washington State University, Ask Dr. Universe: Can you hear in space?", "url": "https://askdruniverse.wsu.edu/2016/01/18/can-you-hear-in-space/"},
        {"title": "Astronomy magazine, Ask Astro: the black sky on the Moon", "url": "https://astronomy.com/magazine/ask-astro/2015/02/black-sky"},
        {"title": "BBC Science Focus: Are there really still human footprints on the Moon?", "url": "https://www.sciencefocus.com/space/are-there-really-still-human-footprints-on-the-moon"},
        {"title": "Space.com: Footprints on the Moon", "url": "https://space.com/14740-footprints-moon.html"},
        {"title": "Britannica: When does water boil?", "url": "https://britannica.com/question/When-does-water-boil"},
        {"title": "US FDA: Refrigerator thermometers, cold facts about food safety (freezer at 0 F)", "url": "https://www.fda.gov/food/buy-store-serve-safe-food/refrigerator-thermometers-cold-facts-about-food-safety"},
        {"title": "Space.com: December full moon 2026, the Cold Moon", "url": "https://space.com/stargazing/december-full-moon-2026-when-where-and-how-to-see-the-cold-moon"},
        {"title": "National Geographic: December 2026 night sky events", "url": "https://nationalgeographic.com/science/article/december-2026-night-sky-events"},
    ],
}

TITLES = [l.strip() for l in open(os.path.join(HERE, "titles.txt")) if l.strip()]
HOOKS = [l.strip() for l in open(os.path.join(HERE, "hooks.txt")) if l.strip()]

plan = {
    "date": "2026-12-07",
    "format": "what_if",
    "topic": "What if you went to the Moon? A pretend trip with five real Moon surprises: a black sky with Earth in it, "
             "weighing six times less, no sound, two-week days with huge heat and cold, and footprints that stay",
    "topic_key": "what-if-you-went-to-the-moon",
    "research": research,
    "hooks": HOOKS,
    "hook": HOOK,
    "titles": TITLES,
    "title": "What If You Went to the Moon? 5 Surprises for Kids",
    "thumbnail_text": "6X HIGHER!",
    "thumbnail": {"svg": "thumb.svg", "text_side": "left", "zoom": 1.0},
    "description": ("What if you went to the Moon? Moon facts for kids, told as a trip to the Moon: blast off, land, and find 5 real "
                    "Moon surprises.\n"
                    "Why is the sky black on the Moon? Why can't you hear a shout? How high could you jump? Plus a quiz, a "
                    "would-you-rather, and the closest full Moon of 2026 to look for on December 23 and 24."),
    "tags": ["what if you went to the moon", "moon facts for kids", "trip to the moon for kids", "space for kids",
             "moon for kids", "astronaut for kids", "gravity on the moon for kids", "why is the sky black on the moon",
             "sound in space for kids", "footprints on the moon", "Artemis II for kids", "supermoon December 2026",
             "space quiz for kids", "science for kids"],
    "search_queries": ["what if you went to the moon", "moon facts for kids", "trip to the moon for kids"],
    "palette": {"bg1": "#4b3fc4", "bg2": "#120f45", "accent": "#FFD23F"},
    "scenes": scenes,
    "outro": {"heading": "See you tomorrow!", "subheading": "Stay curious!",
              "narration": "That's all for today. Stay curious, and see you tomorrow on Zoomy Facts!"},
    "short": {
        "title": "Why can't you hear a shout on the Moon? #shorts",
        "description": "On the Moon, a shout from your friend can't reach you: sound needs air to travel, and the Moon has almost no air. "
                       "That's why astronauts talk by radio. A true space fact for kids.",
        "hook_text": "Shout on the Moon? Nobody hears!",
        "scenes": [
            {"from": "s16", "fit": "tall", "motion": "zoom_in", "layers": "SHORT:s16",
             "narration": "If your friend shouted hello on the Moon, you wouldn't hear a thing! Why not?"},
            {"from": "s01", "fit": "tall", "layers": "SHORT:s01",
             "narration": "Sound needs air to travel. And the Moon has almost no air. So the shout can't reach you."},
            {"from": "s17", "fit": "tall", "layers": "SHORT:s17",
             "narration": "That's why astronauts talk with radios. Their voices zip through the radio instead!"},
            {"from": "s14", "fit": "tall", "layers": "SHORT:s14",
             "narration": "And with the Moon's weak gravity, you could jump about six times higher. "
                          "Super bouncy, but silent. So, what happens when your friend shouts hello?"},
        ],
    },
}

LAY = json.load(open(os.path.join(HERE, "layers.json")))
for sc in scenes:
    if sc["type"] == "illustration" and sc["id"] in LAY:
        sc.update({k: v for k, v in LAY[sc["id"]].items() if v})
# Short scenes cropped "tall" (4:3, x 240..1680) keep only the layers that sit inside the crop
KEEP = {"s16": ("s16_friend.svg", "s16_you.svg", "s16_waves.svg", "s16_hello.svg", "s16_q.svg", "s16_rule.svg"),
        "s01": ("s01_jump.svg", "s01_friend.svg", "s01_waves.svg", "s01_hello.svg", "s01_q.svg"),
        "s17": ("s17_friend.svg", "s17_you.svg", "s17_radio.svg", "s17_label.svg", "s17_hello.svg"),
        "s14": ("s14_kid.svg", "s14_big.svg", "s14_boing1.svg", "s14_boing2.svg")}
for sc in plan["short"]["scenes"]:
    if str(sc.get("layers", "")).startswith("SHORT:"):
        sid = sc["layers"].split(":")[1]
        sc["layers"] = [dict(L) for L in LAY[sid]["layers"] if L["svg"] in KEEP[sid]]
        sc["ambient"] = LAY[sid]["ambient"]
json.dump(plan, open(os.path.join(HERE, "plan.json"), "w"), indent=1, ensure_ascii=False)
words = sum(len(s["narration"].split()) + len(s.get("reveal", "").split()) for s in scenes)
print("scenes", len(scenes), "words", words)
