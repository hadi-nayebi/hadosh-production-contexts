# JSON job types v3 — grouped by what input makes them ready (PROPOSAL)
Hadi 2026-12-15 00:44: containers need no input; audio jobs need only the transcript and start early,
behind the scenes, while PDFs are still being made; visual jobs need the 100% PDF AND the visual asset.
Asset creation is NOT a JSON job: its own category (subtypes: image, Blender, video, audio…), next to discuss.
Supersedes v2 grouping (INDEX_v2_TREE_PROPOSAL.md); the tree and the unit 80→99→100 ladder stay.

Readiness = the dependency graph: a worker may pick a job only when its input class exists.

## A. Containers — no input, ready any time (structure with empty values)
| Type | Kind | Min | Output |
|---|---|---:|---|
| VIDEO-CREATE | atomic | 8 | video.json: unit slots, standards, empty music slot |
| UNIT-CREATE | atomic | 5 | empty unit file + pointer in video.json |
| SCENE-CREATE | atomic | 3 | empty scene container (default: one void scene per unit) |
| BEAT-CREATE | atomic | 3 | empty beat container with id, empty audio/visual/choreo/metadata fields |

## B. Audio line — ready when the unit transcript is locked (audio-only version of the unit)
| Type | Kind | Min | Output |
|---|---|---:|---|
| BEAT-TEXT-FILL | atomic | 4 | transcript text, src, caption text into one beat |
| BEAT-AUDIO-LINK | atomic | 4 | take (Ravi TTS until final run) + sha + word timings into one beat |
| UNIT-AUDIO-FEEL | atomic | 9 | pauses set by ear for rhythm/pacing, no visuals; a listenable unit for Hadi |
| UNIT-AUDIO-PASS | composite | 6 own | parent: TEXT-FILL ×n, AUDIO-LINK ×n, AUDIO-FEEL, CHECK, STAGE |

## C. Visual line, PDF-ready — needs the unit PDF at 100%
| Type | Kind | Min | Output |
|---|---|---:|---|
| UNIT-FILL-PDF | atomic | 8 | purpose, grammar, palette, camera defaults, carry in/out |
| UNIT-TRANSITION | atomic | 6 | transition attached to the unit, offsets fit both neighbours |
| SCENE-FILL | atomic | 8 | one scene: beat range, background pointer or void, visible state, background motion |
| UNIT-SYNC-PDF | composite | 8 own | diff PDF vs unit → opens only the C/D jobs that differ |

## D. Visual line, asset-ready — needs the PDF AND the registered asset
| Type | Kind | Min | Output |
|---|---|---:|---|
| BEAT-VISUAL-ADD | atomic | 5 | one element: pointer, metadata, layer, position, appear/leave anchors |
| BEAT-CHOREO-ADD | atomic | 6 | one motion/pulse/camera item anchored to a word |
| ASSET-RELINK | atomic | 5 | re-rendered asset → every pointer + sha + metadata, nothing else |

## E. Unit ladder — the unit is the JSON deliverable (no gates on scenes/beats)
| Type | Kind | Min | Output |
|---|---|---:|---|
| UNIT-JSON | composite | 8 own | one unit from PDF 100% to Hadi's 100 |
| UNIT-SCORE | atomic | 9 | non-maker score /100, gaps as child jobs |
| UNIT-STAMP80 | atomic | 10 | voice note + live link + 1–2 questions to Hadi |
| UNIT-APPLY | atomic | 5 | one Hadi feedback item applied |
| UNIT-AUDIO-POLISH | atomic | 8 | 80→99: pauses and pacing tuned against the visuals |
| UNIT-FINAL100 | atomic | 8 | approval record, unit locked, A/B only after |

## F. Every write
| JSON-CHECK | atomic | 6 | core + profile checks to 0 findings, different worker |
| JSON-STAGE | atomic | 6 | same sha at staging head, player loads it |

## G. Schema — rare, on demand, longer
| SCHEMA-DIAGNOSE | atomic | 45 | problem seen twice → diagnosis + proposed shape |
| SCHEMA-CHANGE | atomic | 20 | after Hadi's yes: generic core + planted tests |
| SCHEMA-MIGRATE | atomic | 15 | one unit to new shape, identity proof |
| JSON-REVIEW | atomic | 25 | wrong depth, duplicates, drift → fix rows |

27 types: 22 at 3–10 min, 2 at 15–20, 2 at 25, 1 at 45.

## Readiness now (all 14 transcripts locked 2026-12-13)
- A + B: ready for all 14 units (the live audio film already holds this for every unit; B is where it gets re-done/tuned per unit)
- C + D: ready only for units with a 100% PDF (U1–U5); U6+ wait on their PDFs; D also waits on asset jobs
- E: opens per unit at PDF 100%; audio polish lives in its 80→99 step
