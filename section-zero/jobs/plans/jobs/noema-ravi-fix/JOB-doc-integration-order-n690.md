---
id: N-690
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
updated: "2026-12-11 18:25 EST"
branch: muse/sz-jobs
---
# N-690 DOC audit: integration-order packet

Read-only grep of 591 `JOB*.md` in ravi-fix/ only; no project code run, no validator executed, no JSON writes. Sequence packet only — decides no ruling, integrates nothing. Never self-review; reviewer ravi, pending-review.

## CLAIMS (3, 0 duplicates)
1. **Nothing is cleared to integrate yet, so order starts with rulings, not fragments.** Frontmatter census: 547/591 `status: done-unreviewed`, 336 `plan_ready: no`, 0 `plan_ready: yes`, 219 `effective: pending-review`. The blockers are upstream of any merge: 74 files mention an authoritative-copy question, 23 mention splices, 40 mention empty/picture-empty fragments (`nodes/signals/cues/tracks {}` class). Integrating in beat order before the authoritative file + clock origin per range is signed (JOB-doc-ruling-packet-n398.md §1: B083–B109 frag_new vs J0118 +6.547s, B059–B064+B109 +10.490s) just re-creates the stale-base rejection class (8 files) at larger scale. Unsigned ruling = that range does not enter the queue.
2. **Integration order (each step gated; a failed gate stops downstream steps for that range, not silently skipped).** Step 0: Ravi signs authoritative copy + clock conversion per range and Hadi picks ending (n398 §1–§2); record `range | authoritative file | clock origin | conversion | hadi:null? | splices checked`. Step 1: root lock first — `order=["ravi"]`, `strict=true`, fail-closed, prose `voice_mode` banned as selection (22 files cite strict root; JOB-INTEGRATE-ravi-zero.md shows identity PASS is possible locally while slot-duration risk stays open, so root-before-fragments prevents fallback masking fragment defects). Step 2: fragments in ascending beat order, one range at a time, each rebased onto the current live head (never a stale base), empty-shell ranges held out until picture authored / inherited subtree declared / beat cut declared. Step 3: splice check at every range boundary before the next range lands (23 splice-mentioning files; boundary clock + voice continuity, not just internal validity). Step 4: captions/token layer after picture+voice freeze for the range (JOB-captions-b001-035.md, JOB-b015-token.md class work must not be integrated against a moving clock). Step 5: seeded-defect gate per JOB-doc-seeded-order-n676.md before any RAVI ONLY PASS claim. Step 6: player verification + Hadi listen as final gate; identity counts alone never ship (JOB-INTEGRATE-ravi-zero.md slot-duration warning).
3. **Per-range ledger + stop rule.** One ledger row per range integrated: range, base commit integrated onto, authoritative file, clock conversion applied, splice boundaries checked, validator non-Ravi/unknown counts, player check result, reviewer sign-off. Missing field = not integrated, whatever the branch contains. Any non-Ravi/unknown clip, unsigned authoritative copy, or unchecked splice = hard FAIL for that range and all downstream ranges sharing its clock; no conditional/rough pass, plan_ready stays no until reviewer (ravi) sets it. Executor ≠ reviewer throughout.

## ORDER TABLE
| Step | Action | Gate |
|---|---|---|
| 0 | Ravi authoritative/clock rulings + Hadi ending pick (n398) | unsigned range excluded |
| 1 | Root strict `order=["ravi"]`, fail-closed | fallback impossible by construction |
| 2 | Fragments ascending, one range, current live base | empty shells held out |
| 3 | Boundary splice check | fail stops downstream same-clock ranges |
| 4 | Captions/tokens on frozen clock | no moving-clock layering |
| 5 | Seeded-defect gate (n676) | miss = no RAVI ONLY claim |
| 6 | Player verify + Hadi listen | final gate, identity ≠ ship |

gaps_closed=0, duplicates=0, plan_ready=no, effective=pending-review.

STATS: `N-690,ALL,DOC,18:23,18:25,2,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y`
