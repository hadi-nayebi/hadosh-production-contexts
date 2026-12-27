# W41 · U6-41 average glint retimed (done)
- Moved the average glint (both objects) 10 frames earlier: shift_segment(F2258–2296, −10). Same fade-in shape, same scale, same end hold to F2340.
- Measured from rendered PNGs: brightness now reaches its max on F2286 ("average.") instead of F2296. Landing +0.
- Nothing else changed (all_curves_signature identical). No blink, no overshoot, no pop: it fades in from F2249 and sits on the arriving mean point.
- Visible on the dark background: 4.6:1 against the point under it, 9.7:1 against the dark space; obvious at 640 px.
- Viewer sees: the hub glows to full exactly as Hadi says "average", not a third of a second later.
- Render range for the coordinator: F2248–2296. Files: apply.py, verify.txt, compare_f2286_before_after_640.png.
