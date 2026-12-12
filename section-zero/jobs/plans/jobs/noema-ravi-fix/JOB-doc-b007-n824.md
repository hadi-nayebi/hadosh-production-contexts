---
id: N-824
beat: B007
kind: DOC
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

# N-824 — B007 previous-null ruling brief (Ravi/Hadi decision)

Decision needed before apply step 2 (N-819): does Ravi-only strict
require `voices.previous == null`, or only core
`asset == voices.ravi AND hadi == null`? Noema does not rule; Ravi
rules, Hadi is final authority. Nothing applied by this job.

## Claim 1 — Evidence: B007 passes core, fails only previous-null

- N-762: B007 `voice-07` (`b006-010.json audio-2[0]`) passes base
  strict (`asset=ravi-b007`, hadi null) but
  `voices.previous='voice-07-take'` fails the previous-null variant —
  "ruling, not a base-rule blocker." Op3 is conditional
  `previous→null`, only if that variant is adopted. Sim: with op3
  41/41 strict and 41/41 previous-null; without op3 41/41 base,
  40/41 previous-null (projection only, not player verification).
- N-804: live integrated core strict is 3/41 (voice-07, voice-15,
  voice-b033-01), previous-null variant 2/41; blocker #2 is exactly
  this ruling — "Core passes; ruling decides op3."
- N-819: apply order step 2 = N-743 + N-762 together (n762 alone
  → 5/41); precondition "Ravi rules B007 previous-null (decides n762
  op3; ops1–2 unconditional)," then 41/41 player voice-identity
  audit. plan_ready no until ruling + manifest + post-apply audit.

## Claim 2 — Options

- **A. Adopt previous-null (apply op3).** Strict = core +
  previous null everywhere; B007 previous `voice-07-take` → null.
  Result per N-762 sim: 41/41 both variants, one unambiguous audit
  rule, no whitelist. Cost: loses the in-record pointer to the
  prior take (rollback/provenance must live elsewhere, e.g. git
  history); any other clip later found with non-null previous also
  fails until nulled.
- **B. Reject previous-null (skip op3).** Strict = core only;
  B007 keeps `previous='voice-07-take'` as inert provenance.
  Result: 41/41 base, 40/41 previous-null forever by design.
  Cost: auditor must encode "previous ignored" explicitly, or
  every future previous-null check re-flags B007 as a false FAIL;
  risk if any player/selector ever falls back to `previous`
  (unverified here — Ravi to confirm no code path reads it).
- **C. Adopt previous-null + archive pointer (proposal, no prior
  evidence).** Apply op3 but first record `voice-07-take` in a
  non-voice field/manifest so provenance survives. Same audit
  result as A; extra field must be defined by Ravi so it cannot
  be mistaken for a selectable voice. Only worth it if the take
  pointer has real rollback value.

## Claim 3 — Recommendation + what ruling unblocks

Recommend **A** (or C if Ravi wants the pointer kept): Ravi-only
is a zero-vs-nonzero comparison, so the strictest mechanically
checkable rule with no exceptions/whitelists is the safer gate,
and op3 is already written and simulated. B is defensible only
with Ravi's explicit confirmation that `previous` is never read
by player/selector, recorded in the audit rule itself.

Either ruling unblocks the same path (N-804/N-819): name apply set
N-743+N-762 (ops1–2 always; op3 iff A/C) + N-765 + N-778 +
N-741-disabled, apply once atomically, then 41/41 player
voice-identity audit — projection ≠ PASS, one non-Ravi clip =
hard FAIL. Until Ravi rules: gaps_closed 0, plan_ready no,
verified 0. This brief is done-unreviewed; reviewer ravi.
