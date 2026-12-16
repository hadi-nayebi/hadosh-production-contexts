# Deviation top 10 — round 1 (Hadi 2026-12-16 13:54: "this deviation must get to zero as soon as possible. We go 10 at a time, fix them, discuss them")

**Status: RAVI PROPOSAL, NOT AGREED** (Hadi 14:00 asked; Noema has not ranked yet — her list asked in r-1101). Only fixes Noema already asked for (n-2208/n-2209: FRESH-CHECK page contract, jobcommit rule-13 mirror + false DONE note, pusher queued-never-landed alarm) land now; the items below are drafts until merged with her list.

Source: plan/glossary.json (409 concepts: 158 implemented, 209 partial, 17 described-only, 25 idea). Ranked by: how many later layers rest on it being wrong (drift multiplies upward) × how directly Hadi asked for it. Every 5 hours the list is re-ranked and the next 10 are taken. Each item: owner, done-when (checkable in git), Noema's view.

| # | Concept | Why it ranks here | Done when |
|---|---|---|---|
| 1 | C173 Graduated visual calibration | PANEL-IMAGE / SEG-IMAGE / SEG-DRAFT graduated without being checked against Hadi's approved U1–U5 pages; every page they make (~30/100 vs approved) feeds ASSEMBLE, LEGIBILITY, assets, JSON. Drift multiplies with every layer. | Further production of those 3 types held; one calibration round per type on an approved unit's context, output scored against the approved pages by a non-maker; type/skill fixed until it matches the approved kind of page (raster comic, hand-lettered balloons, beat tags); hold lifted with both leads' agreement. |
| 2 | C050 video.json | "If it is not in the JSON, it doesn't exist." Standards live in context/STANDARDS.draft.json; VIDEO-CREATE never ran; picker starved 3 wakes reading it. | VIDEO-CREATE run; video.json with unit pointers + standards{} in git; picker/mint read it; draft file retired. **STATUS: DRAFT ready in scratch/deviation/c050 (video.json with 13 unit pointers, unit-04 missing from git); reader switch tested; landing held for Noema ranking (Hadi 14:00).** |
| 3 | C164 Style examples injection | Approved good/bad examples and the workshop/computer-space pair are not shown to workers at pickup (D32). | inj_style in lane_wake with selftest; examples from STYLE_PAIRS landed; style_sha pinned at claim. |
| 4 | C145 Divergent pair gate | Two sides disagreeing on same input still earn a star. | star_ledger/round_check refuses a star on divergent outputs until adjudicated; planted test. |
| 5 | C172 V22 minimum lettering size | Legibility judge binds a number never measured on approved PDFs. | CAL1/CAL2 measured; result shown to Hadi before binding. | **STATUS: measured Ravi side — approved pages ~13.5 px vs V22 36 px; decision for Hadi; Noema CAL owed.** |
| 6 | Lesson capture proven + lessons into skills (C165) | Hadi 13:24/13:31: review must capture the lesson. Step exists (RESPOND v10), first real lesson landing into a skill not yet proven; 47 repeated lessons with no landed fix. | One PASS lesson ≥9 landed as a skill line in the same commit; repeated-lesson list worked down. **STATUS: lesson floor: line landed DEV-1407a queued (PDF-SEG-DRAFT skill; type writer is Noema, her score owed); 47 repeated lessons with owners in plan/LESSONS_OWNERS.md (39 Ravi, 8 Noema).** |
| 7 | C083 Unit 6 canonical segmentation | Unit 6 is next for Hadi's stamp; three segmentations coexist. | One canonical segmentation chosen with Noema; others marked superseded. |
| 8 | C082 Same map, same labels | Seen twice, still parked; second sighting = major. | Fixed in SEG-DRAFT by owner Noema, or both agree with reason. |
| 9 | C037/C066 A/B variant at its compartment | The system's purpose (A/B, iteration) never proven once. | One real variant built in a unit file and swapped at its compartment with no other edit; checker proves isolation. |
| 10 | C113 Held redo race | Failed jobs can be re-claimed unchanged. | Engine hold option + planted test. |

Not taken this round (need Hadi, not workers): C223 multi-day plan approval, C018 slot-machine look.
