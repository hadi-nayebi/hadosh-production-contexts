# Unit 5 storyboard v5: fresh independent check v9 (2026-12-13 ~17:15 EST)

Checker: a fresh subagent that did not build this. Inputs: out/lettered/p01–p27.jpg, desc_v5.json, FRESH_CHECK_PROMPT_v4.md, the source photo J0065-snapshot-6322.webp, and the five rejection screenshots of v3 from the director. I judged all 27 panels from the images. I did not rely on fresh_check_v8. Measurements were made with PIL on the lettered JPGs (1606×903).

Measurements:
- Shaft lighting, from a perpendicular luminance profile across one shaft:
  - P4 (green): 221 peak, 152 at the shaded edge, 69 at the rim. Gradient about 31% across the core, 69% to the rim. Lit.
  - P13 (lilac): 251 → 119 → 91. 53–64%. Lit.
  - P17 (cyan): 223 → 144 → 95. 35–57%. Lit.
  - P26 (pink): 157 → 93. 41%. Lit, but only about 6 px wide.
  - Arrow thickness was not changed, by the director's call. It is noted below, not failed.
- Dimming in P22–P24: the lilac shaft peaks at 211 in P21 and about 132 in P22, P23 and P24. The white average arrow stays at 254–255. Coloured arrows are clearly dimmer.
- Balloon clearance, measured on the tip rows:
  - P22 lilac (cutter) head to the "We'll call it boatness." balloon outline: **0 px**. The tip runs into the outline at x≈1002–1003, y≈336–338.
  - P24 cyan head to its balloon: about 18 px. Clear.
- P10 vs P11 artwork, compared over the arrow region: mean pixel difference 1.2. Only 0.1% of pixels differ by more than 20. The two panels show the same image.

| Panel | Beat | Verdict | FAN | PLANE | 3D | STYLE | SOURCE | STRAYS | LABELS | SEQUENCE | BEND | Balloons | Notes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| P1 | B048 | CONFIRMED | no | no (the screen is the computer, not concept space) | n.a. | n.a. (hinge from the workshop, comic table scene) | n.a. | no | n.a. | n.a. | n.a. | exact yes · 2 (linked …) · clear yes | Push-in on the cream computer, with a single glowing dot on the dark screen. |
| P2 | B049 | CONFIRMED | no | no | n.a. | n.a. (photograph) | yes: pixel-matches J0065-snapshot-6322 (12 tags, Longer history / More recent designs / Size) | no | yes (photo's own tags) | n.a. | n.a. | exact yes · 1 · clear yes (~20 px above the print) | The correct print. The director's "wrong image" fault is fixed. |
| P3 | B049 | CONFIRMED | no | no (the only flat surface is the print itself) | yes (two shaded tubes with cone heads) | n.a. | yes (same print, tilted) | no | yes | n.a. | n.a. | exact yes · 1 · clear yes | The tubes sit on the photo's axes, within about 10–20 px. Weakness: the history tube is short and stops well below the "Longer history" label. |
| P4 | B049 | CONFIRMED | no (the plane is foreshortened in perspective, not the picture plane) | no | yes (31% core gradient, cone heads, glow) | yes | n.a. | no | n.a. (tags come in P8) | n.a. | n.a. | exact yes · 1 · clear yes | 13 heads counted. No rectangle. The director's "?? rectangle" fault is fixed. |
| P5 | B049.1 | CONFIRMED | no (oblique low view, clear perspective) | no (no plane drawn) | yes | yes | n.a. | no | n.a. | n.a. | n.a. | silent · 0 · n.a. | 13 heads. The plane is implied by the arrows only. |
| P6 | B050 | CONFIRMED | no | no | yes | yes | n.a. | no | n.a. | n.a. | n.a. | exact yes · 1 · clear yes | A thin white speed axis rises from the origin, with a handwritten "speed" label. No shaded area. |
| P7 | B050 | CONFIRMED | no | no | yes | yes | n.a. | no (the ghosts are intentional and faint) | n.a. | n.a. | n.a. | exact yes · 1 · clear yes (~40 px) | 13 thick arrows, plus 6 faint thin ghosts with dashed drop links (per desc). Weakness: the ghosts are thin flat strokes and add clutter on the left. |
| P8 | B051 | OFF | no | no | **partly no**: the carrack (orange) and galleon (yellow) arrows show only the round back of their cones, and their shafts are hidden behind the hovercraft and yacht shafts. They read as two coloured blobs, not arrows. The trireme head is end-on. | yes | n.a. | **yes**: two arrows with no visible shaft or cone profile | weak: the carrack and galleon tags point at blobs | n.a. | n.a. | exact yes · 1 · clear yes (~30 px to the speedboat tag) | 13 tags, each with a leader to its own head. The v8 fault (longship leader on the speedboat head) is fixed. The camera refit created a new occlusion. |
| P9 | B051 | OFF | no | no | **partly no**: the trireme head points straight at the camera. Carrack and galleon are short stubs with ball heads pointing at the camera, which breaks desc "no head points at the camera". | yes (void, glow, solid axes, no dashes) | n.a. | no | yes: "history" and "size" now have leaders to their own axis heads (v8 fault fixed). Boat tags are dimmed and correct. | **no**: desc says "camera swings to a 3/4 view from the other side". The view is the same as P8, with axes added and the camera moved slightly. | n.a. | exact yes · 2 · clear yes (~40 px) | The grey size and history axes still read as two extra unlabelled grey arrows. The size axis runs almost parallel to the cutter arrow. |
| P10 | B052 | CONFIRMED | no (held film frame) | no | yes per the director's ✓ (film style) | yes (reference) | n.a. | no | n.a. | n.a. | n.a. | exact yes · 1 · clear yes | 13 arrows. One cyan head is half hidden behind the blue head at about (955,412). |
| P11 | B052 | OFF | no | no | yes (film) | yes | n.a. | no | n.a. | **no**: the image is pixel-identical to P10 (mean difference 1.2), which breaks the checklist's "each comic image once" | n.a. | exact yes · 2 · clear yes | The desc admits the still shows only the same moment. The film's own motion here (shared origin receding up-left while the tips stay) is not shown. |
| P12 | B052.1 | CONFIRMED | no | no | yes (cone heads, lit shafts) | yes | n.a. | no | n.a. | yes: a pure push-in on P10/P11. Every colour is in the same direction, about 1.3× larger, with the origin at the same screen point (800,452). | n.a. | exact yes · 1 · clear yes (~80 px) | Continuity holds: pink upper-left, teal up, white up-right, lavender short lower-left, lilac, blue and cyan right, orange and yellow lower-right, lime and teal stubs lower-left, salmon and green down. No colour jumps. The v8 fault is fixed. Weakness: the end-on lavender, lime and cyan heads read as balls on pins. |
| P13 | B052.1 | CONFIRMED | no | no | yes (53–64% gradient) | yes | n.a. | no | n.a. | yes: the tips hold their screen positions (pink 478,225→435,207; salmon 785,775→790,740) while the origin slides to (597,338) as the camera goes off-axis | n.a. | exact yes · 1 · clear yes (~25 px to the white head) | Reveal 1/4 is good. |
| P14 | B052.1 | CONFIRMED | no | no | yes | yes | n.a. | no | n.a. | yes: a high 3/4 view, with the far origin visible on the left | n.a. | exact yes · 2 · clear yes | Reveal 2/4. |
| P15 | B053 | CONFIRMED | no | no | yes | yes | n.a. | no | n.a. | yes: a farther side view, and the bundle runs together | n.a. | exact yes · 1 · clear yes | Reveal 3/4. The grey head is partly hidden near (1215,385). |
| P16 | B053.1 | CONFIRMED | no | no | yes (cone bases seen from behind) | yes | n.a. | no (13 cone bases counted) | n.a. | yes: low behind the near-camera origin (large glow at the top), with the bundle converging to the tips | n.a. | exact yes · 2 · clear yes (~40 px) | Reveal 4/4. Weakness: from behind, every head reads as a bead on a pin. |
| P17 | B053.1 | CONFIRMED | no (the arms go all round, with pink and orange foreshortened toward and away from the viewer) | no | yes (35–57% gradient) | yes | n.a. | no | yes: the "local origin" leader runs to the knot and touches no shaft | n.a. | yes: one stem from the left, bending only at the knot. 13 heads counted. | exact yes · 1 · clear yes (~40 px to the stem and the mint head) | Biggest remaining risk. The director's sketch showed short curls inside a small ball. Here the arms are long, and the downward group (lavender, lime, lime, salmon) splays in the picture plane. A strict eye could still call that lower group a mini-fan. |
| P18 | B053.1 | CONFIRMED | no | no | yes | yes | n.a. | no | n.a. | n.a. | n.a. | exact yes · 1 · clear yes | High view from behind the far origin. Straight lines. |
| P19 | B054 | CONFIRMED | no | no | yes (end-on heads, lit) | yes | n.a. | no | yes: 13 tags, each at its own head | n.a. | n.a. | exact yes · 1 · clear yes (~19 px to the kayak tag) | The tag-to-colour map matches P25 and P27 (runabout lime, houseboat teal, yacht green, hovercraft salmon). The pattern is a rotated projection of P10/P11, not a literal "other side" mirror. Weakness: runabout was orange in P4–P9 and is lime from here on. |
| P20 | B054 | CONFIRMED | no | no | yes | yes | n.a. | no | n.a. | n.a. | n.a. | exact yes · 1 · clear yes | One bundle of about 14° from one origin. Not a V. Pink sits slightly apart at the bottom. |
| P21 | B055 | CONFIRMED | no | no | yes | yes | n.a. | no | n.a. | n.a. | n.a. | exact yes · 1 · clear yes | A thicker warm-white average arrow runs through the middle. |
| P22 | B055 | OFF | no | no | yes | yes | n.a. | no | yes (boatness tag) | n.a. | n.a. | exact yes · 2 · **clear NO**: the lilac (cutter) tip touches the outline of the "We'll call it boatness." balloon (0 px gap at y≈336–338) | Coloured arrows are dimmed (211→133). The white arrow is bright. |
| P23 | B055 | OFF | no | no | yes | yes | n.a. | no | **no**: the "a made-up word" note floats about 230 px from the boatness tag, directly above the cutter shaft and against the "We made it up." balloon. It reads as a caption for the lilac arrow or the balloon, not for boatness (desc: "beside the boatness tag"). | n.a. | n.a. | exact yes · 2 · clear yes (lilac head about 20 px below the note) | The handwriting does not cross any shaft. |
| P24 | B055 | CONFIRMED | no | no | yes | yes | n.a. | no (no cropped heads now) | yes ("boat · ness" tag; kind·ness above and dark·ness below, both in clear space) | n.a. | n.a. | exact yes · 1 · clear yes (cyan head about 18 px, lilac head about 20 px) | The v8 reframe works: no head touches the balloon, and no head is cut off at the frame edge. |
| P25 | B055 | OFF | no | no | yes | yes | n.a. | no | **no**: the carrack leader drops about 70 px, crosses the trireme leader (forming a T-junction) and the cyan speedboat shaft, and ends on an orange head that is mostly hidden under the cyan shaft. A viewer cannot tell which head is carrack and which is trireme. | n.a. | n.a. | exact yes · 2 · clear yes (~40 px) | The other 12 tags are clean. The boatness tag glows brightest. |
| P26 | B056 | CONFIRMED | no | no | yes (41% gradient, thin) | yes | n.a. | no | n.a. | n.a. | n.a. | exact yes · 1 · clear yes (~35 px) | Looking back down the white average arrow (big end-on head) to the far origin at the centre. 13 heads plus the average arrow. Weakness: the balloon says "local origin" while the picture shows the far origin. The shafts are about 6 px, very thin. |
| P27 | B056 | CONFIRMED | no | no | yes | yes | n.a. | no | yes: 13 tags at their own heads, matching P19 and P25 | yes: back on axis, with the same pattern as P10/P11 (pink upper-left, teal up, white up-right, cutter, speedboat and trireme right, carrack and galleon lower-right, longship lower-left, houseboat and runabout lower-left, hovercraft and yacht down) | n.a. | exact yes · 1 · clear yes (~15 px to the kayak tag) | Weakness: the white average arrow from P26 is gone in P27 without explanation. |

## Totals

**CONFIRMED 21/27.** **OFF 6/27**: P8, P9, P11, P22, P23, P25.

The v8 OFF list was P8, P9, P12 and P24:
- P12 is fixed. The P10/P11→P12 continuity is now a clean push-in.
- P24 is fixed.
- P8 and P9 are still OFF, for new reasons.
- P11, P22, P23 and P25 are new OFFs. P22, P23 and P25 come from the v5 re-render. P11 is a duplicate-image fault that earlier checks let pass.

## OFF panels: concrete fixes

- **P8:** Re-aim the camera (about 20–30° of azimuth, or more elevation) so the carrack and galleon arrows show their shaft and cone in profile and are not hidden behind the hovercraft and yacht shafts. Avoid any head pointing along the view axis, trireme included. Acceptance check: every one of the 13 arrows shows a visible shaft and a profile cone. Then re-place the 13 tags.
- **P9:** Give it the camera the desc asks for: a 3/4 view from the other side of P8, so the frame is visibly different from P8. Trireme, carrack and galleon must be seen side-on, not as end-on balls. Keep the v5 axis-label leaders. Consider a distinct axis colour or a thicker tip so the grey axes stop reading as boat arrows.
- **P11:** Do not repeat the P10 image. Either show the film's actual motion (staging B052 frame later in 338.3–340.5 s, with the shared origin receded up-left and the tips held), or merge P10 and P11 into one panel carrying the three balloons. This is subject to the 2-balloon limit, so the receding-origin frame is the better fix.
- **P22:** Leave at least 6 px between the lilac tip and the balloon. Move the "We'll call it boatness." balloon up or right by about 15 px, or reframe 1–2% wider.
- **P23:** Put the handwritten "a made-up word" note right next to the boatness tag, for example in the empty space to its right at about (990,500), with a short leader if needed. Keep it clear of the shafts and of the "We made it up." balloon.
- **P25:** Move the carrack tag so its leader reaches the orange head without crossing the trireme leader or the speedboat shaft. One spot is below-right of the head, in the gap between the speedboat and galleon heads at about (1330,375). Or nudge the camera so the orange head is not under the cyan shaft. Acceptance check: no two leaders cross.

## Honest opinion: would a strict director call this clear, high-quality 3D?

Mostly yes, and it is a big step up from v3. Everything the director marked in his rejection screenshots is gone:
- no flat planes or shaded areas, and no stray rectangle;
- the correct photograph;
- boat tags at the tips;
- a real slow reveal (P12→P16 reads as one continuous camera move, with no step back);
- P17 now bends one stem at a local origin.

The arrows are genuinely lit tubes with cone heads (35–64% gradients), in the dark-void film style he ticked, and P10/P11→P12→P27 now hold the film's arrangement with no colour jumps. What would still catch his eye on sight:
- P8 and P9 have arrows reduced to coloured blobs or balls, and P9 has no camera move.
- P11 is a repeated image.
- Three label and spacing slips: P22 (a tip touching a balloon), P23 (a floating note) and P25 (crossing leaders).

The weaknesses he may also raise:
- thin shafts, especially P26, though thickness is his own call;
- many end-on heads that read as beads on pins (P12, P16, P19, P26, P27);
- runabout changing from orange to lime after P9;
- P17's long downward arms, which still splay a little like a fan instead of the tight 3D ball in his sketch.

Fix the six OFFs and this should survive his look as "clear 3D". Calling it "high-quality" will also depend on the bead-on-pin heads and the shaft thickness.
