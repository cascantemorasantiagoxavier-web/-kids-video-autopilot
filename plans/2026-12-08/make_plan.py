"""Write plans/2026-12-08/plan.json from script.py (narration) and layers.json (build_art.py).
Run from the repo root:  python3 plans/2026-12-08/build_art.py && python3 plans/2026-12-08/make_plan.py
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
    ill("s01", "zoom_in", chapter="Meet the water bear", focus=[0.5, 0.5]),
    ill("s02", "zoom_in", focus=[0.75, 0.38]),
    quiz("q1", "How many legs does a water bear have?", ["4", "6", "8"], 2, 5),
    ill("s04", "pan_right"),
    ill("s05", "zoom_out"),
    card("c0", "The Countdown!", "5 tough tricks"),
    card("c5", "Trick #5", "The dry-out trick", chapter="Trick 5: The dry-out trick"),
    quiz("q2", "The moss dries out. What does a water bear do?", ["Runs to a new puddle", "Curls into a dry ball", "Digs a deep hole"], 1, 5),
    ill("s07", "pan_right"),
    ill("s08", "zoom_in", focus=[0.5, 0.65]),
    card("c4", "Trick #4", "The deep-freeze trick", chapter="Trick 4: The deep freeze"),
    ill("s10", "pan_right"),
    quiz("q3", "How long did those water bears stay frozen?", ["3 days", "3 years", "Over 30 years"], 2, 5),
    ill("s11", "zoom_out"),
    card("c3", "Trick #3", "The big squeeze", chapter="Trick 3: The big squeeze"),
    ill("s13", "pan_down"),
    card("c2", "Trick #2", "The space trick", chapter="Trick 2: Ten days in space"),
    ill("s15", "zoom_in", focus=[0.55, 0.45]),
    ill("s16", "pan_right"),
    quiz("q4", "Would you rather...", ["Take a space trip", "Explore a moss jungle"], None, 5),
    card("c1", "Trick #1", "The Mars test", chapter="Trick 1: The Mars test"),
    ill("s18", "pan_left"),
    ill("s19", "zoom_in", focus=[0.45, 0.72]),
    ill("s20", "zoom_out"),
    ill("s21", "pan_up", chapter="The weak spot"),
    ill("s22", "zoom_in", focus=[0.6, 0.45], chapter="Find a water bear"),
    ill("s23", "pan_right", chapter="Recap"),
    ill("s24", "zoom_in", focus=[0.5, 0.45]),
]

research = {
    "summary": (
        "Name and look: tardigrades are 'microscopic eight-legged animals', size 0.5 millimeter, with 'four to six claws on each foot', "
        "named 'kleiner Wasserbar' (little water bear) by J.A.E. Goeze in 1773, also called 'moss piglet' (National Geographic); 'four pairs "
        "of short and stubby legs, ending with four to eight claws' (Frontiers for Young Minds); 'mostly about 1 mm or less' (Britannica); "
        "'most are smaller than the period at the end of a sentence', the name means 'slow stepper' (Ranger Rick, National Wildlife "
        "Federation); under a microscope they look rotund and seem to amble, hence 'water bears' (Minnesota DNR). Where: 'from the poles to "
        "the equator and from mountaintops to the deep ocean', 'more than half of species live on land, in places like lichen, wet leaves, and "
        "damp moss', 'likely in your backyard' (Ranger Rick); 'the highest mountains, rainforests, and Antarctica' (Frontiers). Tun: in a dry "
        "environment they 'push all the water content out of their body, pull in their head and limbs, and roll up into a small ball' "
        "(National Geographic); 'the tun state'; 'tuns for years, or even decades' (Britannica); 'shrivels into a shape resembling a dried "
        "bean', 'biological processes nearly stop', 'after rehydrating for roughly four to eight hours, it can resume normal activity' "
        "(Minnesota DNR); revive 'in just a few hours' (NG Kids). Water: 'Tardigrades need water to live, grow, and make new tardigrades' (ASU "
        "Ask A Biologist). Deep freeze: moss collected in Antarctica in November 1983, stored at -20 C, thawed May 2014; two individuals and "
        "an egg revived; one moved its legs on day one and took 2 weeks to crawl and eat, then laid 19 eggs, 14 hatched (ScienceDaily on "
        "Tsujimoto, Imura and Kanda, Cryobiology 2016). Pressure: dehydrated tardigrades survived 600 MPa (Seki and Toyoshima, Nature 1998); "
        "'pressure six times greater than the ocean's deepest trenches' (National Geographic); 'up to six times that on the ocean floor' (BBC "
        "Science Focus). Space: 'For 12 days in September 2007, some 3000 water bears hitched a ride into space' on Foton-M3, 'the first "
        "animals to survive exposure to space' (ESA); 'spent ten days in low Earth orbit', survivors 'managed to lay viable eggs that hatched' "
        "(National Geographic 2008); the facility 'opened for 10 days, bathing the sleeping tardigrades in open space', those shielded from the "
        "sun 'survived as well as if they had stayed on earth' (ASU). Mars test: nearly 6,000 dehydrated tardigrades, 28 days of simulated "
        "Martian regolith, CO2 atmosphere and UV, then 24 h rehydration; dehydrated tardigrades 'could survive long times on Mars - more than "
        "1,000 years - when adequately shielded from UV'; Astrobiology, published 17 Nov 2026 (Penn State news release on EurekAlert, 2 Dec "
        "2026; Space.com 3 Dec 2026); 'We saw no decrease in survival over four weeks' for the atmosphere; regolith and radiation were "
        "harder; survival is not thriving (IFLScience, 4 Dec 2026). Mars is 'a dusty, cold, desert world', 'the cold, dry desert we see on "
        "the surface today' (NASA). Heat: active tardigrades' median lethal temperature is 37.1 C; heat 'might actually be the Achilles heel "
        "of these otherwise super-resistant animals' (University of Copenhagen via ScienceDaily, Scientific Reports 2020). Find one: collect "
        "moss, soak it in water overnight, squeeze the water out, view a drop under a microscope at 15 to 30 times (Ranger Rick; Minnesota DNR)."),
    "sources": [
        {"title": "National Geographic: Tardigrades (water bears)", "url": "https://www.nationalgeographic.com/animals/invertebrates/facts/tardigrades-water-bears"},
        {"title": "ScienceDaily: tardigrades revived after more than 30 years frozen (Cryobiology, 2016)", "url": "https://www.sciencedaily.com/releases/2016/02/160216104552.htm"},
        {"title": "ESA: Tiny animals survive exposure to space", "url": "https://www.esa.int/Science_Exploration/Human_and_Robotic_Exploration/Research/Tiny_animals_survive_exposure_to_space"},
        {"title": "Penn State via EurekAlert: Dehydrated water bears may be able to survive a millennium on Mars (Dec 2026)", "url": "https://www.eurekalert.org/news-releases/1154222"},
        {"title": "Ranger Rick (National Wildlife Federation): Tardigrades, everywhere bears", "url": "https://rangerrick.org/ranger_rick/tardigrades/"},
        {"title": "ScienceDaily (University of Copenhagen): high temperatures are the tardigrades' weak spot (2020)", "url": "https://sciencedaily.com/releases/2020/01/200113104203.htm"},
        {"title": "National Geographic Kids: Tardigrade", "url": "https://kids.nationalgeographic.com/animals/invertebrates/facts/tardigrade"},
        {"title": "Britannica: Tardigrade", "url": "https://www.britannica.com/animal/tardigrade"},
        {"title": "Frontiers for Young Minds: water bears (2021)", "url": "https://kids.frontiersin.org/articles/10.3389/frym.2021.573691"},
        {"title": "Minnesota DNR Conservation Volunteer: Tardigrades (2026)", "url": "https://www.dnr.state.mn.us/mcvmagazine/issues/2026/jul-aug/tardigrades.html"},
        {"title": "Seki and Toyoshima, Preserving tardigrades under pressure (Nature, 1998)", "url": "https://ui.adsabs.harvard.edu/abs/1998Natur.395..853S"},
        {"title": "BBC Science Focus: amazing facts about tardigrades", "url": "https://www.sciencefocus.com/nature/amazing-facts-about-tardigrades-the-worlds-toughest-animal"},
        {"title": "National Geographic: Tardigrades become first animals to survive vacuum of space (2008)", "url": "https://www.nationalgeographic.com/science/phenomena/2008/09/08/tardigrades-become-first-animals-to-survive-vacuum-of-space/"},
        {"title": "ASU Ask A Biologist: Space tardigrades", "url": "https://askabiologist.asu.edu/space-tardigrades"},
        {"title": "Space.com: Tiny tardigrades could survive on Mars for 1,000 years, scientists say (Dec 2026)", "url": "https://www.space.com/astronomy/mars/tiny-tardigrades-could-survive-on-mars-for-1-000-years-scientists-say"},
        {"title": "IFLScience: Tardigrades could survive on Mars for a millennium, but it doesn't mean they would thrive (Dec 2026)", "url": "https://www.iflscience.com/tardigrades-could-survive-on-mars-for-a-millennium-but-it-doesnt-mean-they-would-thrive-85357"},
        {"title": "NASA Science: Mars facts", "url": "https://science.nasa.gov/mars/facts/"},
    ],
}

TITLES = [l.strip() for l in open(os.path.join(HERE, "titles.txt")) if l.strip()]
HOOKS = [l.strip() for l in open(os.path.join(HERE, "hooks.txt")) if l.strip()]

plan = {
    "date": "2026-12-08",
    "format": "countdown",
    "topic": "Water bears (tardigrades) for kids: a countdown of their five toughest survival tricks - drying into a tun, 30 years "
             "frozen, six times the deepest-ocean pressure, ten days in open space, and the new (Nov 2026) Mars test - plus their weak spot (heat)",
    "topic_key": "water-bear-tardigrade-survival-countdown",
    "research": research,
    "hooks": HOOKS,
    "hook": HOOK,
    "titles": TITLES,
    "title": "This Tiny Animal Went to Space! 5 Water Bear Tricks",
    "thumbnail_text": "NO SPACESUIT!",
    "thumbnail": {"svg": "thumb.svg", "text_side": "left", "zoom": 1.0},
    "description": ("Water bear facts for kids! Meet the tardigrade, a tiny animal that went to space, stayed frozen for 30 years, "
                    "and was just tested on a pretend Mars.\n"
                    "Tardigrades for kids, counted down: the dry-out tun, the deep freeze, the big squeeze, tardigrades in space and "
                    "the brand-new Mars test. Plus quizzes, a would-you-rather, and how to look for water bears in moss with a grown-up."),
    "tags": ["water bear facts for kids", "tardigrades for kids", "tardigrade", "water bear", "moss piglet", "tardigrades in space",
             "tardigrades on Mars", "tardigrade tun", "microscopic animals for kids", "toughest animal for kids",
             "animal facts for kids", "how tardigrades survive", "science for kids", "space for kids"],
    "search_queries": ["water bear facts for kids", "tardigrades for kids", "tardigrades in space"],
    "palette": {"bg1": "#3fae6a", "bg2": "#0f3a3a", "accent": "#FFD23F"},
    "scenes": scenes,
    "outro": {"heading": "See you tomorrow!", "subheading": "Stay curious!",
              "narration": "That's all for today. Stay curious, and see you tomorrow on Zoomy Facts!"},
    "short": {
        "title": "This tiny animal spent 10 days in space! #shorts",
        "description": "In 2007, scientists sent dried-up water bears (tardigrades) into open space for ten days. Back on Earth, "
                       "they added water, and the ones shaded from the Sun's strongest rays woke up! A true science fact for kids.",
        "hook_text": "10 days in space. No spacesuit!",
        "scenes": [
            {"from": "s15", "motion": "zoom_in", "layers": "SHORT:s15",
             "narration": "Scientists sent this tiny animal into open space, with no spacesuit, for ten whole days! Did it make it?"},
            {"from": "s07", "layers": "SHORT:s07",
             "narration": "It's a water bear! Before the trip, it dried up into a little ball called a tun, like a super deep nap."},
            {"from": "s16", "layers": "SHORT:s16",
             "narration": "Back on Earth, scientists added water. The ones shaded from the Sun's strongest rays woke up, and later laid eggs!"},
            {"from": "s24", "fit": "tall", "layers": "SHORT:s24",
             "narration": "Most water bears are smaller than the dot at the end of a sentence, and they live in moss, maybe near you! "
                          "So, can a tiny animal survive space with no spacesuit?"},
        ],
    },
}

LAY = json.load(open(os.path.join(HERE, "layers.json")))
for sc in scenes:
    if sc["type"] == "illustration" and sc["id"] in LAY:
        sc.update({k: v for k, v in LAY[sc["id"]].items() if v})
# Short scenes keep only the layers that matter for their line
KEEP = {"s15": ("s15_ship.svg", "s15_days.svg", "s15_air.svg"),
        "s07": ("s07_a.svg", "s07_b.svg", "s07_tun.svg", "s07_label.svg"),
        "s16": ("s16_drop.svg", "s16_bear.svg", "s16_bear2.svg", "s16_eggs.svg"),
        "s24": ("s24_kid.svg", "s24_zoom.svg")}
for sc in plan["short"]["scenes"]:
    if str(sc.get("layers", "")).startswith("SHORT:"):
        sid = sc["layers"].split(":")[1]
        sc["layers"] = [dict(L) for L in LAY[sid]["layers"] if L["svg"] in KEEP[sid]]
        sc["ambient"] = LAY[sid]["ambient"]
json.dump(plan, open(os.path.join(HERE, "plan.json"), "w"), indent=1, ensure_ascii=False)
words = sum(len(s["narration"].split()) + len(s.get("reveal", "").split()) for s in scenes)
print("scenes", len(scenes), "words", words)
