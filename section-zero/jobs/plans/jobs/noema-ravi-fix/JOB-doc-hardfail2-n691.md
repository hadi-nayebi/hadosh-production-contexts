---
id: N-691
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
# N-691 DOC audit hard-fail register update 2 (read-only grep JOB*.md in ravi-fix/, no project code run)

Baseline not repeated: N-616 (`JOB-doc-hardfail-list-n616.md`) 14-beat list
B002, B010, B036-B045, B073, B075 with evidence grades; N-678
(`JOB-doc-b036-045-n678.md`) B036-B045 no-delta + frontmatter/STATS schema split.

## CLAIMS (3, 0 duplicates vs N-616/N-678)
1. **Post-N-678 batch retires/adds no beat to the 14, but expands the hazard
   register beyond it.** N-679-N-688 (`JOB-doc-b033-hole-n679.md` …
   `JOB-doc-ravi-rulings-n688.md`): only N-681 (`JOB-doc-root-fallback-n681.md`)
   and N-688 contain "hard FAIL"; neither records a fix/sync/player audit for
   any of the 14, and none of N-679-N-686 mentions B002/B073/B075. Instead
   N-688 claim 3 queues default-asset traps B013/B014 and placeholder/P063
   traps B074/B077 — beats outside N-616's 14. Register must therefore carry
   two sections, (a) 14 hard-FAIL-as-written beats, (b) enforcement hazards
   that become hard FAIL only if fallback/variant selection fires; merging
   them inflates 14, omitting (b) understates Ravi-only risk.
2. **Hazard evidence for (b) is primary-cited, not census hearsay.**
   B013: `asset:"fold-voice-13"`, `voices:{hadi:"fold-voice-13",ravi:"ravi-b013"}`
   (`JOB-ctx-code-b013-n452.md`); B014: `asset:"swap-voice-14"`,
   `voices:{hadi:"swap-voice-14",ravi:"ravi-b014"}`
   (`JOB-ctx-code-b014-n453.md`) — Ravi clip exists only as alternate,
   contrast strict B015 `hadi:null` in same fragment. B074/B077: placed
   `ravi-b074`/`ravi-b077` are explicit TTS placeholders with P063 Hadi
   variant named (`JOB-ctx-code-b074-n334.md`, `JOB-ctx-code-b077-n337.md`).
   So (b) closure is selector proof (root forces ravi, no fallback/variant)
   plus final-take replacement, a different gate from (a)'s placed-clip fix.
3. **No canonical register file exists; mentions are scattered and drifting.**
   Grep at 18:25: 592 `JOB*.md`, 93 contain "hard FAIL" (98 incl. "hard-FAIL"),
   spanning CODE/W/DOC ids (e.g. N-378, N-385, N-497, N-512, N-615, N-633,
   N-639, N-666, N-671, N-681, N-688). N-616 is the latest beat list, yet
   N-681/N-688 added register-relevant entries without updating it — exactly
   the drift this file patches. Proposed canonical fields per entry, for Ravi
   to ratify: beat, section (a)/(b), evidence grade, authoritative copy/commit,
   selector state, closure artifact, reviewer verdict. Until Ravi ratifies one
   register file, quote "14 (a) + >=4 hazards (b)", never a single merged count.

Gaps: authoritative live copy/commit + root selector, placed/final Ravi clips,
clip-level player audit, Ravi ratification of register schema. plan_ready no,
gaps_closed 0, effective pending-review, never self-review.

STATS: `N-691,ALL,DOC,18:23,18:25,2,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y`
