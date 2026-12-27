# W38 · U6-38 still accent on "live" (done)
- One warm-amber glow (u6lib.add_glow, the Units 1–5 envelope) on the house direction: "house" label, its leader line, the house arrow (shaft + head) and its tip point. Peak 1.0, full exactly on "live" F2023 (+0), hold to F2029, gone by F2037.
- Viewer sees: in the 5-second hold, as Hadi says "live on", the house label and house arrow brighten from amber to a pale bright yellow for about half a second, then settle back. Boatness and the houseboat stay as they are.
- Contrast vs the dark space: 11.8:1 at rest → 16.0:1 at peak; only ever brighter. Obvious at 640 px (compare_f2023_before_after_640.png).
- Colour RGB only, keys only F2017–2037; alpha, scale, position untouched (no blink, no overshoot). Every other object's curves identical; pixels identical outside F2017–2037.
- Merges cleanly with the worker changing the 'House' label entrance (ends ~F1940): my keys start after F1945 and add on top of the colour there, so order doesn't matter.
- Render range for the coordinator: F2017–2037. Files: apply.py, verify.txt, touches.json, png/.
