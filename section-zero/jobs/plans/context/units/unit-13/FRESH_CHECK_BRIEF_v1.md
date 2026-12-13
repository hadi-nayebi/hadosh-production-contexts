# Fresh panel check brief: Unit 13 storyboard v1 (row 12570 UPDF-MATCH-U13V1)

You are an independent checker. You did NOT build these panels. Judge each panel only from the image file and the rules below. Be strict: a panel that does not show what its beat needs is OFF. Do not edit any panel or file except the output file named at the end.

## Inputs
- Panels: `~/workspace/section-zero/polish/plans/context/units/unit-13/panels_v1/p01.jpg` … `p18.jpg` (2048×1152). Open every one with the read tool and look at it.
- Panel list with beats, balloons and the intended picture ("moves"): `~/workspace/section-zero/polish/plans/context/units/unit-13/desc_v1.json` (key `panels`).
- Locked transcript (exact words): `~/workspace/section-zero/polish/plans/context/units/unit-13/TRANSCRIPT_LOCKED.md`.
- Panel spec: `~/workspace/section-zero/polish/plans/context/units/unit-01/PANEL_SPEC.md`.

## Rules every panel must meet
1. Balloon text = the locked transcript words for that beat, exactly (check punctuation). At most 2 balloons per panel. Balloons do not cover the important picture.
2. Real 3D look (Hadi 2026-12-13 03:47): glowing tube arrows with cone heads, points, tube rings/wireframes on a dark void with soft glow. NO flat 2D fans, NO flat filled planes or shaded areas.
3. Concept sphere (P4–P11, P12–P15, P17): a ball shown only by small glowing points on its surface (no solid shell surface).
4. At most 6 readable labels and at most 4 lit at once, except a sentence row (counted as one sentence element; note it).
5. Beat-specific (Unit 13 STANDARDS):
   - P1–P2 (blank hold, question): NO candidate words shown anywhere.
   - P3: threads from the last word back to earlier words + an arrow pointing ahead past the blank.
   - P5 (B103.4): the guess point is the only bright element; no ring, no words.
   - P6 (B103.5 "Look closer."): close to the curved surface; no words.
   - P7 (B103.6): shrinking area around the point (rings); fields, town, village readable + at most 1–2 dim unnamed points.
   - P8 (B103.7): closeness shown by glow/threads (no numbers); town is the pick (marked) and is NOT the nearest word (fields nearer); village still readable.
   - P9–P11 (B103.8–B103.9): only bank, town, village readable; pages are unlabelled texture; in P10 more pages toward town than village and a thin pull from bank toward town; the word "bias" is never lettered.
   - P12–P13 (B104, B104.1): sentence grows ("town", then "town before dawn"), threads redraw from the newest word, new point(s) on the sphere.
   - P14 (B104.2): two points only labelled at most (guess vs real word) and one flick toward the real word; threads re-thicken.
   - P15–P16: text streams / sea of text are unlabelled texture.
   - P17 (B104.5): dense whole sphere; "twelve thousand" NOT lettered.
   - P18 (B104.6): two bank sentences; each bank turns into its own family (water / money labels allowed); no end card.
6. Each image appears once (no duplicates).

## Output
Write `~/workspace/section-zero/polish/plans/context/units/unit-13/fresh_check_v1.md` with a header (who/when, "independent fresh check") and a table with EXACTLY this row shape so the gate parser reads it:

`| P1 | B103 | CONFIRMED | <one-line reason> |`

Verdict is one of CONFIRMED, OFF, MISSING. Use OFF when the picture exists but breaks a rule or does not show what the beat needs; say precisely what to fix. One row per panel P1–P18. End with a short summary line (counts).
