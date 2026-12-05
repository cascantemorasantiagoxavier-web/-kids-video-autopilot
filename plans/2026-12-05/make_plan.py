"""Write plans/2026-12-05/plan.json from script.py (narration) and layers.json (build_art.py).
Run from the repo root:  python3 plans/2026-12-05/build_art.py && python3 plans/2026-12-05/make_plan.py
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
    ill("s01", "zoom_in", chapter="Meet our snowflake", focus=[0.55, 0.45]),
    ill("s02", "pan_right"),
    card("c1", "Step 1", "A tiny speck", chapter="Step 1: A speck of dust"),
    ill("s04", "zoom_in", focus=[0.46, 0.46]),
    card("c2", "Step 2", "Six sides", chapter="Step 2: Six sides"),
    ill("s06", "still"),
    quiz("q1", "How many sides does an ice crystal have?", ["Four", "Six", "Eight"], 1, 6),
    card("c3", "Step 3", "Growing arms", chapter="Step 3: Growing arms"),
    ill("s09", "zoom_in", focus=[0.5, 0.48]),
    ill("s10", "zoom_out"),
    ill("s11", "still"),
    card("c4", "Step 4", "The long fall", chapter="Step 4: The long fall"),
    ill("s13", "pan_down"),
    ill("s14", "zoom_out"),
    ill("s15", "still", chapter="No two alike"),
    ill("s16", "zoom_out"),
    ill("s17", "zoom_out", chapter="Why snow looks white"),
    quiz("q2", "Why does snow look white?", ["Clouds paint it", "Light bounces off the crystals", "It's full of milk"], 1, 6),
    ill("s19", "zoom_out"),
    quiz("q3", "Would you rather be...", ["A star snowflake", "A needle snowflake"], None, 5),
    ill("s21", "zoom_out", chapter="Recap"),
]

research = {
    "summary": (
        "Snow forms in clouds below freezing (0 C / 32 F) (UCAR SciEd). Clouds are tiny water droplets and ice crystals; water "
        "vapor is an invisible gas; dust and other particles give vapor a surface to form drops or ice on (NASA Science Kids). "
        "A snowflake begins when an extremely cold water droplet freezes onto a pollen or dust particle in the sky, making an ice "
        "crystal (NOAA); UCAR: ice crystals form around tiny bits of dust carried up by the wind. Ice crystals are six-sided "
        "because of how water molecules organize when they freeze (UCAR; NOAA SciJinks: a snowflake generally starts as a "
        "six-faceted prism); ice crystals usually have six sides, occasionally three or 12, never five or eight (NPR report "
        "with chemist Thomas Koop; hence 'star snowflakes almost always have 6'). Branches: vapor condenses on the first thing it touches, so a small bump catches more vapor and grows into "
        "a branch (SciJinks); a bump sticks out a bit farther than the rest of the crystal and grows faster (Caltech, Libbrecht); "
        "branches sprout from the corners (Caltech primer). Temperature sets the basic shape, humidity to a lesser extent: needles "
        "at 23 F, flat plates at 5 F (NOAA); columns and slender needles near -5 C (23 F), plates and stars near -15 C (5 F) "
        "(Caltech). All six arms see the same conditions at the same times, so they grow about the same (Caltech FAQ; NOAA); "
        "snowflakes that spin like tops stay symmetrical (UCAR). Snowflakes usually fall at about 1.5 mph and typically take about "
        "an hour to reach the ground (Britannica One Good Fact; Met Office: 1-4 mph, about 1.5 mph typical, roughly an hour). "
        "Each flake follows a slightly different path, so no two are alike (NOAA; SciJinks); 'probably no two' (UCAR). A "
        "snowflake can be one crystal or many stuck together, as many as 200 (UCAR; Caltech). Wilson 'Snowflake' Bentley, a "
        "farmer in Jericho, Vermont, took the first snowflake photograph in 1885 and photographed more than 5,000 snow crystals; "
        "he concluded every snowflake was unique (Smithsonian Institution Archives; Met Office). Snowflakes are clear ice; snow "
        "looks white because light reflects off the many crystal surfaces, like a pile of crushed glass (Caltech; Met Office). "
        "Fresh, uncompacted snow is 90 to 95 percent trapped air (NSIDC), said as 'about nine parts air and one part ice'. Fresh "
        "porous snow absorbs sound, so it is quieter after a snowfall (AccuWeather, citing University of Kentucky acoustics "
        "professor David Herrin; NSIDC). Honeycomb cells are hexagons (common knowledge, used only as a picture). 'Slower than you "
        "walk' compares 1.5 mph with an ordinary walking pace."),
    "sources": [
        {"title": "NOAA: How do snowflakes form? Get the science behind snow", "url": "https://www.noaa.gov/stories/how-do-snowflakes-form-science-behind-snow"},
        {"title": "NOAA SciJinks: How do snowflakes form?", "url": "https://scijinks.gov/about/k-12-education/ice-snow/how-do-snowflakes-form"},
        {"title": "UCAR Center for Science Education (kids): What are snowflakes?", "url": "https://scied.ucar.edu/kids/snowstorms-blizzards/snowflakes"},
        {"title": "NASA Science Kids: How do clouds form?", "url": "https://science.nasa.gov/kids/earth/how-do-clouds-form/"},
        {"title": "Caltech (K. Libbrecht): A snowflake primer", "url": "https://www.its.caltech.edu/~atomic/snowcrystals/primer/primer-old.htm"},
        {"title": "Caltech (K. Libbrecht): Snow crystal branching", "url": "https://www.its.caltech.edu/~atomic/snowcrystals/dendrites/dendrite.htm"},
        {"title": "Caltech (K. Libbrecht): Snowflake FAQs", "url": "https://www.its.caltech.edu/~atomic/snowcrystals/faqs/faqs.htm"},
        {"title": "SnowCrystals.com (K. Libbrecht): Why is snow white?", "url": "https://snowcrystals.com/white/white.html"},
        {"title": "NPR: What's wrong with this snowflake?", "url": "https://www.npr.org/2009/12/23/121827582/whats-wrong-with-this-snowflake"},
        {"title": "Britannica: How fast is a snowflake?", "url": "https://britannica.com/one-good-fact/how-fast-is-a-snowflake"},
        {"title": "Met Office: 10 facts about snow", "url": "https://www.metoffice.gov.uk/learning/snow/10-facts-about-snow"},
        {"title": "Smithsonian Institution Archives: Wilson A. Bentley, pioneering photographer of snowflakes", "url": "https://torch.si.edu/2015/02/wilson-a-bentley-pioneering-photographer-of-snowflakes"},
        {"title": "NSIDC: Why snow matters", "url": "https://nsidc.org/learn/parts-cryosphere/snow/why-snow-matters"},
        {"title": "AccuWeather: Why does it become so quiet after a fresh snowfall?", "url": "https://www.accuweather.com/en/weather-news/why-does-it-become-so-quiet-after-a-fresh-snowfall/352439"},
    ],
}

TITLES = [l.strip() for l in open(os.path.join(HERE, "titles.txt")) if l.strip()]
HOOKS = [l.strip() for l in open(os.path.join(HERE, "hooks.txt")) if l.strip()]

plan = {
    "date": "2026-12-05",
    "format": "how_it_works",
    "topic": "How a snowflake is made: one snowflake's trip from a speck of dust in a freezing cloud, through six sides, "
             "six arms and branches, to a slow one-hour fall onto your mitten",
    "topic_key": "snowflake-how-it-forms",
    "research": research,
    "hooks": HOOKS,
    "hook": HOOK,
    "titles": TITLES,
    "title": "Why Do Snowflakes Have 6 Arms? How Snow Is Made",
    "thumbnail_text": "FROM DUST?!",
    "thumbnail": {"svg": "thumb.svg", "text_side": "left", "zoom": 1.0},
    "description": ("Why do snowflakes have 6 sides and 6 arms? How do snowflakes form? In this snow science video for kids, follow one "
                    "snowflake from a tiny speck of dust in a freezing cloud all the way down to your mitten.\n"
                    "Learn how snow is made, why snowflakes look so different, why snow looks white, and what Wilson \"Snowflake\" "
                    "Bentley discovered, with two quizzes and a would-you-rather question."),
    "tags": ["how do snowflakes form", "how is snow made", "why do snowflakes have 6 sides", "snowflakes for kids",
             "snow science for kids", "how snowflakes are made", "snowflake facts for kids", "winter science for kids",
             "weather for kids", "no two snowflakes are alike", "why is snow white", "Wilson Bentley snowflakes",
             "science for kids"],
    "search_queries": ["why do snowflakes have 6 sides", "how do snowflakes form for kids", "how is snow made"],
    "palette": {"bg1": "#2A5BD7", "bg2": "#7B5CFF", "accent": "#FFD23F"},
    "scenes": scenes,
    "outro": {"heading": "See you tomorrow!", "subheading": "Stay curious!",
              "narration": "That's all for today. Stay curious, and see you tomorrow on Zoomy Facts!"},
    "short": {
        "title": "Every snowflake grows from DUST?! #shorts",
        "description": "Every snowflake grows around a tiny speck of dust high in a freezing cloud. How snow is made, a true science fact for kids.",
        "hook_text": "Snowflakes grow from... dust?!",
        "scenes": [
            {"from": "s04", "fit": "tall", "motion": "zoom_in", "layers": "SHORT:s04",
             "narration": "Every snowflake grows around a tiny speck of dust, high up in a freezing cloud!"},
            {"from": "s06", "fit": "tall", "layers": "SHORT:s06",
             "narration": "A super cold droplet freezes onto the speck, in a shape with six sides."},
            {"from": "s10", "fit": "wide",
             "narration": "The corners catch the most water vapor, so they grow into six arms, and then into branches."},
            {"from": "s15", "fit": "tall", "layers": "SHORT:s15",
             "narration": "Every flake takes its own path down, so probably no two are exactly the same. But every single one began the same way."},
        ],
    },
}

LAY = json.load(open(os.path.join(HERE, "layers.json")))
for sc in scenes:
    if sc["type"] == "illustration" and sc["id"] in LAY:
        sc.update({k: v for k, v in LAY[sc["id"]].items() if v})
# Short scenes cropped "tall" (4:3) keep only the centred layers, so no side label is cut off on a phone
KEEP = {"s04": ("s04_speck.svg", "s04_drop.svg", "s04_ice.svg"),
        "s06": ("s06_hex.svg",) + tuple(f"s06_n{k}.svg" for k in range(1, 7)),
        "s15": tuple(f"s15_f{k}.svg" for k in range(1, 7)) + ("s15_l1.svg",)}
for sc in plan["short"]["scenes"]:
    if str(sc.get("layers", "")).startswith("SHORT:"):
        sid = sc["layers"].split(":")[1]
        sc["layers"] = [dict(L) for L in LAY[sid]["layers"] if L["svg"] in KEEP[sid]]
        sc["ambient"] = LAY[sid]["ambient"]
json.dump(plan, open(os.path.join(HERE, "plan.json"), "w"), indent=1, ensure_ascii=False)
words = sum(len(s["narration"].split()) + len(s.get("reveal", "").split()) for s in scenes)
print("scenes", len(scenes), "words", words)
