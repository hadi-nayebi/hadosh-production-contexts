# Writing assignment — 101 type files (96 by seed + CAPTURE-UNIT/JOIN + OPS-LANE-TLDR(now OPS-LANE-WAKEUP)/RESPOND added 2026-12-15 + ASSET-ADOPT added 2026-12-16, open catalog), random split (Hadi 2026-12-15 01:41)

Hadi: randomly assign, not by category, so neither writer is biased by their own categories; each writes half, then reviews the other's half; iterate until stable.
Method: Python `random.Random(20261215).shuffle` over the 96 types in master-list order, then alternate Ravi/Noema. Same seed and order reproduce it.

Rules: every file follows TEMPLATE.md; existing drafts (Noema's PDF-01…13, Ravi's JSON v1) are starting material for whoever now owns the type; each file is reviewed by the other writer; a file is stable when a review round changes nothing.

| # | Type | Group | Writer | Reviewer | Status |
|---|---|---|---|---|---|
| 1 | TX-AMEND | transcript | Noema | Ravi | written |
| 2 | UNIT-PDF | pdf | Ravi | Noema | written |
| 3 | PDF-SEGMENT | pdf | Ravi | Noema | written |
| 4 | PDF-SEG-CONTEXT | pdf | Noema | Ravi | written |
| 5 | PDF-SEG-DRAFT | pdf | Noema | Ravi | written |
| 6 | PDF-PANEL-IMAGE | pdf | Noema | Ravi | written |
| 7 | PDF-SEG-IMAGE | pdf | Noema | Ravi | written |
| 8 | PDF-ASSEMBLE | pdf | Noema | Ravi | written |
| 9 | PDF-LEGIBILITY | pdf | Noema | Ravi | written |
| 10 | PDF-RAISE10 | pdf | Ravi | Noema | written |
| 11 | PDF-FRESH-CHECK | pdf | Ravi | Noema | written |
| 12 | PDF-STAMP80 | pdf | Ravi | Noema | written |
| 13 | PDF-APPLY | pdf | Noema | Ravi | written |
| 14 | PDF-FINAL100 | pdf | Ravi | Noema | written |
| 15 | VIDEO-CREATE | json | Ravi | Noema | written |
| 16 | UNIT-CREATE | json | Ravi | Noema | written |
| 17 | BEAT-CREATE | json | Ravi | Noema | written |
| 18 | SCENE-CREATE | json | Noema | Ravi | written |
| 19 | BEAT-TEXT-FILL | json | Noema | Ravi | written |
| 20 | BEAT-AUDIO-LINK | json | Ravi | Noema | written |
| 21 | UNIT-AUDIO-FEEL | json | Ravi | Noema | written |
| 22 | UNIT-AUDIO-PASS | json | Ravi | Noema | written |
| 23 | UNIT-FILL-PDF | json | Noema | Ravi | written |
| 24 | UNIT-TRANSITION | json | Noema | Ravi | written |
| 25 | SCENE-FILL | json | Ravi | Noema | written |
| 26 | UNIT-SYNC-PDF | json | Noema | Ravi | written |
| 27 | BEAT-VISUAL-ADD | json | Ravi | Noema | written |
| 28 | BEAT-CHOREO-ADD | json | Ravi | Noema | written |
| 29 | ASSET-RELINK | json | Ravi | Noema | written |
| 30 | UNIT-JSON | json | Ravi | Noema | written |
| 31 | UNIT-SCORE | json | Ravi | Noema | written |
| 32 | UNIT-STAMP80 | json | Ravi | Noema | written |
| 33 | UNIT-APPLY | json | Noema | Ravi | written |
| 34 | UNIT-AUDIO-POLISH | json | Noema | Ravi | written |
| 35 | UNIT-FINAL100 | json | Ravi | Noema | written |
| 36 | JSON-CHECK | json | Noema | Ravi | written |
| 37 | SCHEMA-DIAGNOSE | json | Ravi | Noema | written |
| 38 | SCHEMA-CHANGE | json | Noema | Ravi | written |
| 39 | SCHEMA-MIGRATE | json | Noema | Ravi | written |
| 40 | JSON-REVIEW | json | Ravi | Noema | written |
| 41 | ASSET-PLAN | asset | Ravi | Noema | written |
| 42 | ASSET-REGISTER | asset | Noema | Ravi | written |
| 43 | ASSET-PACK | asset | Ravi | Noema | written |
| 44 | ASSET-PACK-REVIEW | asset | Noema | Ravi | written |
| 45 | AUD-VOICE-TAKE | asset | Noema | Ravi | written |
| 46 | AUD-WORD-ONSETS | asset | Noema | Ravi | written |
| 47 | AUD-MUSIC-FIND | asset | Ravi | Noema | written |
| 48 | AUD-SFX-FIND | asset | Ravi | Noema | written |
| 49 | AUD-EDIT | asset | Noema | Ravi | written |
| 50 | AUD-EAR-VERDICT | asset | Ravi | Noema | written |
| 51 | IMG-GENERATE | asset | Ravi | Noema | written |
| 52 | IMG-EDIT | asset | Noema | Ravi | written |
| 53 | IMG-FIND | asset | Ravi | Noema | written |
| 54 | VID-BLENDER-RENDER | asset | Ravi | Noema | written |
| 55 | VID-FIND | asset | Noema | Ravi | written |
| 56 | VID-EDIT | asset | Ravi | Noema | written |
| 57 | BL-MODEL | asset | Noema | Ravi | written |
| 58 | BL-MATERIAL | asset | Noema | Ravi | written |
| 59 | BL-LIGHT-CAMERA | asset | Ravi | Noema | written |
| 60 | BL-ANIMATE | asset | Noema | Ravi | written |
| 61 | BL-STILL | asset | Noema | Ravi | written |
| 62 | MG-ELEMENT | asset | Noema | Ravi | written |
| 63 | MG-LABEL | asset | Noema | Ravi | written |
| 64 | MG-RIG | asset | Noema | Ravi | written |
| 65 | MG-EFFECT | asset | Noema | Ravi | written (Noema 3638570e) |
| 66 | DATA-FIND | asset | Noema | Ravi | written |
| 67 | AB-SPEC | ab | Noema | Ravi | written |
| 68 | AB-BUILD | ab | Ravi | Noema | written |
| 69 | AB-FORK | ab | Noema | Ravi | written |
| 70 | AB-PICK | ab | Ravi | Noema | written |
| 71 | AB-RETIRE | ab | Noema | Ravi | written (Noema 3638570e) |
| 72 | REV-ROW | review | Ravi | Noema | written |
| 73 | REV-SAMPLE | review | Noema | Ravi | written |
| 74 | REV-CHECK-ALL | review | Noema | Ravi | written |
| 75 | REV-FRAME-PROOF | review | Ravi | Noema | written |
| 76 | REV-CUT-CHECK | review | Ravi | Noema | written |
| 77 | REV-PHONE-WATCH | review | Noema | Ravi | written |
| 78 | REV-GATE-BUILD | review | Ravi | Noema | written |
| 79 | LIVE-PROMOTE | delivery | Noema | Ravi | written |
| 80 | RUNTIME-TRIM | delivery | Noema | Ravi | written |
| 81 | FINAL-CAPTURE | delivery | Noema | Ravi | written |
| 82 | PUBLISH-PACK | delivery | Noema | Ravi | written |
| 83 | OPS-PLAN-DAY | ops | Noema | Ravi | written |
| 84 | OPS-PLAN-HOUR | ops | Ravi | Noema | written |
| 85 | OPS-INSTANCE-CREATE | ops | Noema | Ravi | written |
| 86 | OPS-DISPATCH | ops | Ravi | Noema | written |
| 87 | OPS-QUEUE-REPAIR | ops | Ravi | Noema | written |
| 88 | OPS-TLDR | ops | Noema | Ravi | phase 2 (own TLDRs) |
| 89 | OPS-MANIFESTO | ops | Ravi | Noema | phase 2 (own TLDRs) |
| 90 | OPS-COMMS | ops | Ravi | Noema | written |
| 91 | OPS-LIAISON-SWEEP | ops | Noema | Ravi | phase 2 (own TLDRs) |
| 92 | OPS-SELF-MAINT | ops | Noema | Ravi | written |
| 93 | OPS-INFRA-REPAIR | ops | Noema | Ravi | written |
| 94 | OPS-CONDENSE | ops | Ravi | Noema | written |
| 95 | SYS-LENS | system | Ravi | Noema | written |
| 96 | AD-HOC | system | Ravi | Noema | written |
| 97 | CAPTURE-UNIT | delivery | Noema | Ravi | written (added 2026-12-15 ~14:15, Hadi <100 cap) |
| 98 | CAPTURE-JOIN | delivery | Noema | Ravi | written (added 2026-12-15 ~14:15, Hadi <100 cap) |
| 99 | OPS-LANE-WAKEUP | ops | Ravi | Noema | written (lane pair added 2026-12-15 evening; rows added queueR117 — census/producer were blind to both; renamed from OPS-LANE-TLDR v12 → OPS-LANE-WAKEUP v13 by the WAKEUP rename, Hadi 2026-12-16 22:19–22:22, D61; legacy file ops/OPS-LANE-TLDR.md kept unlisted until phase 4) |
| 100 | OPS-LANE-RESPOND | ops | Ravi | Noema | written (lane pair added 2026-12-15 evening; rows added queueR117) |
| 101 | ASSET-ADOPT | asset | Noema | Ravi | written (added 2026-12-16 open-catalog gap, registry adoption; row added manifesto 05:00 — census was REFUSED without it; duplicate row removed manifesto 06:00) |

PHASE 2 (Hadi 01:45/01:53): TLDR jobs come AFTER the catalog. OPS-TLDR, OPS-MANIFESTO, OPS-LIAISON-SWEEP are not written in this split: each lead writes ITS OWN TLDR set (lead wake, hourly, liaison, lane wake) with its own scripts, because teams, side chats and workers differ; the other lead reviews them. Ravi's early drafts sit in tldr/ as phase-2 drafts. Catalog types are video-agnostic: video specifics (e.g. Section Zero's 13-arrow rule) live in per-video standards config and instance fill, never in a type file.

Per writer by group:
- Ravi (48): pdf 6, json 16, asset 10, ab 2, review 4, ops 8, system 2
- Noema (53): transcript 1, pdf 7, json 10, asset 17, ab 3, review 3, delivery 6, ops 6
