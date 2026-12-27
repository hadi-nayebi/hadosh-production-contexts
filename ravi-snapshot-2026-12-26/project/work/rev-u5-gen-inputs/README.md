# REV-U5-GEN-INPUTS — verdict: right way

Rerun (cwd PROJ, under cpulock): pauses/retime/moments/inventory/probe — all logs and all five JSON outputs byte-identical to the builder's (diff/cmp empty). probe 5/5.

Critical list covered:
- Chunk boundaries: each gen_start is the parity-snapped middle of the GEN-mapped measured silence (retime.py `new()` on silence first/last); no start inside a word (probe 3). Tiles 1–3380, 14.6–25.47 s.
- Pauses: 42 silences; every UNDER sentence → 21 f (0.70 s), rhetorical "Remember this photograph?" → 48 f (1.6 s). 4 OVER all named: B049.1 silent lift 3.7 s and "Look closer." 3.067 s are storyboard/transcript-specified visual beats (unit5-inventory U5-07, U5-28: camera move/push runs through them, so picture carries the time); 1.400 s and 1.100 s are section shifts inside the idea range 1.1–1.5. census.log: count_outside 0. Unseen plant (kind 'Sentence', OVER, unnamed) → retime refuses by name (plant.log).
- Story order: Z spindle held until the speed axis grows on "speed" GEN 393, word lands "axis." GEN 414 (F5); local grid opens GEN 217.
- Fourth direction equal angle: d4 = (−0.57735, −0.57735, +0.57735), 54.74° = acos(1/√3) to each axis, O/FAR recomputed in world-aligned frame (F3).
- Grids: one linked asset per hub, windows per origin, grammar transitions stated (F4); geometry on hub (F2).
- Music: one continuous run, voice-only retime, only the end extends +4.8 s; 4→5 is a planned restart (clean-music/PLAN.md, in-point 59.372 s) so Unit 4's retime does not move Unit 5's in-point; the 5→6 continuation knock-on (Unit 6 end ≈253.4 s, inside 262.032 s recording) is flagged to the Unit 6 owner.

MUST-FIX: none.

ARCHIVE (2, review-archive.jsonl):
1. chunks-gen.json C4 `words_at_start` "There are two ways to draw these arrows." is inherited from CHUNKS; the boundary sits in the 'arrows.'→'As' silence, so that first B053.1 sentence lands in C3. Draft/build read gen ranges only; boundary is in silence → dropped with reason.
2. F4 grid windows abut (929/930 etc.) while the grammar needs the arriving grid to overlap the leaving one; F4 states the grammar and the standards skill (line 95) carries it to the builder → dropped with reason.
