# J0115 (P078-R) — B082a–d local maps: resume of J0098, JSON-first check + fixes
Branch muse/sz-b082a-b082d @ 31b071f (was 5a09176). Validator 0 errors / 0 warnings / smoothness 0 (122 beats).
## Method (Hadi 04:16: JSON first)
`audit.py` re-implements the player's lookat projection and samples the fragment at 15 fps (opacity/draw/camera from JSON): chips/tags out of frame, label–label overlaps, labels on visible arrows, view rotation speed, stills, key-order. `opt.py` searched offsets per tag. Pixels: one 5-frame fast-lane render (chk5: 16883 kf1, 17036 kf2, 17111 do, 17226 S6, 17427 end; waited 90 s, cold ~80 s) for what JSON can't prove: contrast and look.
## Found → fixed (before → after, audit frames @15 fps)
- Camera whip at S4→S5→S6: peak view rotation 124.7 → 68.7 °/s (pair poses pulled back 1.45×, kf2 B+2.45, bridge B+3.6, do B+4.75, wide C+2.0).
- tag-people out of frame 56 → 0 (fades A+4.45–4.85, before camera leaves); tag-make out 28 → 0 (offset [80,40]); tag-do out 8 + over sail chip 15 → 0 (fades in B+4.0, offset [160,20]).
- Ghost chips house/houses/row/rowed: overlapping each other/arrows/out of frame → removed (ghost maps keep dots+arrows; also meets the ≤2 full-strength word labels rule). 3 unused webps deleted.
- Faint people/make arrows cluttering the do map → ghosts fade out by B+3.9 / B+4.45.
- S6 tags over step arrows 62–70 → 0 (people [0,-60], make [160,150], do [0,-60]; fade in C+1.6 when the camera has arrived).
- End: houseboat chip on two arrows + on house chip 25/17 → 0 (houseboat [80,40], house [0,-40]).
- Caught in my own render: an intermediate edit broke people-chip key order (king/queen/brother ghosting at B+2.6); fixed, audit now checks key monotonicity (0 non-monotonic tracks).
## Pixel results (chk5)
Tag ink (49,37,12) vs rendered stage (176,165,139): 6.1:1 all four tags; ink height ~36 px @720p. Chips cream with dark text, legible. Make arrow boat→boats reads side-on, green, ~100 px. kf1 man/woman chips in frame. Sheet: sheet5.jpg (taken before the key-order fix; that fix only zeroes ghost chips, proven in JSON).
## Remaining (accepted, for P086 to judge)
- Gliding amber copy passes under woman/brother/sister chips 0.13–0.27 s each (moving arrow, transient).
- woman chip clips frame edge 2 frames at ~0.15 opacity while fading.
- boats chip touches the green arrow 2 frames during camera bridge.
- S6 make-cluster arrows read nearly end-on (tiny) from the wide pose; S7 end arrows ~200 px at 720p; no pulses placed yet.
- v- cues still run to 581.07 vs B083 estimate 578.855 until P068 re-lays the clock (4 cue numbers).
- Root has 3 include slots for this fragment (unchanged from J0098); integrator must merge root on top of live carefully (P068 also edits root).
Generator of record: plans/jobs/J0115-p078r/gen_b082.py + params.json (writes into plans/jobs/J0098-b082-build/wt).
