# Slot v2 critique log (Unit 6, B059.1/B060)

producer: muse-slot-subagent-6c295b3d
reviewer: reviewer-subagent-ad74b169 (independent, iteration 4 scores below)
refs: refs/ref1.jpg, ref2.jpg, ref3.jpg, ref4.webp (sources refs/SOURCES.md); notes REFERENCE_NOTES.md

Bar: every frame ≥ 8/10, scored by someone other than the maker against the refs. Below 8 = not done.

## Iteration history (producer view)
1. v1 960px: window rendered black (boolean cutter not parented), chrome blown to white, read as a white box. ~2/10.
2. Lights cut, cutter fixed: reels visible, words legible, body light grey and flat, empty door. ~5/10.
3. Darker painted body, vent grille, wider reels: first time it read as a slot. ~7/10 (producer, too generous).
4. Taller cabinet (1:1.35 → 1:1.47 like refs), bigger words (0.092 → 0.112), machine scaled 1.45, 1920x1080 / 32 spp finals.
   Independent reviewer scored it **5 / 4 / 5** (see below). Producer agrees: the reels are good, the cabinet reads as a grey appliance.
5. (current) Fixes from the review: cabinet now metallic grey (metal=1, coat) reflecting the studio surround + two rim lights; lever pull 62° → 48° and machine moved/scaled (1.34) so the knob stays in frame; reel strips reordered so the landed words are 5 steps away from the rest words (no spoiler in frame 1, frame 3 no longer shows the old words above); "time aboard" back on one line; curved rotation motion blur (motion_steps 4) and 64 spp on the spin frame.

## Iteration 4 independent review (reviewer-subagent-ad74b169)
- frame_1_rest.png: score 5/10. Reels strong (three drums, curvature, pointers, middle row legible at 390 px). Cabinet reads as grey radio/air-conditioner box; flat lighting, no chrome reflections; lever thin, pressed to cabinet; bottom row already shows price/carrying/time aboard (spoiler); slightly left of the right third.
- frame_2_spin.png: score 4/10. Blur = stepped barcode copies; lever knob cropped by the frame edge; same cabinet issues.
- frame_3_landed.png: score 5/10. Correct payline, but "time aboard" two small lines and the old words sit in the row above, so it reads as a one-step scroll, not a new pick.
- Verdict: not done; Hadi should not see iteration 4.

## Iteration 5 independent review (reviewer-subagent-e71dd89e)
- frame_1_rest.png: score 6/10. Reels/story work, spoiler gone. Cabinet all chrome + black, no award glass / belly glass / colour like refs 1 and 4; top/door are empty grille boxes; lever thin with no visible boss.
- frame_2_spin.png: score 5/10. Blur still stepped "barcode"; lever pose reads as swung sideways, not pulled.
- frame_3_landed.png: score 6/10. Fresh pick reads correctly; "time aboard" clipped into the right pointer; carrying/time aboard smaller than price.
- Verdict: not done.

## Iteration 6 changes (producer)
Lit fluted award glass (warm) in the header, deep-red fluted belly glass in the door (one non-chrome accent like refs 1/4), red emissive payline pointers, chunky chrome lever boss on the side so the pivot shows in silhouette, lever pull 48° → 60°, motion blur shutter 1.0 with 7 motion steps (draft shows continuous streaks instead of copies), "time aboard" stacked on two lines inside the reel face, per-reel width caps (0.86 / 0.86 / 0.76), machine x 2.18, scale 1.27.

## Iteration 6 producer critique (current files, not yet independently re-scored)
## frame_1_rest.png
Front faces camera, three curved reels, size · age · speed clear on the payline, red pointers guide the eye. Lever now has a side boss. But the award glass reads as a flat beige card and the belly glass as a flat red slab: blank panels with no artwork, so the cabinet still looks like a 3D mock-up next to refs 1/4. Top/bottom reel rows soft at 390 px. Machine still reaches into the middle third (x≈1180).
score: 6/10
## frame_2_spin.png
Blur is now continuous streaks (copies gone), lever pulled down/forward with knob in frame. Same blank-panel cabinet. Knob close to the right edge.
score: 6/10
## frame_3_landed.png
price · carrying · time aboard all inside the reel faces, fresh pick reads correctly, lever back up. "time aboard" on two lines is smaller than price/carrying. Same blank-panel cabinet.
score: 6/10
Verdict: NOT DONE (all < 8). Next fixes: real artwork in award + belly glass (needs a decision on what text/graphics are allowed — no extra labels rule), a floor contact shadow, move machine ~100 px right, brighter payline band.
