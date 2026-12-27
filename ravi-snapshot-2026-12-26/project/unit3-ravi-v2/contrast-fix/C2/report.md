# C2 — canoe + hovercraft arrowheads on "both": deep honey
- Changed only the shared colour in W4b's mechanism: kit HONEY #E69F37 → deep honey **#B16D19** (linear 0.4397, 0.1529, 0.0097), Body = Bounce, same 10-frame ramp 2913→2923 and same ride back to neutral at 2944. Same material/action names, same key frames.
- Why: honey rendered 209,150,57 = 2.0:1 on cream (heads nearly vanish). Deep honey renders **167,106,30 = 3.51:1** (left head 3.40, right 3.52) vs teal at rest 5.94:1 — still a clear teal→honey change, now standing out.
- Calibration: try 1 #B9721B (from W4b's pixel/colour ratio) gave 175,111,30 = 3.26:1, just under range; try 2 scaled linear ×0.91 → in range.
- Code check: before/after dump of 322 actions / 375 materials / all slots — only the two head actions differ, values change on keys 2914–2943 only; W4b check.py: outside 2913–2944 diff 0, monotonic, no overshoot, both heads identical at every frame (max diff 0).
- Peak measured at scene 2923 (output 2903), not 2930: there is no hold — the return starts right after 2923, so 2923 is the brightest frame.
- Render: 2 one-frame tries, 43.1 s + 39.3 s (queue 8.2 s). Edit ~52 s, verify ~22 s. Hadi still confirms the colour.
