---
id: N-874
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

# N-874 — B007 ruling draft (from N-824)

**Decision draft for Ravi/Hadi:** Adopt previous-null (N-824 option A, or C if the `voice-07-take` pointer must be archived first): Ravi-only strict = core (`asset == voices.ravi AND hadi == null`) plus `voices.previous == null` everywhere, so N-762 op3 applies and B007 `previous='voice-07-take'` → null — no whitelist, no exception.

## Claims

1. B007 already passes core strict (`asset=ravi-b007`, hadi null) and fails only the previous-null variant; N-762 simulation projects 41/41 on both variants with op3, 41/41 base but 40/41 previous-null without it (projection only, not player verification).
2. Option B (core only, keep `previous` as provenance) is defensible only if Ravi explicitly confirms no player/selector code path ever reads `previous`, recorded in the audit rule; otherwise it leaves a permanent false-FAIL flag and a fallback risk.
3. Either ruling unblocks the same apply path (N-819): N-743+N-762 (ops1–2 always; op3 iff A/C) + N-765 + N-778 + N-741-disabled, applied once atomically, then a 41/41 player voice-identity audit — one non-Ravi clip is a hard FAIL, and until Ravi rules and that audit passes: gaps_closed 0, plan_ready no, verified 0.
