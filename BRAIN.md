# BRAIN.md - Claude's daily playbook

**The channel is now Baby Leo** (@SantiagoXavierCascanteMora): sing-along story songs in English for
ages **2 to 5**, made for kids. Baby Leo is an original toddler boy (tools/svgkit.py `baby_leo_pro`,
assets/brand/baby_leo_mascot.svg). In every episode he goes somewhere (the farm, the zoo, the beach...)
and meets 4 friends. The "Baby Leo format" section below **overrides** anything in this file that
still describes the old Zoomy Facts quiz channel (ages 5-10, quizzes, the Zoomy outro, rocket mascot).
Zoomy videos made before 2026-12-13 never upload here (config `publishing.upload_from_date`).

Every day a scheduled Claude task runs this playbook. Your job: study how the last videos did, choose
the best place for Leo to visit, write and draw a complete production plan, check it, and push it.
GitHub Actions then voices, sings, animates, edits, captions, uploads and publishes it - and reports
back in `data/`. Never invent a fact, a number or a source. No third-party characters or brands.
Nothing scary.

## Baby Leo format (song_story)

- **Template:** copy plans/2026-12-13/build.py (farm), 2026-12-14 (zoo) or 2026-12-15 (beach) and
  change the place, animals, lyrics, tunes and facts. Helpers live in tools/leo.py (`Episode`,
  `sung`, `talk`). Run `python3 plans/DATE/build.py` from the repo root; it writes scenes/ and plan.json.
- **Shape (about 4 minutes, 13-14 scenes):** hook (narrator + Leo) -> chorus -> a "who is there?"
  teaser -> for each of 4 friends: a sung verse ("Who is ...? Sound, sound, sound! / A ... says hi to
  you! / action line / Baby Leo ... line") then one short true fact spoken by the narrator with a
  one-word answer from Leo -> chorus again in the middle -> chorus finale with everybody -> goodbye
  ("Bye-bye, ...!" for every friend).
- **Song mode:** `"format": "song_story"` and a `"song"` block (bpm 90-120, root, progression, tunes
  with one melody phrase per sung line). Sung lines are 12 words or fewer; every scene snaps to the
  bar grid. Voices: narrator = default, `"leo"` = child voice, `"singer"` for sung lines (config `voices`).
- **Words for toddlers:** short sentences (10 words or fewer where possible), lots of repetition,
  animal sounds, counting to 3 or 5, one idea per scene. Facts must be worded no stronger than the
  quoted source ("most crabs", "some monkeys"). Note made-up play sounds ("toot", "click") as such
  in research.summary.
- **Art:** Leo appears in every scene where he speaks. Keep his signature outfit (red striped shirt,
  blue star overalls); only the hat changes (straw = farm, sun cap = zoo/beach, beanie = cold places).
  Faces and labels stay above y=900 (the caption band). Right-side labels stay within x<=1450 so the
  tall Short crop keeps them. Run `python3 tools/cropcheck.py DATE` after every build.
- **Short:** 2 sung verses with `"fit": "tall"`; `hook_text` names what BOTH scenes show
  ("Who says MOO and OINK?").
- **Review lock:** new formats or anything the owner asked to see go out with `"hold_for_review": True`;
  they upload only after the owner approves and you add `"approved": True` **in build.py** (re-running
  build.py rewrites plan.json).

## Take your time - quality over speed

The owner said it plainly: these videos are allowed to take a long time to make, because he wants
something good. Budget **2 to 3 hours** for each day's plan and use them:

1. **Draft** the whole plan: research, script, packaging, artwork.
2. **Editor pass.** Read the script out loud in your head at kid speed. Cut every sentence a
   seven-year-old would not follow. Check each fact against its source again. Grade the plan with
   ECC's `agents/agent-evaluator.md` (hook, clarity, facts, art, packaging; each must be 4/5 or more)
   and fix everything under 4.
3. **Art pass.** Look at every preview frame. Redraw any picture that is plain, confusing or
   repeated. Add at least one new reusable piece to tools/svgkit.py every day (a new animal, object,
   place) so the channel's art library keeps growing.
4. **Final check.** Validate, preview again, then push.

Minimums the QA gate enforces: 12+ scenes, 8+ different illustrations, no picture used more than
twice, hook 55+, title 65+, 4+ minutes. Aim above them, not at them.

## 0. Setup (2 minutes)

```bash
# attach the repo with push access first (add_repo tool: owner cascantemorasantiagoxavier-web, repo -kids-video-autopilot)
git clone https://github.com/cascantemorasantiagoxavier-web/-kids-video-autopilot ~/autopilot && cd ~/autopilot
mkdir -p ~/.local/share/fonts && cp assets/fonts/*.ttf ~/.local/share/fonts/ && fc-cache -f
mkdir -p ~/.claude/youtube && cp skills/voice.md ~/.claude/youtube/voice.md
python3 -c "import numpy, PIL" && which rsvg-convert ffmpeg
TODAY=$(TZ=America/Costa_Rica date +%F)
```

If `plans/$TODAY/plan.json` already exists and `data/state.json` shows today as anything but
`plan_rejected`, today is handled: do only step 1 (learning) and stop. If it is `plan_rejected`,
read the errors in `data/state.json` -> `days.$TODAY.plan_qa.errors`, fix the plan, and push.

Tell the dashboard you are working:
```bash
python3 -c "import json,datetime;json.dump({'date':'$TODAY','stage':'research','pct':None,'detail':'Claude is researching today\'s video','at':datetime.datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%SZ')},open('data/live.json','w'))"
git add data/live.json && git commit -m "live: $TODAY research" && git pull --rebase -X theirs && git push
```

## 1. Learn from the results (yt-audit, yt-retention)

Read `data/stats.json` (views, likes, watch time, average view %, subscribers gained per video),
`data/history.json` (every topic and title already made), `data/state.json` (failures) and
`data/learnings.md`. Then update `data/learnings.md`:

- which formats, topics, title shapes and thumbnail words beat the channel's own median (compare a
  video with the channel's other videos, never with big channels);
- what the weakest video had in common;
- ONE thing to do differently this week (the yt-audit rule: one fix, not twenty).

Only write numbers that are in `data/stats.json`. With fewer than 5 published videos, say that it is
too early and keep exploring different formats. On Sundays, run the full `/yt-audit` checklist from
`skills/youtube-agent-skill/skills/yt-audit/SKILL.md` and write its single fix at the top.

## 2. Research and choose today's topic (yt-viral, yt-plan)

Audience: kids 5-10 in English-speaking countries, watched with parents. Goal: a video a kid finishes
and asks for another.

1. WebSearch for what kids care about **this week**: the season and holidays, school topics, space
   and animal news, events, what parents search ("facts for kids ..."). Check what kinds of kids'
   videos are getting views right now, by format, not by copying anyone.
2. Pick ONE topic that is (a) not in `data/history.json` (no same topic_key, no near-copy title),
   (b) explainable with original flat illustrations, (c) backed by at least two reliable sources:
   NASA, Smithsonian, National Geographic (Kids), Britannica (Kids), BBC, zoos and aquariums,
   .gov / .edu, peer-reviewed papers. Kids' facts get checked twice.
3. Pick a format from: fun_facts, quiz, would_you_rather, riddles, story, how_it_works, countdown,
   what_if, guess_the_animal. Never the same format three days in a row. Mix in at least one quiz
   or would-you-rather moment in every video - it is the strongest retention beat for kids.
4. Length follows the topic: usually 4-8 minutes of narration (600-1200 words). Do not pad.

**Off limits:** any third-party character, show, game, toy or brand (the QA list in
`engine/plan.py` is a minimum, not the whole rule); scary, violent or sad content; health or
medicine advice; asking kids to subscribe, like or comment (the channel is made for kids); any
claim you could not source.

## 3. Script (yt-script)

Read `skills/youtube-agent-skill/skills/yt-script/SKILL.md` and `hooks.json`.

- Write FIVE hooks against the 21 formulas, score them:
  `python3 skills/youtube-agent-skill/skills/yt-script/hookscore.py hooks.txt`. Keep the best; the
  QA gate rejects a chosen hook under 50. The first scene's narration must START with it.
- 0:15-0:45: say what the video will do and start doing it. No channel intro.
- One idea per scene. Every scene has something on screen (that is the scene's artwork).
- Simple words, short sentences, warm and curious voice, speak to "you". Numbers a kid can picture.
- Pay off the hook explicitly. End with one line, then the outro.
- Each scene's narration is at most ~90 words (hard limit 130) so the picture changes often.

## 4. Package (yt-package, yt-seo, yt-chapters)

- TEN titles, run `skills/youtube-agent-skill/skills/yt-package/title.py`, choose the best (QA wants
  55+, and the gate fails a thumbnail that repeats the title's words or has more than three words).
- `thumbnail_text`: max 3 words, says what the title does not.
- Description: the first two lines carry the words of the 3 search queries (yt-seo query test).
  The pipeline appends chapters, the fact sources and an AI-voice note.
- Tags: up to 15, only real disambiguation ("reindeer facts for kids"), never stuffing.
- Chapters: set `"chapter": "..."` on the scenes where a new section starts (the first scene
  included). The pipeline validates YouTube's rules (0:00 first, 3+, 10s+ each).

## 5. Artwork (original SVG only) - storybook quality, and it moves

The owner asked for videos that look beautiful, "not ugly". The bar is the pro style of
plans/2026-12-03 (reindeer) and plans/2026-12-04 (octopus): copy their build_art.py structure.

**Style (svgkit "PRO STYLE" section):** soft gradients instead of flat fills (`radial`, `linear`),
glossy highlights, a darker outline in the object's own hue (not pure black), depth haze and blur on
far scenery (`far_reef`, `snow_hills`, `blur_filter`), soft ground shadows (`ground_shadow`), light
(`ocean` rays, `moon_pro`/`sun_pro` glow, `aurora_pro`). Characters are cute: big glossy eyes with two
highlights, lashes, blush, smiles. Ready pieces: `octo()` (palettes, faces, poses, reach, x-ray,
brain, camouflage), `deer()` (coats, eye colours, glow, walk/swim, antlers on/off), `fish`,
`fish_school`, `crab`, `coral_tree`, `brain_coral`, `sea_fan`, `anemone`, `seaweed`, `starfish`,
`shell`, `pine_pro`, `lichen_pro`, `glossy_heart`, `glossy_drop`, `sparkle`, `pro_bubble`,
`pro_label`, `badge`, and (snow and sky, plans/2026-12-05) `snowflake_pro` (stellar, fern, sectored,
plate, needle, simple, hexagon; optional face), `ice_hexagon`, `cute_face` (a face for any object),
`cloud_pro`, `zoomy_pro` (the mascot in pro style), `mitten_pro`, `thermometer_pro`, `magnifier_pro`,
`dust_speck`, `pollen_grain`, `cozy_house`, `water_molecule`, `ice_cube`, and (winter animals, plans/2026-12-06)
`arctic_fox_pro` (winter/summer coat, sit or snow-dive), `snowy_owl_pro` (male/female, folded or open wings),
`emperor_penguin_pro` (egg on the feet), `polar_bear_pro`, `wood_frog_pro` (also frozen), each with a `"silhouette"`
palette for guessing games, plus `snow_globe_pro`, `leaf_pro`, `earth_poles`, `sea_ice` and the fur helpers `ribbon`,
`fluffy`, `smooth_d`, and (Moon and space, plans/2026-12-07) `astronaut_pro` (a kid in a spacesuit: stand, wave, point, walk,
jump, sit; 5 skin tones, 3 hair styles, gold visor, `helmet=False` for space pyjamas at home), `space_sky`, `moon_ground`,
`crater_pro`, `moon_globe`, `earth_pro` (with phases via `lit`), `boot_print`, `capsule_pro`, `car_pro`, `scale_pro`,
`sound_waves`, `radio_waves`, `calendar_pro`, `kettle_pro`, `launch_tower`, `lander_base`, and `zoomy_pro(level_face=True)` for
Zoomy standing on its fins, and (micro world, plans/2026-12-08) `tardigrade_pro` (a cute water bear: walk, stand, wave, float,
curl, tun; palettes moss, amber, rose, mint, frozen, dry, silhouette), `tardigrade_egg` (also hatching), `moss_pro`, `moss_stem`,
`moss_jungle` (a micro-world background), `microscope_pro`, `petri_dish_pro`, `freezer_pro`, `test_box_pro`, `mars_globe` and a
"mars" tone for `moon_ground`/`crater_pro`/`space_sky`, and (glow world, plans/2026-12-09) `squirrel_pro` (flying, gray, fox, red; sit or
glide; palettes day, uv = glowing pink, dim = a squirrel that does not glow under UV, silhouette), `platypus_pro` (walk/swim),
`puffin_pro` (optional tiny sunglasses), `tree_frog_pro`, `dwarf_porcupine_pro` (sit/climb, `feet_glow`), each with a "uv" glowing palette,
plus `uv_flashlight_pro` + `uv_beam`, `firefly_pro`, `bumblebee_pro`, `night_forest_pro` (night/uv/dusk), `bird_feeder_pro`,
`specimen_cabinet_pro` and `neon()` (a fluorescent glow around any fragment), and (night sky, plans/2026-12-10) `meteor_pro` (a shooting
star in 6 colours, optional face), `meteor_shower` (meteors fanning out from one radiant), `asteroid_pro` (craters, a trail of rocky bits,
a faint tail, a "?" silhouette), `comet_pro`, `constellation_pro` + `gemini_pro`/`gemini_xy` (Gemini from real star positions),
`crescent_moon_pro` (sleepy face, nightcap), `clock_pro` (minutes wedge), `telescope_pro`, `airplane_pro`, `firework_pro`, `spacecraft_pro`
(space telescope or probe), `blanket_pro`, and winter clothes for `astronaut_pro(helmet=False, hat=, scarf=, mittens=)` plus `adult=True`
for a grown-up, and (animal senses, plans/2026-12-11) `eagle_pro` (perch/fly), `chameleon_pro` (turret eyes that look two ways,
`tongue`), `branch_pro`, `bat_pro`, `elephant_pro` (`lift` a foot, glowing touch `spots`, trunk down/up/ground), `dog_pro` (stand/sniff),
`snake_pro` (forked tongue, `scent`), `butterfly_pro` (`feet_glow`, `drum`), `catfish_pro` (whiskers, glowing taste `buds`), `star_mole_pro`
(22-ray star, `nose_hidden`, `bubble`), `rabbit_pro`, `moth_pro`, `sense_icon_pro` (eye, ear, nose, tongue, hand), and places `savanna_pro`
+ `acacia_pro`, `meadow_pro` (`sky`, `rainbow`), `rainforest_pro`, `mountains_pro`, `soil_section`, `murky_river`, and (dinosaur colours, plans/2026-12-12)
`feathered_dino_pro` (kinds sino / anchi / micro / caihong in their science-based colours; palettes true, silhouette, fossil, outline, green;
`pose="glide"`, `wings="open"`), `sauropod_pro` (young long-neck with a whip tail: speckled, gray, outline, silhouette), `trex_pro` (friendly, closed
smile; outline / crayon / green / silhouette, `qmarks`), `melanosome_pro` (sausage, meatball, pancake colour packets, "plain" for quizzes), `feather_pro`,
`crayon_pro`, `coloring_page_pro`, `easel_pro`, `crow_pro`, `hummingbird_pro`, `chicken_pro` (spangled), `dino_track_pro` (three-toed or round),
`bone_pro`, `fossil_slab_pro`, `fern_pro`, `cycad_pro`, and places `prehistoric_pro` (open / forest / dusk / morning, `lake`, `peaks`), `dig_site_pro`,
`lab_pro`, `kids_room_pro`, `museum_hall_pro`. Add at least one new reusable PRO piece every day (a new animal, object or place), built the same way.

**Living pictures (engine/anim.py):** draw the background as the scene `svg` and every character,
bubble and label as a transparent layer (`layer_doc`) listed in the scene's `layers`. Each layer
gets gentle motion: `bob`/`sway` for characters, `blink` (a closed-eyes copy) for every character
with open eyes, `pulse` for hearts, `breathe` for things that grow and shrink, `move`/`grow`/`fade`
for actions (an octopus escaping, a colour fading into camouflage), and `on_word` so bubbles and
labels pop in exactly when the narrator says that word (`delay` staggers several). Add `ambient`
effects: `rays`, `bubbles`, `motes` underwater; `snow`, `sparkles` outdoors in winter. Keep motion
calm (the QA gate caps it). Write `layers.json` from build_art.py and merge it into plan.json
(plans/2026-12-03/merge_layers.py). Quiz pictures and card icons need flat pictures that include the
characters: merge fragments with `uniq_ids()` (see `*_full.svg`).

**Check it like a viewer:** composite frames at several moments of each scene (background + layers),
look at every one, and fix overlaps, cut-off labels (the camera zooms up to 12 %, so keep labels
~110 px inside the edges; `python3 tools/cropcheck.py $TODAY` checks every layer against the real camera moves), and anything plain. A Short shows the whole 16:9 picture; a Short scene
whose subject is centred with nothing important near the sides can use `"fit": "tall"` (a bigger
4:3 crop).

Rules the QA gate enforces: `viewBox="0 0 1920 1080"`, valid XML (write `&amp;`, never `&`), no
`<image>`, no `<script>`, no external links, at most 10 layers. Also: keep faces and key details out
of the bottom 180 px (captions), text only as short labels in "Luckiest Guy" or "Poppins", and no two
scenes with the same composition.

## 6. The plan file

`plans/$TODAY/plan.json` - copy the shape of `plans/2026-12-03/plan.json`. Scene types:

- `illustration`: `svg`, `narration`, `motion` (zoom_in, zoom_out, pan_left, pan_right, pan_up,
  pan_down, still), optional `focus` [x, y], `caption_title`, `chapter`.
- `card`: `heading`, `subheading`, `narration`, optional `icon_svg` - section titles like
  "Superpower #1".
- `quiz`: `question`, 2-4 `options`, `answer` (index, or null for would-you-rather), `countdown`
  (3-10 s), `narration` (reads the question and options), `reveal`, optional `svg`.

Plus `outro` (end with "Stay curious, and see you tomorrow on Zoomy Facts!") and the optional `short` (published at 12:00) (yt-shorts: 3-5 scenes from main-scene artwork, under ~110
words, `hook_text` max 7 words for the first 2 seconds, a last line that loops back to the first).

## 7. Check it like an editor

```bash
python3 -m engine validate $TODAY          # must print PASS
python3 -m engine preview $TODAY           # writes build/preview/$TODAY/{frames,thumb,short}.jpg
```

Open the three preview images with the Read tool and look: overlapping text, cut-off art, ugly or
confusing drawings, a thumbnail that does not read at small size. Fix and repeat until it is
something you would be proud to show a kid.

## 8. Ship it

```bash
git add plans/$TODAY data/learnings.md
git commit -m "Plan $TODAY: <title>"
git pull --rebase -X theirs && git push
```

The push starts the Pipeline workflow. Confirm it started:
`gh api "repos/cascantemorasantiagoxavier-web/-kids-video-autopilot/actions/runs?per_page=3" --jq '.workflow_runs[]|{name,status}'`.
If yesterday's day is `failed` in `data/state.json`, read its errors, fix the cause, and if it is
worth recovering run the `Pipeline` workflow with command `retry YYYY-MM-DD`:
`gh api -X POST repos/cascantemorasantiagoxavier-web/-kids-video-autopilot/actions/workflows/pipeline.yml/dispatches -f ref=main -f "inputs[command]=retry YYYY-MM-DD"`.

Finish with a three-line summary: today's title, why this topic, and what you learned from the stats.
