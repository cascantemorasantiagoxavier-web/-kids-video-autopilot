"""Write plans/2026-12-06/plan.json from script.py (narration) and layers.json (build_art.py).
Run from the repo root:  python3 plans/2026-12-06/build_art.py && python3 plans/2026-12-06/make_plan.py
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
    ill("s01", "zoom_in", chapter="Five mystery animals", focus=[0.5, 0.5]),
    ill("s02", "still"),
    card("c1", "Animal #1", "Who am I?", chapter="Mystery animal 1"),
    ill("s04", "zoom_in", focus=[0.6, 0.55]),
    quiz("q1", "Who am I?", ["A squirrel", "An Arctic fox", "A rabbit"], 1, 5),
    ill("s06", "zoom_out"),
    ill("s07", "pan_right"),
    card("c2", "Animal #2", "Who am I?", chapter="Mystery animal 2"),
    ill("s09", "zoom_out"),
    quiz("q2", "Who am I?", ["A barn owl", "A snowy owl", "A seagull"], 1, 5),
    ill("s11", "zoom_out"),
    card("c3", "Animal #3", "Who am I?", chapter="Mystery animal 3"),
    ill("s14", "zoom_in", focus=[0.62, 0.55]),
    quiz("q3", "Who am I?", ["A puffin", "An ostrich", "An emperor penguin"], 2, 5),
    ill("s16", "zoom_in", focus=[0.48, 0.55]),
    ill("s17", "zoom_out"),
    card("c4", "Animal #4", "Who am I?", chapter="Mystery animal 4"),
    ill("s19", "zoom_in", focus=[0.66, 0.6]),
    quiz("q4", "Who am I?", ["A black bear", "A walrus", "A polar bear"], 2, 5),
    ill("s21", "zoom_out"),
    ill("s22", "zoom_in", focus=[0.5, 0.5]),
    card("c5", "Animal #5", "Who am I?", chapter="Mystery animal 5"),
    ill("s24", "zoom_in", focus=[0.66, 0.62]),
    quiz("q5", "Who am I?", ["A raccoon", "A wood frog", "A chipmunk"], 1, 5),
    ill("s26", "zoom_out"),
    ill("s27", "zoom_in", focus=[0.5, 0.6]),
    ill("s28", "pan_right"),
    quiz("q6", "Would you rather have...", ["Fluffy slipper feet", "A blanket tail"], None, 5, chapter="Would you rather"),
    ill("s30", "zoom_out", chapter="How many did you get?"),
]

research = {
    "summary": (
        "Arctic fox: coat white (sometimes blue-gray) in winter as camouflage, brown or gray in summer; furry soles; thick tail used "
        "as warm cover; survives temperatures as low as -58 F (National Geographic) - said as 'way colder than the inside of a freezer' "
        "because the FDA says a freezer should be at 0 F. Feet have thick fur 'like built-in snow boots'; "
        "the long fluffy tail acts like a blanket when the fox wraps it around its body to sleep; lives within the Arctic Circle "
        "(National Geographic Kids). Listens for lemmings moving or burrowing under the snow, then jumps several feet in the air and "
        "nose-dives into the snow; white winter coat (WWF-UK). "
        "Snowy owl: feet covered with feathers 'like fluffy slippers'; males almost completely white, females with dark bars; the "
        "Arctic summer makes them hunt by daylight, unlike most owls (US Fish and Wildlife Service). North America's heaviest owl; "
        "diurnal; males get whiter as they get older and the whitest birds are always males while females keep dark markings; "
        "summers far north of the Arctic Circle; some winter in southern Canada and the northern half of the contiguous US in open "
        "fields and shorelines (Cornell Lab, All About Birds). "
        "Emperor penguin: flightless; up to 1.2 m (4 ft), about the height of a six-year-old child; huddles of hundreds or thousands, "
        "each bird takes a turn on the icy edge before nudging into the warm middle; males cradle the egg on their feet and eat nothing "
        "for two months; the only vertebrates that breed in the Antarctic winter (Woods Hole Oceanographic Institution). The male puts "
        "the egg on his feet and covers it with a skin fold; 65-75 days to hatch; males eat nothing except a little snow; huddle "
        "during winter storms (Australian Antarctic Division). Emperor and Adelie penguins are the permanent residents of Antarctica; "
        "'there are no penguins in the Arctic'; polar bears live in the Arctic (National Geographic). "
        "Polar bear: black skin under the fur (Polar Bears International; WWF). Paws up to 30 cm (about 12 in) across - said as 'as wide "
        "as a dinner plate'; papillae on the pads grip the ice; forepaws paddle and hind paws steer; each hair is transparent with a "
        "hollow core that scatters light, so the fur looks white; relies on Arctic sea ice (Polar Bears International). Transparent "
        "fur lets sunlight reach the black skin where heat is absorbed - said as 'scientists think' because PBI calls it a hypothesis "
        "(Britannica; PBI). Swims with its front limbs only (Britannica). "
        "Wood frog: 1.5 to 3.25 inches long ('could sit in the palm of your hand'); black marking across the eyes 'said to resemble a "
        "mask'; the only frogs that live north of the Arctic Circle (said as 'no other frog lives as far north'); breathing and heartbeat stop when frozen; antifreeze keeps ice out "
        "of the cells (National Wildlife Federation). Lives in forests and wetlands; liver turns stored sugar into glucose; frogs freeze "
        "solid, don't breathe and their hearts don't beat all winter; thaw in spring and go off to find ponds (NPS, Denali). Freeze solid "
        "for up to eight months each year; thaw from the inside out, heart first (NPS, Gates of the Arctic). Overwinter under leaves on "
        "the forest floor; glucose keeps water inside cells; heart restarts first (Lake Champlain Basin Program). Said as 'almost solid' "
        "because ice forms between the cells, not inside them (NWF)."),
    "sources": [
        {"title": "National Geographic Kids: Arctic fox", "url": "https://kids.nationalgeographic.com/animals/mammals/facts/arctic-fox"},
        {"title": "National Geographic: Arctic fox", "url": "https://www.nationalgeographic.com/animals/mammals/facts/arctic-fox"},
        {"title": "WWF-UK: Top 10 facts about Arctic foxes", "url": "https://www.wwf.org.uk/node/44871"},
        {"title": "US Fish and Wildlife Service: 8 fascinating facts about snowy owls", "url": "https://fws.gov/story/8-fascinating-facts-about-snowy-owls"},
        {"title": "Cornell Lab of Ornithology, All About Birds: Snowy Owl", "url": "https://allaboutbirds.org/guide/snoowl1"},
        {"title": "Woods Hole Oceanographic Institution: Fascinating facts about emperor penguins", "url": "https://www.whoi.edu/oceanus/feature/fascinating-facts-about-emperor-penguins/"},
        {"title": "Australian Antarctic Division: Emperor penguin breeding cycle", "url": "https://www.antarctica.gov.au/about-antarctica/animals/penguins/emperor-penguin/breeding-cycle/"},
        {"title": "National Geographic: Arctic and Antarctic wildlife myths explained", "url": "https://www.nationalgeographic.com/animals/article/arctic-antarctica-wildlife-myths-explained"},
        {"title": "Polar Bears International: 10 surprising facts about polar bears", "url": "https://polarbearsinternational.org/news-media/articles/surprising-facts-about-polar-bears"},
        {"title": "Polar Bears International: Why do polar bears have black skin?", "url": "https://polarbearsinternational.org/news-media/articles/why-polar-bears-have-black-skin"},
        {"title": "WWF: Why do polar bears have white fur? And nine other polar bear facts", "url": "https://www.worldwildlife.org/stories/why-do-polar-bears-have-white-fur-and-nine-other-polar-bear-facts"},
        {"title": "Britannica: What are some examples of polar bear adaptations?", "url": "https://britannica.com/question/What-are-some-examples-of-polar-bear-adaptations"},
        {"title": "National Wildlife Federation: Wood frog", "url": "https://nwf.org/Educational-Resources/Wildlife-Guide/Amphibians/Wood-Frog"},
        {"title": "National Park Service, Denali: Amphibians", "url": "https://www.nps.gov/dena/learn/nature/amphibians.htm"},
        {"title": "National Park Service, Gates of the Arctic: Wood frog, a biological miracle", "url": "https://www.nps.gov/gaar/learn/nature/wood-frog-page-2.htm"},
        {"title": "Lake Champlain Basin Program: Can some frogs survive being frozen?", "url": "https://www.lcbp.org/2024/01/q-is-it-true-that-some-frogs-can-survive-being-frozen/"},
        {"title": "US FDA: Refrigerator thermometers, cold facts about food safety (freezer at 0 F)", "url": "https://www.fda.gov/food/buy-store-serve-safe-food/refrigerator-thermometers-cold-facts-about-food-safety"},
    ],
}

TITLES = [l.strip() for l in open(os.path.join(HERE, "titles.txt")) if l.strip()]
HOOKS = [l.strip() for l in open(os.path.join(HERE, "hooks.txt")) if l.strip()]

plan = {
    "date": "2026-12-06",
    "format": "guess_the_animal",
    "topic": "Guess the winter animal from 3 clues: Arctic fox, snowy owl, emperor penguin, polar bear and wood frog, "
             "each with its real winter superpower",
    "topic_key": "guess-the-winter-animal",
    "research": research,
    "hooks": HOOKS,
    "hook": HOOK,
    "titles": TITLES,
    "title": "Guess the Animal! 5 Winter Animals From 3 Clues",
    "thumbnail_text": "WHO AM I?",
    "thumbnail": {"svg": "thumb.svg", "text_side": "left", "zoom": 1.0},
    "description": ("Guess the animal! Can you name 5 winter animals from just 3 clues each? A fun guess-the-animal quiz for kids "
                    "with Arctic animals and Antarctic animals, and a timer for every guess.\n"
                    "Meet the Arctic fox, the snowy owl, the emperor penguin, the polar bear and the wood frog, and learn each "
                    "one's real winter superpower, plus a would-you-rather question."),
    "tags": ["guess the animal", "winter animals for kids", "arctic animals for kids",
             "animal quiz for kids", "animal riddles for kids", "arctic fox for kids", "snowy owl for kids",
             "emperor penguin for kids", "polar bear facts for kids", "wood frog", "how animals survive winter",
             "animal adaptations for kids", "polar animals for kids"],
    "search_queries": ["guess the animal for kids", "winter animals for kids", "arctic animals for kids"],
    "palette": {"bg1": "#2A5BD7", "bg2": "#7B5CFF", "accent": "#FFD23F"},
    "scenes": scenes,
    "outro": {"heading": "See you tomorrow!", "subheading": "Stay curious!",
              "narration": "That's all for today. Stay curious, and see you tomorrow on Zoomy Facts!"},
    "short": {
        "title": "This frog freezes like an ice pop?! #shorts",
        "description": "Every winter, the wood frog freezes almost solid for up to eight months, then thaws out and hops away in spring. A true animal fact for kids.",
        "hook_text": "This frog turns into an ice pop?!",
        "scenes": [
            {"from": "s24", "fit": "tall", "motion": "zoom_in", "layers": "SHORT:s24",
             "narration": "Did you know this frog freezes almost solid for up to eight months? But how does it still hop away in spring?"},
            {"from": "s27", "fit": "tall", "layers": "SHORT:s27",
             "narration": "In fall, it hides under the leaves. Its body makes lots of sugar, and the sugar keeps ice out of the tiniest parts of its body. "
                          "Then it freezes, and it even stops breathing."},
            {"from": "s26", "fit": "tall", "layers": "SHORT:s26",
             "narration": "It's the wood frog, and no other frog lives as far north!"},
            {"from": "s28", "fit": "tall", "layers": "SHORT:s28",
             "narration": "In spring, it thaws from the inside out, heart first, and off it hops! And next winter, it freezes all over again."},
        ],
    },
}

LAY = json.load(open(os.path.join(HERE, "layers.json")))
for sc in scenes:
    if sc["type"] == "illustration" and sc["id"] in LAY:
        sc.update({k: v for k, v in LAY[sc["id"]].items() if v})
# Short scenes cropped "tall" (4:3) keep only the centred layers, so no side label is cut off on a phone
KEEP = {"s24": ("s24_sil.svg", "s24_q.svg"),
        "s27": ("s27_frog.svg", "s27_ice.svg", "s27_zzz.svg"),
        "s26": ("s26_frog.svg",),
        "s28": ("s28_frog.svg",)}
for sc in plan["short"]["scenes"]:
    if str(sc.get("layers", "")).startswith("SHORT:"):
        sid = sc["layers"].split(":")[1]
        sc["layers"] = [dict(L) for L in LAY[sid]["layers"] if L["svg"] in KEEP[sid]]
        sc["ambient"] = LAY[sid]["ambient"]
json.dump(plan, open(os.path.join(HERE, "plan.json"), "w"), indent=1, ensure_ascii=False)
words = sum(len(s["narration"].split()) + len(s.get("reveal", "").split()) for s in scenes)
print("scenes", len(scenes), "words", words)
