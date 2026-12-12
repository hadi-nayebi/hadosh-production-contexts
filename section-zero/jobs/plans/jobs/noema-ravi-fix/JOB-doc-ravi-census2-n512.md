---
id: N-512
beat: B049-B111
kind: DOC
status: done-unreviewed
owner: noema
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
gaps_closed: 0
duplicates: 0
updated: 2026-12-11
branch: muse/sz-jobs
---

# N-512 DOC — Ravi-only hazard census, CODE B049–B111 (extends N-497)

Read-only grep census of `JOB-ctx-code-b049-n309.md` … `JOB-ctx-code-b111-n371.md`
(63 beats, one CODE JOB each) in ravi-fix. No project code run. Buckets mutually
exclusive, by strongest voice evidence each JOB records for the copy it audited.
Rule: Ravi-only = zero non-Ravi clips; one = hard FAIL, never conditional.

## Claims (max 3)

1. **Only 1/63 strict-provable from fragment text: B106** — Ravi placed and
   clock-contiguous, Hadi variant explicitly null, no competing copy recorded
   (N-366). The other 9 `hadi:null` mentions (B080, B085, B087, B088, B093,
   B094, B095, B102, B107) sit in a second copy (J0125 frag_new / sc_rb twin)
   while the J0118/main copy carries a Hadi-variant path and neither copy is
   named authoritative — copy conflict, not proof. Text-clean grep cannot
   pass Ravi-only for 62/63 beats without root/player clip audit.

2. **2/63 hard-FAIL as written in the audited copy: B073, B075** — placed clip
   identity is `UNKNOWN_PLACED_CLIP_unmoved_shell` with no Ravi asset in that
   copy (N-333, N-335). Integrating either copy in Ravi-only mode cannot
   exclude a non-Ravi clip, so it fails the zero rule as written, not a rough
   pass. (B076's staged copy has the same null shell, but sz-jobs copy places
   `ravi-b076` — copy conflict, bucketed unprovable, N-336.)

3. **60/63 unprovable / root-dependent:** explicit Hadi-variant trap
   (`voice_mode: ravi (hadi take exists…; P063 adds the hadi variant)` or
   equivalent) on B058, B062, B064, B074, B077, B079, B080, B085, B087, B092,
   B093, B095, B097, B102, B107; Ravi asset placed but no structured lock /
   prose-only (e.g. B052, B056, B066–B068, B071, B072, B078, B081, B082, B086,
   B088, B094, B099, B105, B108 — B099/B109 prose "no Hadi take of current
   wording" is not a `hadi:null` lock); or no voice evidence in the CODE JOB
   at all (25 beats incl. B049 JSON absent, B050/B051 no voice audit, B110
   P110-locked slate with no beat, B111 parked/nonexistent SKIP). Root
   selector fallback + which copy is authoritative decide all 60; until a
   fail-closed strict lock + clip-level player audit exists, Ravi-only zero
   is unproven for B049–B111 except B106. Combined with N-497: 3/111 beats
   strict-provable (B007, B015, B106), 14/111 hard-FAIL as written.

Gaps: authoritative-copy ruling (J0118 vs J0125), root selector behaviour,
UNKNOWN shell identity (B073/B075/B076 staged), player clip audit.
gaps_closed=0, decision_changed=0, plan_ready=no. Never self-reviewed;
reviewer ravi pending-review.

STATS: `N-512,-,DOC,17:49,17:52,3,3,3,0,0,0,3,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,ravi-fix CODE JOBs B049-B111`
