---
id: N-735
beat: B021-B035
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

# N-735 CODE B021-B035 combined strict simulation

Method: python json read only, in-memory deepcopy simulation; integrated NOT edited, no project code run.
Sources: `integrated/section-zero/b021-025.json`, `b026-030.json`, `b031-035.json`.
Patches simulated: `patch-B021-025-strict-n720.json` (5 changes), `patch-B026-030-strict-n721.json` (5), `patch-B031-035-strict-n722.json` (9). All 19 patch `before` asset/voices matched current entries exactly; 0 mismatches, 0 missing targets.
Strict = `asset == voices.ravi` AND `voices.hadi: null` AND ravi non-null. Trap = otherwise (default/fallback non-Ravi). Ravi-only = zero non-Ravi; one trap = hard FAIL.

## Before / after (exact)

| fragment | voice entries | before strict/trap | after strict/trap | applied |
|---|---|---|---|---|
| b021-025 | 5 | 0 / 5 | 5 / 0 | voice-021..025 |
| b026-030 | 6 | 0 / 6 | 5 / 1 | voice-026..029, take-30 |
| b031-035 | 10 (+1 sfx, no voices) | 1 / 9 | 10 / 0 | voice-b032-01..05, voice-b033-02, voice-033b, voice-034, voice-035 |
| **combined B021-B035** | **21 unique, 0 duplicate ids** | **1 / 20** | **20 / 1** | **19** |

Pre-existing strict: `voice-b033-01` only.

## Missed entries

- **`voice-031` — MISSED, still trap after all 3 patches:** defined in `b026-030.json` (`asset: line-b031`, `voices.hadi: line-b031`, `voices.ravi: ravi-b031`), referenced by `b031-035.json` beats clips but undefined there. N-721 noted it as out-of-scope spill, N-722 as unpatchable-in-file; neither patch changes it. It is the sole remaining trap, so combined simulation is still **HARD FAIL** for Ravi-only — not a pass.
- Cross-fragment ref `voice-025` in b026-030 is undefined in that file but defined in b021-025 and strict after N-720; not missed.
- No other unpatched traps; no duplicate voice ids across the three fragments.

## Claims (max 3, unverified pending Ravi)

1. Combined before 1/21 strict, 20 trap; after simulating n720+n721+n722 in-memory 20/21 strict, 1 trap.
2. The 19 patches are exact against current integrated (0 before-mismatches) and mechanically sufficient for their targets, but leave `voice-031` untouched.
3. Ravi-only B021-B035 cannot pass until `voice-031` is patched (`asset: ravi-b031`, `hadi: null`, presumably in b026-030 where defined) and Ravi integrates/reviews all patches; player/root-default behaviour not verified here.

Blocker: Ravi review/integration + voice-031 patch. No self-review.
verified: 0 | wrong: 0 | duplicates: 0 | gaps_closed: 0 | plan_ready: no
