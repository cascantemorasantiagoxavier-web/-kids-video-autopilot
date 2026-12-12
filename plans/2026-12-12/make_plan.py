"""Write plans/2026-12-12/plan.json from script.py (narration) and layers.json (build_art.py).
Run from the repo root:  python3 plans/2026-12-12/build_art.py && python3 plans/2026-12-12/make_plan.py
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
    ill("s01", "zoom_out", chapter="What color were dinosaurs?", focus=[0.5, 0.5]),
    ill("s02", "pan_right", chapter="The color secret"),
    ill("s03", "zoom_in", focus=[0.5, 0.5]),
    ill("s04", "zoom_in", focus=[0.55, 0.45]),
    ill("s05", "still", chapter="The shape trick"),
    ill("s06", "pan_left"),
    quiz("q1", "Round packets: what color?", ["Black", "Rusty red-brown", "White"], 1, 5),
    card("c1", "Mystery Dino #1", "A super long tail", chapter="Mystery dino 1"),
    quiz("q2", "What did its long tail look like?", ["All green", "Rusty and white stripes", "Blue spots"], 1, 5),
    ill("s07", "pan_left"),
    ill("s08", "zoom_in", focus=[0.6, 0.35]),
    card("c2", "Mystery Dino #2", "Feathers on its legs", chapter="Mystery dino 2"),
    quiz("q3", "What did its wing feathers look like?", ["All brown", "White with black tips", "Rainbow colors"], 1, 5),
    ill("s09", "pan_right"),
    card("c3", "Mystery Dino #3", "As small as a pigeon", chapter="Mystery dino 3"),
    quiz("q4", "What color was this little dinosaur?", ["Shiny black", "Bright pink", "Orange and green"], 0, 5),
    ill("s10", "pan_right"),
    card("c4", "Mystery Dino #4", "A crest on its nose", chapter="Mystery dino 4"),
    quiz("q6", "Its packets were wide and flat. Which bird has packets like that?", ["An owl", "A hummingbird", "A penguin"], 1, 5),
    ill("s11", "zoom_in", focus=[0.5, 0.45]),
    quiz("q5", "Would you rather have...", ["Shiny black feathers", "A rainbow neck"], None, 5),
    card("c5", "Mystery Dino #5", "A super long neck", chapter="Mystery dino 5"),
    quiz("q7", "What might its skin have had?", ["Spots or speckles", "Zigzags", "Checkers"], 0, 5),
    ill("s12", "zoom_in", focus=[0.55, 0.5]),
    ill("s13", "zoom_in", chapter="Still a mystery", focus=[0.5, 0.45]),
    ill("s14", "zoom_out"),
    ill("s15", "zoom_out", chapter="Recap: 5 dinosaur colors"),
    ill("s16", "zoom_in", focus=[0.5, 0.45]),
]

research = {
    "summary": (
        "Why it was hard: 'one thing that fossils don't tell us a whole lot about is dinosaur color'; some scientists look to the "
        "colours of their reptile cousins (snakes, turtles, lizards) (WSU Ask Dr. Universe); 'Up to now, though, fossils have not provided "
        "a lot of clues about what color dinosaurs were' (NPR, 2015). Birds: 'all birds are dinosaurs' (AMNH, paleontologist Aki "
        "Watanabe). Melanosomes: found in fossil feathers; 'Different kinds of melanosomes create different colors in the feathers'; in "
        "2010 two teams reported melanosomes in Sinosauropteryx and Anchiornis (AMNH); 'a hundred melanosomes can fit across a human hair' "
        "(National Geographic, 2010); hair 'gets its color from a pigment called melanin, which also gives your skin its color' "
        "(KidsHealth). Shape trick: 'a sausage-shaped kind that produces ... eumelanin' which gives raven feathers their black colour, "
        "'a meatball-shaped variant that makes pheomelanin, which imparts a rusty red hue'; 'Gray and brown colors ... arise from "
        "combinations of eumelanin, pheomelanin and pigment absence'; feathers 'unpigmented by melanosomes and thus white'; carotenoids "
        "'produce bright reds and yellows' and 'have turned up in the fossil record on occasion' (Scientific American, Jakob Vinther); "
        "black melanosomes are sausage-shaped, red ones meatball-shaped (NPR). Checking against birds: scientists 'compared melanosome "
        "shape and density from a Microraptor fossil' to modern birds (AMNH). Sinosauropteryx: Nature, Jan 2010, led by Fucheng Zhang; "
        "dark tail areas 'absolutely packed with phaeomelanosomes', a tail striped with 'chestnut to rufous [reddish brown] tones' "
        "(National Geographic); 'a reddish coat and a tiger-striped tail', 'a bandit mask of pigmented feathers over its eyes' (Scientific "
        "American); 2017 Bristol study (Fiann Smithwick): 'a bandit mask-like stripe across its eyes', 'a dark back and light belly' "
        "(counter-shading), lived 130 million years ago (University of Bristol); countershading 'is a common form of camouflage in modern "
        "animals' (University of Bristol, 2016). Anchiornis: Science, Feb 2010 (Yale): 29 feather samples, 'a generally gray body, a "
        "reddish-brown, Mohawk-like crest and facial speckles', 'white feathers on its wings and legs, with bold black-spangled tips', "
        "limb patterns 'strongly resemble those sported by modern day Spangled Hamburg chickens', 'a four-winged troodontid' (Yale "
        "News); 'black-and-white striped wings and a rusty brown crest' (AMNH); long feathers on its arms and legs (Scientific American). "
        "Microraptor: 'a pigeon-sized, four-winged dinosaur', 'lived about 130 million years ago', 'hues of black and blue like a crow', "
        "'completely black with a glossy, weakly iridescent blue sheen' (AMNH, Science 2012); 'long, sausage-shaped melanosomes arranged "
        "to bend light', 'black, with the same shiny sheen as a crow's' (Scientific American). Caihong: the name 'means \"rainbow with the "
        "big crest\" in Mandarin', 'lived in China about 161 million years ago', 'a bony crest on its snout', 'a shaggy ruff of rainbow "
        "feathers', neck feathers with 'wide, flat, pigment-containing packages, or melanosomes' that 'most closely resembled those in "
        "the iridescent, rainbow feathers of hummingbirds' (UT Austin Jackson School, 2018); 'pancake-shaped melanosomes', best matches "
        "'hummingbirds', 'about the size of a duck' (Field Museum, Nature Communications 2018). Young Diplodocus: Royal Society Open "
        "Science, published Dec 2025 (Tess Gallagher, University of Bristol); melanosomes in fossil Diplodocus skin, 'the first ever to "
        "be found from a sauropod dinosaur', 'speckles of pigment across their hexagonal scales' (IFLScience, 11 Dec 2025); juvenile "
        "Diplodocus skin from Mother's Day Quarry, Montana; shapes 'appeared together in small clusters'; 'Spots, speckles, or patches "
        "may have covered parts of the body'; oblong ones 'suggest dark tones such as brown or black'; 'Exact colors remain unknown' "
        "(Earth.com, May 2026); 'reddish-brown and/or black', published 1 December 2025 (Fossil Guy). T. rex: 'Scientists are collecting "
        "clues about what colors Tyrannosaurus rex was, but they have a long way to go', 'Nobody really knows' (AMNH OLogy). The debate: "
        "some scientists (Mary Schweitzer, Maria McNamara) question whether melanosome shape alone shows colour; melanosomes do persist "
        "in fossils (The Scientist)."),
    "sources": [
        {"title": "AMNH: What color were extinct dinosaurs?", "url": "https://www.amnh.org/explore/videos/dinosaurs-and-fossils/what-color-were-extinct-dinosaurs"},
        {"title": "Scientific American: Fossil pigments reveal the true colors of dinosaurs (Jakob Vinther)", "url": "https://www.scientificamerican.com/article/the-true-colors-of-dinosaurs/"},
        {"title": "National Geographic: First dinosaur colors revealed - Sinosauropteryx (2010)", "url": "https://www.nationalgeographic.com/animals/article/100127-dinosaur-feathers-colors-nature"},
        {"title": "Yale News: Yale scientists first to reveal flamboyant colors of a dinosaur's feathers (Anchiornis, 2010)", "url": "https://news.yale.edu/2010/02/04/yale-scientists-first-reveal-flamboyant-colors-dinosaur-s-feathers"},
        {"title": "University of Bristol: Feathered dinosaur camouflage - Sinosauropteryx bandit mask (2017)", "url": "https://bristol.ac.uk/news/2017/october/feathered-dinosaur-camouflage.html"},
        {"title": "University of Bristol: Dinosaur colour patterns reveal habitat - Psittacosaurus countershading (2016)", "url": "https://bristol.ac.uk/news/2016/september/dinosaur-colour-patterns.html"},
        {"title": "AMNH: Four-winged dinosaur's feathers were black with iridescent sheen (Microraptor)", "url": "https://www.amnh.org/explore/news-blogs/research-posts/new-finding-dinosaur-s-feathers-were-black-with-iridescent-sheen"},
        {"title": "AMNH: Microraptor black iridescent feathers", "url": "https://www.amnh.org/explore/news-blogs/microraptor-black-iridescent-feathers"},
        {"title": "UT Austin Jackson School: Tiny dinosaur may have dazzled mates with rainbow ruff and a bony crest (Caihong, 2018)", "url": "https://www.jsg.utexas.edu/news/2018/01/tiny-dinosaur-may-have-dazzled-mates-with-rainbow-ruff-and-a-bony-crest/"},
        {"title": "Field Museum: Rainbow dinosaur had iridescent feathers like a hummingbird (2018)", "url": "https://www.fieldmuseum.org/about/press/rainbow-dinosaur-had-iridescent-feathers-hummingbird"},
        {"title": "IFLScience: What color was Diplodocus? First sauropod fossils with melanosomes (Dec 2025)", "url": "https://www.iflscience.com/what-color-was-diplodocus-first-ever-sauropod-fossils-with-melanosomes-bring-us-a-step-closer-to-finding-out-81869"},
        {"title": "Earth.com: Fossilized skin gives clues about Diplodocus color", "url": "https://www.earth.com/news/fossilized-skin-discovery-diplodocus-sauropods-clues-about-dinosaur-color/"},
        {"title": "Fossil Guy: New research reveals the first evidence of color in sauropods", "url": "https://www.fossilguy.com/news/diplodocus-colors/"},
        {"title": "AMNH OLogy: Dress up a T. rex", "url": "https://amnh.org/explore/ology/paleontology/dress-up-a-t-rex"},
        {"title": "WSU Ask Dr. Universe: What color was a T. rex?", "url": "https://askdruniverse.wsu.edu/2015/08/24/what-color-was-a-t-rex/"},
        {"title": "NPR: What color was the T. rex? Scientists may soon know (2015)", "url": "https://www.npr.org/2015/09/30/444660099/what-color-was-the-t-rex-scientists-may-soon-know"},
        {"title": "AMNH: Are dinosaurs still alive today?", "url": "https://www.amnh.org/explore/videos/dinosaurs-and-fossils/are-dinosaurs-alive-today"},
        {"title": "KidsHealth: Hair, skin and melanin", "url": "https://kidshealth.org/en/kids/word-melanin.html"},
        {"title": "The Scientist: Debate on dinosaur colors persists after 15 years", "url": "https://www.the-scientist.com/debate-on-dinosaur-colors-persists-after-15-years-73747"},
    ],
}

TITLES = [l.strip() for l in open(os.path.join(HERE, "titles.txt")) if l.strip()]
HOOKS = [l.strip() for l in open(os.path.join(HERE, "hooks.txt")) if l.strip()]

plan = {
    "date": "2026-12-12",
    "format": "quiz",
    "topic": "What color were dinosaurs? How scientists read colour from fossil feathers and skin (melanosome 'colour packets': "
             "sausage = black, meatball = rusty red-brown, none = white; checked against living birds), then five guess-the-colour "
             "quizzes: Sinosauropteryx (rusty with a white-striped tail, bandit mask, countershading), Anchiornis (grey, black-tipped "
             "white wings, rusty crest), Microraptor (shiny black with a blue sheen like a crow), Caihong (rainbow-shimmer neck like a "
             "hummingbird), a young Diplodocus (Dec 2025: spots or speckles); T. rex is still a mystery and scientists keep checking",
    "topic_key": "what-color-were-dinosaurs-quiz",
    "research": research,
    "hooks": HOOKS,
    "hook": HOOK,
    "titles": TITLES,
    "title": "What Color Were Dinosaurs? Guess All 5!",
    "thumbnail_text": "RAINBOW FEATHERS?",
    "thumbnail": {"svg": "thumb.svg", "text_side": "left", "zoom": 1.0},
    "description": ("What color were dinosaurs? A dinosaur quiz for kids: guess the colors of 5 dinosaurs from real fossil clues!\n"
                    "Dinosaur facts for kids about how scientists find dinosaur colors with tiny color packets in fossil feathers "
                    "and skin, plus a would-you-rather and the newest long-neck clue."),
    "tags": ["what color were dinosaurs", "dinosaur colors", "dinosaur facts for kids", "dinosaur quiz for kids", "dinosaurs for kids",
             "feathered dinosaurs for kids", "real dinosaur colors", "melanosomes for kids", "Sinosauropteryx", "Microraptor",
             "Anchiornis", "Caihong", "Diplodocus for kids", "fossils for kids", "science for kids"],
    "search_queries": ["what color were dinosaurs", "dinosaur facts for kids", "dinosaur quiz for kids"],
    "palette": {"bg1": "#e0782c", "bg2": "#3a1206", "accent": "#FFD23F"},
    "scenes": scenes,
    "outro": {"heading": "See you tomorrow!", "subheading": "Stay curious!",
              "narration": "That's all for today. Stay curious, and see you tomorrow on Zoomy Facts!"},
    "short": {
        "title": "This dinosaur's name means RAINBOW! #shorts",
        "description": "Caihong is a small dinosaur whose name means 'rainbow with the big crest'. Its neck feathers had wide, flat "
                       "color packets like a hummingbird's rainbow feathers, so scientists think its neck shimmered! "
                       "Dinosaur facts for kids.",
        "hook_text": "A RAINBOW dinosaur?!",
        "scenes": [
            {"from": "s11", "layers": "SHORT:s11",
             "narration": "This little dinosaur's name means rainbow with the big crest. And scientists think it really did shimmer!"},
            {"from": "s04", "layers": "SHORT:s04",
             "narration": "In fossil feathers, they found tiny color packets. A hundred of them could fit across one hair!"},
            {"svg": "thumb.svg", "motion": "zoom_in", "fit": "tall",
             "narration": "Caihong's neck packets were wide and flat, a lot like a hummingbird's rainbow feathers. "
                          "So its neck may have shimmered like a rainbow, just like its name!"},
        ],
    },
}

LAY = json.load(open(os.path.join(HERE, "layers.json")))
for sc in scenes:
    if sc["type"] == "illustration" and sc["id"] in LAY:
        sc.update({k: v for k, v in LAY[sc["id"]].items() if v})
# Short scenes keep only the layers that matter for their line
KEEP = {"s11": ("s11_cai.svg", "s11_neck.svg", "s11_crest.svg"),
        "s04": ("s04_view.svg", "s04_hair.svg")}
for sc in plan["short"]["scenes"]:
    if str(sc.get("layers", "")).startswith("SHORT:"):
        sid = sc["layers"].split(":")[1]
        sc["layers"] = [dict(L) for L in LAY[sid]["layers"] if L["svg"] in KEEP[sid]]
        sc["ambient"] = LAY[sid]["ambient"]
json.dump(plan, open(os.path.join(HERE, "plan.json"), "w"), indent=1, ensure_ascii=False)
words = sum(len(s["narration"].split()) + len(s.get("reveal", "").split()) for s in scenes)
print("scenes", len(scenes), "words", words)
