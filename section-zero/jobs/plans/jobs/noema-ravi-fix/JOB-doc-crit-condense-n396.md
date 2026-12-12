---
id: N-396
row: DOC-CRIT-CONDENSE
beat: ALL
family: DOC
stage: condense
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:32 EST"
attempts: 1
report: JOB-doc-crit-condense-n396.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 3}
start: "17:29"
end: "17:32"
branch: muse/sz-jobs
plan_ready: no
---

# N-396 DOC critique — false passes in N-381/N-382 condense checks (read-only grep/read, no code run)

ARC: ALL — method critique only; no beat/picture/voice claimed. Sources: JOB-doc-condense-w-n381.md, JOB-doc-condense-code-n382.md; grep reproduced their counts (40/111 W JOBs mention Preflight; 27 CODE JOBs mention literal `nodes:{}`). Verdict: both checklists are directionally right but, as written, mostly audit *prose about* compliance — a defective job can satisfy every check. Max 3 claims:

1. **FALSE PASS: self-attested declaration = evidence.** N-381 check 1 passes if the worker says it ls/grep-verified the primary path — no required evidence tuple (exact path + beat-offset/version + file:line/hash), so the right path at the wrong numbering offset, or a stale synced copy, passes. Same hole in N-382: check 1 passes on a *declared* (a) authored / (b) inherited-subtree + hold/clear / (c) cut, without requiring the named subtree's node IDs to be shown present-and-not-cleared in the live root at that beat; check 3 passes if a per-beat source clock/conversion/anchor is *stated*, with no measured anchor value and no tolerance — copied or double-applied conversions (e.g. −6.547s / +10.490s applied twice) and sub-tolerance drift (0.269s, N-330 via N-382) all pass. Fix for Ravi to rule: pass requires machine-checkable fields — `checked:[path@offset]`, `inherits:[node-ids]`, `anchor:{voice_onset, measured_delta, tolerance}` — not sentences.
2. **FALSE PASS: keyword/count gates measure mentions, not compliance — and miss non-literal defects.** N-381's own evidence is mention counts (40 Preflight, 64 "3 load-bearing", 87 duplicates); a job *discussing* duplicates/preflight, or negating them, scores identically to one obeying them, and ≤3 claims / 0 duplicates / gaps_closed≥1-or-decision-changed are all worker-judged (a trivial "decision changed" or splitting one claim across jobs passes). N-382 check 1 keys on literal `nodes:{} signals:{} cues:{} tracks:{}` — a fragment with inert, offscreen, zero-opacity, or instantly-cleared nodes passes while showing nothing; check 2's voice clause checks the source copy's voice *fields*, not clip identity by ear, so in RAVI ONLY mode a mislabelled non-Ravi clip with `voices:{ravi:…}` present still passes — exactly the zero-vs-nonzero failure Hadi ruled a hard FAIL. Fix: negative tests (rendered frame non-empty / node visible at beat time; per-clip voice audit) over grep presence.
3. **FALSE PASS: the reviewer gate is vacuous as a progress signal.** N-381 check 3 + N-382's pending-review both pass on form alone — `reviewer: ravi, effective: pending-review, plan_ready: no` — indefinitely, with no expiry, escalation, or sign-off throughput requirement; N-381 itself notes plan_ready 0/276 is structural. So a batch can be 100% check-compliant, 0% verified, gaps_closed=0 (both N-381/N-382 concede this), and still read as disciplined progress in TLDR/dashboard counts — pipeline theatre with better paperwork. Fix: report check-pass and verified/effective as separate numbers with review-age; any TLDR citing condense-check compliance must lead with verified_ok/wrong and oldest pending-review age, or it is a false pass at the reporting layer even if every job doc is honest.

Gaps: Ravi ruling on evidence-tuple fields, negative tests, and review-age reporting — OPEN; none closable by this DOC pass. plan_ready=no, gaps_closed=0, json_writes=0. Never self-reviewed; reviewer ravi pending-review.

STATS: `N-396,ALL,DOC,17:29,17:32,3,3,3,0,0,0,3,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
