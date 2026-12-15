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

## Iteration 7 independent review (reviewer-subagent-7c3e)
### frame_1_rest.png
Composition passes by pixel scan (machine spans x=1288–1865, so left edge ≥1280 by only 8 px; no arrow overlap; knob in frame). Proportions are about 1:1.36, squat next to ref1/ref3 (1:1.5+). The side face is barely visible, so it reads as a flat chrome box with no depth. Chrome reflections are plausible but too uniform: no long bevel highlights or bright studio surround like ref4, so it looks CG. Reels are separate with curvature shading, but they sit flush in the window instead of recessed behind a deep bezel. Upper/lower rows are barely foreshortened, and the payline drifts downhill left→right (size → age → speed, about 14 px drop). The lever hub is a black block, not the round chrome boss from the refs. Top panel = empty box with a beige/cardboard edge, belly = dark red slab with orange edge glow: both read BLANK/unfinished, not premium smoked glass. The floor is a soft light pool with no dark contact shadow under the plinth, so it floats a little. At 390 px the words are ~4–5 px tall and illegible.
score: 5/10
### frame_2_spin.png
Same cabinet issues as frame 1. The spin blur reads as clumped vertical white bars/barcode in the middle of each reel, not a continuous smear wrapping the drum. The upper and lower parts of each reel go clean grey, which kills the spin illusion. The lever is NOT pulled down: it swings outward to the right at ~45° (knob x≈1906, 14 px from the frame edge), like a rod tipping sideways rather than rotating forward/down around the hub. Pointers and panels unchanged. At 390 px you can tell "something is moving" but nothing more.
score: 4/10
### frame_3_landed.png
The payline reads correctly at full size: "price · carrying · time aboard" on one line, same size, lever back up. "time aboard" fills the right reel face edge to edge and nearly touches the dividers. The payline still slopes downhill to the right, and off-payline words are almost as bright and large as the payline, so the eye isn't pulled to the chosen three. Same blank top/belly panels, flat depth, weak contact shadow. At 390 px the chosen three are unreadable, which defeats the beat (B060 names them aloud, so the screen has to confirm them).
score: 5/10
Top fixes (ranked, concrete): 1. Phone legibility + payline focus: scale the machine up ~1.3× within the right third (or crop tighter with a slow push-in on the reel window for B060), dim off-payline rows to ~40% and foreshorten them, make payline letters bold and bright, and level the payline (fix the camera roll/drift so all three words sit on one horizontal). 2. Make the cabinet read as a real object: recess the reels behind a deep chrome bezel with dark slots above and below, show more side depth (gentle 3/4 so the side face and lever read in silhouette), replace the black lever block with a round chrome hub, add a coin tray, and put a real dark contact shadow under the plinth. 3. Panels and motion: rework the smoked glass so it reads as glass, not empty frames. Use a neutral cool tint (drop the beige and orange edges), add a soft diagonal reflection streak and faint inner depth/gradient. In frame 2, rotate the lever forward/down about the hub axis (knob lower, not outward to the frame edge), and make the reel blur a continuous vertical smear over the full visible drum.

## Iteration 7 producer changes (subagent 5d3fb184, 2026-12-14 ~17:40–18:08 EST)
Smoked dark glass in header + belly (no text/artwork, Ravi decision per no-extra-labels rule) with edge light; machine moved into the right third (pixel scan x=1288..1865) with yaw -14, scale 0.98; soft floor plane with key-light shadow; brighter, larger payline pointers on the bezel + payline lamp; ExtraCondensed Bold font, reels widened 0.345→0.43 so all words share one size (0.115) and "time aboard" is one line; lever pull 50° so the knob stays in frame; cabinet widened to 1.66 × 2.16.
Result: independent scores 5/4/5 (above) — DOWN from producer 6/6/6, plateau 5–6 since iteration 4.
STALL CAUSE: (a) at 390 px the reel words of a machine confined to the right third are 4–5 px tall — unreadable at any word size the reel can hold; needs a framing decision (machine ~1.3× larger, or a camera push-in on the reel window during B060), not a material fix; (b) the cabinet still reads as a 3D mock-up (shallow reel recess, even chrome, squat 1:1.36, block lever hub, frame-2 lever swings sideways, clumped blur). Not shown to Hadi; visual_show_gate REFUSED on all three.
