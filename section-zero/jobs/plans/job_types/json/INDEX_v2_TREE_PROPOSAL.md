# JSON job types v2 — the nested-tree lens (PROPOSAL)
Hadi 2026-12-15 00:34: start from the top file, each level its own file/node, a create job per level,
structure-preserving jobs isolated from structure-changing ones, rare long schema-investigation jobs.
Replaces the 14-type flow version (INDEX.md) once agreed; type files get regenerated then.

Tree: video.json → unit-NN.json → scene → beat → items (audio, visual element, choreography, metadata).
Today's files: one root (story, units, music, shared assets) + one file per unit, joined by include.

Operation classes (the lens):
- CREATE — adds a node (structure changes)
- FILL — writes values from a source (transcript, PDF) into an existing node, structure unchanged
- LINK — points a node at an asset and copies its metadata, structure unchanged
- CHECK / STAGE — prove it, land it
- SCHEMA — changes the shape itself; rare, on demand, longer

| # | Type | Level | Class | Kind | Own min | Input → output | Runs when |
|---|---|---|---|---|---:|---|---|
| 1 | VIDEO-CREATE | video | create | atomic | 8 | objective, arc, unit list → video.json (unit pointers, standards, empty music slot) | once per video |
| 2 | VIDEO-LINK-UNIT | video | link | atomic | 3 | one unit file → pointer added/reordered in video.json | each new unit |
| 3 | VIDEO-MUSIC | video | link | atomic | 8 | music asset → the one track item, bars, duck rule | once, + re-edits |
| 4 | UNIT-CREATE | unit | create | atomic | 6 | locked transcript → unit-NN.json (id, src, purpose, carry slots, one default scene) | transcript locks |
| 5 | UNIT-FILL-PDF | unit | fill | atomic | 8 | approved PDF → purpose, grammar, palette, camera defaults, carry in/out | PDF 100% |
| 6 | UNIT-TRANSITION | unit | create+fill | atomic | 6 | PDF + neighbour unit → transition attached to the unit, offsets fit both sides | PDF 100% |
| 7 | SCENE-ADD | scene | create+fill | atomic | 9 | PDF scene + beat range → scene node: background pointer or void, visible state, background motion, grammar | PDF 100% |
| 8 | BEAT-ADD | beat | create+fill | atomic | 4 | transcript line → beat (id, src, text, pause, caption, metadata) in its scene | transcript locks |
| 9 | BEAT-AUDIO-LINK | beat | link | atomic | 4 | take + words → audio item, sha, word timings | take exists (placeholder ok) |
| 10 | BEAT-VISUAL-ADD | beat | create+link | atomic | 5 | PDF panel line + asset → one visual element (pointer, layer, position, appear/leave anchors) | asset registered |
| 11 | BEAT-CHOREO-ADD | beat | create | atomic | 6 | PDF narration → one motion/pulse/camera item anchored to a word | elements exist |
| 12 | ASSET-RELINK | any | link | atomic | 5 | re-rendered asset → every pointer + sha + metadata updated, nothing else | asset replaced |
| 13 | UNIT-SYNC-PDF | unit | composite | 8 own | diff PDF vs unit JSON → opens #5–#11 children only for what differs | PDF 100% or PDF revised |
| 14 | JSON-CHECK | unit | check | atomic | 6 | unit file → core + profile checks to 0 findings, different worker | after any write |
| 15 | JSON-STAGE | unit | stage | atomic | 6 | checked file → same sha at staging head, player loads it | after check |
| 16 | SCHEMA-DIAGNOSE | system | schema | atomic | 45 | a recurring JSON problem + history → diagnosis + proposed shape change | on demand only |
| 17 | SCHEMA-CHANGE | system | schema | atomic | 20 | approved proposal → generic core + planted tests updated | after Hadi's yes |
| 18 | SCHEMA-MIGRATE | unit | schema | atomic | 15 | one unit → new shape, identity proof (no time moves) | after #17 |
| 19 | JSON-REVIEW | unit | review | atomic | 25 | unit file + PDF → wrong-depth, duplicate, drift findings, non-breaking fixes as rows | on demand / per milestone |

## Unit maturity ladder (Hadi 2026-12-15 00:36)
A unit is a deliverable like a PDF: it enters video.json when its PDF reaches 100%, grows through the
atomic/composite jobs above to an honest 80, Hadi checkpoint, then 99, then Hadi's 100.
The score lives at UNIT level only; scenes, beats and items have no approval gates.

| # | Type | Level | Class | Kind | Own min | Input → output | Runs when |
|---|---|---|---|---|---:|---|---|
| 20 | UNIT-JSON | unit | composite | composite | 8 | 100% PDF → one unit from entry in video.json to Hadi's 100 (parent of everything below) | PDF 100% |
| 21 | UNIT-SCORE | unit | review | atomic | 9 | unit JSON + live render + PDF → score /100 by a non-maker, gaps listed as child jobs | each round |
| 22 | UNIT-STAMP80 | unit | stamp | atomic | 10 | unit at honest 80 → voice note + live link + 1–2 questions to Hadi, feedback recorded | score ≥80 |
| 23 | UNIT-APPLY | unit | fill | atomic | 5 | one Hadi feedback item → one change | after stamp |
| 24 | UNIT-FINAL100 | unit | stamp | atomic | 8 | Hadi's 100 → approval record, unit locked, A/B only after | Hadi approves |

Ladder: PDF 100% → UNIT-JSON opens → VIDEO-LINK-UNIT → UNIT-SYNC-PDF (fills, scenes, beats, visuals, choreo) → CHECK/STAGE → UNIT-SCORE → repeat until 80 → UNIT-STAMP80 → UNIT-APPLY ×n → 99 → UNIT-FINAL100.
Mirrors the PDF ladder (13 types) one level down: transcript→PDF→100 then PDF→unit JSON→100.

Open (decision for Hadi): the 14 units already exist as audio skeletons from the locked transcripts (live film). Keep that as a pre-ladder skeleton state (audio + captions in one void scene), with the 80/99/100 ladder starting at PDF 100%? Or does a unit enter video.json only at PDF 100%?
Default for beats: live inside scenes (skeleton = one default void scene).

Durations (24 types): 19 at 3–10 min, 2 at 15–20, 2 at 25, 1 at 45 (the rare investigation tail).

Order for one unit:
- transcript locks: UNIT-CREATE → VIDEO-LINK-UNIT → BEAT-ADD ×n (parallel) → BEAT-AUDIO-LINK ×n → CHECK → STAGE
- PDF 100%: UNIT-SYNC-PDF opens → UNIT-FILL-PDF, UNIT-TRANSITION, SCENE-ADD ×k → beats move from the default scene into their scenes → BEAT-VISUAL-ADD ×m (as assets register) → BEAT-CHOREO-ADD ×p → CHECK → STAGE
- asset replaced: ASSET-RELINK → CHECK → STAGE
- problem seen twice: SCHEMA-DIAGNOSE → Hadi → SCHEMA-CHANGE → SCHEMA-MIGRATE ×14 → CHECK → STAGE

Open: beats live inside scenes (audio fill puts them in one default void scene until the PDF splits them) vs beats owned by the unit with scenes pointing at beat ranges.
