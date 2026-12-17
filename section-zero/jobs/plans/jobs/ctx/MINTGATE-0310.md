---
id: MINTGATE-0310
family: FIX
stage: fix
status: done
owner: ravi
updated: "2026-12-17 03:10 EST"
attempts: 1
consumer: "python3 plans/core/jobs/mint_input_gate.py --selftest"
target_file: plans/core/jobs/mint_input_gate.py
---

done MINTGATE-0310

Hadi 01:24 audit structural fix (Ravi-main worker): test mints refused on inputs that can never pass —
(a) absent input / feedback source with no named producer, (b) two segment plans disagreeing in the input chain,
(c) pinned input PDF already in a LEGIBILITY-banned font (LEGIBILITY may declare expected_verdict: FAIL honest-fail rounds).
Layer: worker-role (builder/condenser/reviewer) own submit note remapped at mint from plans/hq/inbox_*/<iid>-submit.md
to plans/job_instances/<iid>.files/submit.md (65 types carried the inbox form in front matter; writer of
hq/inbox_ravi/PDF-ASSEMBLE-U6-ravi-REG3-submit.md = PDF-ASSEMBLE v13 front-matter hq_note); any worker target still
under plans/hq/inbox_* refuses; queueR207 no longer forces input-gate notes (RAISE10 legibility_note) into target_files.
Engine seal/seal-evidence and audio/ops/review/pinned note checkers accept the contract path. check_types W-LAYER flags
front-matter inbox submits (40 -> 68 types).
