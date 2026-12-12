---
id: N-804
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

# N-804 CODE B001-B035 combined apply-set final gate

Python recheck of N-795 blockers vs `integrated/` read-only; no apply,
no self-review. Integrated tree sha256 (sorted paths+bytes, this run):
`a6d78c72…b1edb47` — differs from N-795's quoted hash/method, so no
cross-job before=after claim; nothing written to `integrated/`.

## Claim 1 — integrated unchanged in substance; Ravi-only hard FAIL

Root `section-zero-b001-035.final.json`: no `captions` key,
`token-twice-b015` absent from `assets`, `b015-twice-second` absent
from `cues` (168). Voice clips in `integrated/section-zero/b*.json`
`audio_runs`: 41 (40 `voice-*` + `take-30`; `sfx-shutter-b033`
excluded), strict core (`asset==voices.ravi AND hadi==null`) **3/41**
(voice-07, voice-15, voice-b033-01), previous-null variant 2/41.
38 non-strict = hard FAIL as-is; no part of the apply set has landed.

## Claim 2 — exact blocker list for Ravi (0/6 closed)

1. **Apply set unnamed/unapplied:** N-743 `applied:false`, 38 patches;
   N-762 `applied:false`, `base_patch:patch-B001-035-consolidated-n743.json`,
   3 ops — must apply N-743+N-762 together (N-762 alone → 5/41 per N-795).
2. **B007 previous-null ruling:** integrated voice-07 asset `ravi-b007`,
   `hadi:null`, `previous:'voice-07-take'`; N-762 op3
   `add_missing_op_conditional`/`requires_ruling`. Core passes; ruling
   decides op3.
3. **N-765 listen gates:** `apply:false`, `done-unreviewed`, 5 trims;
   Ravi/player listen 23.2–23.9s and 198.6–210.8s before apply.
4. **N-741 captions:** `proposal-only-do-not-apply-without-ravi`,
   `enabled:false`, 4 `decisions_required_from_ravi`, 4 fail-closed
   gates — all 4+4 before `enabled:true`.
5. **N-778 B015 twice:** `apply-ready-gated-unreviewed`; Ravi review/
   apply + post-apply player frames 78.912/79.5/80.9/81.1.
6. **Player voice-identity audit:** none exists; projection ≠ player
   verification. Required after any apply, 41/41, one non-Ravi = FAIL.

## Claim 3 — gate verdict: DO NOT APPLY piecemeal; plan_ready no

gaps_closed 0. Final gate = Ravi only: (1) name apply set
N-743+N-762(ops1–2; op3 iff previous-null adopted)+N-765+N-778+
N-741-disabled; (2) rule B007; (3) listen-gate N-765; (4) decide
N-741 ×4; (5) apply once, then 41/41 player voice audit + N-778
frames. Until then combined stack is projection-only, not PASS.
