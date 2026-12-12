---
id: N-714
beat: B013
kind: CODE
owner: noema
reviewer: ravi
status: done-unreviewed
plan_ready: no
gaps_closed: 0
duplicates: 0
json_writes: 1
---

# N-714 CODE B013 — strict Ravi-only selector patch (proposal, not applied)

Context: Ravi-only mode = zero non-Ravi voice; one non-Ravi clip = hard FAIL.
N-703 rank1 flagged B013 default-asset trap. Inspected ONLY B013 (`voice-13`)
in `integrated/section-zero/b011-015.json` by grep/python JSON read; no project
code run, integrated file NOT edited, no self-review.

## Claims (3 max)

1. **Default asset is the Hadi take.** `b011-015.json:9175-9176`
   `"id": "voice-13", "asset": "fold-voice-13"` — if voice selection is
   unset/fails, the default plays `fold-voice-13`, not Ravi. Hard FAIL risk
   in Ravi-only mode.
2. **Hadi fallback is live in the selector.** `b011-015.json:9186-9187`
   `"hadi": "fold-voice-13", "ravi": "ravi-b013"` — both voices selectable;
   nothing forces Ravi.
3. **Strict pattern already exists at B015.** `b011-015.json:9209-9210`
   `"id": "voice-15", "asset": "ravi-b015"` and `:9220-9221`
   `"hadi": null, "ravi": "ravi-b015"` — default = Ravi asset, Hadi null.
   B013 patch mirrors this exactly.

## Patch written

`patch-B013-strict-n714.json` (valid JSON, verified with `json.tool`):
exact before/after for `audio_runs.audio-3[id=voice-13]` —

- `asset`: `fold-voice-13` → `ravi-b013`
- `voices.hadi`: `fold-voice-13` → `null`
- unchanged: id, time `[60.078333, 66.308333]`, gain `0.8741`, why,
  fadeIn `0.01`, fadeCurve `linear`, `voices.ravi: ravi-b013`,
  `voices.previous: null`

`applied: false` — proposal only; Ravi integrates/reviews.

## Counts

- verified: 0 (unreviewed; reviewer ≠ owner)
- wrong: 0
- duplicates: 0
- gaps_closed: 0
- plan_ready: no

## Blocker

Ravi review + integration of the patch into the live file, then player/strict
audit confirming B013 plays `ravi-b013` with no Hadi fallback. Until applied,
B013 remains a Ravi-only hard-FAIL risk (default asset = Hadi take).
