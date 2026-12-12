---
id: N-750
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

# N-750 CODE B001-B035 consolidated-patch full simulation (in-memory only)

Ravi-only = zero non-Ravi voice; one non-Ravi clip = hard FAIL.
Strict test (patch rule): `asset == voices.ravi AND voices.hadi is null`.
Python-loaded all 7 chunks `integrated/section-zero/b001-005.json` …
`b031-035.json` (42 `audio_runs` entries; 41 voice entries with `voices`,
excluding 1 SFX `sfx-shutter-b033`) plus
`patch-B001-035-consolidated-n743.json` (38 ops); deep-copied and simulated
in memory only. `integrated/` never edited. No self-review.

## Claims (3)

1. **Before: 3/41 strict, 38/41 trap = hard FAIL.** Strict only:
   B007 `voice-07` (`ravi-b007`), B015 `voice-15` (`ravi-b015`),
   B033 `voice-b033-01` (`line-b033-01-ravi`). All other 38 voice clips have
   `asset` = hadi take and `voices.hadi` non-null. Note B007
   `voices.previous='voice-07-take'` non-null: under the stricter
   previous-null variant (cf. N-734) before is 2/41 strict.
2. **Ops: 38 total, 36 applied clean, 2 skipped, 1 blocking conflict.**
   Applied 36 (every `before` asset+voices matched integrated exactly;
   B001–B006, B008–B009, B011–B014, B016–B030, B032×5, B033×2, B034, B035).
   Skipped 2: B015 `voice-15` no-op (`after=null`, before matched, already
   strict); B010 `voice-10` conflict-not-applied — patch `before`
   `voices.ravi=null` vs actual `ravi-b010` in `b006-010.json audio-2[3]`
   (patch declares conflicts 0 / effective 37, so this mismatch is new).
   Non-blocking metadata mismatches: B021–B025 `default_before='hadi'` ×5
   vs no `default` key in integrated (asset/voices applied cleanly;
   `default_after='ravi'` set in sim). Applying B010 anyway changes no
   strict count: its `after` keeps `asset='voice-10-revised'`.
3. **After: 39/41 strict, 2/41 traps remain = still hard FAIL, not PASS.**
   Traps: (a) B010 `voice-10`, `asset='voice-10-revised'` ≠
   `voices.ravi='ravi-b010'`, hadi still non-null in sim (null if B010 op
   forced — trap either way); (b) B031 `voice-031` in `b026-030.json
   audio-6[5]`, `asset='line-b031'`, `hadi='line-b031'`,
   `ravi='ravi-b031'` — no patch op (known gap per N-743).
   Previous-null variant: after 38/41 strict (B007 `previous` trap added).

## Counts
voice entries 41 · before strict 3/41 trap 38/41 · ops 38 · applied 36 ·
skipped 2 (1 no-op, 1 conflict) · conflicts 1 blocking (+5 default_before
metadata) · after strict 39/41 trap 2/41 (B010, B031) ·
previous-null variant before 2/41 after 38/41 · verified 0 · wrong 0 ·
duplicates 0 · gaps_closed 0 · plan_ready no

## Blocker
Ravi review: fix B010 op (`before.voices.ravi` + `after.asset='ravi-b010'`),
rule on B031 `voice-031` and B007 `previous`, then apply + player
voice-identity check. Consolidated patch as-is cannot reach Ravi-only PASS.
