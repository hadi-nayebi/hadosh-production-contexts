# Block A — self-contained Unit 2 scene (Direction-02-FINAL.blend)
- Built by scripts/make_u2_production.py from Picture-02-FINAL.blend (identical to repo opening/Picture-02-FINAL.blend). 67,948,309 bytes.
- 15 packed sounds: Unit 2 score (ch1, local -95..2686, 1 s equal-power fade-in keyed before frame 1 = film 42.0 s), 13 voice takes (ch2, FINAL frames), Unit 3 score head (ch3, 2687..2748, gain 0.99704). 0 libraries; fonts packed; no external images.
- Isolated test: copied alone to /tmp/iso, opened headless (Blender 4.3.2, -t 1): missing files = [] ; rendered frames 1105, 2413 (Cycles, scene settings).
- Isolated render == render of the original in the project tree: max diff 0.0 at both frames (bit-identical) -> nothing lost by self-containing.
- vs Unit-02-FINAL-video.mp4 frames: mean 2.98 / 3.53 levels, 3.4% / 4.5% of pixels >20 — the known Cycles-3-sample vs delivered fast-tray-path look (the delivered film's tray shots come from render.py's fast rasterizer over Cycles plates, not from a plain scene render). Same content and positions (canoe gone, brass reader on galleon): sceneA/side1105.jpg, side2413.jpg (left = isolated render, right = video).
