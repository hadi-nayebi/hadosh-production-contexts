---
id: N-762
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

# N-762 CODE B001-B035 consolidated-sim FAIL fixes (proposal only)

Source: `JOB-code-consolidated-sim-n750.md` (39/41 strict, hard FAIL) +
`patch-B001-035-consolidated-n743.json` (38 ops) + integrated chunks read-only.
`integrated/` untouched. No self-review. Ravi-only = zero non-Ravi voice.
Strict: `asset == voices.ravi AND voices.hadi is null`.

## Claims (3)

1. **Exact blockers (3 + 1 metadata).** (a) B010 `voice-10`
   (`b006-010.json audio_runs.audio-2[3]`): consolidated op `before.voices.ravi=null`
   vs actual `ravi-b010` (blocking conflict, skipped in sim) AND `after.asset`
   stays `voice-10-revised` ≠ `ravi-b010` (default-asset trap even if forced).
   (b) B031 `voice-031` (`b026-030.json audio_runs.audio-6[5]`, not in
   `b031-035.json`): `asset=hadi='line-b031'`, `ravi='ravi-b031'`, no op at all
   (N-743 known_gap). (c) B007 `voice-07` (`b006-010.json audio-2[0]`): passes
   base strict (`asset=ravi-b007`, hadi null) but `voices.previous='voice-07-take'`
   fails previous-null variant — ruling, not a base-rule blocker.
   Metadata: B021–B025 ops declare `default_before='hadi'`; integrated has no
   `default` key — must not fail apply.
2. **Corrected ops proposal written: `patch-consolidated-fix-n762.json`**
   (applied:false, Ravi applies). Op1 replaces consolidated B010 op:
   before `{asset:voice-10-revised, voices:{hadi:voice-10-revised, ravi:ravi-b010,
   previous:null}}` → after `{asset:ravi-b010, voices:{hadi:null, ravi:ravi-b010,
   previous:null}}` (keeps N-716 `also_ensure_present` ravi-b010 asset/sha).
   Op2 adds missing B031 op in-place in `b026-030.json`: `line-b031` →
   `{asset:ravi-b031, hadi:null}`. Op3 conditional B007 `previous→null`, only if
   previous-null variant adopted. Plus metadata correction for B021–B025.
   Flags for Ravi: B010/B031 hadi:null breaks dual/Hadi mode unless selector
   overrides; B010 ravi take 4.880s vs 4.755s slot (retime/overlap check);
   `ravi-b031` asset existence/duration vs 2.1525s slot unverified here;
   B031 entry placement in wrong chunk not moved by op2.
3. **In-memory re-simulation: 41/41 strict, 41/41 previous-null.** Deep-copied
   7 chunks (41 voice entries), applied 36 clean consolidated ops (excl. B010
   conflict + B015 no-op) + fix ops 1–3 by id: strict 41/41, traps [], 
   previous-null 41/41. Without op3: 41/41 base, 40/41 previous-null.
   Projection only — not player voice-identity/timing verification.

## Counts
blockers 2 base-rule (B010, B031) + 1 conditional (B007 previous) + 1 metadata
(B021–B025 default_before) · fix ops 3 (1 replace, 1 add, 1 conditional) ·
sim after 41/41 strict · verified 0 · wrong 0 · duplicates 0 · gaps_closed 0 ·
plan_ready no

## Blocker
Ravi review/apply: approve ops 1–2 (+ rule op3), verify ravi-b031 asset +
B010/B031 timing in player, confirm hadi:null dual-mode impact. Until applied
+ player-checked, consolidated patch remains hard FAIL (39/41).
