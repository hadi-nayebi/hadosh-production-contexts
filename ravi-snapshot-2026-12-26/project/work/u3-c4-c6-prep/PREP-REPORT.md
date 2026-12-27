# U3-C4-C6-PREP — chunks 4–6 code-only prep (Dec 26, 2026)

Ranges: c04 2189–2948 (B030–B032), c05 2949–3461 (B033–B034), c06 3462–4084
(B035/B035.1/B036) after the re-snap below. No Blender used. Heavy runs under
cpulock normal priority. Reproduce every number: from PROJ
`python3 work/u3-c4-c6-prep/census.py` (log `work/u3-c4-c6-prep/census.log`,
data `work/u3-c4-c6-prep/census.json`; source: accepted v6 dump
`unit3-build/dump/v6.*`, sha256 a61a5be8, drawn = pres 1 + world scale > 1e-3,
the compare judge's own definition).

## 1. Dry runs — every gap by spec row

First run (live spec): all three ranges refused on one row:
`camera.rig.reframe_for_map_true_xy = TODO_DUMP:...` (logs `dry-*.log`).
That row was filled `false` at 01:39 EST by a concurrent job while this job
ran. My projection verifies it: every boats_map XY (angle × length from hub
0.1,-0.58,0.1442) through the v6 camera on every frame 1376–4084 stays
≥208.2 px inside frame (worst: trireme f1376 at 707.5,208.2 of 1280×720).
No reframe needed; camera stays the v6 rig.

Behind it (temp-copy probe with reframe=false, then live re-run after the
fill; logs `dry-probe-*.log`, `dry-live-*.log`): 13 of 14 layers ok in all
three ranges. One gap remains, identical in c04/c05/c06:

- **GAP A (blocks c04 build): `look.json` params for
  `Map | speedboat | line | sheen head`, `nodes["Body"].inputs[0]`** —
  L5_look asserts "colour look input exposed as one scalar, not per
  component" (build_unit.py:503). Spec declares 3 component rows (index
  0/1/2, real colour: rest 0.235/0.205/0.162), but the library material in
  u3_props exposes the input as one scalar. Fix is an asset session
  (Blender): re-expose per component through Combine Color, like the other
  274 multi-component groups. Registered as U3-SHEEN-HEAD-EXPOSE. Not fixed
  here (no Blender in this job).
- `arrows.overlap_episodes` TODO: scoped to [] automatically (all map-arrow
  overlaps are `timing: static`: canoe/kayak ×0.826, houseboat/speedboat
  ×0.627). The Q4 overlap taste decision (chunk 5, ~1:48) is still Hadi's;
  static shrink is what spec currently declares.
- `camera.proof.worst_px` and `u3-hide-render.intended_diff_frames`
  TODO_DUMP:roundtrip are POST_BUILD rows, exempt by chunk_scope; written
  after a build, not gaps.
- Leaders in range need compare declarations before c04 compare can pass:
  see §3 proposal (leader-rig-ends objects empty; v6 `Leader | carrack`,
  `Leader | houseboat`, `B035 | Tether` in neither replaced_by nor
  built_names).

## 2. Cut re-snap (done, `draft/u3/chunks.json`)

- c04/c05 cut 2948/2949: already exactly still in v6 (max matrix/colour
  diff into 2949 = 0, no presence change). Unchanged.
- c05/c06 cut was 3470/3471, crossing projection-mark motion 3463–3478
  (max diff into 3471 = 0.096). Re-snapped to **c05 end 3461 / c06 start
  3462**: frames 3461–3462 exactly identical (diff 0), the mark grow stays
  whole in c06 with B035 (take starts 3476). Draft counts now c04 254,
  c05 172, c06 209 (own first frame + global step-3 grid; verified
  `python3 draft/draft_core.py --frames 4084 range u3 c06` → 3462 4084,
  blender-args `-f 3462 -s 3463 -e 4084 -j 3 -a`).

## 3. Intended differences (proposal, not applied)

U3-NO-ZAXIS-LEADER owned `spec/intended-differences.json` throughout, so
fills are in `intended-differences-proposal.json` beside this report.
Headline: **emphasis-on-word, exit-shrink-14f and text-face-constraint are
declared but not built** — spec anim rows still source=v6 (Flash keys
2964–2965, Tag SIZE/EARLIER baked rotation, Fleet exits at v6 lengths).
Filling objects[] before building would exempt presence for objects that
match v6. Proposal gives derived objects + narrowed spans per entry, to be
applied by the job that builds each change, then re-pin. text-face spans
84–1375: nothing in c04–c06. leader-rig-ends objects (3 kept leaders,
2541–4084) must be filled by the c04 builder or compare matrix-judges the
leaders against unmatched v6 names.

## 4. Story order + leader rule, frames 2189–4084 (Hadi Dec 26 01:02/01:05)

Transcript: locked beats B030–B036 (cut17-prep Transcript.md); take frames
from spec/sound.json. First-drawn census: 189 rendered objects first appear
in range (census.json `first_drawn`), grouped below.

Leaders (v6 dump counts over each leader's life in range):
- `Leader thread | carrack` 2541–4084, `Leader thread | houseboat`
  2561–4084, `B035 | Copper line` 2570–4084: **0 boat shapes, 9–12 word
  labels** on screen. Keep — exactly Hadi's many-word-labels case.
- No other leader/thread/tether drawn in range. Galleon leader ends 2469
  in v6 and is already removed by the lines fix.
- **Flag for Ravi/Hadi:** houseboat/speedboat fleet models return
  (`Fleet | Houseboat` 3246–3643, `Fleet | Speedboat` 3274–3643, B034
  "Look at houseboat and speedboat") while their leader threads and all 12
  word labels stay on screen. The 12-label ambiguity that justifies the
  threads is unchanged, but shape+word are both visible for those two
  boats 3246–3643. Keep or drop those two threads for that stretch is a
  judgement call, not settled by the rule as stated.

Grid/axes: `Grid • divisions` drawn 98–4084, XY only in GEN (spindle
removed by lines fix). Nothing in c04–c06 introduces the third direction:
B035.1 "speed needs its own direction, perpendicular to both. Can you find
it?" is the tease; no SPEED axis label, no Z element first-appears in
range. Correct as built.

First appearances vs narration (all introduced, three mild anticipations):
- 2206/2238, 2419/2440 projection marks — B030 size/history drops. OK.
- 2471 word tags (galleon/yacht/runabout), 2489 canoe/kayak, 2500–2567
  seven new boats arrow+tag+pin — B031 "Let's add a few more vessel
  words" (take 2483). Tags start 12f before the take; anticipation, flag.
- 2951 viewfinder corners + "01", 2965 flash/shutter — B033 "Let's keep
  that picture for later" (take 2961). Viewfinder 10f early; flash timing
  is audit row U3-57, already Hadi's call.
- 2977 photo print — after shutter, on "keep that picture". OK.
- 3246/3274 fleet models — B034 names them. OK (thread flag above).
- 3463 projection marks — 13f before B035 take (3476), in the pause after
  B034's question. Anticipation, flag.
- 3656 readout [6, 2] — B035 slide passage. OK.
- 3926 shimmer bead on speedboat arrow — B035.1 "Can you find it?"
  emphasis. OK.

## Limits

Dry run never evaluates matrices (fakes are identity): composition/camera
proof still needs the Blender build. Census counts Model | */Word | *
names only; fleet models counted separately above. Emphasis/exit/text-face
objects derived from audit rows + dump spans, not from a built change.
