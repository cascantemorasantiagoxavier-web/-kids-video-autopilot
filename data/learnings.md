# Learnings

Claude updates this file every morning from data/stats.json before choosing the next topic.

## Current one fix

**Connect YouTube (Sunday yt-audit, 2026-12-06).** Four videos are produced (reindeer, octopus,
snowflakes, and today's) and none is published: the secrets YT_CLIENT_ID, YT_CLIENT_SECRET and
YT_REFRESH_TOKEN are still missing, so there is no data/stats.json and nothing to learn from. Every
other fix waits until real viewers see the videos. Until then: keep exploring formats and let the
numbers decide after the first 5 published videos.

### Sunday audit 2026-12-06 (yt-audit checklist, no stats yet)

- Titles as a set (title.py): 100, 94, 94. Each carries a number (5, 5, 6) and promises a different
  thing. The two "x mobile" notes are tails cut on phones; the subject survives in both.
- Thumbnails at feed size (246x138): all three stay readable - big yellow 2-3 word text on the left,
  one glossy character with a face on the right. Keep that layout.
- First 15 seconds (hookscore.py): 73, 70, 70. All three hooks use the same shape ("You could never
  X, but Y does. How?"). Not a problem yet, but vary the hook formula so the channel does not sound
  like a template.
- Upload rhythm: production is daily and steady (every day planned and produced); publishing is 0.
- Retention: no data until YouTube is connected.
- Working, do not break: number-led titles that score 94+; one format per day, never repeated
  (fun_facts, quiz, how_it_works); quiz and would-you-rather beats in every video.
- Not yet: do not pivot formats, lengths or the songs idea on guesses - wait for 5 published videos.

## Log

- 2026-12-03: first video planned - "5 Reindeer Superpowers Kids Never Knew" (fun_facts with two
  quizzes and a would-you-rather). Seasonal (December), verified with 6 sources.
- 2026-12-03 (morning check): no data/stats.json yet. The reindeer video is rendered (298s plus a
  Short) but not on YouTube: the YT_CLIENT_ID, YT_CLIENT_SECRET and YT_REFRESH_TOKEN secrets are
  not set. Still too early for learnings; keep exploring formats once videos go live.
- 2026-12-03 (evening): second video planned by hand for 2026-12-04 - "5 Octopus Facts That Sound Fake (But Are True)" (quiz format, 3 quizzes, 8 sources). Chosen for shareability: surprising body facts kids repeat to friends (3 hearts, blue blood). Hook scored 70. Too early for numbers.
- 2026-12-04 (morning check): today's plan already existed and is produced (octopus, quiz; validate
  PASS again), so no new plan today. Still no data/stats.json (Stats run: "YouTube not connected
  yet") - neither video is on YouTube because the YT_CLIENT_ID, YT_CLIENT_SECRET and
  YT_REFRESH_TOKEN secrets are still not set. Too early for learnings. Formats so far: fun_facts,
  quiz - try a third one next (would_you_rather, how_it_works or what_if) to keep exploring.
- 2026-12-05 (morning): still no data/stats.json (YouTube not connected: YT_CLIENT_ID, YT_CLIENT_SECRET and
  YT_REFRESH_TOKEN are missing), so no numbers yet and still too early for learnings. Planned "Why Do Snowflakes
  Have 6 Arms? How Snow Is Made" - third format, how_it_works, told as one snowflake's trip (dust speck -> six
  sides -> arms and branches -> slow fall), with 2 quizzes and a would-you-rather. Seasonal (December snow), 14
  sources (NOAA, SciJinks, UCAR, NASA, Caltech/Libbrecht, NPR, Britannica, Met Office, Smithsonian, NSIDC). Hook
  73 (reworded so it is exact: "almost always have 6"), title 98. New svgkit pieces: snowflake_pro, ice_hexagon,
  cute_face, cloud_pro, zoomy_pro (the mascot in pro style), mitten_pro, thermometer_pro, magnifier_pro,
  dust_speck, pollen_grain, cozy_house, water_molecule, ice_cube. Formats tried so far: fun_facts, quiz,
  how_it_works; once videos are live, compare these three first. Topic idea for later this month: the Geminid
  meteor shower (peaks mid-December; check the dates and the moon before using it).
- 2026-12-06 (Sunday, yt-audit above): still no data/stats.json (YouTube not connected), so no numbers yet. Planned
  "Guess the Animal! 5 Winter Animals From 3 Clues" - a fourth format, guess_the_animal: five mystery animals in snow
  globes (Arctic fox, snowy owl, emperor penguin, polar bear, wood frog), 3 clues each (hardest first), a 5-second
  quiz per animal, then each one's real winter superpower, plus a would-you-rather and a recap. Hook 74 with a new
  shape (a question, not "You could never..."), title 98, thumbnail "WHO AM I?". 17 sources (National Geographic and
  NG Kids, WWF-UK, WWF, US FWS, Cornell All About Birds, WHOI, Australian Antarctic Division, Polar Bears
  International, Britannica, National Wildlife Federation, NPS Denali and Gates of the Arctic, Lake Champlain Basin
  Program, FDA). An independent evaluator pass (ECC agent-evaluator) caught that colour quiz pictures gave the answer
  away during the countdown; quiz pictures are now magnifier close-ups of one clue detail. New svgkit pieces:
  arctic_fox_pro, snowy_owl_pro, emperor_penguin_pro, polar_bear_pro, wood_frog_pro (all with a "silhouette" palette
  for guessing games), snow_globe_pro, leaf_pro, earth_poles, sea_ice, and fur helpers bez_pts/ribbon/fluffy/smooth_d.
  Formats tried so far: fun_facts, quiz, how_it_works, guess_the_animal. Geminid idea: peak is the night of Dec 13-14,
  2026 with a 16%-lit crescent moon that sets early (space.com), so a Geminids video fits Dec 11-13.
- 2026-12-07 (Monday): still no data/stats.json (Stats run at 08:58 UTC: "YouTube not connected yet"; YT_CLIENT_ID,
  YT_CLIENT_SECRET and YT_REFRESH_TOKEN still missing), so no numbers and still too early for learnings. The one fix stays
  "connect YouTube". Planned "What If You Went to the Moon? 5 Surprises for Kids" - a fifth format, what_if, told as a
  pretend trip with Zoomy (blast off, land, five numbered Moon surprises: black sky with Earth in it, weighing six times
  less, no sound so astronauts use radios, two-week days with huge heat and cold, footprints that stay), 3 quizzes and a
  would-you-rather, recap, and a real thing to see: the closest full Moon of 2026 on Dec 23-24. Timely hooks: Artemis II
  flew four astronauts around the Moon in April 2026. Hook 75 (a new "What if ... Why not?" question shape), title 98,
  thumbnail "6X HIGHER!". 21 sources (NASA x7, ESA x2, Royal Museums Greenwich x2, Caltech IPAC, Keele University,
  Washington State University, Astronomy magazine, BBC Science Focus, Space.com x2, Britannica, US FDA, National
  Geographic). ECC agent-evaluator (independent agent) graded hook/clarity/facts/art/packaging 5/4/4/4/4, then 5/5/4/4/5 after fixes (its last polish items were fixed too); it caught a quiz picture
  (q2) with a lavender sky and a cloud that pointed kids to the wrong answer, "extra big and bright" for a supermoon that
  only looks a little bigger, and a Short scene whose picture was about light while the line was about sound. Art bug fixed:
  astronaut ground shadows were drawn in the top-left corner. New svgkit pieces: astronaut_pro, space_sky, moon_ground,
  crater_pro, moon_globe, earth_pro (phases), boot_print, capsule_pro, car_pro, scale_pro, sound_waves, radio_waves,
  calendar_pro, kettle_pro, launch_tower, lander_base, zoomy_pro(level_face). Formats tried so far: fun_facts, quiz,
  how_it_works, guess_the_animal, what_if. Week plan (yt-plan): Geminids video on Dec 11-13 (peak night Dec 13-14); a
  winter-solstice "why are days short" how_it_works near Dec 21. Rule for quiz pictures: never show the answer's colour or
  shape during the countdown, including card icons right before a quiz.
- 2026-12-08 (Tuesday): still no data/stats.json (Stats run at 02:36 UTC: "YouTube not connected yet"; Doctor: YT_CLIENT_ID,
  YT_CLIENT_SECRET and YT_REFRESH_TOKEN still not set), so no numbers and still too early for learnings; five videos are produced
  and waiting. The one fix stays "connect YouTube". Planned "This Tiny Animal Went to Space! 5 Water Bear Tricks" - a sixth format,
  countdown (#5 to #1): the dry-out tun, 30+ years frozen (Antarctic moss, 1983-2014), about 6 times the deepest-ocean pressure,
  10 days in open space (2007), and the brand-new Mars test (Penn State, Astrobiology, 17 Nov 2026: shielded dried water bears
  could last 1,000+ years), then the honest beat (heat is their weak spot) and how to look for them in moss with a grown-up. Timely:
  the Mars study made the news on Dec 2-4. 3 quizzes and a would-you-rather. Hook 73 (a new mystery shape: "You've probably never
  seen this animal, but..."), title 98, thumbnail "NO SPACESUIT!". 17 sources (National Geographic x2, NG Kids, Britannica, Ranger
  Rick/NWF, Frontiers for Young Minds, Minnesota DNR, ScienceDaily x2, Nature 1998, BBC Science Focus, ESA, ASU Ask A Biologist,
  Penn State/EurekAlert, Space.com, IFLScience, NASA). yt-viral could not collect channel listings from here (network allowlist),
  so format research was by web search only. ECC agent-evaluator (independent agent) graded hook/clarity/facts/art/packaging
  4/4/4/4/4, then 5/5/5/5/5 after fixes; it caught a thumbnail that read as "frozen in space for 30 years", "smaller than a dot"
  without "most", a label in the caption band, "rays from the stars" (unsourced), and yellow bears that looked like a different
  animal. New svgkit pieces (MICRO WORLD): tardigrade_pro (walk/stand/wave/float/curl/tun, 7 palettes incl. silhouette),
  tardigrade_egg (also hatching), moss_pro, moss_stem, moss_jungle, microscope_pro, petri_dish_pro, freezer_pro, test_box_pro,
  mars_globe, and a "mars" tone for moon_ground/crater_pro/space_sky. Formats tried so far: fun_facts, quiz, how_it_works,
  guess_the_animal, what_if, countdown. Rule kept: a quiz picture never shows the answer; the thumbnail text and picture must tell
  one true story together. Week plan (yt-plan): Geminids on Dec 11-13 (peak night Dec 13-14); winter solstice near Dec 21.
- 2026-12-09 (Wednesday): still no data/stats.json (last Stats run 2026-12-08 19:05 UTC: "YouTube not connected yet"; YT_CLIENT_ID,
  YT_CLIENT_SECRET and YT_REFRESH_TOKEN still missing), so no numbers and still too early for learnings; six videos are produced and
  waiting. The one fix stays "connect YouTube". Planned "This Squirrel Glows PINK! 5 Animals That Glow Under UV Light" - a seventh format,
  story: a true glow-detective story (Jon Martin's UV flashlight at a Wisconsin bird feeder, how a black light and fluorescence work and
  why a firefly is different, the museum hunt and the blue-green platypus, the puffin's glowing bill ridges and tiny sunglasses, the
  first glowing frog, and the Mexican hairy dwarf porcupine with yellow-glowing hands and feet), then the honest beat: nobody knows yet why
  they glow. Timely: the porcupine study made the news on Nov 25-30, 2026. 3 quizzes and a would-you-rather. Hook 76, chosen over two
  84-scoring options because it sounds natural read aloud; title 100, thumbnail "HIDDEN COLORS". 19 sources (National Geographic x4,
  Smithsonian x3, NASA, Britannica x3, Britannica Kids, NG Education, AMNH, University of Nottingham, Audubon, EurekAlert/Pensoft,
  IFLScience, Sci.News). ECC agent-evaluator (independent agent) graded hook/clarity/facts/art/packaging 4/4/3/3/4, then 5/5/4/4/5 after
  fixes; it caught a quiz picture (q1) whose dark squirrel hinted the answer, the Short dating the porcupine glow to 2026 (first seen in
  2024; only the paper and news are 2026), "wild" porcupines (not in the sources), "135 skins... all but one" reading as 134 of 135,
  labels inside the camera's pan/zoom crop, s03 repeating s01's layout, and a thumbnail/description that gave away the q2 answer. New
  tool: tools/cropcheck.py checks every layer against the real camera moves (it also flags 4 layers in 2026-12-08's plan). New svgkit
  pieces (GLOW WORLD): squirrel_pro (flying/gray/fox/red, sit/glide, day/uv/dim/silhouette), platypus_pro, puffin_pro (sunglasses),
  tree_frog_pro, dwarf_porcupine_pro (feet_glow), uv_flashlight_pro, uv_beam, firefly_pro, bumblebee_pro, night_forest_pro,
  bird_feeder_pro, specimen_cabinet_pro, neon(). Formats tried so far: fun_facts, quiz, how_it_works, guess_the_animal, what_if,
  countdown, story (still untried: would_you_rather, riddles). Rules kept: a quiz picture never shows the answer, and neither does the
  thumbnail or description; date a discovery by when it happened, the news by when it was published. Week plan (yt-plan): Geminids on
  Dec 11-13 (peak night Dec 13-14); winter solstice near Dec 21.
- 2026-12-10 (Thursday): still no data/stats.json (last Stats run 2026-12-10 03:41 UTC: "YouTube not connected yet"; the YT_CLIENT_ID,
  YT_CLIENT_SECRET and YT_REFRESH_TOKEN secrets are still missing), so no numbers and still too early for learnings; seven videos are produced and
  waiting. The one fix stays "connect YouTube". Planned "Geminid Meteor Shower for Kids: 5 Shooting Star Riddles" - an eighth format,
  riddles: five "What am I?" riddles, each with a 5-second quiz (a shooting star is a tiny space rock that makes the air glow; the Geminids
  come from the rocky asteroid Phaethon, not a comet; they seem to fly out of Gemini, the Twins; in 2026 the thin crescent Moon goes to bed
  early on the best night, Sunday Dec 13 into Monday; your eyes need 20-30 minutes in the dark), a bonus meteoroid/meteor/meteorite riddle,
  how to watch with a grown-up, a would-you-rather and a recap. Timely: it publishes three days before the peak. Hook 86 ("You've never seen
  a star fall..."), title 98 - a new title shape for the channel: search-led (the main query first) instead of curiosity-led, to compare
  once stats exist; thumbnail "WHAT AM I?". 13 sources (NASA x4, Royal Museums Greenwich, EarthSky x2, Space.com, National Geographic,
  Science News Explores, UCAR, JAXA, DLR). ECC agent-evaluator (independent agent) graded hook/clarity/facts/art/packaging 5/4/4/4/4, then
  5/5/5/4/5 after fixes (its last art polish items were fixed too); it caught a chapter title and a description line that gave away quiz
  answers, "it all happens more than 30 miles up" and "much of that color" (sources say most Geminids, and partly), the Short applying the
  Geminid speed to all shooting stars, an analogy (snow and headlights) that stopped before its point, a "grown-up" drawn with kid
  proportions, and a label "GEMINIDS: A ROCK!" (they come FROM a rock). New svgkit pieces (NIGHT SKY & METEORS): meteor_pro, meteor_shower,
  asteroid_pro, comet_pro, constellation_pro + gemini_pro/gemini_xy, crescent_moon_pro, clock_pro, telescope_pro, airplane_pro,
  firework_pro, spacecraft_pro, blanket_pro, and winter clothes + adult=True for astronaut_pro(helmet=False). Formats tried so far:
  fun_facts, quiz, how_it_works, guess_the_animal, what_if, countdown, story, riddles (still untried: would_you_rather). Rules kept: chapter
  titles and the description must not give away a quiz answer either (YouTube shows the chapter name in the player); a seated figure must
  touch its blanket; vary the backdrop when many scenes share one setting. Week plan (yt-plan): winter solstice "why are days short" near
  Dec 21; full Moon on Dec 23-24.
- 2026-12-11 (Friday): still no data/stats.json (last Stats run 2026-12-10 23:34 UTC: "YouTube not connected yet"; YT_CLIENT_ID,
  YT_CLIENT_SECRET and YT_REFRESH_TOKEN still missing), so no numbers and still too early for learnings; eight videos are produced and
  waiting. The one fix stays "connect YouTube". Planned "Would You Rather? 10 Animal Super Senses for Kids" - the ninth and last untried
  format, would_you_rather, built on the school "5 senses" topic and a break from three space-heavy days: five rounds, one per sense, two
  real animal powers per round (eagle vs chameleon eyes; bat ears vs elephant feet; a dog's nose vs a snake's tongue; butterfly feet vs a
  catfish body; the star-nosed mole's star vs the platypus's electric bill), five would-you-rather votes plus three real quizzes (bats are
  not blind; why a mother butterfly drums on leaves; the mole's 22 rays), a recap of all ten and the payoff "your own five senses are
  super too". Hook 73 with a new shape ("It sounds silly. But before you laugh, 2 real animals can!"), title 98, thumbnail "HEAR WITH
  FEET?" (an elephant lifting a glowing foot). 24 sources (Live Science x2, All About Vision, Audubon, San Diego Zoo, Perth Zoo, NPS,
  Maryland DNR, Stanford Medicine, KQED, NWF, PBS NOVA, PetMD, Britannica x2, WSU Ask Dr. Universe, North Dakota Game and Fish, The Naked
  Scientists, KidsHealth, AMNH x2, Natural History Museum London, Australian Museum, McGill OSS). ECC agent-evaluator (independent agent)
  graded hook/clarity/facts/art/packaging 4/4/4/4/4, then 5/5/5/5/5 after fixes; it caught a "smelling spot" pointer that landed on the
  snake's eye, LEFT/RIGHT labels that read as up/down on a side-on snake, "50 times more" after "up to 300 million" (now "up to 50"),
  "a bat sends out calls" (only many bats echolocate), a nostril line that credited the wiggle instead of each nostril smelling by itself,
  ground waves in the caption band, a Short line whose picture lacked the thing it described, and the "You could never X, but Y does"
  hook template the 12-06 audit asked to vary. New svgkit pieces (ANIMAL SENSES): eagle_pro (perch/soar), chameleon_pro (turret eyes that
  look two ways, sticky tongue, curly tail), branch_pro, bat_pro, elephant_pro (lifts a foot, glowing touch spots, trunk down/up/ground),
  dog_pro (stand/sniff), snake_pro (forked tongue, scent dots), butterfly_pro (glowing taste-feet, drumming), catfish_pro (whiskers, glowing
  taste buds), star_mole_pro (22-ray star, hidden-nose quiz version, sniff bubble), rabbit_pro, moth_pro, sense_icon_pro (eye, ear, nose,
  tongue, hand), and places savanna_pro + acacia_pro, meadow_pro (with rainbow and sky colours), rainforest_pro, mountains_pro, soil_section,
  murky_river. All nine formats have now been tried once (fun_facts, quiz, how_it_works, guess_the_animal, what_if, countdown, story,
  riddles, would_you_rather): once stats exist, compare them before repeating any. Rules kept: an on_word must be the FIRST time that word
  is said in the scene (a label meant for the end of a line needs a word that only appears there); a pointer label must land on the body
  part it names. Week plan (yt-plan): winter solstice "why are days short" near Dec 21; full Moon on Dec 23-24.
- 2026-12-12 (Saturday): still no data/stats.json (state.json: youtube_connected false; YT_CLIENT_ID, YT_CLIENT_SECRET and YT_REFRESH_TOKEN
  still missing), so no numbers and still too early for learnings; nine videos are produced and waiting. The one fix stays "connect YouTube".
  Planned "What Color Were Dinosaurs? Guess All 5!" - the channel's first dinosaur video (an evergreen kids' search topic and a break from
  winter and space), back to the quiz format after all nine formats were tried once: how scientists read colour from fossil "colour packets"
  (melanosomes: sausage = black, meatball = rusty red-brown, none = white; checked against living birds), then five guess-the-colour quizzes
  (Sinosauropteryx's rusty-and-white striped tail and bandit mask; Anchiornis's black-tipped white wings and rusty crest; Microraptor's shiny
  black with a blue sheen like a crow; Caihong's rainbow-shimmer neck like a hummingbird; the Dec 2025 young-Diplodocus clue: maybe spots or
  speckles), a would-you-rather, the honest beats (nobody knows T. rex's colours; scientists still debate the method) and the payoff "colour
  your next dinosaur with real colours". Hook 78 with a new shape (The Warning: "Before you color your next dinosaur, stop!"), title 100 - a
  search-led title with the main query first and fitting the 40-character mobile cut; thumbnail "RAINBOW FEATHERS?". 19 sources (AMNH x5,
  Scientific American/Vinther, National Geographic, Yale, University of Bristol x2, UT Austin, Field Museum, IFLScience, Earth.com, Fossil Guy,
  WSU Ask Dr. Universe, NPR, KidsHealth, The Scientist). ECC agent-evaluator (independent agent) graded hook/clarity/facts/art/packaging
  4/4/3/3/4, then 4/4/5/4/5 after fixes; it caught "colour clues for 5 of them" (more dinosaurs have colour studies), "the packets sat in
  little clusters" stated as fact (the lead author said they can't say yet), a description promising "the real colors of 5 dinosaurs" (the
  Diplodocus colours are unknown), a quiz that said "rainbow" right before asking which bird (and the thumbnail shows a rainbow neck), and
  three scenes sharing one room layout (s01/s13/s16). New svgkit pieces (DINOSAUR COLORS): feathered_dino_pro (sino/anchi/micro/caihong,
  palettes true/silhouette/fossil/outline/green, glide, open wings), sauropod_pro, trex_pro, melanosome_pro, feather_pro, crayon_pro,
  coloring_page_pro, easel_pro, crow_pro, hummingbird_pro, chicken_pro, dino_track_pro (three-toed or round), bone_pro, fossil_slab_pro,
  fern_pro, cycad_pro, and places prehistoric_pro (open/forest/dusk/morning, lake, peaks), dig_site_pro, lab_pro, kids_room_pro,
  museum_hall_pro. Rules kept: when sources hedge ("may have", "can't say yet"), the narration hedges too; a count in the hook must be true
  of the world, not just of the video ("clues for some of them - can you guess 5?"); vary rooms and backdrops so no two scenes share a layout.
  Week plan (yt-plan): winter solstice "why are days short" near Dec 21; full Moon on Dec 23-24.
