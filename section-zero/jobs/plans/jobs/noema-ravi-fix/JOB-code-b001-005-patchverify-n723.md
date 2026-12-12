---
id: N-723
beat: B001-B005
kind: CODE
owner: noema
reviewer: ravi
status: done-unreviewed
plan_ready: no
gaps_closed: 0
duplicates: 0
---

# N-723 CODE B001-B005 patch-verify — in-memory simulation: scoped 0/5 → 5/5 strict, file 0/6 → 5/6 (B006 spillover remains trap)

Method: Python `json` read only of `integrated/section-zero/b001-005.json` + `patch-B001-005-strict-n718.json`; patch simulated on a deep copy in memory only. Integrated file NOT edited, no project code run. Strict = `asset == voices.ravi AND voices.hadi is null`. Ravi-only = zero non-Ravi; one clip = hard FAIL. Fallback-trap = `asset == voices.hadi` (non-null).

Patch preconditions: all 5 patch `before` snippets matched current integrated entries exactly (id/asset/voices), 0 mismatches; `json_writes: 5`.

| beat | entry | before asset / hadi / ravi | after (simulated) asset / hadi / ravi | strict before→after |
|---|---|---|---|---|
| B001 | `audio_runs.audio-1[0]` `voice-01` | `voice-01` / `voice-01` / `ravi-b001` | `ravi-b001` / null / `ravi-b001` | no→yes |
| B002 | `audio_runs.audio-1[1]` `voice-02` | `voice-02` / `voice-02` / `ravi-b002` | `ravi-b002` / null / `ravi-b002` | no→yes |
| B003 | `audio_runs.audio-1[2]` `voice-03` | `voice-03` / `voice-03` / `ravi-b003` | `ravi-b003` / null / `ravi-b003` | no→yes |
| B004 | `audio_runs.audio-1[3]` `voice-04` | `voice-04` / `voice-04` / `ravi-b004` | `ravi-b004` / null / `ravi-b004` | no→yes |
| B005 | `audio_runs.audio-1[4]` `voice-05` | `voice-05` / `voice-05` / `ravi-b005` | `ravi-b005` / null / `ravi-b005` | no→yes |
| B006 spillover | `audio_runs.audio-1[5]` `voice-006` | `line-b006` / `line-b006` / `ravi-b006` | unchanged (out of patch scope) | no→no (trap) |

Counts: scoped B001-B005 strict 0/5 before → 5/5 after, trap 5→0. Whole file strict 0/6 before → 5/6 after, trap 6→1 (sole remainder = B006 spillover `voice-006`). So even after this patch is applied, the file as a whole is not Ravi-only strict until B006 is separately patched — if B006 plays from this fragment, that one clip is a hard FAIL.

Claims (3 max):
1. N-718 patch is mechanically exact against current integrated state (5/5 `before` matches) and its in-memory application makes B001-B005 5/5 strict, 0 trap.
2. File-wide result is only 5/6 strict because B006 spillover (`voice-006`, asset/hadi=`line-b006`, ravi=`ravi-b006`) is untouched and remains fallback-trap.
3. Nothing is fixed in the integrated film yet: simulation only, no integrated edit, no player listen — B001-B005 remain hard FAIL as-is until Ravi applies + player-verifies.

verified: 0 (no self-review; reviewer: ravi) | wrong: 0 | duplicates: 0 | gaps_closed: 0 | plan_ready: no
Blocker: Ravi review + apply N-718 patch to integrated/root, separately patch B006 spillover, then player-verify Ravi-only (zero non-Ravi) before any strict/PASS claim.
