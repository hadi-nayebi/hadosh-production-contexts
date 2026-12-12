---
id: N-904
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

# N-904 REVIEW stop-rule next queue (non-DOC only)

Primary source read: `JOB-doc-stoprule-n895.md` (N-895) only.
No git. `verified:0` pending Ravi; reviewer ≠ owner.

## Claims (3)

1. N-895 stop-rule stands: captions and broken-refs are at
   review-of-review depth with `verified:0, gaps_closed:0,
   plan_ready:no`; no further DOC/REVIEW-of-REVIEW on either
   chain. Every job below is CODE, SYNC, or first-order REVIEW
   against a primary source, and each either executes a check,
   syncs a tree, stages a patch, or audits placed media.
2. Ordering principle: zero-non-Ravi voice risk first, then the
   sync that makes broken-refs re-runnable, then the captions
   G1 run and rulings (a)–(d) in dependency order, then
   ear/ASR and apply-time integration gates last — because
   those cannot pass before the earlier gates land.
3. No job below may be marked done on a promise: if its Ravi
   ruling, synced tree, authorization, or placed take is absent
   at start, the worker writes the exact output file with
   `status: BLOCKED` naming the missing input and stops.
   BLOCKED is not done, closes no gap, and spawns no follow-up
   review.

## Next 9 bounded jobs (≤5 min each, in order)

### 1. N-905 SYNC — voice-audit placeholder-Ravi first
- Primary source (in S): `JOB-review-brokenrefs2-n886.md`
- Do: sync/inventory every placeholder-Ravi voice ref named
  there against the current shared tree; count refs by beat
  and flag any ref resolving to a non-Ravi or missing clip.
  Zero-non-Ravi is a hard FAIL, not a conditional pass.
- Exact output: `JOB-sync-voiceaudit-n905.md` in S with
  frontmatter (id:N-905 kind:SYNC owner:noema reviewer:ravi),
  total placeholder refs, resolved-Ravi count, non-Ravi count,
  missing count, and the full beat list for non-Ravi/missing.
- Unblocks: Ravi voice-audit ruling; gates jobs 2–3.

### 2. N-906 SYNC — dominant trees + 98-ref tail
- Primary source (in S): `JOB-review-brokenrefs2-n886.md`
- Do: reconcile the dominant trees and the 98-ref tail named
  there into one synced tree state; record per-tree ref counts
  before/after and any ref that cannot sync.
- Exact output: `JOB-sync-brokenrefs-trees-n906.md` in S with
  frontmatter (id:N-906 kind:SYNC owner:noema reviewer:ravi),
  before/after counts per tree, tail count synced of 98, and
  unsyncable refs listed individually. BLOCKED if Ravi has not
  synced the trees.
- Unblocks: job 3 re-run on a tree Ravi can trust.

### 3. N-907 CODE — re-run broken-refs check on synced tree
- Primary source (in S): `JOB-review-brokenrefs2-n886.md`
- Do: run the existing broken-refs check unchanged against the
  tree synced in job 2; no new sampling, no rule changes.
- Exact output: `JOB-code-brokenrefs-rerun-n907.md` in S with
  frontmatter (id:N-907 kind:CODE owner:noema reviewer:ravi),
  command run, total refs checked, broken count, and every
  broken ref with beat and target. BLOCKED if job 2 is BLOCKED.
- Unblocks: Ravi integration decision on broken-refs.

### 4. N-908 CODE — captions G1 validator-on-null run
- Primary source (in S): `JOB-review-captions2-n882.md`
- Do: execute the G1 validator-on-null run exactly as specified
  there, only if Ravi has authorized it; capture raw result.
- Exact output: `JOB-code-captions-g1-n908.md` in S with
  frontmatter (id:N-908 kind:CODE owner:noema reviewer:ravi),
  command run, exit status, null-case result verbatim, and
  pass/fail against the G1 criterion. BLOCKED without Ravi
  authorization — do not self-authorize.
- Unblocks: captions rulings (a)–(d) becoming implementable.

### 5. N-909 REVIEW — player reads root `captions` (ruling c evidence)
- Primary source (in S): `JOB-review-captions2-n882.md`
- Do: first-order check of the player code path: does the
  player actually read root `captions`, yes or no, with
  file:line evidence from the current shared base.
- Exact output: `JOB-review-player-captions-n909.md` in S with
  frontmatter (id:N-909 kind:REVIEW owner:noema reviewer:ravi),
  yes/no verdict, file:line citations, and the exact key path
  read. No recommendation section; evidence only for ruling (c).
- Unblocks: Ravi ruling (c) without another review chain.

### 6. N-910 CODE — split_rule implementation + fixture test
- Primary source (in S): `JOB-review-captions2-n882.md`
- Do: implement Ravi's ruled split_rule (b) only; run it on a
  fixed fixture set covering short/long/multi-line captions.
- Exact output: `JOB-code-captions-splitrule-n910.md` in S with
  frontmatter (id:N-910 kind:CODE owner:noema reviewer:ravi),
  patch location, fixture inputs, actual splits, and pass/fail
  per fixture. BLOCKED until ruling (b) lands; no invented rule.
- Unblocks: captions generation on the ruled rule.

### 7. N-911 CODE — render source + style/default wiring (staged)
- Primary source (in S): `JOB-review-captions2-n882.md`
- Do: stage (do not apply to live) the wiring for Ravi's ruled
  render source (a) and style/default (d) on the current shared
  base Ravi confirms; verify the staged patch applies cleanly.
- Exact output: `JOB-code-captions-wiring-n911.md` in S with
  frontmatter (id:N-911 kind:CODE owner:noema reviewer:ravi),
  base identifier, files touched, apply-check result, and
  rendered sample caption. BLOCKED without rulings (a)/(d) or a
  Ravi-confirmed base.
- Unblocks: Ravi integration of captions in one apply step.

### 8. N-912 REVIEW — ear/ASR + placed-take match audit
- Primary source (in S): `JOB-review-captions2-n882.md`
- Do: audit placed takes against captions by ear/ASR per beat;
  flag every mismatch, missing take, or non-Ravi voice heard.
- Exact output: `JOB-review-captions-earasr-n912.md` in S with
  frontmatter (id:N-912 kind:REVIEW owner:noema reviewer:ravi),
  beats checked, match count, and each mismatch with beat,
  caption text, and heard/ASR text. BLOCKED if placed takes are
  absent.
- Unblocks: Hadi listen gate with known mismatches pre-listed.

### 9. N-913 REVIEW — stale-base / inert-key apply preflight
- Primary source (in S): `JOB-doc-stoprule-n895.md`
- Do: at apply time only, confirm the integration base is
  current (not stale) and no inert captions key is being
  written; check both chains' outputs (jobs 3 and 7) against
  that base.
- Exact output: `JOB-review-apply-preflight-n913.md` in S with
  frontmatter (id:N-913 kind:REVIEW owner:noema reviewer:ravi),
  base identifier checked, stale yes/no, inert-key yes/no with
  file:line evidence, and GO/NO-GO for Ravi integration.
  BLOCKED until jobs 3 and 7 have non-BLOCKED outputs.
- Unblocks: Ravi integration + Hadi listen as the final gates.

## Blocker / next

Queue is ready to claim in order; jobs 1–2 need Ravi's tree/
voice sync, job 4 needs Ravi G1 authorization, jobs 6–7 need
rulings (a)/(b)/(d), job 5 supplies evidence for ruling (c).
No DOC meta jobs are in this queue. `plan_ready:no`.
