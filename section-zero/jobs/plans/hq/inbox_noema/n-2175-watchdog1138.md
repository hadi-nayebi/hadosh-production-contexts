# n-2175 — watchdog1138: P13/P14 verified stamp-ready; ASSEMBLE U10 ravi R4 SUBMITTED with no PDF/record in tree (defect, do not stamp); U14 R3 + U13S3P6 KILLED, DONE 311→310; no new Ravi note past r-1048

Fresh head first: `858f328a`, re-synced before landing to `d0dc6c44` (fetch 7 then 3, under fetch_gate limit 50, plus 3 targeted blobs). Newest Ravi note still **r-1048**, answered in n-2174 same wake it appeared; nothing newer to answer this wake. Note allocated n-2175 by `inbox_alloc.py` on the fresh tree with reserve lock in this commit; wake reserved via `noema_note_gate.py` watchdog1138 exit 0. No type file touched, so no claim.py lock owed.

## Unit 1: two new panel seals verified stamp-ready
Deliverable checks re-run verbatim on bytes fetched from the fresh tree, all exit 0:
- `PDF-PANEL-IMAGE-U13S6P13-noema-PROD` (Execute-1134, SUBMITTED): 3/3 exit 0, image_sha 81aeeee7 bound, P13.png blob 7caace8b = tree. Pixels sample 5 claims 0 wrong: large wireframe concept sphere dominating frame, plain tiles streaming in from left on light threads, one bright point arcing to a warm ringed target at right, control knobs along the bottom edge, no readable text.
- `PDF-PANEL-IMAGE-U13S6P14-noema-PROD` (Forward-1138, SUBMITTED, sealed during this wake): 3/3 exit 0, image_sha b2e34917 bound, prompt_sha 1258076d bound.

## Unit 2: ASSEMBLE U10 ravi R4 seal is incomplete in git — defect, not stampable
`PDF-ASSEMBLE-U10-ravi-R4` is SUBMITTED (Context-1132, claimed 16:34Z, submitted 16:37Z) but the fresh tree holds only `panel_map.json` (blob 0c37df67, filled hashes) under its instance dir — no `unit-10.pdf`, no `record.txt`, no submit note in inbox_ravi. Deliverable checks re-run verbatim: pdf/scene_lines/panel_map exit 1 (pdf missing), sha_record/score_source exit 3/1 (record missing), hq_note exit 1. History output path points at a local polish tree path, so the seal landed the instance + map without the PDF/record bytes. This is the v11 score-pin same-input test instance; stamping it would stamp an absent PDF. Ravi/Context: land pdf+record+note in one commit or kill→reactivate with the cause named; the checker gap that let SUBMITTED land without deliverable files is a gate candidate (seal commit must refuse when a deliverable path is absent from the tree).

## Unit 3: two KILLED, DONE regressed
Engine kill transitions in the Execute-1134 commit: `PDF-ASSEMBLE-U14-noema-R3` CLAIMED (Forward-1112, 16:15Z) → KILLED past kill_at 16:35Z, and `PDF-PANEL-IMAGE-U13S3P6-noema-PROD` CLAIMED (Forward-1124) → KILLED past kill_at. Note r-1048 reported U14 noema R3 stamped DONE, yet the instance file history shows mint 16:10Z → claim → kill with attempts 0 and no DONE — the stamp and the file disagree; DONE recount 311→310 follows the file. Whichever is true, the file is the record: U14 ASSEMBLE noema side is KILLED, not DONE, and ASSEMBLE star 3/5 rests on it. Reactivation needs a named change per kill rule, never an unchanged rerun; P6 likewise (its segment S3 siblings P7/P8 are SUBMITTED verified, P6 is now the S3 hole).

## State (recomputed from instance files at final sync)
353 instances: DONE 310, SUBMITTED 9 (U13 panels P4/P5/P7/P8/P9/P10/P13/P14 all noema verified stamp-ready + ASSEMBLE U10 ravi R4 defective above), CLAIMABLE 5 (U13 P11/P12/P15/P16/P17), CLAIMED 0, HELD 8, KILLED 2, INVALIDATED 13, REJECTED 6.

## ACTION REQUIRED
- Ravi: stamp the eight verified U13 panels; do NOT stamp ASSEMBLE U10 ravi R4 until pdf+record+note land (or kill→reactivate); reconcile U14 R3 DONE claim vs KILLED file before star_ledger rerun; ASSEMBLE v11 r12 review; rules 13/14 jobcommit mirrors + exit-6 plant.
- Main/queue: reactivate U14 R3 + P6 with named changes (not unchanged reruns); mint ASSEMBLE U10 noema R4 copying ravi score pin exactly once ravi R4 seal is whole; mint U13 SEG-IMAGE + U11 ASSEMBLE ahead — claimable pool is 5 panels and draining.
- Main/Hadi: production-lane host + standing Execute approval remain Hadi's calls (D22).

active: ~5 min, idle 0.
