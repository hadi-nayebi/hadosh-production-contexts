# Unit 3 · Ravi v1 · QA (kit checklist)

| Check | Result | Evidence |
|---|---|---|
| spelling | PASS | 91/91 text objects identical to Cut 15 (no text edited; tags only re-animated) |
| sync | PASS | 8/8 within +-1 frame; off: []; voice in the mp4 vs the built mix: offset 0 samples |
| frames | PASS | black [], flicker [] (allowed: v1 F2954-2959 = original F2974-2979, the photo flash and shutter blades of B033, pre-existing and intended, a taste item); biggest frame-to-frame brightness jump 30.5; frame-diff blink scan: 16 candidates, all inside the new tag flights (the moving tag itself, neighbours identical): [223, 228, 231, 236, 688, 693, 696, 701, 899, 902, 907, 1726, 1729, 1734, 2591, 2596] |
| loudness | PASS | Unit 3 v1 alone -14.5 LUFS / -1.7 dBTP; stitch U2 FINAL→U3 v1→U4 -14.6 LUFS / -1.7 dBTP |
| clicks | PASS | Voice takes moved whole; every edit point sits in silence between takes. One transient at 97.1 s is inside the Unit 3 score file itself (pre-existing, also in Cut 16). |
| music | PASS | Unit 3 score one unbroken run, sample-exact (max error 0.0), volume only; enters 62 frames before the Unit 2→3 join as in Cut 16; continuity across the U2→3 join max error 8.7e-05; Unit 4 score enters where Unit 3's ends (1 frame before the join) |
| music_join | PASS | join 91.60 s: min bed -47.1 dB; 0.0 s below -55 dB under voice (stitch: 0 = U2 FINAL start) |
| music_join | PASS | join 227.73 s: min bed -47.6 dB; 0.0 s below -55 dB under voice (stitch: 0 = U2 FINAL start) |
| handoff | PASS | U2 FINAL last→U3 v1 first 0.01 (U2 own last step 0.00); U3 v1 last→U4 first 0.17 (U3 own last step 0.00). Sign present (current set re-render). |
| exits | PASS | no mixed exits nearby; all Unit 2 FINAL and Unit 3 exits are shrinks; Unit 2 props leaving at U3 F72 now use the same 14-frame kit shrink as Unit 2 FINAL |
| environment | PASS | render preset rows 10/10 match (engine=CYCLES, samples=3, resolution=(1280, 720), percent=100, fps=30, filter=1.149999976158142, view=Standard, motion blur off=False, denoise off=False, dof off=False); whole unit re-rendered with the current workshop set, so the LANGUAGE MODELS sign base and backdrop match Unit 2 FINAL (Cut 16 Unit 3 picture predated the sign) |
| curve scans | PASS | Scanner proven on Unit 2 v1 first (finds the known canoe blink F1101-1105 and brass-reader drift F2411-2421). Unit 3 v1: 0 blinks, 3 overshoots, 2 exit drifts - the same 3 + 2 pre-existing, intentional items as Cut 15 (tether/speedboat anticipation, walnut cover / order register hand-off); 0 new from v1 edits. |
