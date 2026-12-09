"""Write plans/2026-12-09/plan.json from script.py (narration) and layers.json (build_art.py).
Run from the repo root:  python3 plans/2026-12-09/build_art.py && python3 plans/2026-12-09/make_plan.py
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
    ill("s01", "zoom_in", chapter="A squirrel that glows pink", focus=[0.6, 0.4]),
    ill("s02", "pan_right"),
    ill("s03", "zoom_in", focus=[0.65, 0.45]),
    card("c1", "How Does It Glow?", "The special light", chapter="How the glow works"),
    ill("s04", "pan_right"),
    ill("s05", "zoom_in", focus=[0.6, 0.55]),
    quiz("q1", "The UV flashlight turns off. What happens to the pink glow?", ["It gets brighter", "It stays the same", "It goes away"], 2, 5),
    ill("s06", "zoom_out"),
    ill("s07", "pan_left", chapter="The museum hunt"),
    ill("s08", "zoom_out"),
    quiz("q2", "What color did the platypus glow?", ["Pink", "Blue-green", "Orange"], 1, 5),
    ill("s09", "pan_right"),
    card("c2", "Glow Tour!", "3 more glowing animals", chapter="Glow tour: puffin and frog"),
    ill("s10", "zoom_in", focus=[0.55, 0.45]),
    ill("s11", "pan_left"),
    ill("s12", "pan_right"),
    ill("s13", "zoom_in", focus=[0.5, 0.45], chapter="The newest glow: a porcupine"),
    ill("s14", "zoom_out"),
    quiz("q3", "What part of the porcupine glowed bright yellow?", ["Its nose", "Its tail", "Its hands and feet"], 2, 5),
    ill("s15", "pan_up"),
    ill("s16", "zoom_in", focus=[0.5, 0.5], chapter="Why do they glow?"),
    quiz("q4", "Would you rather...", ["Glow pink like a flying squirrel", "Have glowing yellow hands and feet"], None, 5),
    ill("s18", "zoom_in", chapter="Recap", focus=[0.5, 0.5]),
    ill("s19", "zoom_out"),
]

research = {
    "summary": (
        "Flying squirrel discovery: forestry professor Jon Martin, exploring a Wisconsin forest at night with a UV flashlight 'to scan the "
        "canopy for lichens, fungi, plants, and frogs that occasionally fluoresce', 'heard the chirp of a flying squirrel at a bird feeder, "
        "pointed the flashlight at it, and was amazed to see pink fluorescence', 'bubble-gum pink'; team checked skins at the Science Museum "
        "of Minnesota and the Field Museum in Chicago; Journal of Mammalogy, January 2019 (National Geographic). 'fur glows a fluorescent "
        "bright pink', Bayfield County, Wisconsin; 135 squirrel skins, flying and non-flying; 'The fluorescence was there in the Glaucomys "
        "from the 19th to 21st century'; all but one Glaucomys specimen glowed; eastern gray, fox and American red squirrels did not; flying "
        "squirrels are nocturnal while their non-flying relatives are more active during the day (Smithsonian Magazine). Flying squirrels "
        "'glide rather than fly' using 'a furry membrane called the patagium that connects at their wrists down to their ankles'; 'Their "
        "eyes are large, helping these nocturnal mammals navigate the dark' (National Geographic). UV light: 'Although UV waves are invisible "
        "to the human eye, some insects, such as bumblebees, can see them'; the Sun is a source of UV (NASA Science). Black light: the "
        "ultraviolet lamp is 'sometimes referred to as black light because it is not visible to the unaided eye'; UV 'may cause [certain "
        "materials] to fluoresce', emitting lower-energy radiation 'such as visible light' (Britannica). Fluorescence 'ceases as soon as the "
        "exciting source is removed' (Britannica). 'Bioluminescence is light produced by a chemical reaction within a living organism'; 'Adult "
        "fireflies ... are bioluminescent'; 'In fluorescence, a stimulating light is absorbed and re-emitted' (National Geographic Education). "
        "Platypus: Anich et al., Mammalia 2020; the team shone UV on a platypus specimen at the Field Museum out of curiosity; 'their fur glows "
        "a bluish-green hue under ultraviolet (UV) light'; 'It's still unclear why platypuses glow'; camouflage possible; 'It's also possible "
        "the trait has no real function' (National Geographic). 'the platypus closes its eyes, nose, and ears when it dives' (AMNH). Eastern "
        "Australia and Tasmania, rivers and lakes, a duck-like bill, lays one to three eggs (Britannica Kids). Puffin: Jamie Dunning (University "
        "of Nottingham); 'two yellow ridges, called the lamella and the cere, lit up' under UV (Smithsonian); live Atlantic puffins tested on "
        "Petit Manan Island, Maine, eyes protected with custom 'sunglasses', UV never shone into their eyes; 'we expect that they can detect "
        "it' (Nottingham, Bird Study 2019); eye shields made by Goldsmiths designers; bird retinas let them see ultraviolet light (Audubon); "
        "puffins can see UV (Smithsonian). Frog: polka-dot tree frog, about 3 cm long, 'drab green, with reddish, white, or yellow spots', "
        "'glows a bright fluorescent green', announced March 2017 by Argentine and Brazilian scientists, 'the first known amphibian to do so' "
        "(Britannica); mostly green body with small red polka dots, blue-green glow, Natural Sciences Museum in Buenos Aires, 'first naturally "
        "fluorescent amphibian ever discovered' (Smithsonian); later work found photoluminescent skin in '92 percent of 187 frog species' "
        "(National Geographic, 2025). Porcupine: Mexican hairy dwarf porcupine, 'solitary, nocturnal, and arboreal', rescued animals managed "
        "in Chetumal; head most photoluminescent, greenish-blue; quills green where they look yellow in daylight, brown tips blue; "
        "Neotropical Biology and Conservation, 16 Nov 2026 (EurekAlert/Pensoft, 25 Nov 2026). 'quiet, shy, solitary'; Jonathan Perez-Flores's "
        "idea was to use a UV torch on animals in his care; 'Every single animal glowed'; palms and soles 'a very bright yellow "
        "photoluminescence', believed not seen in another mammal; 20 sightings on night walks, 'glowing brightly in the trees' (IFLScience, "
        "27 Nov 2026). Palms and soles yellow 'not been reported in any other mammal'; UV flashlight scanned the canopy, 20 detections in 12 "
        "night walks; 'The ecological and communicative significance of this trait is unknown' (Sci.News, 30 Nov 2026). Why: night-time "
        "communication or camouflage suggested for squirrels (National Geographic 2019); may help porcupines perceive one another at night "
        "(EurekAlert); the utility 'is very much still up in the air' (National Geographic 2025)."),
    "sources": [
        {"title": "National Geographic: Flying squirrels secretly glow pink (2019)", "url": "https://www.nationalgeographic.com/animals/article/flying-squirrels-fluorescent-secretly-glow-pink"},
        {"title": "Smithsonian Magazine: Flying squirrels glow fluorescent pink under ultraviolet light (2019)", "url": "https://www.smithsonianmag.com/smart-news/flying-squirrels-glow-fluorescent-pink-under-ultraviolet-light-180971397/"},
        {"title": "National Geographic: Flying squirrels", "url": "https://www.nationalgeographic.com/animals/mammals/facts/flying-squirrels"},
        {"title": "NASA Science: Ultraviolet waves", "url": "https://science.nasa.gov/ems/10_ultravioletwaves"},
        {"title": "Britannica: Ultraviolet lamp (black light)", "url": "https://www.britannica.com/technology/ultraviolet-lamp"},
        {"title": "Britannica: Fluorescence", "url": "https://www.britannica.com/science/fluorescence"},
        {"title": "National Geographic Education: Bioluminescence", "url": "https://education.nationalgeographic.org/resource/bioluminescence/"},
        {"title": "National Geographic: We knew platypuses were incredible. Now we know they glow, too (2020)", "url": "https://www.nationalgeographic.com/animals/article/glowing-platypus"},
        {"title": "American Museum of Natural History: To hunt, the platypus uses its electric sixth sense", "url": "https://www.amnh.org/explore/news-blogs/platypus-electroreception-hunting"},
        {"title": "Britannica Kids: Platypus", "url": "https://kids.britannica.com/kids/article/platypus/353640"},
        {"title": "University of Nottingham: Puffin bills 'glow' under UV light (2019)", "url": "https://www.nottingham.ac.uk/news/pressreleases/2019/jan/puffin-bills-%27glow%27-under-uv-light-study-discovers.aspx"},
        {"title": "Smithsonian Magazine: Puffin beaks are fluorescent", "url": "https://www.smithsonianmag.com/smart-news/puffin-beaks-are-fluorescent-and-theyre-not-only-ones-180968724/"},
        {"title": "Audubon: Puffins and their glowing beaks", "url": "https://www.audubon.org/news/puffins-amp-their-sex-appeal-glowing-beaks"},
        {"title": "Britannica: Freaky fluorescent frog found (2017)", "url": "https://www.britannica.com/story/freaky-fluorescent-frog-found"},
        {"title": "Smithsonian Magazine: Researchers find the first fluorescent frog", "url": "https://www.smithsonianmag.com/smart-news/researchers-find-first-fluorescent-frog-species-180962538/"},
        {"title": "National Geographic: Why do so many animals 'glow' in UV light? (2025)", "url": "https://www.nationalgeographic.com/animals/article/why-animals-glow-uv-ultraviolet-light"},
        {"title": "EurekAlert (Pensoft): Mexican hairy dwarf porcupines glow under UV light (Nov 2026)", "url": "https://www.eurekalert.org/news-releases/1153161"},
        {"title": "IFLScience: Mexican hairy dwarf porcupines glow under UV light (Nov 2026)", "url": "https://www.iflscience.com/mexican-hairy-dwarf-porcupines-glow-under-uv-light-with-adorable-results-85299"},
        {"title": "Sci.News: Porcupines glow under ultraviolet light, scientists say (Nov 2026)", "url": "https://www.sci.news/biology/porcupine-photoluminescence-15225.html"},
    ],
}

TITLES = [l.strip() for l in open(os.path.join(HERE, "titles.txt")) if l.strip()]
HOOKS = [l.strip() for l in open(os.path.join(HERE, "hooks.txt")) if l.strip()]

plan = {
    "date": "2026-12-09",
    "format": "story",
    "topic": "Animals that glow under UV light, told as a true glow-detective story: the flying squirrel that glowed pink at a "
             "Wisconsin bird feeder, how a UV flashlight and fluorescence work (and how a firefly is different), the museum hunt and the "
             "blue-green platypus, a puffin's glowing bill ridges (and tiny sunglasses), the first glowing frog, and the brand-new "
             "(Nov 2026) Mexican hairy dwarf porcupine with yellow-glowing hands and feet; why they glow is still a mystery",
    "topic_key": "animals-that-glow-under-uv-light",
    "research": research,
    "hooks": HOOKS,
    "hook": HOOK,
    "titles": TITLES,
    "title": "This Squirrel Glows PINK! 5 Animals That Glow Under UV Light",
    "thumbnail_text": "HIDDEN COLORS",
    "thumbnail": {"svg": "thumb.svg", "text_side": "left", "zoom": 1.0},
    "description": ("Animals that glow under UV light, for kids! A flying squirrel glows pink, a platypus glows too, and three "
                    "more animals have a hidden glow.\n"
                    "Glowing animals for kids, told as a true science story: how a black light works (fluorescence), the museum hunt, "
                    "a puffin in tiny sunglasses, the first glowing frog, and brand-new glowing porcupine news from November 2026. Plus "
                    "quizzes and a would-you-rather."),
    "tags": ["animals that glow under uv light", "glowing animals for kids", "flying squirrel glows pink", "glowing platypus",
             "biofluorescence for kids", "black light animals", "uv light for kids", "puffin beak glows",
             "polka-dot tree frog", "glowing porcupine", "Mexican hairy dwarf porcupine", "animal facts for kids", "science for kids"],
    "search_queries": ["animals that glow under uv light", "glowing animals for kids", "flying squirrel glows pink"],
    "palette": {"bg1": "#7a2ac8", "bg2": "#12062e", "accent": "#FFD23F"},
    "scenes": scenes,
    "outro": {"heading": "See you tomorrow!", "subheading": "Stay curious!",
              "narration": "That's all for today. Stay curious, and see you tomorrow on Zoomy Facts!"},
    "short": {
        "title": "This squirrel glows pink under UV light! #shorts",
        "description": "A scientist pointed a UV flashlight at a flying squirrel and it glowed bubble-gum pink! Then a platypus glowed "
                       "blue-green, and in November 2026 scientists reported porcupines with glowing yellow hands and feet. True science for kids.",
        "hook_text": "This squirrel glows PINK!",
        "scenes": [
            {"from": "s03", "motion": "zoom_in", "layers": "SHORT:s03",
             "narration": "A scientist pointed a special flashlight at a flying squirrel, and it glowed bubble-gum pink! How?"},
            {"from": "s05", "layers": "SHORT:s05",
             "narration": "It was a UV flashlight. The squirrel's fur soaks up invisible UV light, and gives it back as pink light you can see!"},
            {"from": "s09", "layers": "SHORT:s09",
             "narration": "Scientists tried a platypus next. It glowed blue-green!"},
            {"from": "s15", "layers": "SHORT:s15",
             "narration": "And in November 2026, scientists shared news of porcupines that glow green and blue, with bright yellow hands and feet!"},
            {"from": "s19", "layers": "SHORT:s19",
             "narration": "So which animal will glow next, when a scientist points a special flashlight?"},
        ],
    },
}

LAY = json.load(open(os.path.join(HERE, "layers.json")))
for sc in scenes:
    if sc["type"] == "illustration" and sc["id"] in LAY:
        sc.update({k: v for k, v in LAY[sc["id"]].items() if v})
# Short scenes keep only the layers that matter for their line
KEEP = {"s03": ("s03_sq.svg", "s03_on.svg", "s03_glow.svg", "s03_pink.svg"),
        "s05": ("s05_torch.svg", "s05_sq.svg", "s05_in.svg", "s05_out.svg"),
        "s09": ("s09_pl.svg", "s09_glows.svg"),
        "s15": ("s15_beam.svg", "s15_p1.svg", "s15_p2.svg", "s15_p3.svg", "s15_feet.svg"),
        "s19": ("s19_a.svg", "s19_b.svg", "s19_c.svg", "s19_d.svg", "s19_e.svg")}
for sc in plan["short"]["scenes"]:
    if str(sc.get("layers", "")).startswith("SHORT:"):
        sid = sc["layers"].split(":")[1]
        sc["layers"] = [dict(L) for L in LAY[sid]["layers"] if L["svg"] in KEEP[sid]]
        sc["ambient"] = LAY[sid]["ambient"]
json.dump(plan, open(os.path.join(HERE, "plan.json"), "w"), indent=1, ensure_ascii=False)
words = sum(len(s["narration"].split()) + len(s.get("reveal", "").split()) for s in scenes)
print("scenes", len(scenes), "words", words)
