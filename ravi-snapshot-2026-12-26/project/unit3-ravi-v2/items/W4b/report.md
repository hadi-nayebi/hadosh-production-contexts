# W4b — canoe + hovercraft arrowheads turn one colour (HONEY) on "both" (orig frame 2913)
Supersedes W4's amber glow. Run W4b **instead of** W4 (if W4 already ran on the scene, W4b removes W4's copies first).

**Mechanism (Unit 2 colour change, F3):** each arrowhead (Arrowhead.005 canoe, Arrowhead.011 hovercraft; heads only) gets its own copy of `Map | <boat> | line` and its own copied node-tree action. Body and Bounce colour are keyed together. Every keyed Map/Fleet pair in Unit 3 has Bounce = Body (strength 0.36), so here Bounce = Body = HONEY too.
**Colour:** kit `style.HONEY` = #E69F37 → linear (0.7913, 0.3467, 0.0382), converted with kit `style._lin`.
**Timing:** teal hold to 2913 → 10-frame ramp 2913→2923 to HONEY → the return rides the original neutral return 2923→2944: v = HONEY + (neutral − HONEY)·u(f), where u is the original ramp's own normalised easing. The 10-frame ramp in uses the same easing shape, compressed. Baked as linear keys for every frame 2913–2943; the 2944 key is the original. Existing keys are frozen with FREE handles so that no other segment changes shape.

| frame | Body = Bounce (linear) |
|---|---|
| 2912 / 2913 | 0, 0.1329, 0.0931 (teal, same as v1) |
| 2918 | 0.3957, 0.2398, 0.0656 |
| 2923 | 0.7913, 0.3467, 0.0382 (HONEY) |
| 2933 | 0.4540, 0.2023, 0.0275 |
| 2944 | 0.0648, 0.0356, 0.0152 (neutral, same as v1) |

How opening/fast renders HONEY: fill = 0.36·Bounce, direct = (.91355, .8497, .7492)·Body·sun. Predicted on-screen colour: sRGB (210,142,47) at sun factor 0.5, (235,159,53) at 0.75, and (255,173,58) at 1.0, so red clips only on a face pointing straight at the sun. (#E69F37 is (230,159,55).)

**Verify (code only, verify_result.json):**
- 0 existing fcurves changed. Only 2 slot changes, 2 new materials, 2 new actions (16 curves).
- Shafts and pins (Shaft | canoe/hovercraft, Porcelain pin.074/.086) evaluate identically 2880–2970. Bounce strength is identical.
- The copied curves equal the originals at every 1/10 frame from 1 to 4084 outside 2913–2944 (max diff 0). The heads change only on frames 2914–2943 (30 frames).
- No overshoot or blink: every channel is monotonic within 2913–2923 and 2923–2944 (sampled every 1/10 frame).
- The two heads are identical on every frame 2900–2960, and Body = Bounce on every frame checked.
- Running apply.py twice on a fresh v1 copy gives the same result (idempotent).

**Render range:** 2909–2948 (changed frames 2914–2943, ±4 margin; original numbering).
Test copy: work/project/opening/Picture-03-W4b.blend.
