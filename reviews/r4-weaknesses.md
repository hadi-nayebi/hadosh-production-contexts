# Round 4 · 100 weaknesses of the round 3 cut, and the fix for each

Hadi scored the round 3 cut (commit d5f15b4, 151 s) at 20/100 at most: weak, sparse animation; missed chances for
animation to carry the story; weak visual storytelling; a thin, badly executed arc; script weaknesses left unfixed;
and the build must follow the system exactly (agnostic HTML compiler, video JSON with every decision, assets).

Each line: id · where (timecode in the round 3 cut) · weakness · fix in round 4. The status of each against the round 4 render is at the end of this file.

## A. System and architecture (fixed first; see `reviews/r4-architecture-audit.md`)
- W001 · all · Every visual decision lives in Python generators (`tools/author/u1–u4.py`), not in JSON. The JSON is a build product, so a change is a code change. · The direction JSON becomes the only source, written by hand; the generators are retired.
- W002 · all · Times in the JSON are baked numbers (e.g. 81.37), so any voice change breaks every key. · Times are symbolic and word-anchored (`"L17.physical-0.1"`), resolved by the compiler from `cues.json`.
- W003 · all · The mix lives in `tools/audio/mix.py` (numpy + ffmpeg), outside the compiler; the film's sound exists twice. · The compiler mixes the sound (`engine/audio.js`, OfflineAudioContext) from an `audio` block in the video JSON: clips, gains, ducking, edits, loudness target.
- W004 · all · Labels printed on objects are placed by authoring-time screen maths (`stagekit.stext`, `ref_cam`), so they drift when the camera moves (three drift bugs in round 3). · Labels anchor to points in the scene; the compiler projects them every frame.
- W005 · all · No style tokens: colours, type sizes, eases and durations are repeated literals in four scripts. · A `style` block in the video JSON (palette, type tiers, motion identity) referenced by name.
- W006 · all · No `why` on decisions; the plan lives in a Markdown file, apart from the data it explains. · Every beat and every key node carries a `why`; the QA tool fails a beat without one.
- W007 · all · The story arc exists nowhere as data. · A `beats` array in the video JSON: beat id, lines, idea, visual, transformation link to the next beat.
- W008 · all · Blender asset parameters (camera, lens, light, materials) are only in scripts; no manifest says which script and settings made each file. · `assets/manifest.json`: source script, parameters, sha256 and purpose for every asset.
- W009 · all · No generic 3D: a moving camera only pans/zooms flat 2D plates, which is why depth reads as cardboard. · A generic `space3d` node: perspective camera from JSON, instanced sprites in 3D, depth fog and focus, labels anchored in 3D.
- W010 · all · Animation vocabulary is tiny (fade, rise, slide, flock along a path). · Generic node types: counter, typewriter, split-flap, waveform, formation morph (tiles flock into a shape and back), bars, draw-on paths, page stacks.
- W011 · all · Stagger, overshoot and follow-through are hand-keyed per object. · A `stagger` and `spring` option on any node or formation.
- W012 · all · The renderer muxes audio only for full renders; patches are spliced by a shell script. · One render path: compiler renders picture and sound; the splice script is retired.

## B. Story arc
- W013 · 0–40 s · The opening is a run of numbers with no question and no stakes. · Open on one token, a word the viewer recognises, then pull back to the flood: the question "how much is that?" drives unit 1.
- W014 · 0–6 s · "Token" is never defined; most viewers do not know what one is. · Add Hadi's cloned-voice line N02 "A token is a small piece of text: a short word, or part of a longer one." with the word split into tokens on screen.
- W015 · 87–125 s · The origin story ends at "the Transformer was born" with no link back to the 3.2 quadrillion. The arc never closes. · Add N32 "That design is still inside the AI you hear about today. The T in ChatGPT stands for Transformer." and return the token stream to the transformer on screen.
- W016 · 111–118 s · Attention is described in the abstract only. · Add N29 (boat → dock, horse → post) and animate attention choosing the next word.
- W017 · 40–62 s · The five examples are a list; nothing builds. · The examples escalate from one person (a search) to the planet (billions of searches), each a token transformation.
- W018 · 62–70 s · Electron vs token stream is two dotted lines on a road; the analogy is not made visible. · Show electricity doing many jobs from one stream, then tokens doing many jobs from one stream.
- W019 · 71–86 s · "Industrialization multiplied physical power" has no picture of physical power being multiplied. · Machine arms multiply a lifted weight; then the token network multiplies thought.
- W020 · 27–39 s · "Let me say that again" has no visual beat: the cube just sits. · The film rewinds (tiles fly back), then replays faster, with the ratio made physical.
- W021 · 126–145 s · The series promise (one ability grew into another) shows three blank boards and a belt; no growth is visible. · A timeline 2017 → today on which one ability grows into the next, ending on agentic jobs.
- W022 · 140–151 s · The ending recaps a static cube. · The ending returns to the opening token in the stream, now known: a ring closure.
- W023 · all · The recurring character (the token tile) appears only in places; long stretches have no token. · The token tile is on screen in every beat and is the agent of every transformation.
- W024 · all · No emotional rise: every unit has the same energy. · Energy plan in the beats: wonder (U1), momentum (U2), stillness (think about it), discovery (U3), promise (U4).
- W025 · 87.8 s · The jump to 2017 is a push through a window into a desk; why 2017 is not prepared. · The quadrillion stream is traced back along a timeline to a single paper.
- W026 · 95–102 s · "Holy grail" is an untranslated English sentence card. · Translation tries that fail word by word, then one that works.
- W027 · 102–107 s · Next-word prediction is shown as a cat/mat example not tied to the film's own tokens. · Use the film's own sentence and token tiles, with candidate probabilities rising as bars.
- W028 · 118–125 s · "A model of language that could learn from vast collections of text" shows tiles circling a rack; no "vast collections". · Pages of text pour into the layers.
- W029 · all · Units do not hand over; each starts in a new place with a cut. · Every unit boundary is a transformation through a shared element (a tile, the stream, the paper).
- W030 · all · No callbacks: nothing from the opening returns. · The opening word token returns at the attention beat and at the end.

## C. Script (within the 20% cap)
- W031 · L01 · The hook states a number without a frame of reference. · Keep "Did you know…"; the picture gives the frame (one tile → the flood).
- W032 · L02 · "and that is google alone" follows L01 directly; "that" is vague after a definition. · Use N03 "And that number is Google alone, by Google's own count." (one word added).
- W033 · — · No definition of token (see W014). · N02 added (15 words).
- W034 · L22 · Abstract mechanism with no example (see W016). · N29 added (24 words).
- W035 · L23 · The arc does not land (see W015). · N32 added (18 words).
- W036 · all · Transcript change measured loosely. · Measured after the editorial pass: net +66 words on 343 published = 19.2% (≤ 20%; recounted Dec 14 against the master recording, word by word; the earlier 19.4% used the round-1 cue sheet as the base), each change and its reason in `cues.json` `transcript`.
- W037 · L16 · "Think about it" sits between a dark gap and a line with no lead-in. · A 1.2 s silence with music out before it, tokens freeze mid-air, then the line lands.
- W038 · L06–L07 · The repeat ("let me say that again") is delivered over an unchanged picture, so it sounds redundant. · The picture changes: rewind and replay with the 10× made physical (see W020).
- W039 · L24–L25 · The series promise lists abilities with no visual anchor for "how to use it, how to live through it". · Three outcome cards build on the timeline as each phrase is spoken.

## D. Visual storytelling
- W040 · 4–30 s · The month cube is a single static Blender render sitting on a city for ~30 s. · The cube is built from tiles in 3D while the camera orbits.
- W041 · 12–20 s · ×330 growth is a small cube appearing beside the big one; growth is not shown as growth. · The 2024 cube grows into the 2026 cube with a rolling counter 9.7T → 3.2Q.
- W042 · 19–24 s · The public-text cube is a pale box; nothing says "written by people". · Book pages fold into the public-text cube.
- W043 · 24–29 s · "About a tenth" is ten painted lines on the cube. · The public-text cube is copied ten times, the copies stack into the month cube.
- W044 · 30–39 s · "The same words passing through again and again" is a ring of tiles around the cube. · The same tiles visibly cycle: a marked tile passes through again and again with a count.
- W045 · 40–49 s · "A search comes back as a written answer": two blank billboards, text appears late. · A typed query (tokens) goes in, an answer types out word by word.
- W046 · 49–52 s · "A voice becomes text": no voice is shown. · A waveform breaks into tokens that become text.
- W047 · 50–53 s · "A long document, a summary": a page stack and a card that says "Summary". · Pages fan out, collapse into three lines that type in.
- W048 · 53–56 s · "Millions of hours of speech": a street of lamps. · Many waveforms flow into one token stream with a counter.
- W049 · 56–59 s · "Billions of searches": the same street. · A wall of queries that each resolve into answers, scaling out.
- W050 · 59–62 s · Translation: two cards, one types Spanish. · Split-flap tokens flip from one language to the other.
- W051 · 63–70 s · Electron stream: white dots on a road. · An electric stream powering a row of devices.
- W052 · 66–70 s · Token stream: amber dots on the same road. · A token stream powering a row of language jobs.
- W053 · 71–76 s · "At this scale": the cube floats over a dark grid. · Every job's tokens join one stream that thickens until it fills the frame, then folds back into the month cube.
- W054 · 79–86 s · Industry/cognitive is a plinth with sticks. · Physical power multiplied (one hand → machine arm), cognitive power multiplied (one thought → token network).
- W055 · 88–91 s · The window push reads as a cut to an empty room. · The stream runs backward in time to one sheet of paper.
- W056 · 91–95 s · The paper title is the only real object; it sits still. · Title types in, authors and year roll, the page breathes in lamp light.
- W057 · 95–102 s · Two blank cards then sentences. · Failed translation attempts scramble, then one works.
- W058 · 102–110 s · Candidate words with static weights. · Probability bars grow, settle, winner drops into place.
- W059 · 111–118 s · Attention arcs are thin orange curves under tiles. · Arcs pulse with weight; the attended word glows.
- W060 · 118–125 s · Transformer rack: tiles circle a shelf. · Tokens rise through stacked layers, each layer glows as they pass.
- W061 · 126–139 s · Three blank job cards and a belt. · Cards fill with real job content as tokens arrive.
- W062 · 137–139 s · "2017" and "today" labels on a belt. · A timeline with year ticks drawing on.
- W063 · 139–151 s · Window pull-out back to a static cube. · Pull back from today's stream to the full flood.
- W064 · all · Blank cards/boards on screen for seconds (40–46, 59–60, 96–98, 126–133). · No blank surface: every card is written or writing while it is on screen.
- W065 · all · Real objects are few; most of the film is cube, cards, lamps. · Each beat has a recognisable object (keyboard, phone, page, waveform, paper, machine arm).

## E. Animation richness and motion
- W066 · 6–40 s · Long stretches where the only motion is a slow drift. · Primary, secondary and ambient motion in every shot.
- W067 · all · Text only fades and rises. · Counters roll, words type, split-flap flips, labels slide with follow-through.
- W068 · all · No anticipation or overshoot on object entrances. · Springs with 105–115% overshoot on hero entrances.
- W069 · all · Particles move along fixed paths; no formation behaviour. · Tiles flock and assemble into shapes (cube, words, page) and release along tangents.
- W070 · all · Camera is mostly static push/pan over flat plates. · A 3D camera with single-axis moves per beat (orbit, crane, dolly), eased.
- W071 · 0–4 s · Keyboard macro pull-back is the only real camera move in U1. · Every unit has at least one motivated camera move.
- W072 · all · No motion blur on fast tiles. · Velocity streaks on fast tiles (180° shutter equivalent).
- W073 · all · Exits are fades. · Exits transform into the next beat's element.
- W074 · all · Few things move together; the frame rarely feels alive. · An ambient token drift layer at depth in every space shot.
- W075 · 40–62 s · Example cards appear one after another with identical motion. · Each example has its own transformation motion.
- W076 · all · No loopable life on still objects (lamp flicker, paper breathing). · Subtle ambient keys on hero props.

## F. Visual design and depth
- W077 · all · Palette drifts unit to unit (amber city, white street, navy grid, cream desk). · One palette: night navy space, amber tokens, cream paper, one accent for "people".
- W078 · 40–70 s · Street plates are dark, low-contrast clay renders. · Replaced by the 3D token space with lit cards.
- W079 · all · Depth cues are few in the cube shots (no DOF, no haze). · Depth fog and focus by distance in `space3d`.
- W080 · all · Text placement is inconsistent (left top, right top, bottom centre). · Type grid in the style block: title zone, caption zone, object labels.
- W081 · all · Mono "frame width" HUD conflicts with the narration numbers. · Removed; numbers appear only when spoken.
- W082 · 14–19 s · "×329" rolled past the narrated "more than 300 times". · Counter shows "×330" only when "three hundred times" is spoken; the roll ends on the true value.
- W083 · all · Labels are small (48–56 px) secondary text. · Must-read text ≥ 63 px, titles 96 px.
- W084 · all · The amber tile reads as a brown brick. · A brighter resin tile with an inner glow and a readable word.

## G. Pacing and timing
- W085 · 6–40 s · Visual changes come every 4–6 s in U1, slower than the narration's ideas. · A new visual event at each idea (about every 2–3 s), within the load limit.
- W086 · 87–102 s · Two scenes hold for ~4 s with little change. · Events tied to word onsets.
- W087 · 126–145 s · U4 is 19 s with one belt idea. · Four events tied to the four phrases.
- W088 · 144–151 s · 6 s end hold on a static cube. · End title over a living stream, 4 s.
- W089 · all · Pauses were set by rule (0.6/1.2/2.0 s) without checking what the picture does in them. · Every pause has a picture event (a breath, a transformation) recorded in the beat.

## H. Sound
- W090 · all · Only one effect in the whole film. · A small set of identifiable effects at designed moments (rewind, typewriter clicks, page flip), each in a speech gap, ≥ 10 dB under the voice.
- W091 · 0–1.5 s · The score starts under a static frame. · The score enters with the first token's motion.
- W092 · 27.9 s · No sound design for "let me say that again". · Rewind whoosh in the gap before it.
- W093 · 118 s · "The Transformer was born" has no musical lift. · Duck releases and the score rises in the gap after the line.
- W094 · all · Cloned-voice lines and master lines differ in level and tone. · Each voice clip is loudness-matched (EBU R128 short-term) in the audio block.
- W095 · all · Score was cut to fit 151 s; it will not fit the new length. · Bar-line edits in the audio block extend it to the new length.

## I. Correctness and process
- W096 · all · Narration says "learn"; on-screen text must not claim the model learns (series rule). · Kept: no on-screen "learn"; the QA checks the string.
- W097 · 102–117 s · "illustrative example" note sat at 40 px in a corner. · A 52 px caption tied to the example cards.
- W098 · all · The review gate passed a 20/100 film: measured checks do not catch weak storytelling. · The gate gains a beat-by-beat story check: every beat's idea is visible without the narration.
- W099 · all · No phone-width check of the busiest frames was recorded. · Phone-width sheet for every beat.
- W100 · all · No independent review before delivery. · A fresh reviewer agent runs the gate on the render before it reaches Hadi.

## Status against the round 4 cut
Resolved: the fix is in this cut, at the time given. Answered: handled another way, for the reason given.

| Id | Status | Where and how |
|---|---|---|
| W001 | resolved | units/*/unit.json are hand-written; tools/author/ deleted |
| W002 | resolved | every time in the units is a word anchor or a time near one; preflight resolves all of them |
| W003 | resolved | engine/audio.js mixes from video.json audio in the same compile (reviews/r4-audio.md) |
| W004 | resolved | label3d is projected per frame; text_check finds no drift |
| W005 | resolved | video.json style: palette, type tiers, motion |
| W006 | resolved | every beat and group has a why; preflight checks beats |
| W007 | resolved | video.json beats b01–b20 |
| W008 | resolved | assets/manifest.json: 59 files with sha256 and reason |
| W009 | resolved | space3d in every chapter |
| W010 | resolved | counter, typewriter, flap, tiles, bars, arcs, waveform in the compiler |
| W011 | resolved | stagger and spring on tiles, flaps and formations |
| W012 | resolved | tools/render.mjs renders picture and sound from one compile |
| W013 | resolved | 0–6 s: one token close up, then the pull-back to the flood |
| W014 | resolved | 6.9–12.9 s: N02 with the sentence built tile by tile and a word split |
| W015 | resolved | 145–152 s: N32, the tower glows, ChatGP + T |
| W016 | resolved | 122–131 s: boat → dock, horse → post on the tiles with attention arcs |
| W017 | resolved | 47–66 s: one search, a field of searches, voice, document, translation |
| W018 | answered | 66–74 s: an electron stream and a token stream side by side on the river with their captions; the device rows were dropped as extra props |
| W019 | answered | 84–91 s: the same city from above; the industrial district lights for physical power, the token network for cognitive power |
| W020 | resolved | 27–36 s: the cream cube build plays back like a rewind, and the score plays backwards in the gap |
| W021 | resolved | 153–171 s: one path with abilities growing along it |
| W022 | resolved | 172–177 s: everything converges to the single token; the opening number returns |
| W023 | resolved | the token tile is on screen in every chapter: flood, river, desk tiles, path, end |
| W024 | resolved | video.json beats carry energy; silence before L16; the lift into chapter four |
| W025 | resolved | 92–97 s: the year rolls back to 2017 and the camera pushes through the window |
| W026 | resolved | 101–107 s: the right card flickers and never settles |
| W027 | resolved | 106–112 s: "Once upon a ?" with candidate bars; the film's own boat sentence carries attention and translation |
| W028 | resolved | 139–145 s: cream text tiles pour into the tower |
| W029 | resolved | unit seams: month cube opens into the river; tilt down to the city; window push-in; window pull-out into the sky |
| W030 | resolved | the opening token returns at 172 s; the boat sentence recurs across L19, N29 and N30 |
| W031 | resolved | L01 kept with the pull-back |
| W032 | resolved | N03 in cues.json |
| W033 | resolved | N02 |
| W034 | resolved | N29 |
| W035 | resolved | N32 |
| W036 | resolved | 19.2% net (+66 of 343), in cues.json |
| W037 | answered | 80.6–81.6 s: the score is pulled out to silence for "Think about it"; the picture holds on the city |
| W038 | resolved | see W020 |
| W039 | resolved | 167–171 s: "understand", "use", "live through" on the spoken words |
| W040 | resolved | the month cube condenses from the flood of tiles in 3D while the camera moves |
| W041 | resolved | the 2024 cube, a drawn growth arc and the ×330 label |
| W042 | answered | cream tiles mean human writing throughout, labelled "all public text"; no book prop |
| W043 | resolved | ten copies of the cream cube flatten into ten slabs inside the month |
| W044 | answered | the passing tiles near the camera carry common English words; no counter, to keep the frame to one idea |
| W045 | resolved | 52–55 s: the question types in, the true answer types back |
| W046 | resolved | 58–60 s: a waveform and its text |
| W047 | resolved | 60–62 s: print lines and a three-line summary |
| W048 | answered | the "millions of hours of speech" line was cut in the editorial pass (L11), so no picture is needed |
| W049 | resolved | 57 s: the search becomes a field of 700 searches |
| W050 | resolved | 63–66 s: split-flap from English to Spanish |
| W051 | answered | see W018 |
| W052 | answered | see W018 |
| W053 | resolved | 74–80 s: the city with its lit token network, "at this scale" |
| W054 | answered | see W019 |
| W055 | resolved | see W025 |
| W056 | resolved | 97–101 s: the title set word by word, authors and year after |
| W057 | resolved | 101–107 s, then 132–138 s: noise, then correct German and French |
| W058 | resolved | 109–111 s: bars grow and "time" drops into the blank |
| W059 | resolved | arc thickness and the attended word's glow follow the spoken word |
| W060 | resolved | 111–116 s: the tower is built layer by layer on the words |
| W061 | answered | the job cards are not repeated; chapter four shows abilities growing, not jobs again |
| W062 | resolved | "2017" and "today" placed on the path when spoken |
| W063 | resolved | 152–154 s: window pull-out into today's sky |
| W064 | resolved | no blank card is held: each card is written or flickering while on screen |
| W065 | resolved | search bar, waveform, document, split-flap, paper, cards, desk, tower |
| W066 | resolved | ambient traffic, river and drift layers in every space shot |
| W067 | resolved | counters, typewriters, flaps and tile swaps |
| W068 | resolved | tile entrances spring with overshoot; the T of ChatGPT pops to 130% and settles |
| W069 | resolved | formations: flood → cube → river; clusters assemble and converge |
| W070 | resolved | 3D camera with eased single-axis moves per beat |
| W071 | resolved | every chapter has a motivated camera move |
| W072 | resolved | velocity streaks on fast tiles (streakMin) |
| W073 | resolved | exits hand over: the cube becomes the river, the window takes the camera in and out |
| W074 | resolved | see W066 |
| W075 | resolved | each job has its own motion: typing, waveform, summary, flap |
| W076 | answered | the tower glows from within; the desk plates have no animated flicker |
| W077 | resolved | one palette in video.json style |
| W078 | resolved | the street plates were replaced by the 3D river |
| W079 | resolved | fog and focus in space3d |
| W080 | resolved | statements in the sky zone, captions low, labels on objects |
| W081 | resolved | the HUD is gone |
| W082 | resolved | ×330 shown on "three hundred times" |
| W083 | resolved | every readable text ≥ 63 px, secondary ≥ 48 px (reviews/r4-text.md) |
| W084 | resolved | the 1024 px resin token in the opening and the end |
| W085 | resolved | events on each idea, tied to word anchors |
| W086 | resolved | the desk scenes change on the spoken words |
| W087 | resolved | chapter four has events on each phrase |
| W088 | resolved | the end title sits over the single token, not a still cube |
| W089 | resolved | each pause has a picture event (rewind, push-through, silence) |
| W090 | resolved | 20 effects in video.json audio.effects, each tied to an on-screen event and timed from the unit JSON: the counters' ticks, tiles and blocks landing, split-flap ripples, typewriter strikes, whip and window whooshes, the month cube's cascade, and the score's last chord held under the end card. Generated by tools/audio/foley.py from physical models (modal partials, contact clicks, band-passed air); each sits 20 dB under the voice within 0.3 s of speech and 12 dB under in gaps (renders/*.mix.report.json). A human blind listen is still pending. |
| W091 | resolved | the score fades in over the first second with the first token |
| W092 | resolved | see W020 |
| W093 | answered | the lift comes after "stands for Transformer" (N32), where the origin story closes |
| W094 | resolved | clips are loudness-matched in engine/audio.js |
| W095 | resolved | bar-line edits in video.json audio |
| W096 | resolved | preflight checks for on-screen "learn" |
| W097 | resolved | "illustrative" captions at 50 px centred under each example |
| W098 | resolved | reviews/r4-gate.md has a story check per beat |
| W099 | resolved | phone-width sheet in reviews/r4-evidence |
| W100 | resolved | a fresh reviewer agent runs the gate |

## Found by the independent gates, and fixed

The fresh reviewer (W100) found weaknesses this list had marked resolved too early. Each was fixed and re-checked in a new render.

| Review 2 blocker | Fix | Where |
|---|---|---|
| 1 · flat UI cards at 6.5–13.7, 52–55.5, 58.3–65.5 s | the token tiles float alone; the jobs are rendered objects (a laptop, a tablet, a printed sheet, a station departure board) lit in the river's night | `tools/blender/u2_objects.py`, `units/u1` `n02-card`, `units/u2` `p-search`, `p-voice`, `p-doc`, `p-translate` |
| 2 · the word loop crossed its own words | the loop runs around the words; the text check now fails any swarm tile drawn over a word | `units/u1`, `tools/qa/text_check.py` |
| 3 · the window in and out were a flat panel and a dissolve | a 2017 office front rendered in Blender (wide and close plates), the camera passes through the hero window and cuts between identical frames | `tools/blender/u3_facade.py`, `tools/assets/window_layers.py`, `units/u2`, `units/u3`, `units/u4` |
| 4 · the series stage names were too small for a phone | a larger tier | `units/u4` |
| 5 · 75–92 s repeated chapter one; physical power was a thin fan; the cube about 6% of the width | the city from above (`tools/blender/u2_city.py`): the token network lights the streets ring by ring as the month cube gathers over the city; a power station and works by the river light cold blue on "physical power" with a twelve-stream fan from its stacks; a matching amber fan from the cube; the network brightens across the city on "cognitive power"; the cube at 18–20% of the width | `units/u2` `city-*`, `phys-*`, `cog-*`, camera |
| 6 · the public-text cube read 0.48–0.54 of the month cube's side, not 0.454 | placed at the month cube's depth; measured on screen with `tools/qa/cube_ratio.py` | `units/u1` |

## Review 3 blockers, and what changed

Review 3 (reviews/r4-gate-review-3.md, DO NOT DELIVER) listed five blockers. Each fix is a JSON field or an asset change, re-checked on stills before the next full render.

| Review 3 blocker | Fix | Where |
|---|---|---|
| 1 · 49.8–66.5 s: job objects faded in and out like slides; flat grey sheet; placeholder lines; blank board at the exit | no fades: each object is already in the river and the camera finds it (pan, crane to the wall of searches, truck right). Laptop, tablet and clipboard re-rendered at three-quarter angles with visible sides; a real lease page (written for this film) on a clipboard, its three key terms highlighted, then lifted into a three-line summary; the answer stays on the laptop through "billions"; the board flips English to Spanish and leaves showing Spanish | `tools/blender/u2_objects.py`, `tools/assets/lease_page.py`, `units/u2` `p-search`, `p-voice`, `p-doc`, `p-translate`, camera 52.3–63.15 s |
| 2 · 40.5–42.2 s: ten copies drawn at 0.65 of the month cube | copies at the month cube's depth, true scale 0.454; they flatten and stack into the cube; the loop words wait for the last copy | `units/u1` ten copies, `word-loop` in |
| 3 · 75–92 s: city read as a grid; cognitive step about +15%; fans read as spray | city re-rendered with block massing, towers and a low moon; the whole token network lights at "cognitive" over 0.6 s (measured +22% city luminance at 89.1 → 89.95 s, on a held camera); both fans are directed streams that grow from their source and drain; the repeated cube caption is gone | `tools/blender/u2_city.py`, `tools/assets/city_layers.py`, `units/u2` `city-cog`, `phys-*`, `cog-*`, engine stream `reach`/`tail` |
| 4 · 13.5–15.5 s: definition tiles ghost out into an empty field | the tiles drop into the flood and the gather starts at the end of N02, so the field always has a forming subject | `units/u1` `n02-card`, flood gather |
| 5 · 94.5 s facade faded in; 152.15 s window showed the paper | the facade has no fade: it stands behind the city plates from 91.4 s and is uncovered as the city lifts away. The window on the way out shows the finished layer stack the chapter ends on | `units/u2` `win-*` (`time`, `zBias`), `units/u4` `win-room4` asset `tower6` |
| evidence · frozen stretches missed; blur exemption too wide; contrast header | freeze detector on frame differences (runs under 0.05 for 0.5 s; 39.3, 139.7, 147.4, 149.7 s removed with continuous camera moves); blur exemption only inside declared whip windows, each listed; contrast report names its MP4 and text log | `tools/qa/gate_frames.py`, `tools/qa/text_check.py`, `tools/qa/contrast.py`, `units/u1` camera 39.6, `units/u3` `tw6-cam` |

## Review 4 blockers, and what changed

The fourth independent gate (reviews/r4-gate-review-4.md) said do not deliver: 6 blockers, 7 of 23 shots failed the smell audit. Every fix is a JSON field or an asset; the two engine additions are generic options driven from JSON.

| # | Review 4 found | What changed | Where |
|---|---|---|---|
| 1 | 61.03-61.30 s: the three summary lines crossed in flight (hidden from the text QA by `texture`) | The lines fly one at a time, lowest first, each landing before the next leaves (60.75, 61.05, 61.35 s); texture text is now logged and overlap-checked by the QA, and texture at 48 px or more is listed | units/u2 pd-fly1..3, pd-sum/under; engine logText; tools/qa/text_check.py |
| 2 | 13.67-13.93 s: the tiles faded in place (a 3D panel ignores `out.to.y`) | The tiles lift 0.08 s and fall out of the bottom of the frame under gravity at full opacity (`tracks.at`), then fade out of view | units/u1 n02-card |
| 3a | 75.67-75.93 and 91.6-92.0 s: two plate crossfades | The plate arrives inside a whip pan (75.45-75.95 s) and leaves inside a whip pan (91.6-92.1 s), at the peak of 320 px motion blur; a pure camera turn keeps the plate in register | units/u2 camera, u2-world `tracks.mblur`, city-* opacity |
| 3b | The city reads as a grid plate | Night grade: the grey roofs are sunk with a gamma curve, lit windows kept; the network at half strength before "cognitive" | tools/assets/city_grade.py, city_base_night |
| 3c | "cognitive" only +13% | The whole network, 3x brighter with a soft knee, lights on the word: the city region is 65% brighter after it than before (measured on the composited layers) | city_net_hot, city-cog |
| 3d | The blue fan reads as a dome | Each fan is six long, low ribbons from its source to six districts across the city | phys-1..6, cog-1..6 |
| 3e | Labels over busy lines | Both labels sit on a feathered dark quiet zone (`backing`, a new text option), placed clear of the ribbons | c-phys, c-cog; engine nodes.text |
| 4a | River of flat card icons with 12 px text | The river carries the Blender-rendered laptop, tablet, lease and departure board at river size | obj_* sprites, jobs-* swarms |
| 4b | Billions wall of one repeated card | 36 different searches, each a real everyday query with its own results layout, spread at random (`assets`, a new swarm option) | tools/assets/search_thumbs.py, search-field |
| 4c | Grey bars on the 2017 paper | The opening three sentences of the paper's real abstract, set as print | units/u3 l18-print |
| 5 | 53.25 s: the answer typed before the query finished | Query at 28 characters a second, done by 53.06 s; the answer starts at 53.29 s | p-search-q, p-search-a |
| 6 | Leader line orphaned at 23.4-23.9 s; freeze tool too lax; no sound effects at 46-92 s or in U4 | The arc leaves with its label; frozen.txt at 0.25/255 with holds listed in video.json; typing, board flaps, two whips, an electric surge, a token cascade on "cognitive", the ability clusters assembling | grew-arc; tools/qa/gate_frames.py; tools/audio/foley.py; video.json audio.effects |

## Found in my own checks of the review 4 fix render

Before the fifth review, I ran every measured check on the new render and looked at the changed shots at full size. Each item was fixed in the JSON or in a generic engine option.

| # | What I found | What changed | Where |
|---|---|---|---|
| 7 | frozen.txt (at the stricter 0.25/255) listed 24 camera holds that video.json did not explain | Each is a hold while text is read or written, with ambient motion continuing; each is listed in video.json "holds" with its reason. 0 unintended | video.json holds |
| 8 | 14.00 s: the falling definition tiles, 58 px at the frame's bottom edge, failed the text check | The fall now carries vertical motion blur at a 180-degree shutter (19 to 58 px). A new `mblurAngle` field sets the blur direction, and 3D panels now honour `mblur` | engine/compiler.js, u1 n02-card |
| 9 | 58.4 s: the "billions of searches" caption still showed while the tablet's frame crossed it | The caption leaves at 57.8 s, as the line ends, and is gone before the camera moves | u2 l12-cap |
| 10 | 90.3 s: a cognitive ribbon ended against the "cognitive power" label | The label is lifted 80 px. Its right edge stays inside title-safe | u2 c-cog |

## Review 5 blockers, and what changed

The fifth independent gate (reviews/r4-gate-review-5.md) said do not deliver: 3 blockers, 3 of 23 shots failed (review 4: 7).

| # | Review 5 finding | What changed | Where |
|---|---|---|---|
| 1 | 101.6-106.2 and 131.95-138.9 s: a pure-black band under the translator desk (245 black rows in the plate) | The desk now has a front panel and two drawers, re-rendered in Blender from the same camera (anchors unchanged); the bottom of the frame is the desk's own face | tools/blender/u3_desk.py, assets/u3/cards.webp |
| 2 | 23.4-26.2 s: "All" sat alone for 2.8 s and is never spoken | The heading reads "Usable public text written by people" and starts on the spoken "usable" (26.32 s); the hold's reason corrected | u1 l04-what, video.json holds |
| 3 | 37.6-40.3 s: the wide frame was mostly empty | The camera stays on the two cubes (about 52% of the width) through "Every month, Google alone processes" and pulls wide only as "ten" sends the copies out (39.25-40.75 s) | u1 u1-world camera |
| n1 | Three fast job pans strobed (200-400 px a frame) | Motion blur at a 180-degree shutter following each move's speed | u2 u2-world mblur |
| n2 | Blue ribbons ended in mid-air | Endpoints set in the camera's ground axes so each lands visibly on the city inside the frame; lower apex | u2 phys-1..6 |
| n3 | Grid lines through "cognitive power"; caption over the search wall | Denser quiet zone on the label; a quiet zone behind the caption | u2 c-cog, l12-cap |
| n4 | Hold reason at 145.6-148.4 s was wrong | Corrected | video.json holds |
| n5 | U4 timeline stroke about 5 px | 7 px | u4 u4-path |

## Review 6 (DELIVER), and the one change after it

- Review 6 note 1, a cropped "ación?" on the departures board at the left edge for about 2 s (66.25–68.2 s): fixed by swinging the 66.7 s camera key further right so the board clears the frame during the move. Re-rendered and every measured check re-run: all pass. See reviews/r4-gate-review-6.md.
- Left for a later pass, not rule breaks: the opening token's slow first 2 s, the blue ribbons reading as a tent around the plant, faint grid lines under "cognitive power".
