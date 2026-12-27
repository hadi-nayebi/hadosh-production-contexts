# W04 · U6-04 ID labels grow in place (done, PASS)
- "houseboat" now grows from a 3 % dot (F54) to exactly 100 % on its word F62; "cutter" from F73 to 100 % on F81 (both ±0). Never above 100 %.
- Then Unit 1's three bounces (9/6/4 frames, first hop 22.9 px straight up on screen), same as Unit 5 tags.
- Leaders stay attached through grow and bounces (gap ≤0.03 px) and fade in with the label (alpha 0.77·k), no full line popping on.
- Viewer sees: labels pop from a dot and hop three times instead of slowly fading in late (old full F70/F88, 8 and 7 frames after the word).
- Exit fade F388-436 and everything after F82/F101 identical to Cut 16; all other objects' curves identical.
- Reusable: items/W04/label_grow.py `grow_label(label, leader=None, P, first_visible, bounce=True)` for "a home"/"patrol"/"house".
- Render union F50-101. Proof PNGs in png/, sheets sheet_crops.png and sheet_640px.png.
