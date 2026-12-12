---
id: N-795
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

# N-795 CODE B001-B035 combined-sim blocker closure check

Python recheck of N-786's Claim-3 blockers vs `integrated/` read-only
(no apply, no self-review; Ravi reviews). Integrated tree sha256
(sorted paths+bytes): `9f110428…eba30c4b` — differs from N-786's
quoted hash, so no before=after claim across jobs; nothing below was
written to `integrated/`.

## Claim 1 — nothing applied; integrated still fails Ravi-only hard

Root `section-zero-b001-035.final.json`: no `captions` key,
`token-twice-b015` absent from `assets`, `b015-twice-second` absent
from `cues` (168 entries) — N-741/N-778 adds not landed. Voice clips
in `integrated/section-zero/b*.json`: 41 ids, strict core
(`asset==voices.ravi AND hadi==null`) **3/41**, previous-null variant
2/41 — identical to N-786 base. Literal N-762-only in-memory sim:
5/41 strict. So integrated as-is remains hard FAIL (38 non-strict
clips); projection PASS in N-786 has not become reality.

## Claim 2 — every N-786 blocker still open, none closed

| Blocker (N-786) | Recheck evidence | State |
|---|---|---|
| N-743 base must be named | N-762 `applied:false`, `base_patch: patch-B001-035-consolidated-n743.json`; N-743 `applied:false`, 38 patches | OPEN — apply set must include N-743 or result is 5/41 |
| B007 previous-null ruling | integrated `voice-07` still `previous='voice-07-take'`; N-762 op3 `add_missing_op_conditional`, `requires_ruling` | OPEN — Ravi ruling; core rule already passes B007 |
| N-765 listen gates | `apply:false`, `status:done-unreviewed`, 5 trims, note gates listen at 23.2-23.9s and 198.6-210.8s | OPEN — Ravi/player listen |
| N-741 captions decisions+gates | `proposal-only-do-not-apply-without-ravi`, `enabled:false`, 35 entries, 4 `decisions_required_from_ravi`, 4 fail-closed gates | OPEN — all 4 decisions + 4 gates |
| N-778 gated-unreviewed | `status:apply-ready-gated-unreviewed`, post-apply player-frame gate 78.912/79.5/80.9/81.1 listed | OPEN — Ravi review/apply + frames |
| Player voice-identity audit | no audit artifact in stack; N-762 `projected_after.note` itself says projection, not player verification | OPEN — must run after any apply |

## Claim 3 — closure verdict: 0/6 closed, apply order for Ravi

gaps_closed 0, plan_ready no. Shortest closure path, all Ravi-gated:
(1) name apply set = N-743 + N-762 (ops1-2; op3 only if previous-null
adopted) + N-765 + N-778 + N-741-disabled; (2) rule on B007
previous-null; (3) listen-gate N-765 trims; (4) decide N-741's 4
items before `enabled:true`; (5) apply, then player voice-identity
audit 41/41 + N-778 frames — one non-Ravi clip = hard FAIL. Until
then combined stack stays projection-only, not PASS.
