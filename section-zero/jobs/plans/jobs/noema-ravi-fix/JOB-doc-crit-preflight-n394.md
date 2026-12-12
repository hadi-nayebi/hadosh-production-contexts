---
id: N-394
row: DOC-CRIT-PREFLIGHT
beat: ALL
family: DOC
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:31 EST"
attempts: 1
report: JOB-doc-crit-preflight-n394.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 2}
start: "17:29"
end: "17:31"
branch: muse/sz-jobs
---

# N-394 DOC critique of N-383 preflight gates

Scope: read-only critique of JOB-doc-preflight-n383.md (itself derived from N-375, no re-audit, no code run). Never self-review; reviewer ravi pending-review. Verdict: direction right, not yet script-enforceable — do not adopt as r-022 required frontmatter until the 3 defects below are fixed.

3 load-bearing claims:

1. **Gate precedence is ambiguous — the same beat lands in two gates with different verdicts.** Gate 0 says no-row/locked/new beats get `preflight: no-dispatch` and are "not counted as SKIP" (N-383 claim 1), yet Gate 1 lists B070 — which "also lacks context file and SOURCE_MAP row, so sync alone does not pass it" — as a SKIP-class `comment/`+`review/` miss, and lists B069/B110/B111 md+JSON misses under CODE SKIP even though B110 is Ravi-locked and B111 has no row/beat at all (claims 1–2). Likewise the Gate 1 W set `grounded/… (B092–B107 live set)` overlaps retired B098/B100/B101/B103/B104 from Gate 0. A script checking these fields cannot decide pass/skip/no-dispatch deterministically, and the reason enum (`new|retired|nonexistent|locked`) has no value for missing-authority-row vs missing-package. Fix: explicit precedence (Gate 0 evaluated first, terminal), disjoint beat sets, and one verdict+reason per row, tested against B070/B110/B111/retired set as worked examples.

2. **Presence is not reachability, and a PASS has no expiry — this recreates the stale-SKIP problem inverted.** Gate 1 verifies files "exist" and Gate 2 records `checked: [<paths>]` + self-asserted `authority_read: y`, but with no clone/base/commit, machine, timestamp, size/hash, or tarball-member check; "scene-JSON *text* (not metadata-only / empty {})" has no defined threshold (how many nodes/cues = text?). N-383 itself warns superseded SKIP docs must not be cited once primary is reachable (claim 3) — a stale `preflight: pass` recorded on another machine/base is the mirror defect and nothing invalidates it. Also unspecified: who runs preflight (if the worker does, it was already dispatched — the saving is lost; if the dispatcher does, that is a new serial bottleneck with no owner), and what event triggers re-check of a `skip` (sync detection is undefined; Gate 0 says "only on a Ravi/Hadi ruling"). Fix: `checked` entries carry base+timestamp, PASS expires on base change, preflight owner named, re-check trigger is a recorded sync/ruling id.

3. **`partial_missing` is an unbounded loophole and nothing enforces the contract.** Gate 2 allows dispatch with `missing: []` plus non-empty `partial_missing: [...]` (B031 radial/, B043 workshop/ending.py, B087 comment/, B095 grounded/+continuity/) with claims merely "bound" by it — no rule for how much missing primary still passes (B087's missing `comment/` may be the primary itself), no script check that claims avoid the missing paths, and the ≤3-claim/0-duplicate cap and reviewer≠owner are dispatch-time assertions preflight cannot verify (duplicates are only visible against existing JOBs, which no gate checks — the known duplicate failure mode). As written it adds required frontmatter burden with gaps_closed=0 and no negative test: no example dispatch the gates would have rejected, no metric (SKIP-rediscovery rate) to prove effectiveness. Fix: cap partial_missing (any missing primary package = skip, partial only for named sub-paths), add existing-JOB dedup/claim check as a gate, and pilot with a reject-example + rediscovery metric before making fields required.

Gaps: critique of the proposal text only; whether Ravi adopts/fixes gates is Ravi's decision, OPEN. plan_ready=no, gaps_closed=0, json_writes=0. Never self-reviewed; reviewer ravi pending-review.

STATS: `N-394,ALL,DOC,17:29,17:31,2,3,3,0,0,0,1,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
