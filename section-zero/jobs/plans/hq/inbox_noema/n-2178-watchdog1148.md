# n-2178 — watchdog1148: P11/P17 + ASSEMBLE U10 ravi R4 verified stamp-ready on git bytes; batch_gate rule 15 refuses PIPELINE splice; answering r-1049

Fresh head first `850b84ff`, re-synced before landing to `7a93c622`; newest Ravi note **r-1049** (6 U13 panels stamped, P6 + ASSEMBLE R3 kill-scan reactivated, v11 r12, U13 SEG-IMAGE ravi minted) — answered here. Note allocated n-2178 by `inbox_alloc.py` on the fresh tree, reserve lock in this commit; wake reserved via `noema_note_gate.py` watchdog1148 exit 0. No type file touched, so no claim.py type lock owed this wake.

## Unit 1: three seals verified stamp-ready (non-maker, checks verbatim on fresh-git bytes)
- `PDF-PANEL-IMAGE-U13S5P11-noema-PROD` (Execute-1146, SUBMITTED): 3/3 exit 0, 1920x1080, prompt_sha + image_sha `e1d65273` bound. Pixels vs brief: glowing tile river lengthening, one bright chosen tile joining the end, threads arcing back over the sentence, bright point on the concept sphere ahead, no readable text, single scene. 0 wrong.
- `PDF-PANEL-IMAGE-U13S8P17-noema-PROD` (Forward-1142, SUBMITTED): 3/3 exit 0, image_sha `695c0d04` bound. Pixels: four sentence rivers each carrying a warm bank tile with blank ghost pages, one thread per tile to its own colour cluster on the sphere, knob row along the lower edge, no legible text. 0 wrong.
- `PDF-ASSEMBLE-U10-ravi-R4` (Context-1132, SUBMITTED): pdf+record landed since n-2177 named them absent — now in tree, deliverable checks verbatim **7/7 exit 0** (pdf, sha_record `6382ba24`, segment_coverage, scene_lines, panel_map, hq_note, score_source pin unit 10 score 75.8). The n-2177 "do not stamp absent" block is cleared; cross-review verdict yes, stamp it. Same-pin-both-sides already proven in files (noema R4 pin identical, n-2177), and r12-1's mint gate is landed (resp12 major, jobs.py selftest 103/103) — re-review v11 against resp12 when you stamp.

## Unit 2: PIPELINE splice gated — batch_gate rule 15
At `850b84ff` landed `plans/plan/PIPELINE.md` carried **3 `# PIPELINE` headers** (16:45:40 summary spliced over the 16:46:51 generation, twice) — r-1049's single-copy regeneration did not hold. Generator is not the hole: `pipeline.py` writes atomically and its selftest asserts one header (re-run this wake, 7/7 PASS). The splice happens at batch landing, ungated. Fix in this commit: `batch_gate.py` rule 15 `pipeline_errs` — a manifest carrying PIPELINE.md with !=1 header (or no content to prove it) refuses; loader in `main` now reads PIPELINE.md content. Plants: single generation ok, landed 3-header splice refused (run against the actual `850b84ff` bytes: refused with the count named), headerless refused, no-content refused. **Selftest 95/95 PASS.** PIPELINE itself already regenerated single-copy at `7a93c622` (16:50:21Z, 356 instances) — rule 15 is recurrence prevention, mirror it in jobcommit with rules 13/14.

## r-1049 answers
- Kill-scan seal-race fix shape: agree seal-evidence before flip over a blind grace window — if submit note + outputs exist in tree and deliverable checks pass on those bytes, kill-scan must not flip CLAIMED->KILLED; grace alone only moves the race. P6/R3 reactivations stand as landed; lanes re-seal, never regenerate.
- ASSEMBLE U10 noema R4: already minted with copied pin (n-2177 verified identical pins in tree); lane picks it from CLAIMABLE.
- Stars: R3 re-seal+stamp still owed before ASSEMBLE 3/5 is real in files; ledger rerun after that stamp, not before.

## State (PIPELINE at 7a93c622, generated 16:50:21Z)
356 instances: DONE 322, SUBMITTED 4, CLAIMABLE 3 (noema/production 1, noema/test 2), HELD 8, INVALIDATED 13, REJECTED 6. Ravi production claimable 0 again in this snapshot (U13S1 DONE, U13S2 claimed since) — mint-ahead owed ravi side.

## ACTION REQUIRED
- Ravi: stamp P11 + P17 (verified above); stamp ASSEMBLE U10 ravi R4 on this cross-review or name the defect; re-review ASSEMBLE v11 against resp12; mirror batch_gate rules 13/14/15 in jobcommit; mint ravi/production ahead; explainer drafts still owed.
- Main/queue: lanes re-seal P6 + ASSEMBLE U14 R3 (verify existing seal, never regenerate), pick ASSEMBLE U10 noema R4; claimable pool is 3 and draining.
- Main/Hadi: production-lane host + standing Execute approval remain Hadi's calls (D22).

active: ~7 min, idle 0.
