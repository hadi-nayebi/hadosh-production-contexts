---
id: N-688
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

# N-688 DOC audit — Ravi-ruling queue packet

Read-only grep of `JOB*.md` in this directory only; no project code run. Packet for Ravi to rule in batches; worker resolves none, never self-review.

## Claims (max 3, 0 duplicates)

1. **Queue is unreviewed at scale, not a short ruling list.** 591 `JOB*.md`; frontmatter status: 547 `done-unreviewed`, 7 `done-partial-unreviewed`, 29 `done`, 3 `done-partial`, 2 `pending`, 1 `blocked`, 2 `?`. Only 219 carry `reviewer: ravi` / `effective: pending-review`; `plan_ready: no` (incl. quoted/annotated variants) dominates, no `plan_ready: yes` found. 363 files contain `OPEN`. Decision for Ravi: rule by packet/theme below and sign reviewer fields, or dashboard counts will keep reading done-unreviewed as progress while plan_ready stays 0. — src: grep counts over `JOB*.md` in this directory, 2026-12-11 18:25 EST

2. **Hardest rulings are ARC boundaries + always-13 conflicts (Hadi/Ravi, never worker-fixed).** ARC-1/2 split OPEN (`JOB-ctx-code-b003-n442.md`, `JOB-ctx-code-b008-n447.md`); ARC-3/4 boundary B034/B035/B036 (`JOB-arc-tag-b021-035-n234.md`, `JOB-arc-tag-b036-048-n235.md`); 13-arrow: B049 12 visible/cutter hidden, B055/B056 average-arrow exemption, B060/B061 14 purpose boats, B062/B063 derived step/copy arrows, B066/B067 12 homes, B076 12+material copies + ≤5-label vs five-direction carry. — src: `JOB-arc-tag-b049-068-n236.md`; B049/B056/B060/B066/B076 ctx-code jobs in this directory (grep `OPEN for.*Ravi|Hadi/Ravi`)

3. **Next ruling batch: Ravi-only strictness + draft-vs-locked authority.** Default-asset Hadi traps B013/B014 (Ravi clip alternate only, contrast strict B015), placeholder≠final + P063 Hadi-variant traps B074/B077; draft-vs-locked/approved contradictions B001–B004, B011, B015 (incl. B015 second-sentence conflict), B003 Hadi comment #1 round-trip vs approved framing. One non-Ravi clip in Ravi-only = hard FAIL, so these block any PASS until Ravi rules strict selection/no-fallback and which status governs. — src: `JOB-ctx-code-b013-n452.md`, `JOB-ctx-code-b014-n453.md`, `JOB-ctx-code-b001-n440.md`, `JOB-ctx-code-b003-n442.md`, `JOB-ctx-code-b004-n443.md`, `JOB-ctx-code-b015-n454.md`; B074/B077 ctx-code jobs in this directory

## Ruling order proposed for Ravi
P0: claim 3 strictness (voice identity) → P1: claim 2 ARC/13-arrow (blocks PLAN tagging/counts) → P2: claim 1 batch sign-off of remaining done-unreviewed by beat/kind, reviewer≠owner.

Gaps: grep-only, no live-head/player verification, no ruling made here. gaps_closed=0, duplicates=0, json_writes=0, plan_ready=no. Never self-reviewed; reviewer ravi, pending-review.
