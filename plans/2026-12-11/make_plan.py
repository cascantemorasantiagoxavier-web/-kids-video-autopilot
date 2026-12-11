"""Write plans/2026-12-11/plan.json from script.py (narration) and layers.json (build_art.py).
Run from the repo root:  python3 plans/2026-12-11/build_art.py && python3 plans/2026-12-11/make_plan.py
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


WYR = "Would you rather have..."
scenes = [
    ill("s01", "zoom_out", chapter="Would you rather? 5 rounds", focus=[0.5, 0.5]),
    card("c1", "Round 1", "Super Eyes", chapter="Round 1: Super eyes"),
    quiz("q1", WYR, ["Eagle eyes", "Chameleon eyes"], None, 5),
    ill("s02", "pan_right"),
    ill("s03", "zoom_in", focus=[0.5, 0.5]),
    card("c2", "Round 2", "Super Ears", chapter="Round 2: Super ears"),
    quiz("q2", "True or false: bats are blind.", ["True", "False"], 1, 5),
    quiz("q3", WYR, ["Bat ears", "Elephant feet"], None, 5),
    ill("s04", "pan_left"),
    ill("s05", "pan_right"),
    ill("s06", "zoom_in", focus=[0.5, 0.55]),
    card("c3", "Round 3", "Super Noses", chapter="Round 3: Super noses"),
    quiz("q4", WYR, ["A dog's nose", "A snake's tongue"], None, 5),
    ill("s07", "zoom_out"),
    ill("s08", "pan_right"),
    card("c4", "Round 4", "Super Taste", chapter="Round 4: Super taste"),
    quiz("q5", "Would you rather taste with...", ["Butterfly feet", "A catfish body"], None, 5),
    ill("s09", "zoom_in", focus=[0.5, 0.5]),
    quiz("q6", "Why does a mother butterfly drum on leaves?", ["To clean her feet", "To find a plant for her eggs", "To make music"], 1, 5),
    ill("s10", "pan_left"),
    card("c5", "Round 5", "Super Touch", chapter="Round 5: Super touch"),
    quiz("q7", "How many little fingers are on its nose?", ["5", "10", "22"], 2, 5),
    quiz("q8", WYR, ["A star nose", "A platypus bill"], None, 5),
    ill("s11", "zoom_out"),
    ill("s12", "zoom_in", focus=[0.5, 0.55]),
    ill("s13", "pan_right"),
    ill("s14", "zoom_out", chapter="Recap: 10 super senses"),
    ill("s15", "zoom_in", focus=[0.5, 0.5]),
]

research = {
    "summary": (
        "Eagle: birds of prey see 'four to five times farther' than the average person, 20/5 or 20/4 vision (Live Science); 'what "
        "looks sharp and clear to us at 5 feet is just as clear to an eagle from 20 feet away' (All About Vision); a golden eagle "
        "'spots the minute movement of its favorite prey, a rabbit, over a mile away' (Audubon). Chameleon: eyes 'can be moved "
        "independently of each other'; it 'can rotate and focus its eyes separately to look at two different objects at the same "
        "time'; 'a full 360-degree view around its body'; when it sees prey 'both eyes can focus in the same direction'; a sticky-"
        "tipped tongue (San Diego Zoo); eyes 'can move independently, see in two directions at once and swivel nearly 180 degrees', "
        "'a long, sticky tongue' (Perth Zoo). Bats: 'sound waves at frequencies above human hearing, called ultrasound' that 'bounce "
        "off objects' and return to the bats' ears; they 'navigate and find insect prey using echolocation' (NPS); bats can see about "
        "as well as people (not blind); echolocation is precise enough to detect an object as thin as a human hair; about 70% of bat "
        "species echolocate (Maryland DNR). Elephants: they communicate 'by listening with their feet to vibrations in the ground'; "
        "distant elephants 'can get the news by feeling the ground ripple through their feet or trunk'; in a playback study 'the "
        "elephants at the watering hole responded only to the familiar calls', i.e. they recognize whether an underground message "
        "comes from a familiar or unfamiliar source (Stanford Medicine, 2007); low-frequency sounds 'too deep to be heard by most "
        "humans' (National Wildlife Federation); pressure-sensing Pacinian corpuscles clustered around the edge of the foot; listening "
        "poses include standing still and lifting a foot (KQED). Dogs: 'up to 300 million olfactory receptors in their noses, "
        "compared to about six million in us' (300/6 = 50); smell '10,000 to 100,000 times as acute'; 'could detect a teaspoon of "
        "sugar in a million gallons of water, or two Olympic-sized pools worth'; dogs can wiggle their nostrils independently, which "
        "helps them tell which nostril an odor arrived in (PBS NOVA); 'up to 300 million olfactory receptors... versus only about 6 "
        "million for us'; 'Dogs can smell separately with each nostril' (PetMD, quoting a Virginia-Maryland College of Veterinary "
        "Medicine veterinarian). Snakes: the flicking tongue picks up odor particles and brings them to the vomeronasal (Jacobson's) "
        "organs just above the palate, 'not to taste them, but to smell them'; each tip of the forked tongue delivers to its own "
        "side, so the snake can tell which side has the stronger scent (Britannica). Butterflies: 'Butterflies taste with their feet; "
        "this lets them quickly identify if a plant is suitable for baby caterpillars' (Britannica); a female 'drums on different "
        "plants, tasting for the perfect place to lay eggs' (WSU Ask Dr. Universe, entomologist Rich Zack). Catfish: 'the entire body "
        "of a channel catfish is covered in taste receptors', most near the mouth and on the barbels (whiskers), 'aptly nicknamed "
        "swimming tongues' (North Dakota Game and Fish); catfish 'typically have more than 100,000 taste buds. Some large catfish can "
        "have as many as 175,000', most concentrated on the whiskers (Live Science); taste buds over the whole body including the "
        "tail, and their taste lets them tell which direction food is coming from (The Naked Scientists); 'People are born with about "
        "10,000 taste buds' (KidsHealth). Star-nosed mole: '22 finger-like tentacles' with about 25,000 papillae, touching 'up to 10 "
        "times per second', '120 milliseconds for its quickest find-and-gulp' (about one-eighth of a second), sniffs underwater by "
        "exhaling and inhaling bubbles (AMNH); 22 rays, 11 on each side of the nostrils, about 25,000 Eimer's organs, fastest 120 ms, "
        "lives in wetlands with moist soil in eastern North America, blows a bubble and sucks it back to smell underwater (Natural "
        "History Museum, London). Platypus: 'closes its eyes, ears and nostrils when foraging underwater'; the bill has 'receptors "
        "sensitive to pressure, and with electro-receptors' (Australian Museum); 'About 40,000 specialized electroreceptor skin "
        "cells'; electroreceptors 'track the electrical signals produced by the muscular contractions of the small prey'; 'closes its "
        "eyes, nose, and ears when it dives'; called an 'electric sixth sense' (AMNH); 'almost 40,000 special cells in their bills "
        "called electroreceptors' (McGill Office for Science and Society)."),
    "sources": [
        {"title": "Live Science: What if humans had eagle vision?", "url": "https://www.livescience.com/18658-humans-eagle-vision.html"},
        {"title": "All About Vision: What is eagle eye vision?", "url": "https://www.allaboutvision.com/eye-care/pets-animals/eagle-vision"},
        {"title": "Audubon: How golden eagles spot prey from incredible distances", "url": "https://audubon.org/news/how-golden-eagles-spot-prey-incredible-distances"},
        {"title": "San Diego Zoo: Veiled chameleon", "url": "https://animals.sandiegozoo.org/node/211"},
        {"title": "Perth Zoo: Veiled chameleon", "url": "https://perthzoo.wa.gov.au/animal/veiled-chameleon"},
        {"title": "National Park Service: Bat echolocation", "url": "https://www.nps.gov/subjects/bats/echolocation.htm"},
        {"title": "Maryland DNR: Bat echolocation", "url": "https://dnr.maryland.gov/wildlife/pages/plants_wildlife/bats/batelocu.aspx"},
        {"title": "Stanford Medicine: African elephants communicate by ground vibration (2007)", "url": "https://med.stanford.edu/news/all-news/2007/05/caller-id-in-the-wild-african-elephants-communicate-by-ground-vibration-stanford-researcher-finds"},
        {"title": "KQED Science: How elephants listen with their feet", "url": "https://kqed.org/science/1926248/how-elephants-listen-with-their-feet"},
        {"title": "National Wildlife Federation: Secret sounds of elephants", "url": "https://www.nwf.org/en/Magazines/National-Wildlife/2005/Secret-Sounds-of-Elephants"},
        {"title": "PBS NOVA: Dogs' dazzling sense of smell", "url": "https://www.pbs.org/wgbh/nova/article/dogs-sense-of-smell"},
        {"title": "PetMD: Dog nose facts (vet-reviewed)", "url": "https://petmd.com/dog/behavior/5-dog-nose-facts-you-probably-didnt-know"},
        {"title": "Britannica: Smelling in stereo - the real reason snakes have flicking, forked tongues", "url": "https://www.britannica.com/story/smelling-in-stereo--the-real-reason-snakes-have-flicking-forkedtongues"},
        {"title": "Britannica: What unusual body part can butterflies taste with?", "url": "https://www.britannica.com/one-good-fact/what-unusual-body-part-can-butterflies-taste-with"},
        {"title": "WSU Ask Dr. Universe: How do butterflies taste with their feet?", "url": "https://askdruniverse.wsu.edu/2026/07/16/butterflies-taste-feet/"},
        {"title": "North Dakota Game and Fish: Catfish taste receptors", "url": "https://gf.nd.gov/wildlife-notes/catfish-taste-receptors"},
        {"title": "Live Science: What animal has the best sense of taste?", "url": "https://www.livescience.com/32970-what-animal-has-the-best-sense-of-taste.html"},
        {"title": "The Naked Scientists: Catfish, super-taster of the underwater world", "url": "https://thenakedscientists.com/articles/interviews/catfish-super-taster-underwater-world"},
        {"title": "KidsHealth: What are taste buds?", "url": "https://kidshealth.org/CookChildrens/en/kids/taste-buds.html"},
        {"title": "American Museum of Natural History: The star-nosed mole", "url": "https://www.amnh.org/explore/news-blogs/news-posts/star-nosed-mole"},
        {"title": "Natural History Museum (London): Star-nosed moles have a hand on their face", "url": "https://www.nhm.ac.uk/discover/star-nosed-moles-have-a-hand-on-their-face.html"},
        {"title": "Australian Museum: Platypus", "url": "https://australian.museum/learn/animals/mammals/platypus/"},
        {"title": "American Museum of Natural History: To hunt, the platypus uses its electric sixth sense", "url": "https://www.amnh.org/explore/news-blogs/platypus-electroreception-hunting"},
        {"title": "McGill Office for Science and Society: The platypus", "url": "https://www.mcgill.ca/oss/node/6938"},
    ],
}

TITLES = [l.strip() for l in open(os.path.join(HERE, "titles.txt")) if l.strip()]
HOOKS = [l.strip() for l in open(os.path.join(HERE, "hooks.txt")) if l.strip()]

plan = {
    "date": "2026-12-11",
    "format": "would_you_rather",
    "topic": "Would you rather: five rounds of real animal super senses, one per human sense - eyes (eagle sees 4-5 times farther, "
             "a rabbit over a mile away; chameleon eyes move separately), ears (bats are not blind but hunt by echo; elephants feel "
             "rumbles through the ground with their feet), noses (a dog's up to 300 million smell sensors; a snake smells with its "
             "forked tongue), taste (butterflies taste with their feet and drum on leaves to find the plant for their eggs; catfish "
             "have 100,000+ taste buds all over), touch (the star-nosed mole's 22-ray star; the platypus's electric bill)",
    "topic_key": "animal-super-senses-would-you-rather",
    "research": research,
    "hooks": HOOKS,
    "hook": HOOK,
    "titles": TITLES,
    "title": "Would You Rather? 10 Animal Super Senses for Kids",
    "thumbnail_text": "HEAR WITH FEET?",
    "thumbnail": {"svg": "thumb.svg", "text_side": "left", "zoom": 1.0},
    "description": ("Would you rather for kids: pick between 10 real animal super senses! Would you rather hear with your feet like an "
                    "elephant, or taste with your whole body like a catfish?\n"
                    "Five rounds for the 5 senses for kids (seeing, hearing, smelling, tasting and touching): eagle and chameleon eyes, "
                    "bat ears and elephant feet, a dog's nose and a snake's tongue, butterfly feet and a catfish body, a star-nosed "
                    "mole and a platypus. Plus quizzes along the way."),
    "tags": ["would you rather for kids", "animal senses for kids", "5 senses for kids", "five senses for kids", "animal super senses",
             "would you rather animals", "elephants hear with their feet", "butterflies taste with their feet", "catfish taste buds",
             "star-nosed mole for kids", "dog sense of smell for kids", "chameleon eyes for kids", "bat echolocation for kids",
             "platypus electric sense", "animal facts for kids"],
    "search_queries": ["would you rather for kids", "animal senses for kids", "5 senses for kids"],
    "palette": {"bg1": "#2f8ad0", "bg2": "#0e2a5a", "accent": "#FFD23F"},
    "scenes": scenes,
    "outro": {"heading": "See you tomorrow!", "subheading": "Stay curious!",
              "narration": "That's all for today. Stay curious, and see you tomorrow on Zoomy Facts!"},
    "short": {
        "title": "Elephants can listen with their FEET! #shorts",
        "description": "Did you know elephants can listen with their feet? Elephants talk with deep, rumbly sounds, and the rumbles "
                       "travel through the ground. Special touch spots around the edge of each foot feel the shakes! True animal facts for kids.",
        "hook_text": "Hearing with feet?!",
        "scenes": [
            {"from": "s05", "layers": "SHORT:s05",
             "narration": "Did you know elephants can listen with their feet? They talk with deep, rumbly sounds. "
                          "Some are so low that most people can't hear them. But the rumbles also travel through the ground."},
            {"from": "s06", "layers": "SHORT:s06", "fit": "tall",
             "narration": "Special touch spots around the edge of each foot pick up the shakes!"},
            {"svg": "thumb.svg", "motion": "zoom_in", "fit": "tall",
             "narration": "To listen, an elephant may stand very still, and even lift one foot. "
                          "So next time you see an elephant standing very still, maybe it's listening with its feet!"},
        ],
    },
}

LAY = json.load(open(os.path.join(HERE, "layers.json")))
for sc in scenes:
    if sc["type"] == "illustration" and sc["id"] in LAY:
        sc.update({k: v for k, v in LAY[sc["id"]].items() if v})
# Short scenes keep only the layers that matter for their line
KEEP = {"s05": ("s05_ea.svg", "s05_rumble.svg", "s05_low.svg", "s05_eb.svg", "s05_ground.svg"),
        "s06": ("s06_spots.svg", "s06_ele.svg")}
for sc in plan["short"]["scenes"]:
    if str(sc.get("layers", "")).startswith("SHORT:"):
        sid = sc["layers"].split(":")[1]
        sc["layers"] = [dict(L) for L in LAY[sid]["layers"] if L["svg"] in KEEP[sid]]
        sc["ambient"] = LAY[sid]["ambient"]
json.dump(plan, open(os.path.join(HERE, "plan.json"), "w"), indent=1, ensure_ascii=False)
words = sum(len(s["narration"].split()) + len(s.get("reveal", "").split()) for s in scenes)
print("scenes", len(scenes), "words", words)
