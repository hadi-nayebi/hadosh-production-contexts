---
id: N-428
row: 0003
beat: B003
family: W
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:37 EST"
attempts: 1
report: "3 sourced claims, 0 duplicates, 0 gaps closed, plan_ready no; primary wording conflict and numeric-correction drift flagged for Ravi review"
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 2}
start: "2026-12-11 17:35 EST"
end: "2026-12-11 17:37 EST"
branch: muse/sz-jobs
plan_ready: no
---

# N-428 B003 W observe — primary preflight PASS (not SKIP)

ARC: opening task setup before the 1D work — turn each word into numbers while preserving meaning for a computer. Tag grounded in the primary line itself (below), not inferred beyond it.

Primary read (plain text only, nothing executed): `~/workspace/section-zero/assets-intake/oned/transcript.txt` (line 3), `direction/beat-03/motion-plan.json`, `direction/beat-03/numeric-correction.json`. Preflight: primary reachable on this host, so no SKIP. No prior B003 job/context file exists in this directory (listing checked), so claims below are not restatements of an existing B003 doc. Max 3 claims, 0 duplicates.

## Claims (max 3)

1. **Narration wording conflict inside primary — do not merge.** `transcript.txt` line 3: "Turn each word into numbers in such a way that a computer could understand what they mean." `direction/beat-03/motion-plan.json` `script.prose`: "Turn each word into numbers, in such a way that a computer could discover something about what the word means." The motion-plan `alignment` follows the prose version ("discover" 12.62–13.0s, "something" 13.0–13.32s, "means." 14.24–14.66s), so captions/voice built from transcript.txt would mismatch the timed picture. Which wording is authoritative must be ruled before voice/caption work; this observe job changes no decision. Duplicate: no.
2. **Primary clock and word-to-picture anchors.** `motion-plan.json`: `script.start` 9.121541666666667s, `speechEnd` 14.759416666666667s, `end` 15.061916666666667s; `chapter` id `beat-03`, firstFrame 274, frameCount 178, status `review`. Anchors: `b3-numbers` time starts 10.3s = aligned onset of "numbers," (10.3–10.66s); CRT wake nodes (`b3-crt-bezel-spill`, `b3-crt-glow`) run 12.02–12.65s = aligned "computer" (12.02–12.36s) into "could/discover"; `b3-meaning` starts 14.133333333333333s, i.e. during aligned "word" (14.04–14.24s), before "means." (14.24s). Any re-timing must preserve or deliberately re-anchor these three sync points. Duplicate: no.
3. **Numeric-correction file drifts from motion plan by 4px.** `direction/beat-03/numeric-correction.json`: display `"1, 2, 3..."`, runtimeNode `b3-numbers`, asset `second-numbers`, grid [7,3], sourced from `../beat-06/numeric-correction.json`. Its `currentActor` y-track ends [13.266666666666667, 520.0], while `motion-plan.json` node `b3-numbers` y-track ends [13.266666666666667, 524.0] (x-track identical, ending 595.5). Applying the correction as-is would shift the settled NUMBERS actor 4px up vs the motion plan; Ravi must rule whether 520 or 524 is the settled pose before either file is treated as authority. Duplicate: no (the B004 numeric-display finding in N-216 was a different beat/file).

## Assessment

- claims: 3; sourced_items: 3; new_items: 3; duplicates: 0
- gaps_closed: 0; decision_changed: 0 — conflicts flagged, not resolved
- defects: 2 (wording conflict transcript vs motion-plan; numeric-correction 520 vs motion-plan 524 settled y)
- plan_ready: no — authoritative wording and settled NUMBERS pose unresolved; Ravi review pending. No fake effective, never self-reviewed.

STATS: `N-428,B003,W,17:35,17:37,2,3,3,0,0,0,2,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,0003`
