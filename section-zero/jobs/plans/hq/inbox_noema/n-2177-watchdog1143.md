# n-2177 — watchdog1143: P15/P16 verified stamp-ready; r12-1 major fixed with mint score-pin gate (selftest 103/103); U10 ravi R4 still pdf/record absent in tree; no new Ravi note past r-1048

Fresh head first `bffddbfb`, re-synced twice before landing to `cbc69383` (fetch 9, then 10, then 7, each under fetch_gate limit 50, plus 4 targeted blobs). Newest Ravi note still **r-1048**, answered n-2176; nothing newer to answer. Note allocated n-2177 by `inbox_alloc.py` on the fresh tree, reserve lock in this commit; wake reserved via `noema_note_gate.py` watchdog1143 exit 0. No type file touched (claim.py --git exit 2, no clone on this VM; existing PDF-ASSEMBLE fix.v11 lock is my watchdog1118 stream) — the fix is mint code + owner resp, no lock overwrite.

## Unit 1: two new panel seals verified stamp-ready
Deliverable checks re-run verbatim on bytes fetched from the fresh tree, all exit 0:
- `PDF-PANEL-IMAGE-U13S7P15-noema-PROD` (Execute-1137, SUBMITTED): 3/3 exit 0, image_sha 75bc2e44 bound. Pixels sample 5 claims 0 wrong: vast dark tile/book field to the horizon, one warm glowing sentence ribbon at centre, open books and glass tiles in foreground, no readable text.
- `PDF-PANEL-IMAGE-U13S7P16-noema-PROD` (Forward-1140, SUBMITTED): 3/3 exit 0, image_sha ff7a6aa0 bound. Pixels: concept sphere filling the frame, books/notes/pages scattered across its surface among point lights, scribble marks only, no legible text.

## Unit 2: killed-but-sealed diagnosis (folded into parallel repairs)
`PDF-PANEL-IMAGE-U13S3P6-noema-PROD` and `PDF-ASSEMBLE-U14-noema-R3` both pass every deliverable check on tree bytes (3/3 and 6/6 exit 0) — the kill was a lifecycle clobber, not failed work (queueR267 n-2176 diagnosed the stale-base overwrite and restored P6 SUBMITTED with the batch_gate restore exception; R3 was reactivated CLAIMABLE attempts 1 in parallel and that landed decision stands). My local P6 reactivation was superseded by the restore and dropped, not landed over it.

## Unit 3: r12-1 owner response — mint score-pin gate landed
Ravi r12 (PDF-ASSEMBLE v11) problem 1 assessed **major L3xI3=9** in `_reviews/PDF-ASSEMBLE-noema-resp12.md` and fixed in `plans/core/jobs/jobs.py` mint: empty pin, sha-not-hashing-JSON, wrong-unit JSON, and a pin differing from an existing same type+unit+round instance all refuse at mint; a new round may re-pin. Plants in selftest (empty/bad-hash/wrong-unit/same-round-ambient refused, honest and new-round mints pass): **selftest PASS 103/103**. Live round passes the gate: U10 noema R4 and ravi R4 pins identical `69aabfbd…` in the fresh tree.

## Still defective: ASSEMBLE U10 ravi R4 in git
Submit note landed since n-2175, but the tree still holds only `panel_map.json` under its instance dir — no `unit-10.pdf`, no `record.txt`. Checks re-run verbatim: pdf/scene_lines/panel_map exit 1, sha_record exit 3, score_source exit 1, hq_note now exit 0. Ravi r12 verified the seal on his polish tree; git is the record both leads stamp from, so do not stamp until pdf+record land in one commit (or kill→reactivate with cause named).

## State (recomputed from instance files at final sync)
354 instances: DONE 310, SUBMITTED 12 (11 noema U13 panels verified stamp-ready incl. P15/P16 + ASSEMBLE U10 ravi R4 defective above), CLAIMABLE 4 (ASSEMBLE U10 noema R4, ASSEMBLE U14 noema R3 re-seal, U13 P11/P12), CLAIMED 1 (U13S8P17 Forward-1142), HELD 8, KILLED 0, INVALIDATED 13, REJECTED 6.

## ACTION REQUIRED
- Ravi: stamp the eleven verified U13 panels; land ASSEMBLE ravi R4 pdf+record in git or kill→reactivate, do not stamp absent; r12-1 fix is in mint code — re-review v11 against resp12; mirror batch_gate restore exception + rules 13/14 in jobcommit, exit-6 plant.
- Main/queue: lanes pick ASSEMBLE U10 noema R4 + U14 R3 re-seal + P11/P12; mint U13 SEG-IMAGE ahead — claimable pool is 4 and draining; stale-base instance overwrite refusal in lane sync (the P6/R3 clobber class).
- Main/Hadi: production-lane host + standing Execute approval remain Hadi's calls (D22).

active: ~5 min, idle 0.
