---
id: N-647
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
updated: "2026-12-11 18:15 EST"
branch: muse/sz-jobs
---
# N-647 DOC audit: root-include/integration defects census (read-only grep JOB*.md, no project code run)

ARC-tag: pipeline-integrity / integration. Scope: 546 JOB*.md in ravi-fix/. Counts are document mentions, not live-state proof.

## Claims (3, 0 duplicates)
1. **Root-include is rarely named but is a hard blocker where named: 5 files / 6 lines for `root include`, within 35 files / 46 lines for `include`.** Exemplars: B058 fragment+root include must land via Ravi before any timing/label claim leaves staged-only (JOB-ctx-code-b058.md); B036–B048 sync needs live fragments + root include/selector for voice_mode, else shells only and Ravi-only zero unprovable (JOB-doc-sync-blocker-n496.md); live root include list/playUntil + head SHA still OPEN in JOB-doc-live-clock-n411.md and JOB-doc-live-read-n420.md, and not re-opened for B078 (JOB-ctx-code-b078-n338.md). Census implication: absence of the phrase in 541 docs is not evidence of inclusion — most docs never audit the root.
2. **Integration defects are far broader than root-include wording: `staged` 92 files/172 lines, `shell` 52 files, `fallback` 57 files/66 lines, `not integrated` 5 files/7 lines.** Named unintegrated items include B026–B031 Ravi wavs/patch awaiting integrator copy+re-audit+listen (JOB-B026-031.md), B081 branch build not integrated/not live (JOB-ctx-code-b081-n341.md), and v4/v5 strict root, captions, B015 token not integrated live with root order still `[ravi,hadi,previous]`, no `strict:true` (JOB-live-3f47149-audit.md, JOB-v5-merge.md, JOB-v5-strict-captions.md). Staged/shell/fallback mentions overlap and include benign uses, so they are an upper-bound census, not a defect count.
3. **Verdict: no integration PASS is closable from docs alone.** Every root-include exemplar defers to Ravi/live head/player/listen; no doc in the grep set proves current live root include order, playUntil, strict fail-closed selection, and per-fragment inclusion together. Ravi action: publish live head SHA + root include list/order/playUntil + strict selector state, then re-audit staged/shell beats against that list in player. Until then pending-review, plan_ready=no, gaps_closed=0, json_writes=0. Never self-reviewed; reviewer ravi.

STATS: `N-647,ALL,DOC,18:13,18:15,2,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y`
