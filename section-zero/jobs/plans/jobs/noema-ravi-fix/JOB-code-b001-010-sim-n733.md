---
id: N-733
beat: B001-B010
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

# N-733 CODE B001-B010 combined strict simulation — 1/10 strict, 9 trap → 9/10 strict, 0 trap, 1 other-non-strict (B010 miss) = still hard FAIL

Method: Python `json` read only of `integrated/section-zero/b001-005.json` + `b006-010.json` and patches `patch-B001-005-strict-n718.json`, `patch-B006-009-strict-n724.json`, `patch-B010-voice-n716.json`; patches simulated on deep copies in memory only. Integrated files NOT edited, no project code run, no self-review. Ravi-only = zero non-Ravi voice, one clip = hard FAIL. Strict = `asset == voices.ravi` (non-null) AND `voices.hadi is null`. Fallback-trap = `asset == voices.hadi` (non-null). Other-non-strict = neither (default asset is not Ravi, so default/fallback playback is not Ravi-only).

Voice entries found: 10 total — `b001-005.json audio_runs.audio-1[0..5]` = `voice-01`..`voice-05`, `voice-006` (B001-B006, B006 cross-file spillover); `b006-010.json audio_runs.audio-2[0..3]` = `voice-07`..`voice-10` (B007-B010). Ravi assets `ravi-b001`..`ravi-b006` present in first file's `assets`, `ravi-b007`..`ravi-b010` in second's.

Patch application (in-memory):
- N-718: 5/5 `before` snippets matched integrated exactly; B001-B005 trap → strict.
- N-724: 3/3 `before` matched exactly (incl. cross-file B006 `audio-1[5]` in b001-005.json); B006/B008/B009 trap → strict. B007 already strict, no write needed.
- N-716: **MISS on integrated.** Patch targets sz-jobs copy, not integrated: its `before` (`voices.ravi: null`) does not match integrated B010 (`asset: voice-10-revised`, `voices: {hadi: voice-10-revised, ravi: ravi-b010, previous: null}` at `audio-2[3]`). Even force-applying its `after` in memory (`asset: voice-10-revised`, `hadi: null`, `ravi: ravi-b010`) leaves B010 other-non-strict, because default `asset` stays `voice-10-revised` ≠ `ravi-b010`. No patch in this set sets B010 `asset: ravi-b010`.

| beat | entry | before | after (simulated) |
|---|---|---|---|
| B001-B005 | `audio-1[0..4]` `voice-01`..`voice-05` | trap ×5 | strict ×5 (`asset=ravi-b001..b005`, `hadi:null`) |
| B006 | `b001-005.json audio-1[5]` `voice-006` | trap (`line-b006`) | strict (`ravi-b006`, `hadi:null`) |
| B007 | `b006-010.json audio-2[0]` `voice-07` | strict | strict (unchanged) |
| B008-B009 | `audio-2[1..2]` `voice-08`,`voice-09` | trap ×2 | strict ×2 |
| B010 | `audio-2[3]` `voice-10` | trap (`voice-10-revised`) | other-non-strict (`asset=voice-10-revised`, `hadi:null`, `ravi=ravi-b010`) — MISS |

Counts B001-B010: before strict 1/10, trap 9/10, other 0. After combined simulation strict 9/10, trap 0/10, other-non-strict 1/10 (B010). 9/10 is not Ravi-only: the single B010 non-strict default is a hard FAIL until a B010 strict patch (`asset: ravi-b010`, `hadi: null`) exists and is applied + player-verified.

Claims (3 max):
1. Combined N-718+N-724 patches are mechanically exact (8/8 `before` matches) and simulate B001-B009 to 9/9 strict (B007 already strict), trap 9→0 across B001-B010.
2. B010 is the sole miss: N-716 patch is sz-jobs-targeted, its `before` mismatches integrated, and its `after` still leaves default `asset: voice-10-revised` ≠ `ravi-b010` — other-non-strict, so combined result is 9/10 strict, still Ravi-only hard FAIL.
3. Nothing is fixed in the integrated film: simulation only, no integrated edit, no player listen; B001-B010 remain 1/10 strict / 9 trap as-is until Ravi applies patches, adds B010 strict fix, and player-verifies zero non-Ravi.

verified: 0 (no self-review; reviewer: ravi) | wrong: 0 | duplicates: 0 | gaps_closed: 0 | plan_ready: no
Blocker: Ravi review; apply N-718+N-724 to integrated/root, create/apply B010 strict patch (`asset: ravi-b010`, `hadi: null`, ruling on dual-mode), then player-verify Ravi-only before any strict/PASS claim.
