---
id: N-648
beat: ALL
kind: DOC
status: done-unreviewed
owner: noema
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
gaps_closed: 0
duplicates: 0
updated: "2026-12-11 18:13 EST"
branch: muse/sz-jobs
---
# N-648 DOC audit: validator defects census

Read-only grep of `JOB*.md` in ravi-fix/ only (546 files at snapshot); no project code run, validator not executed. ARC-tag: cross-cutting verification gate. Never self-review; reviewer ravi pending-review.

## CLAIMS (3, 0 duplicates)
1. **Validator coverage is narrow and identity-only.** `validator` appears in only 28/546 files (5%); of its lines, 31 say PASS vs 26 naming fail/blind/not-checked/missing/must-add. The repeated PASS is one check — Ravi-zero identity `41/41` (12 files) — while `non-Ravi` is discussed in 83 files and `strict` root in 74. Census verdict: corpus treats a single identity count as "the validator", leaving most defect classes below outside any gate.
2. **Known blind spots are recorded but not closed into the gate.** Slot-duration: JOB-INTEGRATE-ravi-zero records 9 takes exceeding placed slots (e.g. B027 11.40s vs 3.265s slot) explicitly "not checked by validator", lesson "slot-duration check belongs in validator next iteration" — still a proposal. Captions: B015 was caption-wrong while identity validator passed; "add caption==take-text check" proposed, caption+validator co-occur in only 5 files. Geometry: zero-size label parent boxes (5 files) defeat overlap/legibility validators; `on_screen_text` contradictions span 112 files with no inventory check. Frontmatter: N-373 found YAML type traps, validator must reject — no evidence of enforcement.
3. **Identity PASS certifies labels, not voices, and lacks negative proof.** N-391/N-400: counting `voices.ravi`/`ravi-b0xx` keys passes a renamed Hadi take; content identity needs Ravi-confirmed manifest+hashes (only 3 files mention hash+manifest) and unknown=no-manifest-entry definition. Negative test (remove/rename a take → hard FAIL naming beat) appears in 7 files as requirement, not as recorded result; warnings tolerated (`0 errors/22 warnings` once recorded as progress). Until manifest-hash gate + slot/caption/geometry checks + negative test all run on live head: plan_ready=no.

gaps_closed=0, duplicates=0, plan_ready=no, effective=pending-review.

STATS: `N-648,ALL,DOC,18:13,18:14,1,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y`
