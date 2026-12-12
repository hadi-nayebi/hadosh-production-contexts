---
id: N-770
beat: B001-B035
kind: CODE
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

# N-770 CODE B001-B035 broken-refs corrected patch — verify-only (no FAIL)

Read `JOB-code-broken-refs-verify-n760.md` verdict: not FAIL. N-760 simulated
`patch-broken-refs-n753.json` read-only and passed 14/14, so per task no
corrected `patch-broken-refs-n770.json` was written (confirmed absent before
this doc; proposal-only patch would duplicate a passing patch). Nothing
applied; `integrated/` untouched (46 files, count re-checked read-only).

## Claims (3)

1. **N-760 verdict is PASS, not FAIL:** simulation passes 14/14 destinations
   populated with declared sha256, no collisions, no JSON edits required;
   1,704 entries = 14 `copy_file` ops + 1,690 `unfixable-from-integrated`,
   0 duplicate (id, source) pairs, 0 duplicate destinations.
2. **No correction warranted:** all 14 op sources exist under
   `integrated/chips-b031-035/assets/opening/muse/final/chip-<name>.webp`,
   recomputed sha256 matched `declared_sha256`, `to` is exactly
   `integrated/<src>`, no destination pre-exists, `json_edit: null` on all 14.
   Writing a "corrected" n770 patch would be a duplicate, not a fix.
3. **Gap remains open, not closed by this job:** the 1,690 unfixable refs
   still need a full asset sync / Ravi source, and applying the 14 chip
   copies (or the recorded `src`-repoint alternative) is Ravi's call.
   gaps_closed: 0, plan_ready: no.

## Blocker / next
Ravi review: approve/apply the 14 chip copies from `patch-broken-refs-n753.json`
(or `src`-repoint alternative) and sync the full asset tree for the 1,690.
No self-review; reviewer: ravi. `integrated/` untouched.
