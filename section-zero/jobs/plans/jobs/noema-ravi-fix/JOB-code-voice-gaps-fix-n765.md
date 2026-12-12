---
id: N-765
beat: B001-B035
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

# N-765 CODE B001-B035 voice-gaps fix proposal

Source: `JOB-code-voice-timing-gaps-n755.md`; re-parsed read-only
`integrated/section-zero/b001-005.json` … `b031-035.json` `audio_runs`
(41 voice clips incl. `take-30` B030; `sfx-shutter-b033` excluded).
Proposal: `patch-voice-gaps-n765.json` — one entry per transition
(40 total), exact disposition `hold`/`trim`/`none`. `integrated/` untouched,
nothing applied.

## Claims (3, unreviewed — reviewer: ravi, no self-review)

1. **Gaps: 35, none >2s — 3 hold, 32 none.** Hold (≥1.0s, intentional
   pause, keep exact): `voice-04`→`voice-05` 1.06s; `voice-17`→`voice-18` 1.146666s; `voice-20`→`voice-021` 1.95s.
   Largest is B020 question → B021 guessing beat (N-755). All other
   32 gaps <1.0s = `none`, no edit.
2. **Overlaps: 5, all `trim` (exact, gated).** Trim prev clip window end
   to next clip start, moving no speech: `voice-006` end 23.85→23.565 (−0.285s, next `voice-07`); `voice-b032-01` end 201.625→201.155 (−0.47s, next `voice-b032-02`); `voice-b032-02` end 203.915→203.75 (−0.165s, next `voice-b032-03`); `voice-b032-03` end 206.75→206.27 (−0.48s, next `voice-b032-04`); `voice-b032-04` end 209.43→208.79 (−0.64s, next `voice-b032-05`).
   Rationale: N-755 `why` evidence says overlap is trailing/leading silence
   padding, sequential narration, no crossfade; trim removes double
   room-tone only. `voice-b032-05` spill to 210.79 (0.912s past B032 end
   209.878) left `none` pending listen.
3. **Blocker/gate:** trims must NOT apply until Ravi/player listen at
   23.2–23.9s and 198.6–210.8s confirms speech tails end before next start;
   if any tail is audible, that entry flips to `hold` + shift next start
   (trim would cut speech). JSON alone cannot prove tails (N-755).
   gaps_closed stays 0 until Ravi reviews/applies.
