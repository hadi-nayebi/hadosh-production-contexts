# Section Zero · Unit 7 — build plan (prep only, not built)

> **Read unit7-prep/READINESS.md first (Dec 23, 2026, 22:30 EST audit).** It supersedes this plan where they differ: Unit 7 starts from the last frame of the locked **Unit 6 v4** scene (not v1), with a handoff file; Unit 6 ends on **12** house arrows (not 13); all 12 house props already exist in Unit 6 (no "11 further home props" to build); label question **Q2 is settled** (axis CAPITALS 16 px, names lowercase 20 px). Body below kept unchanged for history.

Prepared 2026-12-23 (research worker). Nothing built, rendered or published.
Updated 2026-12-23 evening for Hadi's local-origin grid standard (19:20 EST;
`origin-grid/RESEARCH.md`): B066/B068/B071 now carry the fading XY grid, its
pulse and its Z axis. Narration, beat order, pauses and timings are unchanged.
Unit 7 starts only when Hadi says go, after Units 3–6 are locked and the
atomic-change speed test on Units 1–6 has passed (his Dec 22 rule). The two
pre-Unit-7 tools now exist: `kit/labels.py` and the linked workshop set
(`kit/workshop_set.blend`, proven Dec 23).

Sources read: `~/memory/topics/section-zero.md`,
`section_zero_unit_upgrade` + `section_zero_standards` skills, `kit/README.md`,
`kit/WORKSHOP_SET.md`, `kit/labels.py`, `unit6-inventory/unit6-inventory.md`,
Cut 16 `Guide/Transcript.md` + `production.json` + `AGENTS.md`, clean-music
`PLAN.md`/`logs/plan.json`, and from repo `hadosh-production-contexts` branch
`muse/sz-jobs` (read-only): `section-zero/jobs/plans/context/UNITS.md`,
`units/unit-07/TRANSCRIPT_LOCKED.md`, `CHOREOGRAPHY_INTENT.md`,
`CLOCK_TABLE.md`, `VISUAL_NARRATION_v4.md`.

## 1. What Unit 7 is

- **Working title:** "House local map → concept space" (UNITS.md). No final
  chapter title yet — Hadi's call (Q6 below). Shape mirrors the boats
  (Units 3–4): 2D spread → two look alike → third axis splits them →
  pull back → the differences become directions → families regroup.
- **Beats:** 13, in the locked flipped order B066, B067, B068, B068.1, B071,
  B076, B073, B075.1, B072, B078, B081, B082, B079. Transcript locked by Hadi
  2026-12-13 01:00 EST ("lock this as our one version", Version A5).
  B081/B082 were moved in from the old sphere unit and must not repeat later.
  Unit 8 (concept sphere, ~12,000 dims) opens from B079's "room for many more".
- **Words:** ~178 words of narration (locked file's count).
- **Estimated length:** 69.5 s on the proposed clock slots (CLOCK_TABLE,
  speech at 5.0 syllables/s + 0.25 s lead/tail per beat) to ~75 s at the
  locked file's estimate; with researched pauses (section 2) plan for
  **~72–78 s, ~2,160–2,340 frames at 30 fps** — about Unit 6's size
  (2,346 frames in v1). Real length is set by the narration takes.
- **Narration audio: DOES NOT EXIST for the locked lines.** CLOCK_TABLE is
  explicit: "AUDIO OWED on every beat (row 10628 TX-U07-LOCK)". Old staging
  takes of pre-lock wording exist for most beats (windows listed in
  CLOCK_TABLE) but B068.1 is new and has no take at all, and several beats
  were rewritten at the lock, so the old takes cannot be reused word-for-word.
  No Unit 7 audio files were found in the repo tree. **First build block is
  therefore generating/recording Hadi's cloned-voice takes for all 13 beats**
  through the same pipeline as Units 1–6, then an `approved.json` verbatim
  lock for the unit (production contract). This is on the critical path:
  word frames, pauses and every landing depend on it. See Q1.
- **Where it starts:** Unit 6 already ends inside the house local map
  (Direction-06 README: last camera looks down the mean of twelve house
  vectors; local offsets = floor area and age; pins 00 and 02 are the cabin
  and cottage; frame 2320 "Local map of homes"). Unit 7 B066 continues that
  shot — one continuous camera move, no cut. The 6→7 join is a continuation,
  so Unit 6 v1's final frames/camera are Unit 7's opening state and must be
  matched frame-for-frame (check both joins; a unit can pass alone and still
  step at the join).

### Locked narration (verbatim, TRANSCRIPT_LOCKED.md)

| Beat | Narration |
|---|---|
| B066 | At the tip of the house arrow, we have a local map again. Just like the boats, homes spread out by floor area and age. |
| B067 | A timber cabin and a stone cottage land close together. Same size, same age. What would tell them apart? |
| B068 | Give each home a third number: what it's built from. Wood, brick, or stone changes its price and how long it lasts. |
| B068.1 | Now the cabin and the cottage pull apart. And homes built from the same material start to point together. |
| B071 | Pulling back from the house local space, the arrows draw together into the shared direction for house. |
| B076 | But the differences we saw up close don't vanish. Each material leaves a small step of its own: a direction for wood, for brick, for stone. |
| B073 | The boat map left steps too. The houseboat's step pointed toward house. The cutter's points toward patrol, and the others toward sport and transport. |
| B075.1 | So inside one category, smaller directions sort things into kinds. |
| B072 | From here, boats and houses trace back to one origin. |
| B078 | Size, age, and speed join them, each with a direction of its own. |
| B081 | Now the directions regroup. Wood and stone come from nature. Boats, houses, and bricks are things people make. Size, age, and speed are how we describe them. |
| B082 | Patrol, sport, and transport gather too. They're things people do. |
| B079 | Together, these directions make our concept space. And there's room for many more. |

13 directions stand at the end (storyboard P16 labels): brick, wood, house,
home, boat, patrol, sport, transport, speed, age, size, floor area, stone.
Note "home" and "floor area" are labelled but never spoken in B078/B081 —
see Q3.

## 2. Story / visual plan per beat (film grammar applied)

Environment: **inside the computer, dark void — no workshop, no tray.**
The linked workshop set and the LANGUAGE MODELS sign therefore do not appear
in this unit (same as Units 5–6; sign rule applies to workshop shots only).
Material progression stays refined-3D/wireframe, never back to stickers.
One continuous camera move per idea, single speed; words land with their
picture (±1 frame); accents peak on their word at exactly 100%, contrast
≥3:1 on the actual (dark) background and eye-checked at phone size — on the
void the risk flips: accents must not blow out or halo, and dimmed elements
must stay readable. No sound effects in this unit (shutter belongs to
B033/B040). Exits per asset with neighbourhood check across the 6→7 join
(Unit 6 exits are fades; keep the same kind of thing exiting the same way).

Origins (per asset, Hadi's rule): nothing flies out of a book or CRT here.
Home/direction labels **grow in place from a 3% dot** at their arrow tip
(Unit 5/6 tag precedent) with leader lines fading in over the 8 grow frames
(`labels.animate_leader`, never pop on). Step copies **travel to the shared
origin keeping their direction**, growing in transit — the B063 houseboat-step
move, reused exactly. Family words write/grow in place beside their group.
Any label that must travel names its origin (`origins.require_origin`).

Local-origin grid (Hadi, Dec 23, 2026 19:20 — film-wide standard, reused
visual vocabulary): whenever a local origin is shown, it carries its own
XY grid plus a Z axis, fading out from the origin, with the workshop pulse
(Unit 4 "B037 | The speed reference": grid opens centre-outward, one ring
pulse peaking 4 frames after the naming word, exit by thinning/dimming).
Inside the computer the Z axis uses the dashed-ruler axis style of Units 5–6,
not the workshop brass spindle; grid and pulse are the shared vocabulary
(`kit/origin_grid.py`, spec in `origin-grid/RESEARCH.md` §3). The grid draws
behind arrows, heads and labels and never crosses a label card. In Unit 7 it
belongs to the house local map only: it opens at B066, its Z axis rises at
B068, and it fades out on the B071 pull-back. The shared/global origin
(B071–B072) keeps its glow and gets **no** grid, so local and global origins
never look alike. **Hadi approved (Dec 23, 19:39 EST):** the house
local map's grid first appears here, at Unit 7's start on "local map again"
(option A in `origin-grid/RESEARCH.md`), not at the end of Unit 6 on
"cluster", where it would compete with the glint on "average" and be cut by
the join. If he picks Unit 6 instead, B066 becomes a return-to pulse only
and the 6→7 opening state below must be re-matched. **Units 8–10:** every
later local map (concept-sphere local maps, English/Spanish local spaces)
follows the same rule — grid opens and pulses when the local origin is first
shown, named or returned to, Z axis included, then fades; plan it per unit
from the same kit tool.

Pauses (researched table, `kit/timing.py`): sentence 0.70–0.95 s, idea/section
shift 1.1–1.5 s, rhetorical question ~1.6 s. Voice takes move whole; only
silence changes. Applied below; final values set once takes exist, and the
same pause list drives picture keys and voice (`timing` remap), with the
scene re-timed in the same job so scene length == movie length
(`kit/retime_scene.py`). Search the renderer for hard-coded frame numbers
before re-timing (Units 3/4 lesson).

| Beat | Picture (80% core from CHOREOGRAPHY_INTENT + grammar) | Labels / accents | Pause after |
|---|---|---|---|
| B066 | Unit 6 fly-in continues, no cut; settles at house-arrow tip; local map opens: 13 arrows fan from a local origin, homes at tips, spread by floor area and age. **Local-origin grid:** the fading XY grid (floor-area/age plane) opens centre-outward at the local origin as the map settles, with one workshop pulse peaking 4 frames after "local map again"; the grid then holds, dimmer than every arrow, behind arrows and labels through B067–B068.1. This is the grid's first appearance for the house local map (Hadi approved Dec 23, 19:39 EST — see §2). No pulse inside B067's question pause. | Axis titles "floor area" / "age" via `labels.axis_title` (or the storyboard's two-line key — Q4); grow in place, full on "floor area" / "age". | sentence ~0.8 s |
| B067 | Timber cabin + stone cottage land close together, tips side by side; other 11 dim (mirror houseboat/cutter B042–43). Hold on the question; film's "?" chip pops in (same asset as boats' question). | Home tags via `labels.boat_tag` (style = Hadi's open Oswald/Lora call, parameter not rebuild) + readout "48 sq m, 75 yr" via `labels.readout`; glow on the pair peaks on "close together", contrast-checked on void. | **question ~1.6 s** after "apart?" |
| B068 | Third direction rises perpendicular from local origin (mirror speed rise B038): **the grid's Z axis rises** from the B066 grid (dashed-ruler style inside the computer), carrying the material direction; map tilts as one smooth move, grid tilting with the local frame. Materials named by ink before anything moves: wood amber, brick rose, stone blue-grey; house bundle becomes striped mix. Price/lifespan spoken only. | "material" axis title lands on "a third number"; wood/brick/stone words land one per spoken word (direction-word style, material ink). | sentence ~0.8 s |
| B068.1 | Cabin and cottage pull apart along material direction; same-material homes regroup into three bundles (wood/brick/stone), settling before next move. Props leave as bundles label. | Bundle labels wood/brick/stone full on "point together" (stagger per bundle); exits of props = fade, matching Unit 6. | idea shift ~1.2 s (pull-back begins) |
| B071 | One slow pull-back: 13 shafts draw together into shared "house" direction; boat bundle already in frame beside it. Bending near local origin, near-parallel farther out. **The local grid fades out as the camera pulls back** (thins, dims, outer lines retract first, ~30 frames), gone before the shared-origin accent so local and global origins never compete. | "house" tip label full on "house"; shared-origin halo accent on "shared direction". | sentence ~0.8 s |
| B076 | Material steps branch at house tip (wood/brick/stone, one per word); copies carried back to shared origin keeping direction (B063 move). | Step labels land per spoken word; copy arrival accent on each word, no overshoot. | sentence ~0.8 s |
| B073 | No second zoom. Boat steps return in same framing: houseboat→house, cutter→patrol, others→sport, transport, one step per word. | Step labels per word ("toward house", patrol, sport, transport). | sentence ~0.8 s |
| B075.1 | Thesis hold: material + purpose steps bright and labelled together; nothing else moves. | One gentle accent pulse per group on "kinds" (contrast + eye check; long-still accent precedent). | idea shift ~1.2 s |
| B072 | Both clusters trace back to one origin; origin brightens on "one origin". Local origins never rival centres. | Origin halo accent peaks on "one origin". | sentence ~0.8 s |
| B078 | Concept space assembles: 13 straight directions from one origin in 3D (sphere sector, not flat fan; concept directions do not bend). Size/age/speed arrive brighter, each on its word. | 13 tip labels, staggered, **at most 6 readable at once** (5–8 band); each lands with/just before its word. New label kind — see section 3. | sentence ~0.8 s |
| B081 | Regroup into families in spoken order, one group settles before next starts: wood+stone → nature; boats/houses/bricks → things people make; size/age/speed → how we describe them. | Family words land with their group (nature / things people make / how we describe them). Regroup animation itself is the 20% freedom (swings/glides/ghosts), groups never stacked. | sentence ~0.8 s |
| B082 | Patrol/sport/transport gather as fourth family; all four families hold readable together for a beat. | "things people do" lands on the phrase. | idea shift ~1.2 s |
| B079 | Family words fade; 13 directions hold as concept space; on "room for many more" faint further directions fade in between them (~44 in storyboard). Sphere itself NOT shown — Unit 8 opens into it. End on held star = Unit 8's opening state. | Family-word exit = fade (group/layer clearing); faint directions unlabelled, read as room not a second set. | end hold ~1.5 s into Unit 8 join |

### Music (clean recording continuation)

Unit 6 Option B (Ravi recommendation, Hadi to confirm) ends at recording
**240.41 s** (start 162.206 s + 2,346 frames = 78.2 s). The recording is
262.03 s, so only **21.6 s remain** — a seamless continuation cannot cover
Unit 7's ~72–78 s, and the recording's own fade begins ~15.8 s after
Unit 6's end. **Unit 7 therefore needs a restart at the 6→7 join**: one
continuous run inside Unit 7, 1 s equal-power crossfade inside Unit 7's first
second (Unit 6 untouched), exactly the 2→3 and 4→5 restart pattern.
In-point chosen by the measured harmony/beat-similarity method
(`clean-music/joint.py`, the method that found ChatGPT's own splice), with
constraints: span ≈ unit length must end before the recording fade
(in-point ≲ 175 s for a 75 s unit), must not start in the recording's quiet
first ~28 s (the rejected-restart lesson), ducking envelope authored to
Units 3–5 levels (−24.84 dB under-voice floor, never below), fade-out ending
on the last frame only if Unit 8 does not continue seamlessly — decide with
Unit 8's length in view; default is seamless-ready (no baked fade), since
whole-film music is replaced after Unit 14 anyway. Prove bed = recording ×
envelope to 1 LSB; join_music check per 0.5 s across 6→7 (below −55 dB for
>1 s under voice = fail). No effects track needed (no shutter, no chimes —
Unit 6's baked chimes do not carry over; whether they return anywhere is
Hadi's open call).

## 3. Reuse vs build new

**Reuse as-is**
- Unit 6 scene geometry/renderer: `unit-06/Direction-06.blend` house local
  map (13 house vectors, cabin/cottage pins), boat bundle, shared origin,
  step-copy machinery (B063), "?" chip, export renderer (`unit-06/export.py`,
  light CPU path like Unit 5). Unit 7 is a new scene file continuing that
  world, not a workshop scene.
- `kit/labels.py`: boat_tag (both styles), axis_title, direction_word,
  readout, word_card, leader_line/animate_leader, fly_in; cap_px 16/24 is a
  parameter awaiting Hadi's label-size call.
- `kit/motion.py` (arc/grow/bounce), `exits.py` (per-asset + neighbourhood),
  `timing.py` (pause table + remap), `audio.py` (one-run proof, loudness
  −14.5 LUFS / ≤ −1 dBTP), `qa.py` (full checklist + join_music),
  `encode.py`, `render_preset.py`, `retime_scene.py`.
- Clean-music pipeline: `clean-music/build_units.py` + `logs/plan.json`
  (add unit "7" entry), joint-similarity restart picker.
- Production contract: `production.json` gains unit 7 (scene, frames, cues,
  renderer "export"); master blend, cues/words/SRT, mix segments, verify.py
  all extended together; approved prefix protected frame/sample-exact.

**Build new**
- Narration takes (13 beats, cloned voice) + `approved.json` lock + word
  timings. Critical path, no precedent shortcut.
- 11 further home props (only cabin/cottage named; 13 homes total) in the
  inside-computer material language; stone cottage prop (storyboard A0).
- Material inks + striped house bundle; three-bundle regroup rig.
- Step sets: material steps at house tip + copies at origin; boat purpose
  steps in origin framing.
- Concept-space star: 13 straight directions, family regroup rig (4 groups),
  ~44 faint "many more" directions (seeded, unlabelled).
- **New label kind:** direction tip labels + family words at ≤6 readable —
  extend `kit/labels.py` (e.g. `direction_label`, `family_word`) measured
  from Unit 5/6 tip labels, selftest at 16/24 px, rather than one-off text.
- Unit 7 scene file `unit-07/Direction-07.blend` + builder script, markers
  B066–B079, clock/cue records, render entry point, tests (contract step 1:
  add scene, links, clock, cue/asset records, renderer and tests BEFORE
  animating).

**Not used:** linked workshop set / sign (void environment). It stays ready
for Unit 14's workshop return. If Hadi wants a workshop callback beat, that
is a transcript change — his call, not assumed.

## 4. Block plan (series / parallel, estimates)

Render cost basis: export path measured ~0.22 s/frame at 1 thread (Unit 5
whole unit); Unit 6 whole-unit ~9 min at 1 thread. Unit 7 ~2,200 frames ⇒
**~8 min whole-unit at −t 1**, less at −t 2; held frames near-zero. Camera
moves do not dominate on the export path (unlike tabletop Units 2–4).
One render at a time; research/review/code at −t 1 alongside; ≤2 Blender
processes (memory). Each fix/change its own timed worker; render only what
proves it (code / one frame / short range / shared batch), reason logged.

| # | Block | Type | Depends on | Estimate |
|---|---|---|---|---|
| A | Narration takes + approved.json + word timings | build | Hadi go + Q1 | 30–60 min (pipeline-dependent) |
| B | Scene scaffold: Direction-07.blend from Unit 6 world, production.json/cues/clock/tests | build | — (parallel with A) | 30 min |
| C | Homes + material inks + bundles rig (B066–B068.1) | build | B | 45 min |
| D | Pull-back + steps + boat steps (B071–B072) | build | B (parallel with C) | 45 min |
| E | Concept star + families + faint directions (B078–B079); labels.py extension | build | B (parallel with C/D) | 45 min |
| F | Timing pass: landings on words, pauses, accents, exits + neighbourhood | build | A, C, D, E | 30 min |
| G | Music restart pick + bed + envelope + join proof | build (audio) | A (length) | 20 min |
| H | Batch render + assembly + encode | build | F | render ~8 min + 15 min assembly |
| I | Kit QA + curve scans (proven on Unit 2 v1) + both joins + spelling | review | H | 20 min |
| J | Independent review (visibility/contrast/pop-ons/joins) | review | H (parallel-safe after) | 20 min |
| K | Fixes from I/J, one worker each, re-render only affected ranges | build | I, J | 30 min allowance |
| L | Deliver package + questions; publish only after Hadi locks | publish | K | 15 min |

Critical path A→F→H→I/J→K→L ≈ **3–3.5 h elapsed** with C/D/E parallel;
wall time dominated by narration and review cycles, not rendering.
2× rule on every block; checkpoint log per block.

## 5. Open questions for Hadi (full context)

**Q1 — Narration takes.** Unit 7's locked words (13 beats, B066–B079, ~178
words) have no voice takes; the old staging takes predate the lock and
B068.1 ("Now the cabin and the cottage pull apart…") was never recorded.
Options: (a) generate all 13 beats in your cloned voice through the same
pipeline as Units 1–6 (recommended — one consistent voice, word timings
measured from the takes); (b) you record them. Nothing else in the unit can
be timed until this exists.

**Q2 — Label size and boat-name style (already open film-wide).** Unit 7's
home tags (cabin, cottage), axis titles (floor area, age, material) and 13
direction labels will use whatever you pick from the Unit 3 test frame
(16 px Oswald capitals / 24 px / Unit 2 lowercase Lora). The builders support
all three as a parameter, so Unit 7 is not blocked, but building before your
pick means a possible re-layout of the crowded 13-label star (at most 6
readable at once). Recommendation: pick before block E.

**Q3 — "home" and "floor area" labels.** At B078–B079 the storyboard labels
13 directions including "home" (beside "house") and "floor area" (beside
"size"), but the narration only names size, age and speed joining, and the
families never mention home or floor area. On screen the viewer would see
two labelled directions the words never explain. Options: (a) keep all 13
labelled (storyboard as drawn; home = the houseboat's step direction from
Unit 6, floor area = the house map's size); (b) label only the 11 spoken
directions and leave home/floor area as unlabelled arrows; (c) drop the two
arrows to 11 directions. Recommendation: (a) if home/floor area read as
callbacks, else (b) — needs your eye on the P16 frame.

**Q4 — Floor area / age key.** B066 words: "homes spread out by floor area
and age." Storyboard shows a two-line key bottom-left ("floor area: how far
it leans / age: which way round"); the boat map in Unit 3 used axis titles
(SIZE / EARLIER / RECENT) instead. Options: (a) axis titles FLOOR AREA / AGE
matching Unit 3 (recommended, one style per label kind); (b) the storyboard
two-line key, which explains more but is a new label kind. 

**Q5 — Music restart.** Unit 6's clean music ends at 240.4 s of the 262 s
recording, leaving 21.6 s — Unit 7 (~75 s) cannot continue seamlessly, so
its music restarts at the 6→7 join with a 1 s crossfade inside Unit 7's
first second (same as 2→3 and 4→5), in-point picked by measured musical
similarity. You would hear the theme return rather than continue.
Recommendation: accept the restart (whole-film music is replaced after
Unit 14 regardless); alternative is a different recording for Units 7+,
which breaks the one-recording continuity Units 3–6 now have.

**Q6 — Chapter title.** Units so far: "The workshop", "One number", "Plane
and direction", "A third number", "Inside the computer", "A step toward
house". Unit 7 working title is "House local map → concept space".
Options: (a) "Concept space" (the payoff line B079); (b) "Kinds within a
kind" (B075.1 thesis); (c) your title. Recommendation: (a).

**Q7 — Faint "many more" directions.** B079 "And there's room for many
more": storyboard fades in ~44 faint arrows. Options: (a) ~44 faint, as
drawn (recommended — plants Unit 8's sphere without showing it); (b) fewer
(~20, calmer end frame); (c) none, hold the 13. Density/brightness is
builder's freedom within your pick.

## 6. Risks

- **Narration is the critical path and the biggest unknown** — no locked
  takes, pipeline time unmeasured for a full unit; every landing, pause and
  the unit length wait on it. Mitigation: block A first, scaffold in parallel.
- **6→7 join continuity:** Unit 7 opens mid-camera-move from Unit 6's last
  frames; if Unit 6 v1's ending changes after Hadi's review (camera swing /
  pause calls open), Unit 7's opening state moves with it. Build B066 against
  Unit 6 v1 final frames and re-check the join after any Unit 6 fix.
- **13-label legibility on a phone:** the concept star is the densest label
  shot so far; ≤6 readable at once is a hard cap from the choreography, and
  24 px labels (if picked) widen every tag. Mitigation: stagger plan in
  block E, one-frame proof at phone size before batch render.
- **New environment? No** — void inside-the-computer continues Units 5–6;
  workshop set/sign not needed. Risk is the opposite: accidentally importing
  tray/workshop look. Material contract: export renderer reads the saved
  geometry/colours/alpha/camera; keep Body/Bounce discipline for any label
  built with kit/labels.py and verify in the export path, not only Cycles.
- **Camera moves:** three big ones (arrival, pull-back, regroup holds).
  One move per idea, single speed; regroup groups must settle sequentially —
  stacked motion is a named defect. Export-path render cost stays low, but
  motion QA (no broken-up moves, no second zoom at B073) is review-critical.
- **Direction-count honesty:** 13 directions, narration never says
  "thirteen"; home/floor-area labels unexplained by words (Q3). One idea per
  arrow — no decorative arrows a viewer could read as meanings; the faint
  B079 arrows must read as room, not meanings.
- **Music restart audibility** at 6→7 (Q5) and envelope authoring for a unit
  with no precedent ducking curve; join_music proof required.
- **Storyboard is draft** (Units 6–14 PDFs were drafts, scores 66–91; Unit 7
  panels P1–P20 are TARGET, staging today shows only a flat 2D map for
  B066–B068). Treat panels as intent, choreography file as the 80% core,
  and expect Hadi taste calls on first delivery.
- **Transcript may still adjust to fit visuals** (Hadi Dec 13: units without
  visuals may adjust in the visual pass) — but any word change is his
  explicit approval, with the locked version kept.

## 7. Conflicts flagged in the grid-standard update (not silently rewritten)

Grid standard:
- §1 "Where it starts" and §6 join risk still say Unit 6 **v1** final
  frames/camera. Unit 6 is now v2 with a flicker fix and a possible grid
  decision pending; B066's opening state must match the final locked Unit 6
  (including whether its last frames contain any grid — see the awaiting-
  answer recommendation in §2), not v1.
- B071 "shared-origin halo accent" / B072 "origin halo accent": keep as
  glow only. Do not let the halo grow into a grid or ring pulse at the
  global origin; the pulse ring is local-origin vocabulary.
- B068 Z axis colour is unspecified. It must not reuse SPEED violet
  (#5B2A86, reserved) for "material"; pick/confirm a material-axis colour
  against the reserved axis colours before building.

Arrow standard (Dec 23, settled; this plan predates it and never mentions it):
- B066's 13 arrows, B071/B076/B073 step arrows, B078's 13 directions and
  B079's ~44 faint directions: all need the standard heads — doubled small
  heads (~8.5× shaft), tip never moves, truly 3D round shaft + cone in this
  3D void, ≥14 px visible length end-on, base ≥~11 px and under ~30 px,
  head never more than half the arrow. Overlapping heads shrink together
  about their tips by one constant factor for the whole overlap (no
  per-frame switching — the Unit 6 houseboat/cutter flicker).
- B079 faint "many more" arrows conflict as written: faint/unlabelled must
  still not read as headless lines or as meanings; heads follow the same
  standard, only brightness/labels differ (ties into Q7).
- B078 sphere-sector directions will point end-on at the camera at some
  framings; the ≥14 px end-on rule and darker cone-back disc apply.

Label standard (Dec 23, settled option B; Q2 below is now answered):
- Q2, §3 `kit/labels.py` ("cap_px 16/24 is a parameter awaiting Hadi's
  label-size call"), §3 "selftest at 16/24 px" and §6 "24 px labels (if
  picked)" are out of date. Settled: axis names CAPITALS 16 px in reserved
  axis colours; boat/home names lowercase 20 px dark ink on cream cards
  (crowded-frame fallback 18 px); readouts ≥24 px. B067's "style = Hadi's
  open Oswald/Lora call" is likewise settled (lowercase Lora) — no longer a
  parameter to wait on.
- B066 axis titles must therefore read FLOOR AREA / AGE and B068 MATERIAL,
  capitals 16 px (Q4's key-vs-titles choice itself stays open). Floor area
  and age need reserved-axis colours distinct from SIZE teal, history/age
  navy, SPEED violet, focus honey and each other — unspecified in this plan.
- B068.1 bundle labels, B071 "house", B076/B073 step labels, B078's 13 tip
  labels and B081/B082 family words: kind/size unspecified. Group/direction
  labels follow the Unit 6 precedent (lowercase 20 px, grow from a dot,
  land on their word); confirm each against the standard and measure pixels
  at the read frame before rendering. B078's "at most 6 readable at once"
  cap stays.
