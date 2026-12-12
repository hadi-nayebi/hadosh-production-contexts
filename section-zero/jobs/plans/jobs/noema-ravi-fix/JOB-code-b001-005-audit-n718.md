---
id: N-718
beat: B001-B005
kind: CODE
owner: noema
reviewer: ravi
status: done-unreviewed
plan_ready: no
gaps_closed: 0
duplicates: 0
---

# N-718 CODE B001-B005 Ravi-only audit — 0/5 strict, 5/5 fallback-trap = hard FAIL until patched

Source (python json read only, no project code run, integrated file not edited): `integrated/section-zero/b001-005.json`, `audio_runs.audio-1`. Strict = default `asset` == `voices.ravi` AND `voices.hadi` == null. Fallback-trap = default `asset` == non-null `voices.hadi` with `voices.ravi` present but non-default — any player/mode fallback to default plays Hadi, violating Ravi-only zero-non-Ravi (one clip = hard FAIL).

| beat | entry | default asset | voices.hadi | voices.ravi | class |
|---|---|---|---|---|---|
| B001 | audio_runs.audio-1[0] `voice-01` | `voice-01` | `voice-01` | `ravi-b001` | fallback-trap |
| B002 | audio_runs.audio-1[1] `voice-02` | `voice-02` | `voice-02` | `ravi-b002` | fallback-trap |
| B003 | audio_runs.audio-1[2] `voice-03` | `voice-03` | `voice-03` | `ravi-b003` | fallback-trap |
| B004 | audio_runs.audio-1[3] `voice-04` | `voice-04` | `voice-04` | `ravi-b004` | fallback-trap |
| B005 | audio_runs.audio-1[4] `voice-05` | `voice-05` | `voice-05` | `ravi-b005` | fallback-trap |

Counts: scoped B001-B005 voice entries 5, strict 0, fallback-trap 5, other 0. Whole file has 6 voice entries (6th `voice-006`/`line-b006`/`ravi-b006` is B006 spillover, also fallback-trap, excluded from this patch scope): file strict 0/6, trap 6/6. Ravi assets exist in `assets` (`ravi-b001`..`ravi-b005`, placeholder-ravi wavs) so patch needs no new asset.

Patch (not applied): `patch-B001-005-strict-n718.json`, json_writes: 5 — per entry before/after snippets setting `asset` to the ravi asset and `voices.hadi: null`, preserving `voices.ravi`/`previous`.

Claims (3 max):
1. B001-B005 are 0/5 strict and 5/5 fallback-trap in the integrated fragment — Ravi-only hard FAIL as-is if default/fallback plays.
2. The 5-entry strict patch in `patch-B001-005-strict-n718.json` closes the trap on paper (default=ravi, hadi:null); effectiveness requires Ravi applying it + player listen, not claimed here.
3. B006 spillover entry in the same file is the same trap (6/6 file-wide) and needs its own scoped patch/review, not silently included.

verified: 0 (owner audit, no self-review) | wrong: 0 | duplicates: 0 | gaps_closed: 0 | plan_ready: no
Blocker: Ravi review + apply patch to integrated/root and player-verify Ravi-only; until then B001-B005 must not be called Ravi-only strict.
