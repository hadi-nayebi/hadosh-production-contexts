---
id: N-755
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

# N-755 CODE B001-B035 voice-timing gaps disposition

Source (read-only, not edited): `JOB-code-voice-timing-n745.md` + re-parse of
`integrated/section-zero/b001-005.json` … `b031-035.json` `audio_runs` voice
entries (41 voice clips; `sfx-shutter-b033` excluded as non-voice), beat
`written.narration`, clip `why`, and `cues`. Gap = next.start − prev.end.

## Claims (3, unreviewed — reviewer: ravi, no self-review)

1. **Gaps >2s: NONE.** Largest inter-voice gap in B001–B035 is 1.950s:
   B020 `voice-20` [114.745, 121.825] → B021 `voice-021` [123.775, 131.365],
   straddling the B020/B021 boundary at 123.578. Disposition: intentional
   pause, not a defect — B020 narration ends on a question ("What could we
   add to represent the galleon's size and era independently?") and B021
   opens "You guessed it right…", i.e. a guessing beat; no cue falls inside
   the silence (next cue `say-numbers-b021` 127.64). Next-largest gaps are
   1.147s (B017→B018) and 1.060s (B004→B005), also <2s. No gap needs a fix.

2. **Overlaps: 5, all intentional clip-window padding per `why` evidence,
   none a proven double-voice defect.** No overlap clip carries a
   fadeIn/fadeOut, so these are not crossfades; the `why` fields state the
   *speech* spacing explicitly, meaning the overlap is trailing/leading
   silence inside the clip windows, and narration is strictly sequential
   sentences (no simultaneous dialogue anywhere in B006/B007/B032):
   - B006→B007: `voice-006` [20.17, 23.85] → `voice-07` start 23.565 =
     **0.285s overlap**. `voice-07.why`: "Starts 0.35 s after B006's speech
     ends" ⇒ B006 speech ends ≈23.215, ~0.635s before its window ends.
     Narration: B006 "Before the answer appears, try to find the next move."
     → B007 "Starting with what you already know…". Intentional.
   - B032 S1→S2: `voice-b032-01` [198.665, 201.625] → `-02` 201.155 =
     **0.470s**. `-02.why`: "0.50 s breath after S1". Cues `say-canoe-b032`
     199.06 / `say-kayak-b032` 199.655 sit inside S1 ("The canoe and kayak
     pointed almost the same way."), well before S2 starts. Intentional.
   - B032 S2→S3: `-02` [201.155, 203.915] → `-03` 203.75 = **0.165s**.
     `-03.why`: centred so 'canoe'/'hovercraft' land at capsule draws;
     cue `say-canoe-b032b` 204.7 is inside S3 ("Now look at the canoe and
     the hovercraft."), after S2's window ends. Intentional placement.
   - B032 S3→S4: `-03` [203.75, 206.75] → `-04` 206.27 = **0.480s**.
     `-04.why`: "0.40 s breath after S3" (S4: "Their arrows point almost
     opposite ways."). Intentional.
   - B032 S4→S5: `-04` [206.27, 209.43] → `-05` 208.79 = **0.640s**
     (largest overlap). `-05.why`: "0.40 s breath after S4" (S5: "Yet both
     are boats."). Intentional per `why`; note `-05` window ends 210.79,
     0.912s past B032's beat end 209.878 — trailing-silence spill into B033,
     consistent with the padding explanation, not extra speech.

3. **Residual risk / blocker:** disposition rests on the `why` fields'
   asserted speech-end/breath times; JSON alone cannot prove the actual
   speech tails don't collide (esp. the 0.640s B032 S4→S5 overlap, where
   implied combined silence padding is ~1.04s). Ravi/player listen at
   23.2–23.9s and 198.6–210.8s is the confirming check; if any tail is
   audible under the next line, that one overlap flips to defect (trim
   window / shift start). No edit made to `integrated/`; no gap fix needed.
