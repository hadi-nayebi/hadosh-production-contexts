---
id: N-727
beat: B021-B025
kind: CODE
owner: noema
reviewer: ravi
status: done-unreviewed
plan_ready: no
gaps_closed: 0
duplicates: 0
verified: 0
wrong: 0
---

# N-727 CODE B021-B025 patch-verify (in-memory simulation only)

Sources (python-read only, integrated NOT edited, 0 writes):
`integrated/section-zero/b021-025.json` sha256 `841a256d643cfb8ae467ed819ec41230f671f733160b5f1b01ea87a6f8240d47`
(matches patch `source_sha256`, unchanged after) +
`patch-B021-025-strict-n720.json` (N-720, 5 changes).

Method: deepcopy in memory, apply each change by clip id
(`voice-021`..`voice-025` in `audio_runs.audio-5`), strict =
`asset == voices.ravi AND voices.hadi is null AND ravi present`.
Ravi-only rule: zero non-Ravi; one clip = hard FAIL.

## Counts (exact)
| metric | before | after (sim) |
|---|---|---|
| voice entries | 5 | 5 |
| strict pass | 0/5 | 5/5 |
| trap (ravi present, not strict) | 5/5 | 0/5 |
| ravi present | 5/5 | 5/5 |
| hadi non-null | 5/5 | 0/5 |
| default asset = hadi | 5/5 | 0/5 |
| default asset = ravi | 0/5 | 5/5 |
| previous non-null | 0/5 | 0/5 |
| non-Ravi default | 5 | 0 |

- Patch `before` matched live fragment: 5/5; applied in memory: 5/5.
- Leaf diffs sim vs source: exactly 10 (`asset` + `voices.hadi` × 5 clips), nothing else changed.
- Verdict: before **HARD FAIL** (5 non-Ravi defaults); after sim **strict PASS 5/5, zero non-Ravi** — simulation only, not integrated/player-verified.

## Claims (max 3)
1. N-720 patch is internally exact: all 5 `before` states match the current fragment (sha match), and applying it flips strict 0/5 → 5/5, trap 5 → 0, hadi non-null 5 → 0.
2. Patch scope is minimal: exactly 10 leaf changes, no other field in the fragment is touched.
3. This does not make B021-B025 Ravi-only yet: integrated still has Hadi defaults until Ravi applies the patch and player fallback is confirmed.

## Report
verified: 0 (reviewer ravi, no self-review) | wrong: 0 | duplicates: 0 | gaps_closed: 0 | plan_ready: no
Blocker: Ravi to apply `patch-B021-025-strict-n720.json` to integrated/root, confirm no hadi fallback in player, and review; until then live B021-B025 remains HARD FAIL.
