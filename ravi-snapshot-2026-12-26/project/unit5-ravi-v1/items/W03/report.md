W03 / U5-03 done (code-only). `Print accent 00` entrance F124–134 shifted +3 with u5lib.shift_segment → now reaches 100 % on F137 = "size" (clock 4.55 s; was F134, −3 f). Offset ±0.
Same 10-frame curve, just later (first visible F128 instead of F125); exit F155–165 untouched; hold 18 f (0.6 s, was 21 f) — still sensible, no change needed.
No blink, no overshoot (max alpha 1.0 both), every other object's curves identical (signature 8996e284…).
Render range: F125–F137, one object. apply.py saves in place; asserts on already-applied scene so it can't double-shift.
Times: total 263 s (edit 211 s incl. apply, verify 52 s) vs 8 min estimate; ~2 min lost to an OOM kill from too many concurrent Blender workers (memory pressure "full" ~4–5 %).
