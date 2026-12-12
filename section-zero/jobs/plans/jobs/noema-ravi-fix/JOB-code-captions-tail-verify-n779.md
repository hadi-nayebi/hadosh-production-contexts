---
id: N-779
beat: ALL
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

# N-779 CODE ALL captions-tail verify (independent check of N-771)

Verdict: **N-771's leave-blank verdict CONFIRMED — no correction.** Recomputed by python (`json`) from `integrated/section-zero-b001-035.final.json`, all 7 chunks `integrated/section-zero/b001-005.json`…`b031-035.json`, and `patch-captions-root-n741.json`, without trusting N-771's numbers. `integrated/` not edited; no patch written.

## Claims (3)

1. **Voice/beat maxima leave the tail speechless (N-771 claim 1 exact).** Across all 35 beats and 42 audio clips in the 7 chunks: max beat end = B035 `[227.045, 240.145]` (`b031-035.json`, caption 184 chars); max audio end = `voice-035` (`b031-035.json#/audio_runs/audio-7[10]`, asset `line-b035`) `[227.328342, 239.793342]` — also the max voice clip; latest non-voice clip is `sfx-shutter-b033` ending 211.5731. Root `duration` = `integration.playUntil` = 240.952. So tail = 240.952 − 240.145 = 0.807s, starting 0.352s after the last caption/beat end and 1.159s after the last voice sample. Nothing spoken exists to caption there.
2. **Score tail independently corroborated in root `music`, beyond N-771's note citation.** Root `integration.playUntil_note_p110`: "the film ends at 4:00.95 (B035 + score resolution). Slates removed."; title range ends 4:00.145. Additionally `music.plan.ending`: build phrase bars 65–68 "resolves on the downbeat of bar 69 … at 240.052 s and fades out over one beat"; `music.fadeOut = {at: 240.052, dur: 0.9}` (240.052 + 0.9 = 240.952 = film end exactly); `music.generated.end_s = 240.952`. The 0.807s tail is therefore the score's bar-69 resolution/fade, deliberately inside `duration` — trimming to 240.145 would cut it, confirming N-771's rejection of the trim.
3. **Caption coverage is complete without the tail; extension would break the patch's own rule.** `patch-captions-root-n741.json`: `captions.enabled:false`, `timing.from/to = beats[].start/end`, 35 entries, span 0–240.145, zero gaps/overlaps between consecutive entries (recomputed pairwise), last entry B035 `[227.045, 240.145]` chars 184 matching the chunk caption length. Extending B035 to 240.952 would hold text 0.807s past its beat and 1.159s past its voice, contradicting `timing.to`. Leave blank; N-771's optional explicit `"tail": {start:240.145, end:240.952, caption:null, kind:"score-resolution-no-caption"}` remains a Ravi-only proposal. `plan_ready:no` until Ravi rules, plus N-741/N-761 open gates unchanged.

No self-review (reviewer: ravi). integrated/ not edited.
