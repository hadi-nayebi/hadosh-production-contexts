# VISUAL COMPARTMENTS — schema for the visual layer (visual-compartments/1)

Source: Hadi, main chat 2026-12-14 13:13 EST: build the visual layer's JSON compartmentalization now,
the same way the audio layer was compartmentalized ("spending time to improve your compartmentalization
schema and reasoning and rationale for audio… now going to visual layer, those are the jobs that you can
already do"). This is STRUCTURAL work every visual job builds on; it waits on nothing (AUDIO-BASE-100 is
not a gate for it: Hadi 13:04/13:13 — ear checks go to the final run, a placeholder of the right length is
enough to build on).

Builds on: `JSON_COMPARTMENTS.md` (beat-compartments/1, the audio/timing schema, landed 2026-12-13 v99),
its red-team table `JSON_COMPARTMENTS_REDTEAM.md` (classes 1–32), the v2 proposal in that file (row 39651,
Gemini V4 §6: variants/inherits/end_state, carry_over, unit asset manifests), `LAYER1_BACKGROUND.md`
(base scene per unit), `units/VISUAL_GRAMMAR_STANDARD.md` (Unit 5 v6f grammar = standard for all units),
`units/VISUAL_NARRATION_STANDARD.md`, and the approved PDFs' choreography pages
(`units/unit-05/CHOREOGRAPHY_v7.md`, `units/unit-0N/CHOREOGRAPHY_INTENT.md`, `VISUAL_NARRATION_v*.md`).

Validator: `plans/context/validate_visual_compartments.py` (selftest below). Rule of this file, same as the
audio red team: every mistake class is prevented by STRUCTURE where possible and backed by a deterministic
validator ERROR proven with a planted bad case. A prose rule is not a prevention.

## The model in one picture

```
film  = ordered units                          (root; no unit start stored)
unit  = visual defaults + asset registry + carry contract + cross-beat spans
beat  = ONE closed visual compartment, beat-local time from 0 to the beat's DERIVED length
          background (exactly one)  -> environment -> elements -> motion -> pulses
          camera (beat-local keys)   choreography (idea, move, why)   variants A/B (end_state)
          src on every block -> approved PDF panel + visual-narration line
```

The beat's length and word table are NOT in the visual block. They come from the audio layer
(derived: lead + longest-mode take + tail / hold; word ids from the take's onset table,
`plans/context/audio/onsets/<beat>.json`). So a take swap (clone voice at the final run, a retake, a
silent placeholder of the right length) moves every visual inside the beat with it, and nothing else.

## Unit level — `unit.visual`

```jsonc
"visual": {
  "src": "plans/context/units/unit-05/CHOREOGRAPHY_v7.md",       // the decision (approved PDF choreography)
  "grammar": "plans/context/units/VISUAL_GRAMMAR_STANDARD.md",
  "material": "wire",                    // sticker | solid3d | glass | wire  (MATERIAL_PROGRESSION.md)
  "palette": {"canoe": "#d9822b", "yacht": "#3a7bd5"},   // one colour map per unit; same word = same colour
  "camera_rig": {"lens_mm": 35, "default_move": "push", "ease": "smooth"},
  "assets": {                            // registry: beats reference ids only
    "computer-void": {"path": "assets/computer/void.png", "sha256": "afc5c7a8…"}},
  "carry_in":  [{"node": "kept-photos", "state": {"visible": true, "pose": "stacked"}}],
  "carry":     [{"node": "arrow-set-boats", "from": "B049", "until": "B056", "src": "CHOREOGRAPHY_v7 persist"}],
  "carry_out": [{"node": "marker", "state": {"visible": true}}],
  "nodes":     [{"id": "boatness-tag", "time": [["@B055", 3.2], ["@B056", 8.0]], "src": "PDF v7 P134"}]
}
```

| Rule | Why (what it makes impossible) |
|---|---|
| `material` is one of four values | Material progression (stickers → 3D → glass → wire) is a unit decision, not per-element taste; a unit cannot drift into a fifth look. |
| Assets live in a per-unit registry with measured `path` + `sha256`; beats use ids | Class 12 (missing/renamed asset) and the "which file is this?" problem: one registry line changes the file everywhere it is used. A unit folder can be borrowed by another producer with its manifest intact (v2 B5). |
| `carry_in` must equal the previous unit's `carry_out` (node + state) | Objects that cross a unit boundary (the two kept photographs U4→U5, the marker U5→U10) arrive exactly as they left: no pop, no silent re-creation. |
| A node that spans beats is declared in `carry` (from, until), and the until-beat has the layer that ends it | Class 20 (frozen B039 map bleeding under the rest of the film): persistence is an explicit, bounded decision, never a default. |
| Unit spans are anchored `[["@Bxxx", off], ["@Byyy", off]]` | Class 2/7: a cross-beat move can never be written in film seconds, so inserts, retakes and pauses cannot strand it. |

## Beat level — `beat.visual`

```jsonc
"visual": {
  "src": "unit-05 PDF v7 P101 + VISUAL_NARRATION_v7.md#B049",
  "background": {"asset": "computer-void", "src": "LAYER1_BACKGROUND.md unit 5"},     // exactly one
  "camera": {"move": "push", "src": "unit-05 PDF v7 P101",
             "keys": [{"at": 0.0, "pose": "top-down"},
                      {"at": {"word": "B049.w03", "off": -0.02}, "pose": "low-oblique"}]},
  "choreography": {"idea": "first print's arrows come out", "move": "push",
                   "why": "the object turns into its abstraction on screen", "src": "VISUAL_GRAMMAR_STANDARD.md"},
  "layers": [
    {"id": "arrow-set-boats", "role": "element", "asset": "arrow-set-boats",
     "time": [1.7, "carry"], "entry": {"kind": "extract"}, "why": "arrows lifted from the photo", "src": "PDF v7 P101"},
    {"id": "pulse-canoe", "role": "pulse", "at": {"word": "B049.w05", "off": -0.02},
     "time": [{"word": "B049.w05"}, 7.0], "src": "pulse rule (stressed syllable −20 ms)"}],
  "active_variant": "A",
  "variants": {"A": {"end_state": {"camera": "low-oblique"}},
               "B": {"inherits": "A", "camera": {"move": "orbit", "keys": [{"at": 0.5, "pose": "3/4"}], "src": "alt"},
                     "end_state": {"camera": "low-oblique"}}}
}
```

### Time — three forms only, all relative to the beat
- a number = beat-local seconds in `[0, derived beat length]`;
- `{"word": "<beat>.wNN", "off": s}` = a word in THIS beat's onset table (speech-coupled events: pulses,
  reveals that land with a word, camera turns on a word — class 26/29);
- `{"voice_end": s}` = relative to the end of the beat's speech.
- `"carry"` as a layer's out-time = continues into the next beat(s) under a unit `carry` declaration.

Any stored/absolute key (`start`, `end`, `film_s`, `at_s`, `duration_s`, `dur_s`, `offset`, `time_shift`,
`clock`) anywhere in a visual block = ERROR. **Why:** the 1:24 drift bug and the 16 s B036 wrapper both came
from storing the same moment twice in film seconds. A visual compartment physically cannot hold a film time,
so audio changes, A/B options and inserts can never desynchronize picture from voice.

### Layer order (z and build order are the same list)
`background (exactly 1) → environment → element → motion → pulse`. The validator refuses a layer listed
after a higher role, two backgrounds, or a beat with none. **Why:** Hadi's build order (void background
first, then elements one atomic job at a time, then animation) becomes the data order, so each atomic job
appends to one slot and a reviewer can see which layer a job touched. A beat with no background is the
"black hole / frozen leftover" class; every beat names its base scene.

### Camera
A camera block is `move` (push | pull | orbit | hold | ride | pan | tilt | rise | drop | cut) + beat-local
`keys`. No keys = ERROR. A move that crosses beats is a unit span. **Why:** the grammar's "one continuous
move per idea, one speed" needs moves as data a validator can see; and a camera defined only by a rig with
no keys is the B036 "no camera move" failure (Hadi 2026-12-11 08:59).

### Choreography metadata
Each beat (and each element/motion layer as `why`) states the idea, the move and why it serves the
transcript, with `src` to the approved PDF's choreography/visual narration. **Why:** this is the PDF's
visual narration made machine-readable, so an approved PDF is traceable value by value into JSON (North
Star: every value traceable to its decision), and fresh checks can test the grammar per beat.

### Entry / exit vocabulary
`fade | grow | draw | extract | slide | pop | morph | carry | cut`. **Why:** grammar rules ("objects turn
into their abstraction on screen, no flips"; "dot grows into the first image") are only checkable when the
transition is a named value instead of buried keyframes.

### A/B variants
Variants are siblings inside the beat; `inherits` deep-merges with per-key replace; every option declares
`end_state`, and all options of a beat must end in the same `end_state`. Each option is re-validated as a
full compartment. **Why:** red-team classes 8/31 — an A/B option can never shift later beats or pop at the
rejoin, so A/B is first-class and never blocks building (defaults play).

### Provenance
`src` is required on the beat visual, background, camera, choreography, every layer, every unit span and
carry. **Why:** North Star — a value without its decision cannot be scrutinized or changed atomically.
Follow-up row resolves `src` (file/panel exists), not just presence (gap named in JSON_COMPARTMENTS.md).

## Ownership and split beats
A beat lives in exactly one unit compartment (class 9; duplicate ids across units = ERROR). B009, B021 and
B036 are split by sentence between two unit PDFs: the beat is owned by the unit where it starts (U1 owns
B009, U2 owns B021, U3 owns B036); the next unit's PDF material for sentence 2 is written in that same beat
compartment with `src` pointing to the next unit's PDF panel and its time anchored to the first word of
sentence 2 (`{"word": "B009.wNN"}`).

## Units 1–4 (legacy picture) vs 5–14
Units 1–4 already have their picture in the legacy root composition (reached per beat via `timing.src`).
Their skeleton visual compartments record the approved picture as data (background = the workshop base
scene, camera move, elements, choreography from the approved PDF narration) with `legacy_picture: true`,
so the decision layer exists and is checkable now; converting the legacy root tree into these compartments
(v2 B1) is a separate per-unit row and must not change a frame (approved PDFs). Units 5–14 have no picture
yet: their compartments are the build spec, background = computer void (LAYER1_BACKGROUND.md; Unit 14 =
workshop room + table).

## Where it lives and how it reaches the film
- Authored now: `plans/context/visual/unit-NN.visual.json`, one per unit, validated by
  `validate_visual_compartments.py` (exit 0 required for any row to count).
- Applied: the same blocks are written into the scene unit compartment (`unit.visual`, `beat.visual`) on
  staging through `stage_writer.py`; the generic player maps `background`/`layers`/`camera` onto its existing
  generic node types (image, space3d, tracks) — a generic loader change, nothing Section-Zero-specific in
  HTML. That mapping + wiring this validator into `tools/validate_compartments.py` are follow-up rows below.

## Planted validator proof (run 2026-12-14 13:2x EST)

```
PASSED  good unit-05 sample: 0 errors []
REFUSED absolute film time in a layer: … time 346.3 outside the beat [0, 6.600]
REFUSED stored start key in a layer: … "start" is a stored/absolute time key
REFUSED missing src on a layer: … no src
REFUSED missing src on the beat visual: … visual has no src
REFUSED element outlives its beat without carry_over: … (9.5 > 6.600); end it in-beat or mark "carry"
REFUSED "carry" layer not declared in unit carry
REFUSED unknown asset id: … 'arrow-set-houses' (not in unit/global registry)
REFUSED variant without end_state
REFUSED variant end_state differs (rejoin pop)
REFUSED variant inherits unknown
REFUSED word id not in this beat's onset table: … B050.w03 not in this beat's word table
REFUSED camera without beat-local keys
REFUSED camera key in film seconds: … 335.0 outside the beat [0, 9.000]
REFUSED two backgrounds in one beat
REFUSED no background
REFUSED layer order broken (pulse before element)
REFUSED pulse on bare seconds
REFUSED carry_in != previous carry_out
REFUSED unit span anchored in seconds
REFUSED wrapper offset in a beat
REFUSED asset without sha256
REFUSED carry until-beat never ends the node
REFUSED material not in progression
OK: good sample passes, 23/23 planted bad samples refused
```
Real-data check: a Unit 5 skeleton (11 beats, void background, src per beat) validated against the real
onset tables (beat lengths 2.5–24.39 s, word tables 0–71 words) → 0 errors.

## Rows (minted this run; none waits on AUDIO-BASE-100)
| Row | Id | Lane | Tier | Target |
|---|---|---|---|---|
| 51101 | VC-SKEL-U01 | noema | T0 | visual/unit-01.visual.json (legacy_picture, workshop) |
| 51154 | VC-SKEL-U02 | noema | T0 | visual/unit-02.visual.json |
| 51207 | VC-SKEL-U03 | noema | T0 | visual/unit-03.visual.json |
| 51260 | VC-SKEL-U04 | noema | T0 | visual/unit-04.visual.json (b036-world) |
| 51048 | VC-SKEL-U05 | noema | T0 | visual/unit-05.visual.json (computer void first) |
| 51313–51525 | VC-CHOREO-U01..U05 | noema | T1 | same files; depends_on the unit's skeleton row only |
| 51565 | VC-WIRE-VALIDATOR | learning | T1 | tools/validate_compartments.py + test_compartments.py |
| 51605 | VC-SRC-RESOLVE | learning | T1 | src resolves (file/anchor/panel), planted typos refused |
| 51645 | VC-PLAYER-MAP | learning | T1 | generic player mapping, staging only, identity test |
| 51685 | VC-CARRY-INVENTORY | context | T1 | visual/CARRY.md cross-unit carry contract U1–U14 |
Units 6–14 skeletons follow the same recipe from their PDFs (minted as each PDF reaches its 80% stamp; Unit 7 next).
