---
id: N-771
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

# N-771 CODE ALL captions tail disposition (N-761's 0.807s)

Verdict: **leave the tail blank — no caption entry, no B035 extension, no duration trim.** The 0.807s is identified in the root itself as score resolution after B035, with no voice, beat, or caption text to caption. Checked by python (`json`) against `integrated/section-zero-b001-035.final.json`, 7 chunks `integrated/section-zero/b001-005.json`…`b031-035.json`, and `patch-captions-root-n741.json`. `integrated/` NOT edited; no patch written.

## Claims (3)

1. **Timing chain: voice ends before caption, caption ends before film.** Last voice clip `voice-035` (`b031-035.json#/audio_runs/audio-7[10]`, asset `line-b035`) time `[227.328342, 239.793342]`; B035 beat and last caption entry both `[227.045, 240.145]` (caption already holds 0.352s past voice end); root `duration` = `integration.playUntil` = 240.952. Tail = 240.952 − 240.145 = 0.807s, i.e. 1.159s past the last spoken word. No chunk beat or voice clip extends into it (maxima are B035 / `voice-035` above).
2. **The tail is deliberate score resolution, not missing caption coverage.** Root `integration.playUntil_note_p110`: "the film ends at 4:00.95 (B035 + score resolution). Slates removed." (Hadi 2026-12-11 09:02, everything after B035 removed for rebuild). Root title range likewise ends 4:00.145 (= B035 end) while `duration` runs to 240.952. There is no narration/caption source for 240.145–240.952 in any chunk, so any text or timing placed there would be fabricated.
3. **Exact disposition proposed to Ravi (apply only on his say-so).** Keep `patch-captions-root-n741.json` entries unchanged (35 entries, span 0–240.145, `enabled:false`). Reject both alternatives: extending B035's caption to 240.952 would hold its 184 chars 0.807s past its beat and 1.159s past its voice, contradicting the patch's own `timing.from/to = beats[].start/end`; trimming `duration`/`playUntil` to 240.145 would cut the score resolution Hadi's note says the film ends with. Optional, if Ravi wants the gap explicit rather than implicit, add to the patch (values copied from existing fields, nothing invented): `"tail": {"start": 240.145, "end": 240.952, "caption": null, "kind": "score-resolution-no-caption", "source": "integration.playUntil_note_p110"}`. Until Ravi rules, this stays a proposal: `plan_ready:no`, plus N-741/N-761's open gates (render source, per-clip split, player support, style).

No self-review. integrated/ not edited.
