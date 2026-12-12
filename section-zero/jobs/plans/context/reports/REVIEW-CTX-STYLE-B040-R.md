# REVIEW-CTX-STYLE-B040-R (23:55 EST) — target CTX-STYLE-B040-R row 4013
Sources: fresh grabs work/rev4013/c264.6|265.1|266.5.png from review-cut-2e35928.mp4 (identical pixels to plans/jobs/CTX-C-B040/cut@*.png); assets-intake/flower/flower.py:32,34; context/b036-040.style.md rows ray shaft/ray colours/glow.
1. ok — cutter amber x496–501 @y330: 266.5 (193,131,36)…(144,88,19); 265.1 (191,131,40); 264.6 dark green (18,79,50), amber absent.
2. ok — houseboat green x490–495 @y330 266.5 (40,128,85)…(60,125,79); speedboat (132,79,28) @478,120 at 265.1 (127,77,37 at 266.5); ink (38,91,107) @546,120.
3. ok — two 6 px shafts side by side; flower.py:34 s.arrow halo 7 / colour 4-or-6 verified on that line.
4. ok — no cyan glow at 266.5 (my scan B>200,G>180,R<150: 1 px; report says 5, threshold-dependent, conclusion same).
5. ok — flower.py:32 color=green if selected and focus>.6 (selected = cutter, houseboat). Caveat: cut already has houseboat green in B040 while cutter amber; code has no amber at all — cut wins (row 46 says so).
verified_ok 5 · wrong 0 · new 5 · duplicates 1 (row 54 restates row 46 palette) · gaps_closed 4 · json_writes 0 · effective yes.
Maturity raw→checked: B040.md lines 46,51,52,53,54; line 55 (idea) left raw.
playbook fix: STYLE redo rows should amend the existing style.arrows row instead of adding a separate "colours per boat" CLOSED row that repeats it (FIX-2155 duplicate).
