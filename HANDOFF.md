# Handoff: Zoomy Facts pivot to kids' songs (2026-12-04)

Context for a Claude Code session picking up from the chat with the owner (Spanish speaker, Costa Rica).
Chat session: https://claude.ai/code/session_0146J4FRcEnajjBkSGeqwNp6

## What the owner asked

1. Analyse Cocomelon and kids' songs, say what makes them famous, and apply it to this channel.
2. Estimate earnings for the first 4 months.
3. Then: "copy Cocomelon", make videos about a millionaire kid with a luxury sports car, make 3 videos,
   schedule them, and show a sample of catchy songs.
4. He wants the videos to be GOOD (see "Take your time" in BRAIN.md), not fast.

## What was done (nothing in engine/ or the daily task was changed)

- Research document with sources, earnings scenarios, risks and a 4-month plan:
  https://claude.ai/artifact/JN8bEnGKzeRGy9VoUShZuJ
- Three original sample jingles (melody only, no singing voice) with lyrics below.
  Regenerate the audio: `python3 tools/songs/make_songs.py <out_dir>` (needs numpy and ffmpeg).
- No Cocomelon characters or songs and no brand names are used. The "Lamborghini" idea became an
  original golden race car (no brand name, logo or copied design), with a seatbelt chorus.

## Key findings (details and sources are in the document above)

- Earnings: no ad revenue until the channel is accepted into the YouTube Partner Program. Today's rule: 1,000
  subscribers + 4,000 public watch hours. YouTube announced on 2026-08-10 that new applicants will need 8,000
  hours or 20M Shorts views, with new terms effective 2027-02-01.
- Kids & Teens median RPM is $0.33 per 1,000 views (range $0.16 to $0.88, AIR, 300 channels).
  Scenarios for Dec 2026 to Mar 2027: slow = $0, good = $25 to $130, excellent (very rare) = $320 to $1,760.
- Cocomelon's method: 2 to 3 minute songs with heavy repetition, everyday routines, soft visuals, a fixed
  character, weekly data review. Moonbug won $23.4M against BabyBus (2023) over copying, so copy the method, not the IP.
- YouTube (clarified 2026-07-16) does not monetise generic, repetitive or template-made channels. AI voices are allowed;
  templates need original value per video. This channel is a template pipeline, so every song needs distinct
  lyrics, melody and images.

## State of the channel

- YouTube is NOT connected: secrets `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN` are missing, so nothing is
  published and `data/stats.json` does not exist. The 2026-12-03 (reindeer) and 2026-12-04 (octopus) videos
  are produced and waiting (`waiting_youtube`).
- Publishing is already scheduled by `config.json`: video 15:00 and Short 12:00, America/Costa_Rica.
- The daily scheduled task still runs the old BRAIN.md (fun-facts videos). It was not changed.

## Engine limits that matter for songs

- `engine/tts.py` uses edge-tts: it speaks, it does not sing.
- `engine/music.py` synthesises only a background bed from a seed; there is no vocal melody or lyric-sync scene type.
- A song video therefore needs a new scene type and a decision on the voice (below). Plan QA in `engine/plan.py`
  is written for narrated videos (hook score, 12+ scenes, etc.).

## Decisions still open (asked of the owner, not answered yet)

1. Voice for singing: (a) original music + on-screen lyrics + rhythmic spoken voice (works today, not real singing),
   (b) an external singing/AI-music service (costs money; check licence and YouTube AI policy), (c) the owner or
   someone he trusts records the chorus. Recommended: (a) for a pilot, then (c).
2. Audience age: Cocomelon targets 2 to 5; the channel targets 5 to 10. Recommended: songs for 3 to 6, facts for 5 to 10.
3. Cadence: one a day, or 3 to 4 a week (recommended, because of the repetitive-content rule).
4. "haz el canal 3": understood as "start with 3 song videos". Not confirmed.
5. Connect YouTube (the three secrets above).

## Hard rules to keep

Made for kids, nothing scary, no third-party characters or brands, no health or medicine advice (this is why
there is no tooth-brushing song), no asking kids to like or subscribe, never invent facts. Validate with
`python3 -m engine validate <date>` before any push.

## The three sample songs (original lyrics)

1. Zoom Zoom, Buckle Up! (millionaire kid "Max" and his golden race car)
   Chorus: Zoom, zoom, zoom, zoom! / Buckle up, click! / Golden wheels go round and round, / Zoom, zoom, off we go!
   Verse: Max has a car that shines like gold, / The sparkliest car in town! / Friends hop in, there's room for all, /
   Click, click, click, we're safe and sound!
2. Tidy Up, One by One (tidying toys, Zoomy as guide)
   Chorus: Pick, pick, one by one, / Put them back, on the shelf! / Pick, pick, tidy up, / Now the room is clean and bright!
   Verse: Toys on the floor, toys everywhere, / Cars and blocks and a teddy bear! / Zoomy says, "Let's tidy fast, /
   Then we can play, a game at last!"
3. Three Hearts Go Thump! (fact song; octopus facts from plans/2026-12-04)
   Chorus: One, two, three! / Three hearts go thump, thump, thump! / Blue blood, blue blood, / Flowing through!
   Verse: An octopus has eight long arms, / And a head that's soft and round, / Three little hearts inside it beat, /
   Thump, thump, thump, what a sound!

## Suggested next steps

1. Get the owner's answers above.
2. Build a song scene type (lyrics on screen, melody track, optional voice) and a QA profile for it, then run
   `python3 -m engine test-render`.
3. Make one pilot song video, preview every frame, then update BRAIN.md and the daily scheduled task.
