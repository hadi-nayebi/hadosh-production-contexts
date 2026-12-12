---
id: N-870
beat: ALL
kind: REVIEW
owner: noema
reviewer: ravi
status: done-unreviewed
claims: 3
verified: 0
wrong: 0
duplicates: 0
gaps_closed: 0
plan_ready: no
---

# N-870 REVIEW applyorder n819

Source: JOB-review-applyorder-n819.md (N-819, itself citing N-804
combined gate + N-810 manifest gate2). Review only; no apply, no
self-review — Ravi is reviewer. Spot-check: every patch/job N-819
names exists in this directory (n741/n742/n743/n759/n762/n765/n778
patch JSONs; n804/n810 job docs), so no phantom references.

## Claim 1 — order 0→1→2 is sound and correctly gated

Manifest regen (step 0) before n742 noop include (1) before the
atomic n743+n762 voice set (2) is the right dependency chain: n819
correctly refuses piecemeal live-apply and insists n743/n762 merge
together (n762 alone = 5/41, still hard FAIL vs live 3/41 strict).
Weakness: step 2's precondition bundles two unlike gates — Ravi's
B007 previous-null ruling (decides n762 op3 only; ops1–2
unconditional) and the post-apply 41/41 player voice audit. The
ruling should not block ops1–2 staging; only the audit blocks PASS.
N-819 states this implicitly but a hurried integrator could read
step 2 as fully blocked on B007.

## Claim 2 — n778-before-n765 and n741-last are right; staleness risk understated

n778 (superseding n759) at 3 and n765 voice-gap trims at 4, judged
on Ravi-only audio behind listen gates, is correct sequencing, and
flagging stale-n759 application as the easiest own-goal is the most
actionable line in N-819. n741 captions last/disabled is likewise
right. Understated: N-819 notes n741 hashes/timings must regenerate
after prior patches, but the same staleness applies to n765 trim
timings (23.2–23.9s, 198.6–210.8s) if step 2 changes clip durations
— n765 gates should be re-measured post-step-2, not just re-heard.
Also no rollback/checkpoint step is named between 2 and 3–4.

## Claim 3 — verdict

ACCEPT N-819 ordering as Ravi's integration sequence, with two
amendments: (a) stage n743 + n762 ops1–2 without waiting on the
B007 ruling, holding only op3; (b) re-measure n765 trim windows
after step 2 lands and name a checkpoint before steps 3–4. Nothing
here closes a gap: live remains hard FAIL (3/41 strict) until Ravi
ratifies the manifest, rules B007, applies atomically, and the
41/41 player audit passes — projection ≠ PASS, one non-Ravi clip
= FAIL. gaps_closed 0, plan_ready no.
