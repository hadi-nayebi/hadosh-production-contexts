# COMPARTMENTS — schema for unit files, audio + visual together (compartments/3)

> **v3 (2026-12-14 14:1x EST, Hadi 13:56): compartments follow the STORY hierarchy, not the layer type.**
> ONE FILE PER UNIT holds the unit level and its beats; each beat holds its speech audio block with the
> words INLINE, its SFX and its visual layers together. Background lives at unit level (a beat overrides only
> when it changes). Music is ONE continuous film-wide track at video level (root), anchored to unit/beat
> openings, ducking derived. Anchors resolve only inside the unit file. No separate visual file, no onset
> files, no stretch files. Placement table + file rule: `COMPARTMENT_HIERARCHY.md`. Everything below about
> the timing chain (v2), layers, camera, variants, provenance and the resolver still holds INSIDE the unit file;
> where it says `visual/unit-NN.visual.json` or "exactly one background per beat", v3 supersedes it.
>
> ```jsonc
> // section-zero/unit-05.json                                   (one file = one unit)
> {"schema": "compartments/3",
>  "unit": {"id": "unit-05",
>   "visual": {"src", "grammar", "material", "camera_rig", "grade"?,      // unit defaults
>              "background": {"asset": "computer-void", "src"},           // ONE, unit level
>              "assets": {id: {path, sha256}},                            // unit-only assets
>              "carry_in", "carry", "carry_out", "nodes"},                // spans anchored ["@Bxxx", off]
>   "sfx": [{"id", "asset", "at": ["@B050", 0.0] | {"word": "B050.w03", "off"}, "src"}],   // cross-beat SFX
>   "beats": [
>    {"id": "B049",
>     "audio": {"take", "take_sha256", "take_dur_s", "lead_s", "tail_s", "pause_after_s",
>               "transcript", "words": {"take_sha256", "method", "items": [{"id", "w", "t0", "t1"}]}},
>               // or {"silent_s": n}; words INLINE (written here by visual_audio_block.py), never words_ref
>     "sfx": [{"id", "asset", "at": {"word": "B049.w03", "off": "std:cut-on-word"}, "gain_db", "src"}],
>     "visual": {"src", "background"?  /* only when it CHANGES */, "camera", "layers", "choreography",
>                "variants", "active_variant"}}]}}
>
> // section-zero root                                             (video level)
> {"schema": "compartments/3",
>  "video": {"units": [{"id": "unit-01", "include": "section-zero/unit-01.json"}, ...],   // order + includes
>            "music": {"asset": "workshop-score", "track": "continuous", "gain", "ducking": "derived-from-speech",
>                      "anchors": [{"at": "@B049", "bar": 9}, ...], "src"},              // openings only
>            "master": {"lufs": -14, "true_peak_dbtp": -1, ...},
>            "standards": "plans/context/standards/TIMING_STANDARDS.json",
>            "assets": {...}, "grade": {...}}}
> ```
>
> **Timing authority = the generic core** (Hadi 14:12): `plans/core/compartments/` (README there) checks the
> internal-consistency rule — every time is a number inside its own container or a pointer to a timed element
> in the same unit file (pointers may cross beats inside the unit; the resolved time must land in the owner's
> container) — with 25 checks / 43 synthetic planted tests and JSON-line findings; `check_all.py --config
> plans/context/compartments.config.json` runs it over the whole video. This file's validator is the Section
> Zero PROFILE on top (layer roles, materials, src resolution).
>
> v3 refusals added to every v1/v2 refusal that still applies (selftest 62/62): anchor into another unit file
> (word / unit span / unit sfx / `unit-NN:` ref), per-beat music, music as an sfx item, unit-level music, word
> table outside its beat audio block (beat.words / words_ref / unit onsets), duplicated audio block (copy in the
> visual / unit `audio_runs` clip list / one take in two beats), beat repeating the unit background, beat
> without an audio block, more than one unit in a unit file, sfx with unknown asset, sfx in film seconds; at
> root: unit included twice, beats at video level, music anchored to a word, music in film seconds, stored
> ducking keys, music split into tracks. v1/v2 docs still read with a WARNING; convert with
> `to_compartments3.py <legacy.json> --out <file> [--gen-audio]`.

## v2 text (timing chain; still valid inside the unit file)


> v2 (2026-12-14 13:5x EST, Hadi 13:34–13:35): the TIMING CHAIN. The audio is the only stored time source;
> every visual event is `{anchor, off}` — anchor = a word in this beat's audio, the beat opening, the voice
> end, or another visual event; `off` = a number or a named standard. See § Time and CHANGELOG at the end.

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

The beat's length and word table are NOT in the visual block. They live in the beat's **audio
subcompartment** (v2), the one place film time is sourced:

```jsonc
"audio": {                                       // generated by plans/context/visual_audio_block.py
  "take": "assets/audio/voice/placeholder-ravi/B049_ravi.wav",
  "take_sha256": "<sha256 of the take file, computed>",
  "take_dur_s": 8.444833,                        // measured from the file
  "lead_s": 0.25, "tail_s": 0.2,                 // layout VALUES (same as unit compartment timing)
  "pause_after_s": 0.0,                          // optional; gap before the next beat opens
  "transcript": "Remember this photograph? …",
  "words": {"take_sha256": "<same sha>",         // the table names the take it was made from
            "method": "faster-whisper base.en word timestamps …",
            "items": [{"id": "B049.w01", "w": "Remember", "t0": 0.0, "t1": 0.56},   // TAKE-local seconds
                      {"id": "B049.w03", "w": "photograph?", "t0": 0.8, "t1": 1.14}]}
}
// or "words_ref": "<file with the same {take_sha256, method, items}>" instead of inline "words"
// silent beat: "audio": {"silent_s": 2.5}   (alias hold_s)
```

Derived (never stored): beat length = `lead_s + take_dur_s + tail_s` (silent: `silent_s`); word onset in
the beat = `lead_s + t0`; voice end = `lead_s + last t1`. ERRORS: no `take_sha256`; the word table's
`take_sha256` ≠ the take's (timings made from another take); the take file's real sha256 ≠ `take_sha256`
or its measured length ≠ `take_dur_s` (checked whenever the file is reachable, `VC_TAKE_ROOT`); a word onset
outside the take. A word END past the take end is a WARNING and is clamped. So a take swap (clone voice at
the final run, a retake, a silent placeholder of the right length) = regenerate one audio block; every
visual in the beat re-times by calculation, and nothing else changes. v1 docs without an audio block still
read the external `audio/onsets/<beat>.json` table (WARNING under /2: no take sha).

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
                      {"at": {"word": "B049.w03", "off": "std:camera-settle-before-word"}, "pose": "low-oblique"}]},
  "choreography": {"idea": "first print's arrows come out", "move": "push",
                   "why": "the object turns into its abstraction on screen", "src": "VISUAL_GRAMMAR_STANDARD.md"},
  "layers": [
    {"id": "arrow-set-boats", "role": "element", "asset": "arrow-set-boats",
     "time": [{"word": "B049.w05", "off": "std:anticipate-lead"}, "carry"],
     "entry": {"kind": "extract"}, "why": "arrows lifted from the photo", "src": "PDF v7 P101"},
    {"id": "flip-glow", "role": "motion",                       // event-to-event: 0.3 s after the camera settles
     "time": [{"ref": "camera.key:1", "off": "std:follow-through-gap"}, {"word": "B049.w09", "off": "std:land-on-word"}],
     "why": "glow follows the camera settling", "src": "PDF v7 P101"},
    {"id": "pulse-canoe", "role": "pulse", "at": {"word": "B049.w05", "off": "std:pulse-peak-lead"},
     "time": [{"word": "B049.w05", "off": "std:pulse-peak-lead"}, 7.0], "src": "standards/TIMING_STANDARDS.json"}],
  "active_variant": "A",
  "variants": {"A": {"end_state": {"camera": "low-oblique"}},
               "B": {"inherits": "A", "camera": {"move": "orbit", "keys": [{"at": 0.5, "pose": "3/4"}], "src": "alt"},
                     "end_state": {"camera": "low-oblique"}}}
}
```

### Time — the timing chain (v2): every event = {anchor, off}
Every time in a visual block (layer `time[0]`/`time[1]`, layer `at` = peak, camera key `at`) is one of:
- `n` (number) = beat opening + n seconds, in `[0, derived beat length]`;
- `{"word": "<beat>.wNN", "off": o, "edge": "onset"|"end"}` = a word in THIS beat's audio subcompartment
  (default edge onset);
- `{"voice_end": true, "off": o}` = the end of the beat's speech (v1 `{"voice_end": s}` still read);
- `{"ref": "<node>.<point>", "off": o}` = ANOTHER visual event; `<point>` = `start` | `end` (layer
  `time[0]`/`time[1]`) | `peak` (layer `at`) | `key:n` (camera key n; node `camera`). A ref stays inside the
  beat, or reaches a node declared in `unit.visual.carry` whose span covers this beat;
- `"carry"` as a layer's out-time = continues into the next beat(s) under a unit `carry` declaration
  (a chain may not END on "carry": it has no time).

`o` = a number (seconds) or `"std:<name>"` from `plans/context/standards/TIMING_STANDARDS.json`. The key is
`off`, never `offset` (`offset` stays a refused stored-time key).

**Named offset standards** (`standards/TIMING_STANDARDS.json`, each with its source): `pulse-peak-lead`
−0.02, `land-on-word` −0.02, `cut-on-word` 0.0, `anticipate-lead` −0.25, `follow-through-gap` +0.3,
`camera-settle-before-word` −0.10. The sync values sit inside ITU-R BT.1359-1 / EBU R37 audio-video sync
tolerance (picture slightly ahead of sound is the direction viewers tolerate); the motion values come from
the animation principles of anticipation / follow-through (Thomas & Johnston 1981) and Hadi's own 0.3 s
example. Change a value there once → every event that names it re-times on the next resolve (selftest
proves it). A word-linked event with a bare number or no `off` = WARNING (name its standard).

Example (Hadi 13:34): in Unit 1's opening the page flip lands on "every" — in the audio that word is
`B002.w05` ("Suppose I gave you every word in English…", onset table B002). The flip and what follows it:
```jsonc
{"id": "page-flip", "role": "motion",
 "time": [{"word": "B002.w05", "off": "std:anticipate-lead"},      // starts 0.25 s before "every"
          {"word": "B002.w05", "off": "std:land-on-word"}]},        // lands 20 ms before "every"
{"id": "page-glow", "role": "motion",
 "time": [{"ref": "page-flip.end", "off": "std:follow-through-gap"}, // 0.3 s after the flip lands
          {"voice_end": true, "off": 0.0}]}
```
Swap B002's take → its audio block (and the word table's t0 for w05) is regenerated → flip and glow move
with "every", no visual edit. (Unit 1 keeps `legacy_picture` until its conversion row; this is the form
that row writes.)

**Chain errors (validator):** CYCLE (a point reaches itself), DANGLING (node/point does not exist), ref into
ANOTHER beat that is not a declared carry, chain that does not terminate at a word / beat open / voice end
(ends on "carry"), unknown `std:` name, a resolved time outside the beat.

### Resolver (generic; the player implements exactly this — row 51645)
Inputs: ordered beats, each with its audio subcompartment and visual block; the standards table.
1. Beat openings: `open(b0) = 0`; `open(b[i+1]) = open(b[i]) + len(b[i]) + pause_after_s(b[i])`, where
   `len = lead_s + take_dur_s + tail_s` (silent: `silent_s`). Units are concatenated the same way. (The
   live film keeps its layout values in the unit compartment; the player reads them from there.)
2. Base points per beat: `open`, `word(id).onset = open + lead_s + t0` (`.end` = `+ t1`, clamped to the take),
   `voice_end = open + lead_s + max t1`.
3. Event points: every layer `start`/`end`/`peak` and camera `key:n` is an expression over a base point or
   another event point plus `off` (std names looked up first). Evaluate by depth-first memoised recursion
   (equivalently Kahn's topological sort, ties in declaration order): a point already on the current path
   = cycle → refuse; a missing point = refuse. Result: `t = anchor_time + off`.
4. Variants: resolve the merged active variant as its own point set (A/B never shares memoised points).
5. Pure function of (audio blocks, layout values, visual blocks, standards): same inputs → same times, no
   wall clock, no Section-Zero names. `validate_visual_compartments.py --resolve <file>` prints the result
   (reference implementation `UnitResolver`).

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
- v3 (supersedes the line below): authored and applied in ONE place, the unit file
  `section-zero/unit-NN.json` on staging (stage_writer), schema compartments/3, validator exit 0 required.
  Until a unit's C3-MIGRATE row lands, a draft unit file may be authored at
  `plans/context/compartments/unit-NN.json` (same schema, same file name), never a `.visual.json`.
- (v1/v2, retired by v3) Authored now: `plans/context/visual/unit-NN.visual.json`, one per unit, validated by
  `validate_visual_compartments.py` (exit 0 required for any row to count).
- Applied: the same blocks are written into the scene unit compartment (`unit.visual`, `beat.visual`) on
  staging through `stage_writer.py`; the generic player maps `background`/`layers`/`camera` onto its existing
  generic node types (image, space3d, tracks) — a generic loader change, nothing Section-Zero-specific in
  HTML. That mapping + wiring this validator into `tools/validate_compartments.py` are follow-up rows below.

## Planted validator proof (v2 run 2026-12-14 13:5x EST; v1 was 23/23 at 13:2x)

`python3 plans/context/validate_visual_compartments.py --selftest` (first error of each plant trimmed):
```
PASSED  good unit-05 sample: 0 errors []
PASSED  chain resolution: camera.key:1=0.75 flip-glow.start=1.05 pulse-canoe.peak=1.43
PASSED  audio swap re-times chained visuals: flip-glow.start 1.05 -> 1.55 (word table +0.5 s, no visual edit)
PASSED  one standard edit re-times its events: pulse-canoe.peak 1.43 -> 1.4
REFUSED absolute film time in a layer
REFUSED stored start key in a layer
REFUSED missing src on a layer
REFUSED missing src on the beat visual
REFUSED element outlives its beat without carry_over
REFUSED "carry" layer not declared in unit carry
REFUSED unknown asset id
REFUSED variant without end_state
REFUSED variant end_state differs (rejoin pop)
REFUSED variant inherits unknown
REFUSED word id not in this beat's word table
REFUSED camera without beat-local keys
REFUSED camera key in film seconds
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
REFUSED timing chain cycle (flip-glow.start <-> pulse-canoe.start)
REFUSED dangling ref (node does not exist)
REFUSED ref to a node in another beat (not carried)
REFUSED word table made from a different take (sha mismatch)
REFUSED unknown named standard
REFUSED chain does not reach audio (ends in "carry")
REFUSED audio subcompartment without take sha
REFUSED ref chain resolves outside the beat
REFUSED src typo'd path
REFUSED src missing PDF panel
REFUSED src missing panel in a range/list
REFUSED src PDF version with no desc file
REFUSED src missing #Bxxx anchor
REFUSED src missing bare-stem anchor
REFUSED src typo'd bare filename
OK: good sample passes, chain/swap/std checks pass, 38/38 planted bad samples refused
```
31 = the 23 v1 plants (all still refused) + 8 v2 timing-chain plants; the 7 `src …` plants were added by
row 51605 VC-SRC-RESOLVE in the same window. Positive checks: chain resolution, an audio swap (word table
+0.5 s, no visual edit) moves the chained glow +0.5 s, one standard edit moves every event naming it.

Real-data check, Noema's landed skeleton `plans/context/visual/unit-05.visual.json` (still /1, 11 beats)
under the v2 validator: **0 errors, 11 warnings** (1 "upgrade to /2", 10 camera keys with bare `-0.02` →
`std:camera-settle-before-word`/`std:pulse-peak-lead`); upgrade ordered to Noema (audio blocks + std names).

Real-data check (v2): `plans/context/visual/samples/unit-05.v2-skeleton.json` = Unit 5, 11 beats, audio
blocks generated by `visual_audio_block.py --unit unit-05` from the live takes (sha256 computed from each
wav, length measured; B049.1 silent 2.5 s), void background per beat, camera key on each beat's first word
via `std:camera-settle-before-word`, and in B049 a word+std reveal, a `ref` glow chained to the camera
settle (+0.3) and a std pulse on "photograph?". Result: the chain resolves (B049 camera.key:1 0.95 s,
reveal-glow.start 1.25 s, pulse peak 1.03 s) and **6 ERRORS that are real data defects, not schema faults**:
the onset word tables place 6 word ONSETS past the end of their take (B053.1 w51–w52, B054 w24, B055 w71,
B056 w24–w25; 8 more word ends overrun, warned). Cause per the onset file's own method line: a per-take
shift anchoring the first word to the first sample above −35 dBFS is applied to every word, so the tail
words slide past the file end. Any pulse anchored to those words would point outside the audio. Fix
belongs to the onset generator (regenerate per take), not to the visual layer.

## Rows (minted this run; none waits on AUDIO-BASE-100)
| Row | Id | Lane | Tier | Target |
|---|---|---|---|---|
| 51101 | VC-SKEL-U01 | noema | T0 | compartments/unit-01.json (compartments/3; was visual/unit-01.visual.json, now the converter input) (legacy_picture, workshop) |
| 51154 | VC-SKEL-U02 | noema | T0 | compartments/unit-02.json (compartments/3; was visual/unit-02.visual.json, now the converter input) |
| 51207 | VC-SKEL-U03 | noema | T0 | compartments/unit-03.json (compartments/3; was visual/unit-03.visual.json, now the converter input) |
| 51260 | VC-SKEL-U04 | noema | T0 | compartments/unit-04.json (compartments/3; was visual/unit-04.visual.json, now the converter input) (b036-world) |
| 51048 | VC-SKEL-U05 | noema | T0 | compartments/unit-05.json (compartments/3; was visual/unit-05.visual.json, now the converter input) (computer void first) |
| 51313–51525 | VC-CHOREO-U01..U05 | noema | T1 | visual blocks inside the same compartments/unit-NN.json; depends_on the unit's skeleton row only |
| 51565 | VC-WIRE-VALIDATOR | learning | T1 | tools/validate_compartments.py calls the generic core plans/core/compartments/ + test |
| 51605 | VC-SRC-RESOLVE | learning | T1 | src resolves (file/anchor/panel), planted typos refused |
| 51645 | VC-PLAYER-MAP | learning | T1 | generic loader reads compartments/3 unit includes; resolver = core, identity <=1 ms |
| 51685 | VC-CARRY-INVENTORY | context | T1 | visual/CARRY.md cross-unit carry contract U1–U14 |

### compartments/3 rows (C3-HIER-1414, 2026-12-14)
| Row | Id | Lane | Tier | Target |
|---|---|---|---|---|
| 52727 | C3-ONSET-DRIFT | learning | T0 | visual_audio_block.py writes take-local words INTO beat.audio; U5 C02/C03 -> 0 |
| 52647, 52767, 52807, 52847, 52887, 52927, 52967, 53007, 53047, 53087, 53128, 53169, 53209, 53249 | C3-MIGRATE-U01..U14 | dispatcher | T1 | work/c3-staging/system/scenes/section-zero/unit-NN.json via stage_writer; 1 ms identity; scene_load.js |
| 53289 | C3-ROOT | dispatcher | T1 | staging root = video level, unit includes, one music track |
| 53329 | CHECK-LOOP | reviews | T0 | check_all.py -> one fix row per finding class -> rerun to 0 |
Units 6–14 skeletons follow the same recipe from their PDFs (minted as each PDF reaches its 80% stamp; Unit 7 next).

## CHANGELOG
- 2026-12-14 14:1x EST — **compartments/3, story hierarchy** (Hadi 13:56: compartments are nested story
  sections video → unit → beat, "doesn't necessarily means many different files"; one file per unit, its beats
  self-consistent; borrowers live in the same file; music at unit/video level, never per beat; plus one
  continuous film-wide music track). Unit file = unit + beats; beat = audio block (words inline) + sfx +
  visual; background at unit level, beat override only on change; root = video level (order + includes +
  music + master + standards + assets + grade) with `validate_root`; 24 new planted refusals (62/62);
  `to_compartments3.py` converter; real Unit 5 v2-skeleton converted → only the 6 known onset-drift errors,
  27 resolved event points identical to the v2 form (max diff 0 s). Placement table: COMPARTMENT_HIERARCHY.md.
- 2026-12-14 13:5x EST — **visual-compartments/2, timing chain** (Hadi, main chat 13:34–13:35: "the only
  source of time is the audio"; every visual event = anchor + offset; anchors = word / beat opening / voice
  end / another visual event; offsets = named standards changed in one place; compiler resolves the chain
  from the beat opening; Unit 1 page flip points to the word "every" + a standard offset). Added: beat
  audio subcompartment (take, take_sha256, take_dur_s, layout values, transcript, take-local word table
  carrying its own take_sha256); `ref` event-to-event anchors with cycle / dangling / other-beat /
  no-termination refusal; `off` = number | `std:<name>`; `standards/TIMING_STANDARDS.json` (6 standards,
  sourced); generic resolver spec + reference `UnitResolver` + `--resolve`; `visual_audio_block.py`
  generator; 8 new planted tests (31/31 with v1's 23; 38/38 with 51605's src plants). v1 docs still
  validate (WARNING). Rows 51645 VC-PLAYER-MAP and 51565 VC-WIRE-VALIDATOR re-scoped to v2.
- 2026-12-14 13:2x EST — visual-compartments/1 (Hadi 13:13): unit/beat visual compartments, 23/23 plants.
