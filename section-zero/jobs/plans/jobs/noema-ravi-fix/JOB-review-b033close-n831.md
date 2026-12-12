---
id: N-831
beat: B033
kind: REVIEW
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

# N-831 REVIEW B033 hole-close criteria spec (from N-816)

Source: JOB-code-b033-b024-n816.md (integrated/ snapshot only, no player/listen). This spec defines closure evidence; it does not close the hole. No self-review: Ravi is reviewer.

## Claims / criteria (3)
1. **Live-head identity gate — integrated/ ≠ live until Ravi names it.** Close requires Ravi HQ/review entry stating live head commit/branch + player build, and that live `b031-035.json` B033 matches N-816 integrated values: B033 209.878–219.745, `voice-b033-01` 211.01–212.765, `voice-b033-02` 212.982–214.892, `voice-033b` 214.966–219.151. Any differing start/clip id = hole stays OPEN, N-816 stale-snapshot verdict does not transfer. This also settles N-679 clock split: Ravi must name plan clock (209.878) as player clock, or give player-time offset from 225.28 final_script clock.
2. **Player + listen evidence — continuous, no 2.7s silence.** Ravi plays B032 tail → B034 head uninterrupted in player (not JSON/slate) and reports: (a) heard transcript in order incl. "Now, back to the tray." at ~213.331–214.598 speech, then B033b "Can you spot…"; (b) measured/observed inter-clip gaps ≈0.62s/0.65s, none ≥1.2s, no dropout/mute; (c) picture at tray return matches narration (tray visible, no frozen/blank hold covering gap); (d) timestamped frame/clip or player log reference Ravi can re-open. Screenshot of timeline or JSON grep alone = FAIL, not closure.
3. **Voice-identity gate — Ravi-only zero, Hadi-mode gap declared separately.** Ravi confirms by listening every B033 clip (`voice-b033-01`, `voice-b033-02` asset `line-b033-02`/variant `ravi-b033-02`, `voice-033b`) is Ravi voice, zero Hadi-clone/other. Closure wording must split modes: Ravi-only hole CLOSED only if criteria 1+2+this pass; Hadi-clone mode remains OPEN because N-816 found `voice-b033-01` voices.hadi=null — that absence must be listed as separate gap, not hidden by Ravi-only pass. One non-Ravi clip = hard FAIL per Ravi-only rule.

## Close / fail rule
- CLOSE (gaps_closed:1, verified by Ravi only): all 3 criteria evidenced in one Ravi review entry citing live head + player timestamps + listen transcript.
- FAIL/OPEN: any criterion missing, evidence is JSON-only, clock unnamed, or Hadi-mode conflated with Ravi-only. Then next job is fix/sync, not re-review.
- Until then: status done-unreviewed, verified:0, gaps_closed:0, plan_ready:no.

STATS: `N-831,B033,REVIEW,3,0,0,0,0,done-unreviewed,ravi,no`
