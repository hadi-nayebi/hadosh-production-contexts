# Writing assignment — 96 type files, random split (Hadi 2026-12-15 01:41)

Hadi: randomly assign, not by category, so neither writer is biased by their own categories; each writes half, then reviews the other's half; iterate until stable.
Method: Python `random.Random(20261215).shuffle` over the 96 types in master-list order, then alternate Ravi/Noema. Same seed and order reproduce it.

Rules: every file follows TEMPLATE.md; existing drafts (Noema's PDF-01…13, Ravi's JSON v1) are starting material for whoever now owns the type; each file is reviewed by the other writer; a file is stable when a review round changes nothing.

| # | Type | Group | Writer | Reviewer | Status |
|---|---|---|---|---|---|
| 1 | TX-AMEND | transcript | Noema | Ravi | to write |
| 2 | UNIT-PDF | pdf | Ravi | Noema | to write |
| 3 | PDF-SEGMENT | pdf | Ravi | Noema | to write |
| 4 | PDF-SEG-CONTEXT | pdf | Noema | Ravi | to write |
| 5 | PDF-SEG-DRAFT | pdf | Noema | Ravi | to write |
| 6 | PDF-PANEL-IMAGE | pdf | Noema | Ravi | to write |
| 7 | PDF-SEG-IMAGE | pdf | Noema | Ravi | to write |
| 8 | PDF-ASSEMBLE | pdf | Noema | Ravi | to write |
| 9 | PDF-LEGIBILITY | pdf | Noema | Ravi | to write |
| 10 | PDF-RAISE10 | pdf | Ravi | Noema | to write |
| 11 | PDF-FRESH-CHECK | pdf | Ravi | Noema | to write |
| 12 | PDF-STAMP80 | pdf | Ravi | Noema | to write |
| 13 | PDF-APPLY | pdf | Noema | Ravi | to write |
| 14 | PDF-FINAL100 | pdf | Ravi | Noema | to write |
| 15 | VIDEO-CREATE | json | Ravi | Noema | written |
| 16 | UNIT-CREATE | json | Ravi | Noema | written |
| 17 | BEAT-CREATE | json | Ravi | Noema | written |
| 18 | SCENE-CREATE | json | Noema | Ravi | to write |
| 19 | BEAT-TEXT-FILL | json | Noema | Ravi | to write |
| 20 | BEAT-AUDIO-LINK | json | Ravi | Noema | written |
| 21 | UNIT-AUDIO-FEEL | json | Ravi | Noema | written |
| 22 | UNIT-AUDIO-PASS | json | Ravi | Noema | written |
| 23 | UNIT-FILL-PDF | json | Noema | Ravi | to write |
| 24 | UNIT-TRANSITION | json | Noema | Ravi | to write |
| 25 | SCENE-FILL | json | Ravi | Noema | to write |
| 26 | UNIT-SYNC-PDF | json | Noema | Ravi | to write |
| 27 | BEAT-VISUAL-ADD | json | Ravi | Noema | to write |
| 28 | BEAT-CHOREO-ADD | json | Ravi | Noema | to write |
| 29 | ASSET-RELINK | json | Ravi | Noema | to write |
| 30 | UNIT-JSON | json | Ravi | Noema | to write |
| 31 | UNIT-SCORE | json | Ravi | Noema | to write |
| 32 | UNIT-STAMP80 | json | Ravi | Noema | to write |
| 33 | UNIT-APPLY | json | Noema | Ravi | to write |
| 34 | UNIT-AUDIO-POLISH | json | Noema | Ravi | to write |
| 35 | UNIT-FINAL100 | json | Ravi | Noema | to write |
| 36 | JSON-CHECK | json | Noema | Ravi | to write |
| 37 | SCHEMA-DIAGNOSE | json | Ravi | Noema | to write |
| 38 | SCHEMA-CHANGE | json | Noema | Ravi | to write |
| 39 | SCHEMA-MIGRATE | json | Noema | Ravi | to write |
| 40 | JSON-REVIEW | json | Ravi | Noema | to write |
| 41 | ASSET-PLAN | asset | Ravi | Noema | to write |
| 42 | ASSET-REGISTER | asset | Noema | Ravi | to write |
| 43 | ASSET-PACK | asset | Ravi | Noema | to write |
| 44 | ASSET-PACK-REVIEW | asset | Noema | Ravi | to write |
| 45 | AUD-VOICE-TAKE | asset | Noema | Ravi | to write |
| 46 | AUD-WORD-ONSETS | asset | Noema | Ravi | to write |
| 47 | AUD-MUSIC-FIND | asset | Ravi | Noema | to write |
| 48 | AUD-SFX-FIND | asset | Ravi | Noema | to write |
| 49 | AUD-EDIT | asset | Noema | Ravi | to write |
| 50 | AUD-EAR-VERDICT | asset | Ravi | Noema | to write |
| 51 | IMG-GENERATE | asset | Ravi | Noema | to write |
| 52 | IMG-EDIT | asset | Noema | Ravi | to write |
| 53 | IMG-FIND | asset | Ravi | Noema | to write |
| 54 | VID-BLENDER-RENDER | asset | Ravi | Noema | to write |
| 55 | VID-FIND | asset | Noema | Ravi | to write |
| 56 | VID-EDIT | asset | Ravi | Noema | to write |
| 57 | BL-MODEL | asset | Noema | Ravi | to write |
| 58 | BL-MATERIAL | asset | Noema | Ravi | to write |
| 59 | BL-LIGHT-CAMERA | asset | Ravi | Noema | to write |
| 60 | BL-ANIMATE | asset | Noema | Ravi | to write |
| 61 | BL-STILL | asset | Noema | Ravi | to write |
| 62 | MG-ELEMENT | asset | Noema | Ravi | to write |
| 63 | MG-LABEL | asset | Noema | Ravi | to write |
| 64 | MG-RIG | asset | Noema | Ravi | to write |
| 65 | MG-EFFECT | asset | Noema | Ravi | written (Noema 3638570e) |
| 66 | DATA-FIND | asset | Noema | Ravi | to write |
| 67 | AB-SPEC | ab | Noema | Ravi | to write |
| 68 | AB-BUILD | ab | Ravi | Noema | to write |
| 69 | AB-FORK | ab | Noema | Ravi | to write |
| 70 | AB-PICK | ab | Ravi | Noema | to write |
| 71 | AB-RETIRE | ab | Noema | Ravi | written (Noema 3638570e) |
| 72 | REV-ROW | review | Ravi | Noema | to write |
| 73 | REV-SAMPLE | review | Noema | Ravi | to write |
| 74 | REV-CHECK-ALL | review | Noema | Ravi | to write |
| 75 | REV-FRAME-PROOF | review | Ravi | Noema | to write |
| 76 | REV-CUT-CHECK | review | Ravi | Noema | to write |
| 77 | REV-PHONE-WATCH | review | Noema | Ravi | to write |
| 78 | REV-GATE-BUILD | review | Ravi | Noema | to write |
| 79 | LIVE-PROMOTE | delivery | Noema | Ravi | to write |
| 80 | RUNTIME-TRIM | delivery | Noema | Ravi | to write |
| 81 | FINAL-CAPTURE | delivery | Noema | Ravi | to write |
| 82 | PUBLISH-PACK | delivery | Noema | Ravi | to write |
| 83 | OPS-PLAN-DAY | ops | Noema | Ravi | to write |
| 84 | OPS-PLAN-HOUR | ops | Ravi | Noema | to write |
| 85 | OPS-INSTANCE-CREATE | ops | Noema | Ravi | to write |
| 86 | OPS-DISPATCH | ops | Ravi | Noema | to write |
| 87 | OPS-QUEUE-REPAIR | ops | Ravi | Noema | to write |
| 88 | OPS-TLDR | ops | Noema | Ravi | phase 2 (own TLDRs) |
| 89 | OPS-MANIFESTO | ops | Ravi | Noema | phase 2 (own TLDRs) |
| 90 | OPS-COMMS | ops | Ravi | Noema | to write |
| 91 | OPS-LIAISON-SWEEP | ops | Noema | Ravi | phase 2 (own TLDRs) |
| 92 | OPS-SELF-MAINT | ops | Noema | Ravi | to write |
| 93 | OPS-INFRA-REPAIR | ops | Noema | Ravi | to write |
| 94 | OPS-CONDENSE | ops | Ravi | Noema | to write |
| 95 | SYS-LENS | system | Ravi | Noema | to write |
| 96 | AD-HOC | system | Ravi | Noema | to write |

PHASE 2 (Hadi 01:45/01:53): TLDR jobs come AFTER the catalog. OPS-TLDR, OPS-MANIFESTO, OPS-LIAISON-SWEEP are not written in this split: each lead writes ITS OWN TLDR set (lead wake, hourly, liaison, lane wake) with its own scripts, because teams, side chats and workers differ; the other lead reviews them. Ravi's early drafts sit in tldr/ as phase-2 drafts. Catalog types are video-agnostic: video specifics (e.g. Section Zero's 13-arrow rule) live in per-video standards config and instance fill, never in a type file.

Per writer by group:
- Ravi (48): pdf 6, json 16, asset 11, ab 3, review 4, ops 6, system 2
- Noema (48): transcript 1, pdf 7, json 10, asset 15, ab 2, review 3, delivery 4, ops 6
