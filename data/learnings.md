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
