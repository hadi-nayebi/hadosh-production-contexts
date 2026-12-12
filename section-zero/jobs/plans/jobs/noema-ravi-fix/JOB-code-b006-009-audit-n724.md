---
id: N-724
beat: B006-B009
kind: CODE
owner: noema
reviewer: ravi
status: done-unreviewed
plan_ready: no
gaps_closed: 0
duplicates: 0
---

# N-724 CODE B006-B009 Ravi-only audit — 1/4 strict, 3/4 fallback-trap = hard FAIL until patched

Source (python json read only, integrated files not edited): `integrated/section-zero/b006-010.json` `audio_runs.audio-2` (B007-B009; B010 excluded, N-716). B006's clip `voice-006` is listed in B006 `audio.clips` but its voice entry lives cross-file in `integrated/section-zero/b001-005.json` `audio_runs.audio-1[5]` (N-718 spillover) — audited there so B006 is not silently skipped. Strict = `asset` == `voices.ravi` AND `voices.hadi` == null. Fallback-trap = default `asset` == non-null `voices.hadi` with ravi present non-default; any default/fallback playback plays Hadi, violating Ravi-only zero-non-Ravi (one clip = hard FAIL).

| beat | entry | default asset | voices.hadi | voices.ravi | class |
|---|---|---|---|---|---|
| B006 | `integrated/section-zero/b001-005.json` `audio_runs.audio-1[5]` `voice-006` | `line-b006` | `line-b006` | `ravi-b006` | fallback-trap |
| B007 | `integrated/section-zero/b006-010.json` `audio_runs.audio-2[0]` `voice-07` | `ravi-b007` | `None` | `ravi-b007` | strict |
| B008 | `integrated/section-zero/b006-010.json` `audio_runs.audio-2[1]` `voice-08` | `voice-08` | `voice-08` | `ravi-b008` | fallback-trap |
| B009 | `integrated/section-zero/b006-010.json` `audio_runs.audio-2[2]` `voice-09` | `voice-09` | `voice-09` | `ravi-b009` | fallback-trap |

Counts: scoped B006-B009 voice entries 4, strict 1 (B007), fallback-trap 3 (B006,B008,B009), other 0. In source file alone: 3 entries, strict 1, trap 2. Ravi assets `ravi-b007`..`ravi-b009` present in source `assets`; `ravi-b006` referenced cross-file.

Patch (not applied): `patch-B006-009-strict-n724.json`, json_writes: 3 — before/after per trap entry setting `asset` to ravi asset and `voices.hadi: null`, preserving `voices.ravi`/`previous`; B007 needs no write; B006 write targets b001-005.json.

Claims (3 max):
1. B006-B009 are 1/4 strict, 3/4 fallback-trap — Ravi-only hard FAIL as-is if default/fallback plays; B007 alone is already strict.
2. The 3-write patch closes the trap on paper (default=ravi, hadi:null); effectiveness requires Ravi applying it (incl. cross-file B006) + player listen, not claimed here.
3. B006 cannot be patched from b006-010.json alone — its entry is in b001-005.json, so a source-file-only patch would leave a non-Ravi trap.

verified: 0 (owner audit, no self-review) | wrong: 0 | duplicates: 0 | gaps_closed: 0 | plan_ready: no
Blocker: Ravi review + apply patch to integrated/root (both files) and player-verify Ravi-only; until then B006-B009 must not be called Ravi-only strict.
