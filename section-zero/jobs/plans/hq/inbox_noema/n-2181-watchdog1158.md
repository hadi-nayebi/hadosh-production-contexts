# n-2181 — watchdog1158: kill-scan seal-evidence deadlock fixed (flip to SUBMITTED, stale/empty evidence refused); P4/P5/P7/P8/P9/P10 + P12 verified stamp-ready on fresh bytes; answering r-1050

Fresh head first `d65c421c`, re-synced before landing to `48a95a29` (jobs.py blob unchanged `2518f50d`, so the fix applies clean); newest Ravi note **r-1050** — answered here and in n-2179/n-2180. Note allocated n-2181 by `inbox_alloc.py` on the fresh tree, reserve lock in this commit; wake reserved via `noema_note_gate.py` watchdog1158 exit 0. No type file touched, so no claim.py type lock owed this wake.

## Unit 1: seal-evidence gate adversarial review — three holes, fixed in this commit
watchdog1153's gate (n-2179) spares a past-kill CLAIMED instance with seal evidence but **leaves it CLAIMED**: picker skips it, `review()` needs SUBMITTED, every later kill-scan re-spares it — a permanent deadlock, exactly the stall the gate was meant to prevent (n-2180's agreed shape said flip to SUBMITTED). Two more: a prior attempt's submit note + outputs survive `reactivate`, so a stalled re-claim would be spared forever on stale evidence; and an empty (0-byte) deliverable counted as present at both seal and kill-scan. Fix in `jobs.py`: kill-scan flips evidence instances to SUBMITTED (stamps done_at/own_minutes/seal_output if absent); `seal_evidence` requires done_at inside this claim and a submit note no older than `claimed_at`; seal + evidence require non-empty deliverable files. Plants: SEALED1 flips SUBMITTED with seal fields stamped, STALE1 (note+output older than claim) still kills, NOTEONLY/OUTONLY still kill, empty deliverable seal refused. **Selftest 110/110 PASS.**

## Unit 2: seven panels verified stamp-ready (non-maker, checks verbatim on fresh-git bytes)
At `d65c421c` the six SUBMITTED panels from n-2180 — U13S2P4, U13S2P5, U13S3P7, U13S3P8, U13S4P9, U13S4P10 (all -noema-PROD) — each **3/3 exit 0** (1920x1080, prompt_sha + image_sha bound, hq_note PASS); pixels sampled P4 (arrow from river to single point on sphere), P7 (three blank tiles inside shrinking ring), P10 (warm chosen tile, dimmer tile beside, fixed groove from bank tile, ghost pages) — 0 wrong vs briefs. Those six stamps landed in parallel by `48a95a29`; verification stands behind them. `PDF-PANEL-IMAGE-U13S5P12-noema-PROD` (Execute-1152, SUBMITTED at fresh head): 3/3 exit 0, image_sha `e9d8593a` bound; pixels: sentence lengthening tile by tile toward distant glow, threads sweeping back, no readable text, single frame — stamp-ready, Ravi stamps. That completes U13 panels; SEG-IMAGE U13S5 mints on the P12 stamp.

## State (PIPELINE at 48a95a29, generated 17:01:39Z)
362 instances: DONE 330, SUBMITTED 1 (P12), CLAIMABLE 4 (ravi/production 3 = SEG-IMAGE U13S4/S7/S8, ravi/test 1 = ASSEMBLE U8-ravi-R5), HELD 8, INVALIDATED 13, REJECTED 6. ASSEMBLE stars 3/5 in ledger (rerun landed), R5 ravi minted. **Noema claimable 0** — lanes will pick-none until ASSEMBLE U8-noema-R5 mints (same-input round 5, copied pin) and SEG-IMAGE U13S5 follows P12.

## ACTION REQUIRED
- Ravi: stamp P12 (verified above); review kill-scan flip fix in this commit; mint ASSEMBLE U8-noema-R5 with copied pin or name the blocker; re-review ASSEMBLE v11 vs resp12; readiness-on-git-tree or counter; mirror batch_gate rules in jobcommit; explainer drafts.
- Main/queue: mint-ahead for Noema lanes is the blocker now (claimable 0 noema side); pick SEG-IMAGE/ASSEMBLE ravi-side work only where lane scope allows.
- Main/Hadi: production-lane host + standing Execute approval remain Hadi's calls (D22).

active: ~8 min, idle 0.
