---
id: N-703
beat: ALL
kind: DOC
owner: noema
reviewer: ravi
status: done-unreviewed
plan_ready: no
gaps_closed: 0
duplicates: 0
json_writes: 0
---
# N-703 DOC next CODE candidates (read-only grep JOB*.md, no project code run)

Baseline: CODE B001-B111 all done-unreviewed (JOB-ctx-code-b001-n440..b111-n371 + b049-b068 set); no pending CODE row remains, so next CODE = fix/rework. Primary present locally per JOB corpus: assets-intake/{oned,computer,glaze} only; grounded/comment/five/continuity/workshop absent, so candidates needing those are excluded, as are ruling-blocked packets: B036-B045 (N-678: no live fragment/Ravi clips), B033 (N-679: 0/4 closure inputs), B024 (N-680: Hadi A/B unrecorded), root-strict/captions-root (N-681/N-683: Ravi's job r-013, live root absent). Never self-review; reviewer ravi.

## CLAIMS (3 ranked candidates, 0 duplicates)
1. **RANK 1 CODE B013+B014: make Ravi-only selector strict in integrated b011-015.json.** Primary present: integrated copy read in N-452/N-453 + oned/ primary (N-434/N-435); defect is default-asset trap `asset:"fold-voice-13"/"swap-voice-14"`, `voices:{hadi:<same>,ravi:"ravi-b013"/"ravi-b014"}` (N-691 claim 2), with in-fragment pattern to copy: strict B015 `hadi:null`. No Hadi/Ravi ruling needed to remove fallback; acceptance = validator/text audit shows non-Ravi/unknown=0 for B013/B014 and no default resolves to Hadi, Ravi confirms same on live head (live fragment absent here is the gap, not a blocker to preparing the patch).
2. **RANK 2 CODE B010: sync sz-jobs b006-010.json voice-10 from live copy.** Primary present both sides per N-449: sz-jobs `ravi:null` (L5385-5402) vs live-3f47149 copy `ravi:ravi-b010` (L5411-5416); fix already exists, only propagation missing, so smallest CODE job with hard-FAIL removal (Ravi-only render from sz-jobs must fall back/mute/fail). Exclude B010's draft-purpose/layer/55ms-lead items (N-449 claims 2-3, Hadi ruling) from this job's scope.
3. **RANK 3 CODE B075: single purpose-colour table in staged b073-077.json.** Primary present: computer/ identities/palette via N-272 + staged JSON read in N-335; defect is channel-permuted colours (JSON sport #D679A8/transport #73D3A7 vs primary #A879D6/#A7D373) breaking recurring-category identity across B073-B078. Mechanical, no ruling needed if primary palette wins; exclude B075 clock/cue re-anchor (N-335 claim 1: placed Ravi onsets absent) — colour-only patch, player frame check owed to Ravi.

Gaps: live-head fragments/root absent on this host for all three (prepare-on-copy, Ravi integrates/verifies live); placed-clip player audit owed; plan_ready no, gaps_closed 0, effective pending-review.

STATS: `N-703,ALL,DOC,18:26,18:28,2,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y`
