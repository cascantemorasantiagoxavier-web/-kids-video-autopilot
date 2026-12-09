"""Narration for 2026-12-09 (story: the glow detectives - animals that glow under UV light). Imported by make_plan.py."""
HOOK = ("You'd never know it, but this squirrel glows pink! You just need 1 special light. "
        "And 4 more animals glow too. Which ones?")

N = {
 "s01": HOOK + " Today, we're glow detectives! We'll follow real scientists, meet five glowing animals, "
        "and find out how the glow works. Ready? Let's go!",
 "s02": "First, meet the flying squirrel! It can't really fly. It glides! It has a furry flap of skin from its wrists to its ankles. "
        "When it leaps, the flap stretches out like a cape, and it swoops from tree to tree. "
        "It comes out at night, and its big eyes help it find its way in the dark.",
 "s03": "One night, in a forest in Wisconsin, in the United States, a scientist named Jon Martin was out with a special flashlight. "
        "He was looking for lichens, plants and frogs that glow. Then he heard a chirp at a bird feeder. "
        "He pointed his flashlight at the feeder, and a flying squirrel glowed bubble-gum pink!",

 "c1": "So what kind of flashlight was that? Let's find out how the glow works!",
 "s04": "Light is all around us. But some light is invisible to our eyes! One kind is called ultraviolet light, or UV for short. "
        "Sunlight has UV light in it. Bumblebees can see UV light, but people can't.",
 "s05": "Jon's flashlight was a UV flashlight. Some people call it a black light. "
        "When its invisible UV light shines on some things, they soak it up and give it back as a color you can see! "
        "Invisible light goes in, and a glowing color comes out. Scientists call this fluorescence.",
 "q1": "Quiz time! What happens to the squirrel's pink glow when you switch the UV flashlight off? "
       "Does it get brighter, stay the same, or go away? Think fast!",
 "q1r": "It goes away! No UV light, no glow.",
 "s06": "A firefly is different. A firefly makes its very own light, inside its body, so it can glow all by itself. "
        "A flying squirrel can't do that. It only glows when UV light shines on it.",

 "s07": "Jon and his team wondered: do other flying squirrels glow too? So they visited two big museums, one in Chicago and one in Minnesota. "
        "Museums keep drawers full of animal skins, collected long ago. Some are more than a hundred years old!",
 "s08": "They checked 135 squirrel skins under UV light. Every flying squirrel but one glowed pink! "
        "But gray squirrels, fox squirrels and red squirrels, which are busy in the daytime, didn't glow at all.",
 "q2": "Then, just to see what would happen, the team shined the UV light on a platypus at the museum in Chicago. "
       "Quiz time! What color do you think it glowed? Pink, blue-green, or orange? Think fast!",
 "q2r": "Blue-green! The platypus has a hidden blue-green glow.",
 "s09": "The platypus was already a very surprising animal. It lives in rivers and lakes in Australia. "
        "It has a bill like a duck, it lays eggs, and when it dives for food, it closes its eyes! And now we know it glows, too.",

 "c2": "Scientists have found even more animals that glow. Let's go on a glow tour, and meet three of them!",
 "s10": "First stop: the Atlantic puffin, a seabird with a big, colorful bill. "
        "A scientist in the United Kingdom named Jamie Dunning shined a UV light on a puffin's bill, and two yellow ridges on it lit up!",
 "s11": "Later, scientists checked live puffins on an island in Maine. To keep the UV light out of the puffins' eyes, "
        "they gave them tiny sunglasses! Puffins can probably see UV light. So to another puffin, that bill might really shine.",
 "s12": "Next stop: South America, and the polka-dot tree frog. It's about as long as a paper clip, and it's green with little red dots. "
        "Scientists in Argentina shined UV light on it, and the whole frog glowed bright green! "
        "In 2017, they told the world: it was the first frog ever found with a glow like this. Since then, scientists have found a glow in lots of other frogs too.",

 "s13": "Last stop, and this one is brand-new news, from November 2026! Meet the Mexican hairy dwarf porcupine. "
        "It's shy, it lives up in the trees, and it comes out at night. In Mexico, scientists look after porcupines that were rescued. "
        "One of the scientists, Jonathan Pérez-Flores, had an idea: shine a UV flashlight on them!",
 "s14": "Every single porcupine glowed! Their heads glowed the brightest, a greenish blue. "
        "And their quills, which look yellow in daylight, glowed green, with blue tips!",
 "q3": "Quiz time! One more part of the porcupine glowed bright yellow, and scientists say no one had reported that in any other mammal! "
       "Was it its nose, its tail, or its hands and feet? Think fast!",
 "q3r": "Its hands and feet! The palms of its hands and the bottoms of its feet glowed bright yellow.",
 "s15": "Then the scientists went on night walks with a UV flashlight. And up in the dark treetops, they spotted porcupines, glowing! "
        "They found them twenty times.",

 "s16": "So why do these animals glow? Here's the surprise: scientists don't know yet! Maybe the glow helps animals spot each other at night. "
        "Maybe it helps some of them hide. Or maybe it has no job at all. It's a real mystery, and maybe one day, a curious kid like you will help solve it!",
 "q4": "Would you rather glow bubble-gum pink like a flying squirrel, or have glowing yellow hands and feet like the porcupine? "
       "There's no wrong answer!",
 "q4r": "Great pick! I think I'd glow pink, just like the squirrel that started it all.",

 "s18": "Let's light them all up one more time! The flying squirrel glows pink. The platypus glows blue-green. "
        "The puffin has glowing ridges on its bill. The polka-dot tree frog glows green. "
        "And the porcupine glows green and blue, with yellow hands and feet!",
 "s19": "These glows were there all along, just waiting for the right light. "
        "So remember: some animals are hiding colors you can't see, until the right light shines on them!",
}

if __name__ == "__main__":
    import re
    total = 0
    for k, v in N.items():
        n = len(re.findall(r"[a-z0-9']+", v.lower()))
        total += n
        print(f"{k:5s} {n:4d}")
    print("total words", total, "~", round(total / 150 * 60), "s at 150 wpm")
