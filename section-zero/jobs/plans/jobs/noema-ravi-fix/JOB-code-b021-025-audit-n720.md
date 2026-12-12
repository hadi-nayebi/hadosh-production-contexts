---
id: N-720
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
json_writes: 1
---

# N-720 CODE B021-B025 Ravi-only audit

Source (read-only, python/grep only, no project code run, integrated NOT edited): `integrated/section-zero/b021-025.json` sha256 `841a256d643cfb8ae467ed819ec41230f671f733160b5f1b01ea87a6f8240d47` (unchanged after).
Patch proposal: `patch-B021-025-strict-n720.json` (before/after per trap; json_writes_to_integrated: 0).

## Counts (exact)
- voice entries (`audio_runs.audio-5`): 5
- strict Ravi-only pass (default asset == ravi AND hadi:null): 0/5
- trap (ravi present but default/hadi non-null): 5/5
- ravi present: 5/5; hadi non-null: 5/5; default_is_hadi: 5/5; default_is_ravi: 0/5
- No explicit `default` key exists in fragment; clip `asset` is default/fallback and equals `voices.hadi` on every clip.
- Verdict: **HARD FAIL** for Ravi-only (zero non-Ravi rule; even one clip fails, here 5).

| beat | clip | default asset | voices.hadi | voices.ravi | class |
|---|---|---|---|---|---|
| B021 | voice-021 | `line-b021` (=hadi) | `line-b021` | `voice-b021-ravi` | trap |
| B022 | voice-022 | `line-b022` (=hadi) | `line-b022` | `voice-b022-ravi` | trap |
| B023 | voice-023 | `line-b023` (=hadi) | `line-b023` | `voice-b023-ravi` | trap |
| B024 | voice-024 | `line-b024` (=hadi) | `line-b024` | `voice-b024-ravi` | trap |
| B025 | voice-025 | `line-b025` (=hadi) | `line-b025` | `voice-b025-ravi` | trap |

## Claims (max 3)
1. All 5 clips B021-B025 are traps, not strict: ravi asset registered (`voice-b02x-ravi`, placeholder-ravi src) but default `asset=line-b02x` = hadi, hadi non-null.
2. Strict fix per clip in patch: `asset := voices.ravi`, `voices.hadi := null` (default ravi); previous already null.
3. Descriptive `beats[].audio.voice` still names `assets/voice/lines/B02x_*.wav`; not counted as a clip, Ravi to confirm if it must be relabelled in strict mode.

## Report
verified: 0 (reviewer ravi, no self-review) | wrong: 0 | duplicates: 0 | gaps_closed: 0 | plan_ready: no
Blocker: Ravi must apply patch to integrated/root and confirm player has no hadi fallback order; until then Ravi-only B021-B025 is HARD FAIL, not conditional pass.
