# Grid stability fix spec (H97; Hadi Dec 24 15:02/15:04; cause measured by J56 15:11)
Rule: every grid is a real 3D object at its origin in world space; fixed axes; only the camera moves.
Causes (J56): common grid axes from camera at one frame + 35° tilt (passes edge-on, 0.12°); LM/#14 = Unit 6 screen frame pinned 3.8 cm before lens, 0.156 u off O, axes skewed 41°; event B origin = fork(camera); C3 uses a different common frame than C1/C2; #17 size/floor from screen.
Spec (Ravi decision):
1. Local frame: origin O=W(0,0,0), axes g.AX, L world units. Distant/common: origin FAR, axes = g.AX (shared, no tilt). C1/C2/C3 one identical frame. Event B: frozen world point (no camera). Check: per-frame keys constant; axes 90±0.1°; distant vs local matching axes ≤0.5°.
2. Camera: Hadi asked the camera to move properly. Distant grid visible: total on-screen line rotation ≤10°, ≤0.5°/frame, edge-on angle ≥15°. Ease turn about grid normal. Keep story beats/frames (3,236 timing) and the dashed→curved transition.
3. Local grid centre-to-O ≤1e-4 u and ≤1 px every frame.
4. Landing: same object before/after, no replacement spec; origin step = camera parallax ±2 px; angle step ≤0.5°/frame; no frame-diff spike >2× neighbours.
5. Unit 5→6: #14 rebuilt at Unit 5's O/AX via join map T; Unit 5 landed grid same transform; origin diff ≤1e-4, axes ≤0.1°. #17 keeps world fit; L world units; brightness world-fixed constant (no rendered measurement); if edge clearance fails, framing decision not shrinking.
6. Screen-pixel width/masks = rendering only, never origin/axes/L/placement.
Unit 4 v4c audited clean (J56).
