---
id: N-442
row: CTX-CODE-B003
beat: B003
family: CODE
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:40 EST"
attempts: 1
report: JOB-ctx-code-b003-n442.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 4}
start: "17:36"
end: "17:40"
branch: muse/sz-jobs
plan_ready: no
---

# N-442 CODE B003 observe (read-only text, no code run, json_writes=0)

ARC: ARC-1 Opening (own camera move, B001–? split OPEN) feeding ARC-2 1D (one number, ?–B020) — `sz-jobs/section-zero/jobs/plans/context/HADI_ARC_20261211-1635.md` v1.1, iterating, conflicts OPEN never worker-resolved. B003's job in that skeleton: state the task (words→numbers preserving meaning for a computer) before the 1D attempt proper.

Preflight: PARTIAL PASS, not clean. Read in full as plain text: `sz-jobs/.../plans/context/B003.md` (plan_ready: no, sources_read: 0, passes_done: 1), HADI_ARC file, prior `JOB-ctx-w-b003-n428.md`, and JSON beat B003 in `hidden_files/ravi-fix/integrated/section-zero/b001-005.json` (beats[2]: 9.367–14.1, U01, motifs M01/M04). Caveat: that JSON is a local integrated copy timestamped 2026-12-11 15:07 UTC; the live fragment B003.md cites (`polish/push/.../section-zero-b001-005.json`) is NOT on this host (`~/workspace/section-zero/` holds only assets-intake/ + sz-jobs/). Claims below are true of the copy read; Ravi must confirm they still hold on live head before acting. Not SKIP because a primary-shaped JSON was readable; not effective until Ravi reviews.

Duplicates checked: B003.md (clock 14.1 vs 14.567 gap, sfx-meaning @14.188, pacing/clutter/legibility STANDARDS breaches, asset-mapping gaps) and N-428 W (transcript vs motion-plan wording, motion-plan anchors, numeric-correction 520 vs 524). None repeated below; 0 duplicates.

## Claims (max 3)

1. **JSON beat omits the WORDS layer its own layer-notes depend on.** beats[B003].visual.layers = count (entrance, count-bounce), arrow, english, crt-light only. Yet arrow.why = "the curl arrow carries WORDS into numbers" and english.why = "ENGLISH leaves; WORDS stays as the subject" — no `words` layer is declared for B003 (it entered in B001, was not listed in B002 either), and B001's `numbers` layer (exited in B002) is silently replaced by `count` with no field saying so. A plan/render check reading only this beat cannot verify WORDS persists through B003 or that count≠numbers; persistence is implicit in root-layer timelines. Fix direction for PLAN (not done here): declare words as held layer in B003 or document the hold convention in the fragment readme. — src: integrated/section-zero/b001-005.json beats[B003].visual.layers vs beats[B001]/[B002].visual.layers
2. **JSON encodes unresolved Hadi direction, contradicting B003.md's "approved" framing.** beats[B003].purpose is a tautology ("Turn words into numbers — draft: needs Hadi") and status reads "Doc verdict: Mixed. Revised in this cut… Open: Hadi comment #1 'turn into numbers and back' — recommend keep (narration change would need new take)". B003.md hadi_direction[0] instead records "Beats 001-010 approved (2026-12-10)" from MEMORY.md with H pass not done. Both cannot be authority: if comment #1 is still open, B003 is not locked and the ARC-1 task statement (one-way conversion) may yet become round-trip, which changes what the loop arrow must show. OPEN for Ravi/Hadi; worker resolves neither. — src: integrated b001-005.json beats[B003].purpose/.status vs sz-jobs B003.md hadi_direction[0], gaps[3]
3. **No ARC tag in JSON; unit/act boundaries disagree with ARC skeleton.** JSON gives B003 unit U01 + motifs M01/M04 and root story Act 1 = B001–B008, Act 2 (one number) = B009–B020. ARC file gives ARC-1 Opening B001–? (split point OPEN gap #3) and ARC-2 1D ?–B020, and requires every beat's PROPOSED rows to name its ARC step or be a GAP. B003.md carries no ARC tag either (only CONCEPTS C001-005-5). So the beat that states the whole film's task is untagged in both JSON and context doc, and U01/Act-1 boundaries cannot be checked against ARC-1/ARC-2 until the opening/1D split is ruled. Tag proposed here: ARC-1 (task setup), pre-ARC-2 — for Ravi to confirm, not asserted as settled. — src: integrated b001-005.json beats[B003].unit/.motifs + root story.arc[0..1] (section-zero-b001-035.final.json) vs HADI_ARC_20261211-1635.md ARC table + OPEN gap 3; B003.md CONCEPTS

## Assessment

- claims: 3; sourced_items: 3; new_items: 3; duplicates: 0
- gaps_closed: 0; decision_changed: 0 — defects/conflicts flagged, none resolved
- defects: 3 (missing words hold declaration; open Hadi comment #1 vs approved framing; missing ARC tag / boundary mismatch)
- plan_ready: no — live-head JSON not on this host, B003.md plan_ready: no, comment #1 + ARC split OPEN. Never self-reviewed; reviewer ravi, pending-review.

STATS: `N-442,B003,CODE,17:36,17:40,4,3,3,0,0,0,3,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,integrated b001-005.json copy 2026-12-11 15:07 UTC (live polish fragment absent on host)`
