import json, os
HOOK = "You could never hide in plain sight in 1 second, but an octopus does it all day. How?"
def ill(i, motion, narr, **kw):
    d = {"id": i, "type": "illustration", "svg": i + ".svg", "motion": motion, "narration": narr}; d.update(kw); return d
def card(i, h, sub, narr, **kw):
    d = {"id": i, "type": "card", "heading": h, "subheading": sub, "narration": narr}; d.update(kw); return d
scenes = [
 ill("s01", "zoom_in", HOOK + " Hiding is only one of this animal's tricks. It also has three hearts, blue blood, and arms that can think for themselves. Today you are going to learn five octopus facts that sound completely fake, but every single one is true. Ready? Let's dive in!", chapter="Meet the octopus", focus=[0.5, 0.4]),
 ill("s02", "still", "Octopuses live in oceans all around the world, and there are about three hundred different kinds. This one has eight long, bendy arms covered in little suckers. Here's a fun word fact. Scientists call them arms, not tentacles, because tentacles are the special long ones squid have. The octopus is a soft, squishy animal with no bones at all. Wait until you see what that body can do."),
 card("c1", "Weird Fact #1", "Three hearts", "Weird fact number one: three hearts!", chapter="Fact 1: Three hearts"),
 ill("s04", "zoom_in", "You have one heart. An octopus has three! Two of them are called gill hearts. Their only job is to push blood past the gills, which is how the octopus picks up oxygen from the water. The third heart is the big one in the middle. It sends the fresh blood around the whole body. Scientists think that this big heart takes a break when the octopus swims. That may be why octopuses like to crawl along the sea floor instead of swimming far.", focus=[0.5, 0.4]),
 card("c2", "Weird Fact #2", "Blue blood", "Weird fact number two: blue blood!", chapter="Fact 2: Blue blood"),
 ill("s06", "still", "Your blood is red because it carries oxygen with a metal called iron. Think of it like the rust on an old bike, which is also red. An octopus carries oxygen with a different metal. It's called copper, and copper turns the blood blue! Scientists say this kind of blood works really well in cold, deep water where there is not much oxygen. So an octopus is blue-blooded, for real."),
 {"id": "q1", "type": "quiz", "question": "How many hearts does an octopus have?", "options": ["One", "Two", "Three", "Four"], "answer": 2, "countdown": 6, "chapter": "Quick quiz", "narration": "Quick quiz time! How many hearts does an octopus have? One, two, three, or four? You have six seconds to think!", "reveal": "Three! Two gill hearts and one body heart. If you got it right, give yourself a big cheer!"},
 card("c3", "Weird Fact #3", "Arms that think", "Weird fact number three: arms that think!", chapter="Fact 3: Brainy arms"),
 ill("s09", "zoom_in", "An octopus has a brain in its head, shaped like a doughnut. But here's the twist. About two thirds of its brain cells are not in its head at all. They are spread out through its arms! Because of that, each arm can feel, move, and make little decisions on its own. Some people joke that an octopus has nine brains, one big one and one for each arm. Scientists say it's not exactly true, but you can see why people say it.", focus=[0.5, 0.45]),
 ill("s10", "pan_right", "And that's not all. The arms can taste! When an octopus reaches into a crack and touches a crab, its arm can tell right away whether the crab is a good snack. Imagine tasting your lunch with your fingers. That would be so strange, but for an octopus, it's just a normal day."),
 card("c4", "Weird Fact #4", "Master of disguise", "Weird fact number four: master of disguise!", chapter="Fact 4: Disguise"),
 ill("s12", "zoom_in", "Now we can answer the question from the start. How does an octopus hide in plain sight? Look at this picture. Can you spot it? An octopus can change its color almost instantly to match the rocks, the sand, or the coral around it. Some octopuses can even change the bumps on their skin so that they feel like a rock too!", focus=[0.53, 0.5]),
 ill("s13", "zoom_out", "The secret is in the skin. It's full of tiny bags of color called chromatophores. Scientists compare them to little water balloons filled with paint. When the octopus stretches a balloon, the color shows. When it squeezes the balloon, the color hides. Thousands of them can change at the same time, and that's what makes the octopus vanish like magic."),
 card("c5", "Weird Fact #5", "The great squeeze", "Weird fact number five: the great squeeze!", chapter="Fact 5: The great squeeze"),
 ill("s16", "pan_right", "An octopus has no bones, so it can squeeze into places that look way too small. Its only really hard part is its beak, and a small stiff case that protects its brain. Everything else is soft and bendy. Even a big octopus can slip through a hole about the size of a quarter. It sends a couple of arms through first, then pulls the rest of its body through. Squish, squish, gone!"),
 ill("s17", "zoom_in", "And if a hungry fish does find an octopus, there's one more trick. It squirts a cloud of dark ink to confuse the fish, then shoots away like a rocket, pushing out a jet of water. By the time the ink floats away, the octopus is long gone. Whoosh!", focus=[0.35, 0.45]),
 {"id": "q2", "type": "quiz", "question": "What is the hardest part of an octopus's body?", "options": ["Its beak", "Its arms", "Its eyes"], "answer": 0, "countdown": 6, "chapter": "Your turn", "narration": "Another quiz! What is the hardest part of an octopus's body? Its beak, its arms, or its eyes? Think fast!", "reveal": "Its beak! That's why an octopus can squeeze through any hole that the beak fits through."},
 {"id": "q3", "type": "quiz", "question": "Would you rather have...", "options": ["Three hearts", "Arms that can taste"], "answer": None, "countdown": 5, "narration": "Last one, and there is no wrong answer. Would you rather have three hearts, or arms that can taste?", "reveal": "Ooh, tough choice! I think I would pick the arms that can taste, so I could pick the yummiest snack with my fingers."},
 ill("s19", "zoom_out", "Let's remember our five octopus facts. One, three hearts. Two, blue blood. Three, brainy arms that can even taste. Four, hiding skills with color-changing skin. And five, a bendy body with no bones that squeezes through tiny holes. The octopus really is one of the strangest, smartest animals in the whole ocean!", chapter="Recap"),
]
research = {"summary": "An octopus has three hearts: two branchial (gill) hearts and one systemic heart (National Geographic Education; Britannica Kids; Shedd Aquarium). Blood is blue because oxygen is carried by copper-based hemocyanin, not iron-based hemoglobin; copper works well at low temperature and low oxygen (Shedd Aquarium; Live Science; National Aquarium). About 500 million neurons, roughly two thirds in the arms; arms can act semi-independently and taste (Smithsonian; Live Science; National Geographic Education). The systemic heart is thought to stop when swimming, one reason octopuses prefer to crawl (Smithsonian via secondary summaries; kept as 'scientists think'). Skin chromatophores change color almost instantly (Scholastic; Impact News; EarthDate). Beak is the hardest body part; a hole the size of a quarter can fit even large octopuses (Scholastic; National Geographic; Smithsonian). Ink cloud plus jet escape (National Aquarium; Impact News). The nine brains idea is quoted by Britannica Kids; we present it as a joke and explain the real arrangement.",
 "sources": [
  {"title": "National Geographic Education: Animals 101, Octopuses", "url": "https://education.nationalgeographic.org/resource/animals-101-octopuses/"},
  {"title": "Britannica Kids: Octopus", "url": "https://kids.britannica.com/students/article/octopus/276161"},
  {"title": "Smithsonian Magazine: Ten wild facts about octopuses", "url": "https://www.smithsonianmag.com/science-nature/ten-wild-facts-about-octopuses-they-have-three-hearts-big-brains-and-blue-blood-7625828/"},
  {"title": "Shedd Aquarium: Eight strange and wonderful facts about octopuses", "url": "https://www.sheddaquarium.org/stories/eight-strange-and-wonderful-facts-about-octopuses"},
  {"title": "National Aquarium: An ode to the octopus", "url": "https://aqua.org/stories/2020-10-08-an-ode-to-the-octopus"},
  {"title": "Live Science: Octopuses, facts about the 8-armed geniuses of the sea", "url": "https://www.livescience.com/55478-octopus-facts.html"},
  {"title": "Smithsonian Magazine: Octopuses are the ultimate escape artists", "url": "https://www.smithsonianmag.com/smart-news/octopuses-are-the-ultimate-escape-artists-now-scientists-know-how-the-creatures-contort-themselves-to-squeeze-through-tiny-holes-180989846/"},
  {"title": "Scholastic Math: Octopus camouflage and squeezing", "url": "https://math.scholastic.com/issues/2023-24/100123/octopus.html"}]}
plan = {
 "date": "2026-12-04", "format": "quiz",
 "topic": "Five true octopus facts that sound fake: three hearts, blue blood, brainy arms, disguise and squeezing",
 "topic_key": "octopus-weird-body", "research": research,
 "hooks": [HOOK, "You have 1 brain, but an octopus has 9. Here are 5 true octopus facts you will never forget.", "You have 1 heart, but an octopus has 3 hearts and blue blood. Why would anyone need that?", "You could never squeeze through a hole the size of a quarter, but an octopus does it every day. How?", "You would never guess which animal has 3 hearts, blue blood, and arms that think for themselves."],
 "hook": HOOK,
 "titles": [l.strip() for l in open("/tmp/w/titles.txt") if l.strip()],
 "title": "5 Octopus Facts That Sound Fake (But Are True)",
 "thumbnail_text": "BLUE BLOOD?", "thumbnail": {"svg": "thumb.svg", "text_side": "left", "zoom": 1.0},
 "description": "How many hearts does an octopus have? Three! Octopus facts for kids: why octopus blood is blue, how octopus arms think and taste, how they hide with color-changing skin, and how they squeeze through tiny holes.\nA fun ocean animal science video for kids, with a quiz and a would-you-rather question.",
 "tags": ["octopus facts for kids", "how many hearts does an octopus have", "why is octopus blood blue", "octopus for kids", "ocean animals for kids", "animal facts for kids", "octopus camouflage", "science for kids", "cool animal facts", "sea animals"],
 "search_queries": ["octopus facts for kids", "how many hearts does an octopus have", "why is octopus blood blue"],
 "palette": {"bg1": "#0B5FA8", "bg2": "#7B2FF7", "accent": "#FFD23F"},
 "scenes": scenes,
 "outro": {"heading": "See you tomorrow!", "subheading": "Stay curious!", "narration": "That's all for today. Stay curious, and see you tomorrow on Zoomy Facts!"},
 "short": {"title": "Octopus blood is BLUE?! #shorts", "description": "An octopus has three hearts and blue blood! A true ocean animal fact for kids.", "hook_text": "Octopus blood is BLUE?!",
  "scenes": [{"from": "s01", "fit": "wide", "narration": "An octopus has three hearts. Yes, three!", "motion": "zoom_in"},
             {"from": "s04", "fit": "wide", "narration": "Two hearts push blood past the gills, and one big heart feeds the body."},
             {"from": "s06", "fit": "wide", "narration": "And its blood is blue, because it carries oxygen with copper, not iron like ours!"},
             {"from": "s19", "fit": "wide", "narration": "So remember, an octopus is blue-blooded for real. An octopus has three hearts. Yes, three!"}]}}
# moving parts and extra pictures from build_art.py
LAY = json.load(open("plans/2026-12-04/layers.json"))
ICONS = {"c1": "c1.svg", "c2": "c2.svg", "c3": "c3.svg", "c4": "c4.svg", "c5": "c5.svg"}
QPICS = {"q1": "q1.svg", "q2": "q2.svg", "q3": "q3.svg"}
for sc in scenes:
    if sc["id"] in LAY:
        sc.update({k: v for k, v in LAY[sc["id"]].items() if v})
    if sc["id"] in ICONS:
        sc["icon_svg"] = ICONS[sc["id"]]
    if sc["id"] in QPICS:
        sc["svg"] = QPICS[sc["id"]]
json.dump(plan, open("plans/2026-12-04/plan.json", "w"), indent=1)
print("words", sum(len(s["narration"].split()) for s in scenes))
