# W22 · U6-22 "sport" arc + label — done (3.1 min of 8 min estimate)
- Shifted the "sport" label ('Use 1') and its 12 arc segments ('Arc 1 0'-'Arc 1 11') +8 frames with u6lib.shift_segment: they now fade in F1113-1132 and are full exactly on the spoken "sport" (F1132, ±0). Before: full at F1124, 8 frames early.
- Left alone on purpose: the kayak drawing (full F1131) and the sport-boat arrow highlight (peak F1131) already land on "sport".
- Exit F1316-1338 and every other object untouched (all_curves_signature identical, 0 mismatches vs the expected shift).
- Viewer sees: the pink "sport" arc and label now finish appearing as the word is said, together with the kayak and its arrows, instead of while "others are built" is still being spoken. The frame at "sport" is identical to before; only F1113-1131 change.
- Patrol group unchanged; its fade now starts 2 frames before sport finishes (patrol ≤9 % there, opposite side of the screen) — reads as one-then-the-other, no collision.
- Render union for the coordinator: F1104-1132. Proof: proof_grid.png, verify.txt.
