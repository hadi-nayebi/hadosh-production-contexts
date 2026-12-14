# JSON COMPARTMENTS — the scene timing schema (beat-compartments/1, landed 2026-12-13)

Hadi 2026-12-13 15:58: *"is there an objectively correct way of compartmentalizing the JSON so these
problems are impossible?"* The problem: the same moment was stored many times as absolute film
seconds (beat start/end, clip time, a second per-voice-mode copy, music anchors…), inserts shifted
some copies and not others, and from 1:24 the Ravi voices ran 6–8 s ahead of the picture. This schema
makes that state **unwritable**: no field below the root can hold a film time.
Red-team classes 1–32: `JSON_COMPARTMENTS_REDTEAM.md`. Planted proof: `tools/test_compartments.py`.
Learning-lane structure study below (§ Findings) — its two "do not copy" warnings are honoured:
no stored duration (contra OTIO), no per-beat `from`/`playbackRate`/infinite layer (contra Remotion).

## The model (an edit decision list, like every NLE)

```
film  = ordered units     (root "units": order is the decision; no unit start is stored)
unit  = ordered beats     (beats [first, last]; ranges tile the film, checked)
beat  = a closed compartment (everything inside is beat-local seconds from 0)
```

**Film time is derived, never stored.** Beat start = sum of the durations of the beats before it.
The compiler derives it at load (`MuseScene.resolveSequence` in `compiler/v2/player.js`, Python twin
`system/capture/scene_sequence.py`, hooked into `resolveIncludes` / `scene_include.load`, so the live
launcher, audio pages and every tool see the same numbers). The only stored derived value is the root
`duration` cache, refreshed by `tools/sequence_cache.py`; the validator ERRORs if it disagrees.

## Beat timing — exactly one of three forms, duration always derived

```jsonc
"timing": { "src": [89.4158, 97.7818] }     // picture beat: legacy picture composition at
                                            // src[0] + local time, held at src[1]; dur = out − in
"timing": { "lead_s": 0.25, "tail_s": 0.2 } // spoken beat: dur = lead + longest-mode take + tail
"timing": { "hold_s": 2.5 }                 // silent beat
"timing": { …, "pause_after_s": 2.0 }       // a pause is a VALUE on the beat before it
```

No `start`/`end`/`duration_s`/`take_s` may be stored (validator ERROR). Swap in a longer clone take
and the beat grows; everything after it moves together — voice, picture, music anchors.

## Voice — one onset for every mode

```jsonc
{ "id": "voice-16", "beat": "B016", "at": 0.29,   // at = beat-local SPEECH onset (sync point)
  "asset": "size-voice",
  "voices": { "hadi_held": "size-voice",          // modes differ ONLY by asset id
              "ravi": { "asset": "ravi-b016", "gain": 0.871 } } }  // gain/fades/sourceStart/len ok
```

Every variant file is placed so its first spoken word lands on `at`:
`file start = beat start + at − (variant speech onset − sourceStart)`. In a lead/tail beat `at` is
derived (`lead_s + onset`) and must not be stored. A variant `time` field does not exist in the
schema — that copy was the 1:24 bug. Sound effects: `{beat, at}`, `at` = beat-local file start,
asset must be in root `sequence.sfx_approved`. Clip audio assets carry measured file properties
(`tools/audio_meta.py --write`): `dur_s`, `speech_s`, `sha256`; change the file without
re-measuring and the validator ERRORs. Takes are never stretched (`rate` ≠ 1 is an ERROR).

## Picture

- **Legacy composition** (root tree, cues, tracks, cameras, warps, signals, grade, spaces): a source
  composition on its own timecode, reached per beat via `timing.src`. Its internal times are source
  time, never film time; a pause in B016 holds the picture and shifts voice + picture together.
  Beats without `src` show **no** legacy picture (background only) — leftover visuals cannot bleed
  past their beat (frozen B039 is structural now). Its 6 legacy `clock` hold-wrappers are counted
  by the validator (INFO); new work never adds one.
- **New visuals** live in the compartment: `beat.visual.nodes` (beat-local, drawn only during the
  beat) or `unit.visual.nodes` (unit-local; cross-beat spans anchored to beats:
  `"time": [["@B036", 0.4], ["@B037", 1.2]]`). Every layer needs an explicit end inside its
  compartment; `offset`/`time_shift` wrappers are ERRORs. Speech-coupled events anchor to `word_id`
  in the beat's word table, never to bare seconds.

## Provenance — every compartment and layer carries `src` (North Star, Hadi 17:09)

Each beat and each new layer node points at the decision that made it:
`"src": "plans/context/units/unit-05/TRANSCRIPT_LOCKED.md#B049"` (transcript line), a PDF panel
(`unit-05 PDF v3 panel 12`), or a context/job row id. Units whose compartments all carry `src` are
marked `"src_complete": true`; there a missing `src` is a validator **ERROR**, elsewhere a warning
until that unit is migrated. All 15 units are src_complete at landing. The legacy picture
composition predates this and is counted as INFO, not errored; new layers inside beats/units must
carry `src` from their first commit.

## Source links (NS-SOURCE-LINK)

Learning, 2026-12-13 17:52 EST, row 22783. Implemented form (migration tree
`work/compartments/wt`, measured this run) is a single string `src`, not the
`src.line/src.panel/src.row` object the row proposed:

```json
{"id": "B049", "src": "plans/context/units/unit-05/TRANSCRIPT_LOCKED.md#B049"}
{"id": "x", "time": [0, 1.0], "src": "unit-05 PDF v3 panel 12"}
```

- Beat compartment: `src` = `<unit transcript path>#<beat id>` (units 1-3:
  `transcript-beats.md#<beat>`, units 4-14: `TRANSCRIPT_LOCKED.md#<beat>`).
- Visual layer node: `src` = PDF panel / context row / beat-file line, free text.
- Validator rule (`tools/validate_compartments.py`): beat or layer without
  `src` in a `src_complete` unit = ERROR, elsewhere WARN with count; legacy
  picture composition counted INFO. All 15 units `src_complete` at landing.
- Planted bad cases (`tools/test_compartments.py`): `NS beat src removed`,
  `NS layer src missing`. Re-run by hand this run on a hardlink copy:
  baseline 0 errors/0 warnings → planting both gave exactly 2 ERRORs
  (`beat B050: no src`, `beat B049 /x: layer has no src`).
- Coverage vs NORTHSTAR-GAP baseline (0/195 beats line-linked, 0/98 layers
  panel-linked): beats now **195/195** carry `src`; new-form visual nodes
  **0** exist yet (legacy composition still carries the picture), so layer
  coverage is unproven in the film, only planted-case proven.
- Gap the migration worker must close (HQ note this run): the validator
  checks `src` **presence only** — a typo'd path, a panel that does not
  exist, or `#B999` all pass; and the anchor is the beat id, not a transcript
  line id, so two beats sharing one locked line are indistinguishable.
  Presence is not traceability: resolve `src` (file exists, anchor/panel/row
  exists) in the validator before calling North-Star (a) done. Also
  `test_compartments.py` does not put `system/capture` on `sys.path`, so a
  bare run dies on `import scene_include` before any case runs.

## Music

Anchors and generated edits anchor to beats, never seconds:
`plan.anchors: [{beat: "B049", bar: 9}, {at: ["B030", 0.0], bar: 35, as_fill: true}]`,
`edits: [{bars: [35, 67], at: ["B030", 0.0], …}]`. Ducking derives from resolved voice spans at
load. After any pause/take change: `tools/music_fill.py ROOT --write` (validator ERRORs on stale
edits). `integration.playUntil` is a beat id. Deep links `?t=B037` resolve through the same timeline.

## Writing tools (none can emit an absolute time)

| tool | job |
|---|---|
| `tools/audio_layout.py ROOT --pause B016 2.0 / --lead / --tail / --hold / --check` | edit values |
| `tools/sequence_cache.py ROOT` | refresh the root duration cache |
| `tools/music_fill.py ROOT --write` | regenerate beat-anchored music edits |
| `tools/audio_meta.py ROOT --write` | measure take files after a swap |
| `tools/compartments_migrate.py <tree> --write` | one-way migration from absolute form (done) |
| `tools/validate_compartments.py ROOT [--manifest]` | schema + red-team checks; film manifest hash |
| `plans/context/time_insert.py` | RETIRED for compartment films: an insert is a `pause_after_s` |

## Validator (deterministic ERRORs; planted cases in `tools/test_compartments.py`)

Stored film time/duration below root · variant time copies · narration speech overlap in any voice
mode · speech/window outside its beat (strict for lead/tail beats) · anchors to missing beats ·
layers without end or outside their compartment · offset wrappers · duplicate beat ids, fragment
included twice, units not tiling in order · missing asset/file, stale dur/speech/sha · silent beat
with voice, sfx not approved · music in seconds or without a beat anchor · root cache disagreeing
with the derived total · declared pause bounds breached · variant fork/rejoin/default/end-state
contract broken. `validate_scene.py` runs these whenever the root has `"sequence"`.

- Filename-range rule (topic134, n-1037, adopted ALLOC-2030): a fragment filename that declares a beat range
  (e.g. `b036-040.json`) is a claim the validator checks - `beats[]` ids must cover exactly that range.
  Mismatch undeclared = ERROR; beats outside the declared range = ERROR always. A staging fragment that is
  genuinely partial declares its missing beat ids in the fragment, the declaration must match the mismatch
  exactly (validator WARN + count), and a declared-partial fragment in a live root = ERROR. No silent
  BEAT-ADD exemption: case `b036-040.json` holding only B036-B039 on staging (B040 sfx clip only, n-1037)
  is exactly the drift this refuses. Planted case owed in `tools/test_compartments.py` (row 26497).

## Identity at migration (2026-12-13, vs the v98 interim fix)

195 beat windows, film duration, 11 music joins, B001–B039 picture clock: **exact** (0 ms).
Narration identical except variant takes moving from file-start to speech-onset alignment
(mixed 19 clips −20…+290 ms; ravi 35 clips): B011–B031 Ravi first words now land exactly where the
Hadi takes' do. RAVI-mode onsets equal MIXED-mode onsets by construction.

---
## Findings (JSONC-STUDY-STRUCTURE)

Learning, 2026-12-13 16:50 EST, row 22129. Spec body absent at study time, so the
draft under test is the design stated in `JSON_COMPARTMENTS_REDTEAM.md`: no
absolute film time below root; beat = closed box in beat-local seconds; one
voice onset for all modes; cross-beat items at unit level anchored to beat IDs
+ local offsets; pauses as values; root times derived only. Verdict per class:
**prevents** = wrong state cannot be written in that structure; **allows** =
structure alone does not stop it, the validator ERROR in the red-team table is
load-bearing and must exist as a planted-case test (row 22169, held).

How timeline formats solve it (sources read this run):
- OTIO: clip position is not stored on the clip; track children lay end to
  end, gaps are explicit, `source_range` is in the clip's own frame and
  `range_in_parent()` is derived; parent duration sums children. This is the
  strongest external precedent for classes 2/9/10/25 — and its warning:
  `source_range.duration` IS a stored duration, so copying OTIO literally
  re-admits class 25. Our beat must derive duration from the asset file.
  https://opentimelineio.readthedocs.io/en/v0.18.0/tutorials/otio-timeline-structure.html#multiple-tracks
  https://opentimelineio.readthedocs.io/en/stable/_sources/tutorials/time-ranges.md.txt
- Remotion: `<Sequence from>` shifts the frame children see (beat-local time,
  cascading when nested) and `<Series>` positions children end to end from
  their durations — precedent for 2/7/20. Its warnings: `from` is an absolute
  parent offset (allows class 2 drift if hand-written per beat; we must use
  Series-style ordering, never per-beat `from`), `durationInFrames` defaults
  to Infinity (allows class 20 bleed; our schema must require an end), and
  `playbackRate` exists (allows class 22; our schema must not have the field).
  https://www.remotion.dev/docs/sequence
- SMIL/MLT nested time (general practice, no source fetched this run):
  nested containers (`<par>`/`<seq>`, MLT playlists/tractors) give children a
  local clock — same shape as ours; neither prevents stored absolute offsets
  inside a child, so classes 2/21 still need the schema ban, not the nesting.

| # | Verdict | Why / source |
|---|---|---|
| 1 overlap | prevents | Beat length derives from longest-mode take; next beat starts after by construction (OTIO end-to-end track). Tail<0 still writable → validator ERROR load-bearing. |
| 2 drift after insert | prevents | No stored film start; prefix-sum only (OTIO range_in_parent derived). Ban on stray time keys is validator work. |
| 3 per-mode copies | prevents | One onset field; modes = asset ids only. No format precedent needed; schema has no per-mode time slot. |
| 4 clone swap length | prevents | Asset-id swap + derived length; later beats move together. take_s must not be stored (class 30). |
| 5 music seams | allows | Beat-ID anchor prevents drift, but bar-grid/ducking correctness is not structural; validator + derived ducking required. |
| 6 captions | allows | Beat-local cues prevent film-time drift; CPS/wording/ASR match are validator checks. |
| 7 camera crossing | prevents | Unit-level from/to anchors only; beat-local keys bounded by derived length (Remotion Sequence window). |
| 8 A/B variants | allows | Fork/rejoin anchoring prevents downstream drift; per-option validity is validator work. |
| 9 insert/retire/rename | prevents | Ordered ID list, IDs not positions (OTIO children order); duplicate/retired anchors = validator. |
| 10 unit reorder | prevents | Ordered root list, no stored unit start. Order vs UNITS.md = validator. |
| 11 include duplication | allows | Nothing structural stops double-include; resolved-ID uniqueness check required. |
| 12 missing assets | allows | Registry + ids only; existence/sha on branch HEAD = validator. |
| 13 silent beats | prevents | hold_s XOR voice in schema; hold>0 = validator. |
| 14 SFX | allows | Beat-local list bounds placement; approved-id list = validator. |
| 15 pulses word_index | allows — superseded | Bare index shifts on variant insert; class 26 word_id replaces it. Do not implement 15 as written. |
| 16 deep links | prevents | ID→computed start, no lookup table to go stale. |
| 17 lazy loading | prevents | Load list derived from same timeline/registry; no second times list exists. |
| 18 staging/live | allows — superseded | Process discipline only; class 32 manifest replaces it. Do not implement 18 as written. |
| 19 stale push | allows | Not a JSON-structure property; pusher parent-sha check required. |
| 20 layer bleed | prevents | Layers inside beat or anchored span with explicit end (contra Remotion Infinity default — end must be required). |
| 21 wrapper offsets | prevents | No offset field in schema (contra Remotion `from` per child). |
| 22 pace/stretch | prevents | No rate field in schema (contra Remotion playbackRate); pace band = warning on asset. |
| 23 wording drift | allows | line_id indirection prevents text duplication; ASR-vs-locked = validator. |
| 24 runtime | prevents | Derived only, no stored field; over-budget = warning, never truncation (Hadi 15:18). |
| 25 stored duration | prevents | Duration derived from file (contra OTIO stored source_range.duration — do not copy that field). |
| 26 word_id anchoring | prevents | Stable word IDs; take swap re-derives onsets. Word-table vs locked line = validator. |
| 27 pause density | allows | Pauses-as-values prevents drift, not density; unit-level bounds = validator. |
| 28 music phase | allows | Anchor+bar/phase_continuity declaration is structural, seam-on-grid is validator. |
| 29 intra-beat drift | prevents | Speech-coupled events anchor to word_id/voice_end; bare seconds only beat-start-declared. |
| 30 stored derived copies | prevents | Generated cache keyed by asset sha256+line_id; source holds no derived times. Resolves 1/3/4 slack question: beat grows, shift warns. |
| 31 variant rejoin pop | allows | State contract declared per option; equality at rejoin = validator. |
| 32 manifest promotion | prevents | Live = pointer to manifest hash over units+root; direct live edit has no route. Root-only change changes hash. |

Bottom line for the migration worker: structure alone prevents 19/32; the
other 13 (5,6,8,11,12,14,19,23,27,28,31 + superseded 15/18) live or die by
the validator's planted cases. Two classes must be implemented in their
superseding form only (15→26, 18→32), and two external fields must NOT be
copied (OTIO stored duration → class 25; Remotion per-child `from`/
`playbackRate`/Infinity duration → classes 2/20/21/22).

## Staging migration extensions (JSONC-STAGING, 2026-12-13, head eafe871c)

Staging (`muse/sz-next`) carries A/B variants and standalone audio fragments
beside the skeleton, so the schema grew these generic forms (validator +
Python/JS resolvers + converter + music_fill all implement them):

- `timing.dur_s` with `timing.src`: beat duration shorter than the src range
  (next beat starts before the old window ended; picture tail unseen).
  Only with src, > 0. Staging B060 is the one instance.
- Dormant variant groups: `dormant: "<why>"` when fork/rejoin beat is
  retired/renamed or its window no longer matches the old stored seconds.
  Stored fork/rejoin/length seconds are still errors; player/resolver skip
  dormant groups until re-anchored editorially. 12 on staging.
- `integration.playUntil` may be `["Bxxx", offset]` (verified prefix inside
  a beat), derived to `_playUntil_s`.
- Music cue `out_from`, `gainKeys` keys and `fadeOut.at` are beat anchors
  `["Bxxx", offset]`, never film seconds; music_fill generates anchor form.
- A layout block governs only its own fragment's beats/clips (staging
  unit-04/05 beside skeleton fragments with the same beat ids). When the
  layout's planned take length differs from the file on disk, the difference
  rides in `tail_s` so the old beat window is preserved.
- Option beats are compartments (`timing.hold_s`), option clips `{beat, at}`
  option-local; option `length` is derived, never stored.
- Validator bundle rule (topic135, n-1043, adopted ALLOC-2034): running the validator remotely dies on
  transitive imports (`validate_compartments` -> `system/capture/scene_include` -> `scene_sequence`), each
  hop a separate fetch. The playbook carries one standard validator bundle path list, fetched in ONE call;
  before spending that call, static-scan the already-fetched validator's imports against the bundle list.
  A hop missing from the bundle is a named blocker in the report, never an extra fetch past the GH cap.

## v2 proposal (Gemini V4 §6) — design only, row 39651, 2026-12-14

Source: `plans/shared/REVIEWS/GEMINI_V4_20261214.md` §6 (joint Hadi+Gemini
review, Hadi 2026-12-14 04:07 EST: apply unless factually/objectively wrong) +
`plans/shared/REVIEWS/GEMINI_V4_ITEMS.md` G4-§6 (APPLY queued: "Muse format v2
design with validator tests first; then gated migration steps… No change to the
live film until the audio base passes"). This section is that design. **Zero
live scene-JSON edits in this row**; every migration step below is minted as
its own row gated `AUDIO-BASE-100` (row gate_note). SFX: the format may carry
an `sfx` role, but Section Zero adds no new SFX — camera shutter at the photo
moments only (Hadi 2026-12-10; GEMINI_V4_ITEMS scope note). The §6 example's
`sfx_punch` is format shape only and is a planted REFUSED case below.

Target shape (one nested pipeline, v1 invariants kept: no stored film time
below root, duration derived, one voice onset, `src` on every beat/layer):

```jsonc
{ "units": [ { "id": "unit-10", "title": "…", "north_star": "…",
  "assets": { "aud_b090_ravi": {"src": "assets/audio/ravi/B090.wav",
                "role": "narration", "dur_s": 4.12, "speech_s": [0.15, 3.92],
                "sha256": "…"},                       // measured, never hand-typed
              "stem_void_pad": {"src": "…", "role": "music_stem", "sha256": "…"} },
  "audio": { "music": [ {"stem": "stem_void_pad", "anchor": ["B087", 0.0],
                          "until": ["B094.1", 0.0], "gain_db": -18,
                          "duck_on_speech_db": -6} ] },   // unit music anchors
  "beats": [ { "id": "B090", "src": "shared/TRANSCRIPT_LOCKED_ALL.md#B090",
    "timing": {"lead_s": 0.25, "tail_s": 0.20, "pause_after_s": 0.60},
    "active_variant": "A",
    "variants": {
      "A": { "label": "80% core",
             "written": {"narration": "…", "words": [{"id": "w_home", "at_speech_frac": 0.88}]},
             "audio": {"narration": {"voices": {"placeholder": "aud_b090_ravi", "final": null}},
                       "sfx": []},                  // shutter only in Section Zero
             "visuals": {"layout": {"stage": "void_3d"},
                         "camera": {"mode": "ride_along", "target_ref": "boat_spine",
                                    "from_u": 0.96, "to_u": 0.72, "ease": "smooth"},
                         "carry_over": ["boat_spine"],
                         "nodes": [{"id": "boat_spine", "type": "…", "time": [0.0, 3.8],
                                    "src": "unit-10 PDF panel …"}]},
             "end_state": {"camera_u": 0.72, "active_origin": "P3_boats"} },
      "B": { "label": "alt camera", "inherits": "A",
             "visuals": {"camera": {"mode": "ride_along", "offset": [1.2, 2.4, 1.8]}},
             "end_state": {"camera_u": 0.72} } } } ] } ] }
```

Measured current state (this run, real files; no invented numbers): v1 landed
2026-12-13 with 195 beat windows identity-exact, 15 units `src_complete`,
6 legacy `clock` hold-wrappers counted INFO, 0 new-form visual nodes yet
(§§ above); staging carries 12 dormant variant groups and one `timing.dur_s`
instance (B060). The local pre-compartment copy
`pipeline/wt/system/scenes/section-zero-b001-035.final.json` (554,992 bytes,
duration 278.907, measured this run) shows the legacy shape v2 retires:
1,673 flat root `assets`, top-level `cameras`/`music`/`root`, 9 `"clock"`
occurrences, 0 `carry_over`/`persist`/`audio_runs`/`variants` — it is a stale
local copy, cited for shape only, not as the live film.

### B1 — Split visual architecture (B001–B035 root tree)
- Target: B001–B035 become ordinary `units[].beats[]` compartments with
  `visuals.nodes` (beat-local) / unit nodes anchored `[["@B036",0.4],…]`;
  `timing.src` windows and `clock` wrappers are deleted, not translated.
  One compiler path `units[] -> beats[] -> variants{}` for the whole film.
- Migration (gated AUDIO-BASE-100, one unit per row): (1) freeze identity
  baseline (beat windows, onsets, music joins — the v1 identity method);
  (2) convert one unit's root-tree nodes to beat/unit nodes with `src`;
  (3) validator + identity diff = 0 ms; (4) phone/ear check; (5) next unit.
  Units 1–4 are Hadi-approved PDFs: conversion must not change a frame.
- Planted test: `B1 root tree + clock` REFUSED (below).

### B2 — Variants decoupled from audio_runs / music.edits / assets
- Target: `variants` lives inside the beat (unit-level variant = same shape
  one level up); a variant overrides any of `timing`/`written`/`audio`/
  `visuals` via `"inherits": "A"` (deep-merge, base named, no cycles), and
  every variant that touches visuals/camera declares `end_state`; the base
  variant always declares it. Fork/rejoin/default + end-state equality stay
  validator ERRORs (red-team classes 8/31). Assets/music a variant needs are
  declared in its unit's `assets`/`audio.music`, so toggling A/B never edits
  a second file.
- Migration: (1) move each root variant group into its fork beat; (2) fold
  its audio/music/asset deltas into the variant/unit blocks; (3) dormant
  groups (12 on staging) stay dormant until re-anchored editorially;
  (4) A/B toggle identity check per group.
- Planted tests: `B2 root.variants`, `B2 inherits unknown`,
  `B2/B6 base variant no end_state` REFUSED.

### B3 — Separate audio_runs
- Target: narration + SFX live in `variants.<v>.audio` (`voices` = asset ids
  only, one onset — v1 rule unchanged; SFX anchored `@word_id` + offset).
  No `audio_runs` array at any level; a take swap is a one-compartment edit.
- Migration: (1) per unit, distribute `audio_runs` entries into their beats;
  (2) assert onset identity per voice mode; (3) delete the array; validator
  ERRORs if it reappears.
- Planted test: `B3 top-level audio_runs` REFUSED.

### B4 — Global-only music & cameras
- Target: unit owns `audio.music[]` cues (`stem` + `[beat_id, offset]`
  anchor/until + gain/duck — never seconds; bar-grid/duck derivation as v1)
  and beats own `visuals.camera` blocks; root keeps only the global grade,
  voice modes, and the derived duration cache. Cross-unit camera moves are
  unit-level anchored spans, same rule as cross-beat nodes.
- Migration: (1) split root `music.edits` by the unit containing each anchor
  beat; (2) move camera blocks into their beats/units; (3) `music_fill`
  regenerates per unit; stale edits = validator ERROR (v1 rule kept).
- Planted test: `B4 music anchor in seconds` REFUSED.

### B5 — Flat root assets
- Target: each unit declares a portable `assets` manifest (`src`, `role`,
  measured `dur_s`/`speech_s`/`sha256` for audio); root assets shrink to
  genuinely global items (grade LUT, shared stems) referenced by id. A unit
  folder can be borrowed/remixed cross-branch with its manifest intact.
- Migration: (1) assign each root asset to the first unit referencing it
  (shared = stays global, listed); (2) move entries, ids unchanged;
  (3) sha/existence re-verified on branch HEAD (class 12).
- Planted tests: `B5 flat root assets`, `B5 unit asset no sha256` REFUSED.

### B6 — No carry_over / persist contract
- Target: `visuals.carry_over: [node_id…]` names props that intentionally
  span beats (kept photographs, `boatness`, boat spine); every carried node
  has an explicit end in its last beat, and the variant `end_state` records
  what the next beat inherits. Undeclared cross-beat persistence stays
  structurally impossible (v1: no `src` = no legacy picture, no bleed).
- Migration: (1) inventory global-timeline layers spanning >1 beat;
  (2) declare each as `carry_over` in its owning beat + end in its last;
  (3) validator ERRORs on undeclared or end-less carry-over.
- Planted tests: `B6 carry_over undeclared node`, node-without-`time` REFUSED.

### Planted validator tests (run this row)
`plans/context/jsonc_v2_planted_test.py` — design-only in-memory validator
for the shape above (no scene JSON read/written). Run 2026-12-14 06:47 EST:

```
PASSED  good v2 sample: 0 errors
REFUSED B1 root tree + clock: B1: legacy root tree present; B1: clock wrapper present
REFUSED B2 root.variants: B2: variants outside beat/unit boundary
REFUSED B2 inherits unknown: B2: B090.B inherits unknown variant
REFUSED B2/B6 base variant no end_state: B2/B6: B090.A has no end_state
REFUSED B3 top-level audio_runs: B3: top-level audio_runs
REFUSED B4 music anchor in seconds: B4: unit music anchor not a [beat_id, offset] anchor
REFUSED B5 flat root assets: B5: flat root assets
REFUSED B5 unit asset no sha256: B5: unit asset aud_b090_ravi missing src, role or sha256
REFUSED B6 carry_over undeclared node: B6: carry_over ghost is not a declared node
REFUSED SFX punch not approved (Section Zero): SFX: sfx_punch not approved for Section Zero (shutter only)
OK: good sample passes, 10/10 planted bad samples refused
```

When migration rows are minted (gated AUDIO-BASE-100), these cases move into
`tools/test_compartments.py` beside the v1 planted cases and the rules into
`tools/validate_compartments.py`; until then v1 remains the live schema and
this proposal changes no film file. Open design points for the migration
rows, not decided here: deep-merge semantics for `inherits` arrays
(replace vs append — propose replace, named per key), and whether unit-level
variants reuse beat-variant merge or stay fork/rejoin groups.
