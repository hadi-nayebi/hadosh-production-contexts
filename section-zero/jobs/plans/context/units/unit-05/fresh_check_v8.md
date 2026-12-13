# Unit 5 storyboard v4 (test_v8) — fresh independent visual check v8

Checker: fresh subagent that did not build the storyboard. Checked 2026-12-13 ~14:05 EST.
Inputs: out/lettered/p01–p27.jpg (regenerated for this check), desc_v4.json, FRESH_CHECK_PROMPT_v4.md, the source photo J0065-snapshot-6322.webp, and the v7 OFF list (P3 P8 P9 P13 P16 P17 P19 P24). I re-judged every panel; I did not assume the v7 fixes had worked.
Method: I opened every panel at full size. I zoomed crops into /tmp for P3, P8, P9, P13, P19, P22, P24 and P27. I took luminance profiles across the shafts. For balloon clearance I ran an automatic distance scan, then measured the borderline cases pixel by pixel.

Shaft profiles (luminance across one shaft):
- **P3, vertical axis:** a specular stripe at 207–211 against a body of 157–170. That is a gradient of about 24%, so it reads as lit.
- **P3, horizontal axis:** body 147–164 (about 10%), with a dark lower edge (95). It is shaded, but low contrast against the grey tray.
- **P4, yellow shaft:** 98 → 251 → 91 over about 13 px. The falloff is symmetric, so it is more a glow core than directional light. It passes the ≥15% test.
- **P17, blue shaft:** 106 → 212, rising slowly and dropping sharply. This is clearly directional lighting, about a 50% gradient.
- **P26, salmon shaft:** 152 → 211 → 155 over about 10 px. It passes.

At phone size (about ¼ scale) the coloured shafts are only 2–3 px wide, so they still read close to neon lines. The heads read clearly as 3D cones.

| Panel | Beat | Verdict | FAN | PLANE | 3D | STYLE | SOURCE | STRAYS | LABELS | SEQUENCE | BEND | Balloons | Notes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| P1 | B048 | CONFIRMED | no | no | n.a. (computer push-in) | yes (hinge from the workshop, dark screen with a single glow point) | n.a. | no | n.a. | n.a. | n.a. | exact yes (linked pair) · 2 · clear yes (~37 px) | |
| P2 | B049 | CONFIRMED | no | no (the tray is the film photograph itself) | n.a. | yes (photo hanging in the dark void) | yes: the J0065 print is unmirrored, with the same tags, labels and key card | no | yes (the photo's own tags) | n.a. | n.a. | exact yes · 1 · clear yes (~12–17 px between the balloon outline and the print's top edge) | |
| P3 | B049 | CONFIRMED | no (the thin brown lines belong to the photo) | no | yes, weakly: real tubes with cone heads. Vertical-axis specular stripe is ~24%; the horizontal axis is shaded but only ~10% inside the tube | yes | yes (same print, tilted) | no | yes | n.a. | n.a. | exact yes · 1 · clear yes (~90 px) | The vertical axis head stops ~15 px below the longship tag (v7 fault fixed). Weakness: the grey axes are low contrast against the grey tray and the horizontal one almost vanishes at phone size. A warmer, whiter or brighter tube material would help. |
| P4 | B049 | CONFIRMED | no (a plane seen in perspective, with near heads larger) | no | yes (P4 yellow profile is lit, ≥15%) | yes (dark void, glowing origin) | n.a. | no | n.a. | n.a. | n.a. | exact yes · 1 · clear yes (~71 px) | 13 arrows counted. |
| P5 | B049.1 | CONFIRMED | no (low oblique view, strong foreshortening) | no (nothing drawn under the arrows) | yes | yes | n.a. | no | n.a. | yes (lower than P4) | n.a. | silent · 0 | 13 arrows. |
| P6 | B050 | CONFIRMED | no | no | yes (boat arrows) | yes | n.a. | no | yes ("speed" at the axis top) | n.a. | n.a. | exact yes · 1 · clear yes | The speed axis is a thin flat white line. The desc allows "thin", but it is the least 3D element in the panel. |
| P7 | B050 | CONFIRMED | no | no (no plane drawn) | yes | yes, mostly | n.a. | no (the ghosts and dashed links are the specified "faint ghost + dashed link") | yes | n.a. | n.a. | exact yes · 1 · clear yes (~11 px to the speed axis) | Weakness: the ghost arrows and dashed links are thin flat strokes, the most diagram-like marks in the unit. A strict director may still dislike the dashes. Consider soft glowing drop lines. |
| P8 | B051 | **OFF** | no | no | yes | yes | n.a. | no | **NO**: the longship (lavender) head is hidden behind the speedboat (cyan) head. Only a lavender sliver shows, and the longship leader ends on the cyan speedboat head, so two tags point at one head. The galleon (yellow) head is half-tucked under the yacht (lime) shaft. | n.a. | n.a. | exact yes · 1 · clear yes (~55 px) | 13 tags. Carrack's leader now lands on its own orange head (v7 fault fixed), but the occlusion moved to longship and speedboat. |
| P9 | B051 | **OFF** | no | no | yes | yes (dark void, glow, no dashed axes, no negative halves) | n.a. | no | **NO**: the "history" label sits ~110 px from the history axis head at (610,452), between the runabout and kayak shafts, so a viewer reads it as naming the pink or orange line. The "size" label sits ~80 px below the grey size-axis head, next to the cutter arrow. Boat tags are all correct and dimmed. | n.a. | n.a. | exact yes · 2 · clear yes (~13 px between "size" and the lower balloon) | 13 boat arrows plus 3 grey axes. Axis heads are small, so the grey axes read as two extra unlabelled grey arrows. |
| P10 | B052 | CONFIRMED | no (film frame; arrows in 3D) | no | yes per the director's tick (film style) | yes (reference style ✓) | n.a. | no | n.a. | n.a. | n.a. | exact yes · 1 · clear yes | Held film frame. 13 arrows (one cyan head hidden behind the blue at ~955,410). |
| P11 | B052 | CONFIRMED | no | no | yes (film) | yes | n.a. | no | n.a. | n.a. | n.a. | exact yes (2 balloons) · 2 · clear yes | Same frame as P10, as the desc says. |
| P12 | B052.1 | **OFF** | no | no | yes (end-on cone heads, lit) | yes | n.a. | no | n.a. | **NO (continuity)**: "Look closer" is meant to be a closer look at the picture the film just held (P10/P11). P12 shows a different arrangement. The film frame has pink upper-left, cyan up, white up-right, lilac and blue right, orange and yellow lower-right, orange and green down. P12 has white, pink and teal upper-left, lavender/blue/orange/yellow upper-right, orange lower-left, and lime/salmon/lilac/cyan/mint lower-right. Every tip jumps on the cut. | n.a. | exact yes · 1 · clear yes (~87 px) | P12→P13 continuity is good: same colours, same layout, tips shift only with the camera. Weakness: the end-on heads read as balls on pins. |
| P13 | B052.1 | CONFIRMED | no | no | yes | yes | n.a. | no | n.a. | yes (camera moves off the axis, the origin slides up-left, lower-right shafts lengthen. Small but visible advance on P12, no step back) | n.a. | exact yes · 1 · clear yes (~10 px from the runabout head to the balloon outline) | v7 fault fixed: P13 now continues P12's layout. |
| P14 | B052.1 | CONFIRMED | no | no | yes | yes (far origin glow visible) | n.a. | no | n.a. | yes (high 3/4 view, far origin now on the left) | n.a. | exact yes (2) · 2 · clear yes | Big step from P13, but in the right direction. |
| P15 | B053 | CONFIRMED | no | no | yes | yes | n.a. | no | n.a. | yes (side view from far away, arrows run together) | n.a. | exact yes · 1 · clear yes | |
| P16 | B053.1 | CONFIRMED | no (perspective convergence from just behind the origin, round heads seen from behind) | no | yes | yes | n.a. | no | n.a. | yes (camera moves round behind the far origin, looking down the bundle toward the tips; continues P15) | n.a. | exact yes (2, read top first) · 2 · clear yes (~22 px) | v7 fault fixed. The view reads as behind and slightly above the origin rather than "below". The direction of travel is acceptable. 13 heads. |
| P17 | B053.1 | CONFIRMED | no (directions surround the knot) | no | yes (blue profile ~50%, directional) | yes | n.a. | no | yes ("local origin" is clear of every shaft) | n.a. | yes: one shared stem from the upper-left. It bends only within ~60 px of the knot into up (3), down (2), back toward the stem (3) and sideways, and three short foreshortened arrows (mint, lilac, lime) point toward or away from the camera | exact yes · 1 · clear yes (~15 px) | 13 arrows now visible (v7 fault fixed). Weaknesses: the burst is still mostly in the picture plane, more star than ball. "local origin" floats ~150 px from the knot with no leader and sits nearer the lavender arrow. Add a short leader to the knot. |
| P18 | B053.1 | CONFIRMED | no | no | yes | yes | n.a. | no | n.a. | n.a. | n.a. | exact yes · 1 · clear yes (~30 px) | Slight render grain on the shafts (denoise). |
| P19 | B054 | CONFIRMED | no (head-on view, as intended) | no | yes | yes | n.a. | no | yes: all 13 tags at their own heads, matching P8's colour map | n.a. | n.a. | exact yes (linked pair) · 2 · clear yes (~10 px from the runabout head to the lower balloon) | v7 fault fixed: tips are spread like the photograph, longship/trireme/carrack separate, houseboat and speedboat apart. |
| P20 | B054 | CONFIRMED | no, borderline (a ~15° wedge in two groups) | no | yes | yes | n.a. | no | n.a. | n.a. | n.a. | exact yes · 1 · clear yes | 13 arrows. Weak against the desc ("from above … one narrow bundle"): it reads as a V of two sub-bundles. Narrowing it would sell "the same way" harder. |
| P21 | B055 | CONFIRMED | no | no | yes | yes | n.a. | no | n.a. | n.a. | n.a. | exact yes · 1 · clear yes | 13 arrows plus a thick white average with a solid cone. |
| P22 | B055 | CONFIRMED | no | no | yes | yes | n.a. | no | yes (boatness tag at the white tip, with a leader) | n.a. | n.a. | exact yes (2) · 2 · clear yes, marginal (~7 px from the galleon tip to the balloon) | The desc says the coloured arrows dim; they do not visibly dim. |
| P23 | B055 | CONFIRMED | no | no | yes | yes | n.a. | no | yes | n.a. | n.a. | exact yes (2) · 2 · clear yes (~14 px) | "a made-up word" is in empty space. |
| P24 | B055 | **OFF** | no | no | yes | yes | n.a. | no ("dark·ness" now in empty space lower right, v7 fault fixed) | yes | n.a. | n.a. | exact yes · 1 · **clear NO**: at y=184 the galleon (yellow) head and its glow run to x≈962, and the balloon's dark outline starts at ≈965, a gap of ≤3 px (<6 px) | The runabout head is cropped by the bottom frame edge, so a long headless gold shaft runs off the panel. The coracle head is off the left edge. |
| P25 | B055 | CONFIRMED | no | no | yes | yes | n.a. | no | yes (every tag at its own head per the P8 map; boatness brightest) | n.a. | n.a. | exact yes (2) · 2 · clear yes (~20 px) | Polish: the canoe tag covers the white average shaft, and the houseboat tag sits on the cyan/lilac shafts. |
| P26 | B056 | CONFIRMED | no (perspective convergence) | no | yes (salmon profile lit) | yes | n.a. | no | n.a. | n.a. | n.a. | exact yes · 1 · clear yes (~8 px+) | 13 arrows plus the average seen end-on. |
| P27 | B056 | CONFIRMED | no (head-on, as intended) | no | yes | yes | yes (matches the photograph's layout, unmirrored) | no | yes (all 13 tags at their own heads) | n.a. | n.a. | exact yes (linked pair) · 2 · clear yes (~15 px) | Polish: the speedboat tag's corner touches the lilac shaft, and the canoe tag sits near the coracle shaft. |

## Totals

**CONFIRMED 23/27**: P1–P7, P10, P11, P13–P23, P25–P27.
**OFF 4/27**: P8, P9, P12, P24.

v7's OFF panels: P3, P13, P16, P17 and P19 are now fixed. P8 and P24 are still OFF, each for a different fault than in v7. P9 is still OFF for its axis labels. P12 is a new OFF.

## OFF panels: concrete fixes

- **P8:** stop the longship (lavender) head hiding behind the speedboat (cyan) head.
  - Rotate or raise the camera ~10°, or use P9's camera side, so the two heads separate.
  - Re-run tag placement so the longship leader ends on the lavender head.
  - Check that the galleon (yellow) head is fully visible, not under the yacht (lime) shaft.
- **P9:** put "history" right at the history axis head (≈610,452), just past its tip. Put "size" right at the size axis head (≈1185,442). Optionally thicken the three grey axes slightly and give them clearer heads, so they read as axes and not stray grey arrows.
- **P12:** make "Look closer" a closer look at the same arrangement the film held in P10/P11. Two options:
  - (a) render P12 with the film fan's tip directions and colours, then carry that layout through P13–P16; or
  - (b) if the photograph layout is the one to keep, replace the P10/P11 stills with v4 renders of the same head-on layout lit in the ticked film style, so P11→P12 is a push-in, not a jump.

  In either case, the tips must not move across the P11→P12 cut.
- **P24:** move the balloon right or up, or pull the galleon head back, so the gap is ≥6 px (now ≤3 px). While re-framing, keep the runabout head inside the frame, or crop so no headless shaft runs off the edge.

## Honest overall opinion

This is clearly better than v7. The slow reveal P13→P16 now runs as one camera move. P13 continues P12. P17 has all 13 arrows, bending near the knot. P19 spreads the tips like the photograph. Tags sit at their own heads in P19, P25 and P27. The heads are convincingly lit 3D cones.

Would a strict director now call it "clear, high-quality 3D"? **Close, not yet.**
- The four OFF faults are each visible on sight. P8 has two tags on one head. P9's labels float. P11→P12 jumps every tip on "Look closer". P24's balloon touches a head.
- Beyond those, the thickened shafts still read as neon lines at phone size, at only 2–3 px. Thickening another ~1.3–1.5× would help.
- End-on heads read as balls on pins (P12, P13, P16, P19, P26, P27).
- P17's burst is still more star than 3D ball.

Fix the four OFF panels, and ideally the P17 depth and leader and the shaft thickness, and the storyboard should hold up with the director.
