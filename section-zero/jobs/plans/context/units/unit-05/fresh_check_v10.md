# Unit 5 storyboard v5 — fresh independent check v10 (2026-12-13 ~18:45 EST)

Checker: fresh subagent, did not build this. Inputs: out/lettered/p01–p27.jpg (regenerated 18:11–18:37 EST), desc_v5.json, FRESH_CHECK_PROMPT_v4.md, source photo J0065-snapshot-6322.webp, fresh_check_v9.md (read, not trusted). All 27 panels opened and judged from the images; zoom crops and pixel rows taken with PIL on the 1606×903 lettered JPGs. P11 was also compared with the staging ground-truth frame groundtruth/v1/p14.jpg (340.8 s).

Measurements:
- Shaft lighting (luminance profile across one shaft): P4 green 221 → 152 → 69 rim (31% core gradient); P13 lilac 251 → 119 → 91 (53%); P17 cyan 223 → 144 → 95 (35%); P26 pink 157 → 93 (41%, only ~7 px wide). All lit. Thickness not changed (director's call) — noted, not failed.
- Balloon clearance on the tightest spots: P22 grey head → top balloon outline ≈14 px (diagonal), cyan/lilac → "We'll call it boatness." ≥55 px (v9's 0 px fault is gone); P23 lilac head → "We made it up." ≈19 px; P24 cyan tip → balloon outline ≈18 px; P13 white head → balloon ≈17 px; P26 teal head → balloon ≈13 px; P27 kayak tag → balloon ≈12 px. All ≥6 px.
- P11 vs P10: no longer a copy — recede rings drawn at the origin, origin halo gone, and a faint glow up-left at (605,255). That glow is present in the real staging frame at 340.8 s (groundtruth/v1/p14.jpg), so it is film ground truth, not a smear.
- P2 source: the panel shows J0065-snapshot-6322 (12 printed tags, "Longer history / More recent designs / Size", key card, book) — matches.

| Panel | Beat | Verdict | FAN | PLANE | 3D | STYLE | SOURCE | STRAYS | LABELS | SEQUENCE | BEND | Balloons | Notes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| P1 | B048 | CONFIRMED | no | no (the screen is the cream computer, not concept space) | n.a. | n.a. (comic workshop hinge) | n.a. | no | n.a. | n.a. | n.a. | exact yes · 2 linked (…) · clear yes | Push-in on the retro computer, single glowing dot on the dark screen. |
| P2 | B049 | CONFIRMED | no | no | n.a. | n.a. (photograph) | yes — J0065-snapshot-6322 | no | yes (photo's own tags) | n.a. | n.a. | exact yes · 1 · clear yes (~20 px above print) | Correct print. |
| P3 | B049 | CONFIRMED | no | no (only the print itself is flat) | yes (two shaded tubes with cone heads) | n.a. | yes (same print, tilted) | no | yes | n.a. | n.a. | exact yes · 1 · clear yes | Weakness: history tube is short, stops well below "Longer history". |
| P4 | B049 | CONFIRMED | no (size×history plane seen in perspective, by design) | no | yes (31% gradient, cones, glow) | yes | n.a. | no | n.a. | n.a. | n.a. | exact yes · 1 · clear yes | 13 heads. Layout matches the photo (coracle/kayak/canoe upper-left, runabout left, yacht/hovercraft right). |
| P5 | B049.1 | CONFIRMED | no (low oblique view) | no | yes | yes | n.a. | no | n.a. | n.a. | n.a. | silent · 0 · n.a. | 13 heads; plane implied by arrows only. |
| P6 | B050 | CONFIRMED | no | no | yes | yes | n.a. | no | n.a. | n.a. | n.a. | exact yes · 1 · clear yes | Thin white speed axis with handwritten "speed", solid not dashed. |
| P7 | B050 | CONFIRMED | no | no | yes (13 main arrows) | yes (borderline) | n.a. | no (ghosts intentional per desc) | n.a. | n.a. | n.a. | exact yes · 1 · clear yes | 13 lit arrows + faint thin ghost strokes with dashed drop links (desc asks for them). Risk: the dashed drop lines and thin flat ghosts are the one place the director could say "dashed / flat 2D". |
| P8 | B051 | OFF | no | no | yes (camera raise worked: carrack, galleon, trireme now show shaft + side-on cone) | yes | n.a. | no | **no**: the canoe (teal) head is mostly hidden behind the pink kayak shaft at ~(480,663), and the canoe leader ends on the pink shaft at ~(438,680), ~40 px left of the teal cone — "canoe" reads as labelling the kayak arrow. Kayak leader lands at the junction of the pink cone tip and the grey coracle shaft, ambiguous between kayak and coracle. | n.a. | n.a. | exact yes · 1 · clear yes | v9 faults (blob heads) are fixed; new fault is the lower-left cluster. 13 tags. Speedboat cone overlaps yacht/hovercraft shafts but reads. Runabout orange here (lime from P12 on) — weakness. |
| P9 | B051 | OFF | no | no | yes (all 13 heads side-on now) | yes (thin grey solid axes, void, glow) | n.a. | **yes**: stray strokes — a detached horizontal line "____" to the right of "history" (x≈1110–1180, y≈578, ~15 px below the axis head, touching nothing) and a detached vertical tick "\|" under "size" (x≈366, y≈720–738, not touching the size head at ~(400,712)). They look like broken leaders. | yes (tags dimmed, each at its own head) | yes — real 3/4 view from the other side, visibly different from P8 | n.a. | exact yes · 2 · clear yes · **order NO**: both balloons sit at the same top tier and "But what makes them all boats?" is on the LEFT, so it reads before "Size, history, and speed…" — reversed against the spoken order. | v9 SEQUENCE fault fixed. Grey size axis still reads a bit like an unlabelled 14th arrow. |
| P10 | B052 | CONFIRMED | no (held film frame) | no | yes per director's ✓ | yes (reference) | n.a. | no | n.a. | n.a. | n.a. | exact yes · 1 · clear yes | 13 arrows; cyan head half hidden behind blue at ~(955,412) (film). |
| P11 | B052 | CONFIRMED | no | no | yes (film) | yes | n.a. | no (up-left glow is in the real 340.8 s frame) | n.a. | yes — no longer a copy of P10: recede rings at the origin, origin halo gone | n.a. | exact yes · 2 · clear yes | v9 duplicate fault fixed. Weakness: the change from P10 is subtle; the unexplained faint glow up-left may puzzle a reader. |
| P12 | B052.1 | CONFIRMED | no | no | yes | yes | n.a. | no | n.a. | yes — pure push-in on P10/P11 | n.a. | exact yes · 1 · clear yes (~80 px) | No colour jumps: pink upper-left, teal up, white up-right, lilac/blue/cyan right, orange+yellow lower-right, lavender short lower-left, lime + teal stub lower-left, salmon+green down. Weakness: lavender, lime, cyan heads end-on → balls on pins. |
| P13 | B052.1 | CONFIRMED | no | no | yes (53%) | yes | n.a. | no | n.a. | yes — tips held, origin slides off-axis | n.a. | exact yes · 1 · clear yes (~17 px to white head) | Reveal 1/4. Same colour pattern as P12. |
| P14 | B052.1 | CONFIRMED | no | no | yes | yes | n.a. | no | n.a. | yes — high 3/4, distant origin visible left | n.a. | exact yes · 2 · clear yes | Reveal 2/4. |
| P15 | B053 | CONFIRMED | no | no | yes | yes | n.a. | no | n.a. | yes — farther side view, bundle runs together | n.a. | exact yes · 1 · clear yes | Reveal 3/4. Grey and orange heads partly hidden near (1215,385)/(1215,485). |
| P16 | B053.1 | CONFIRMED | no | no | yes (cone bases from behind) | yes | n.a. | no (13 cone bases) | n.a. | yes — low behind the origin, looking up the length | n.a. | exact yes · 2 · clear yes (~30 px to pink shaft) | Reveal 4/4. Weakness: every head reads as a bead on a pin. |
| P17 | B053.1 | CONFIRMED | no (orange/yellow foreshortened toward viewer, pink curls back, cyan right, green left) | no | yes (35%) | yes | n.a. | no | yes — "local origin" leader runs to the knot, clear of shafts except at the knot itself | n.a. | yes — one stem from the upper-left, bends only at the knot; 13 heads | exact yes · 1 · clear yes (~40 px) | Biggest remaining risk: arms are long (not a "small ball") and the downward group (lavender, lime, lime, salmon) spreads mostly in the picture plane; a strict eye may still call that lower group a mini-fan. |
| P18 | B053.1 | CONFIRMED | no | no | yes | yes | n.a. | no | n.a. | n.a. | n.a. | exact yes · 1 · clear yes | High view from behind the far origin, straight lines. Weakness: 7–8 heads pile into one mushy cluster at ~(1030–1100,300–350). |
| P19 | B054 | CONFIRMED | no | no | yes (end-on lit heads) | yes | n.a. | no | yes — 13 tags each at its own head | n.a. | n.a. | exact yes · 1 · clear yes (~20 px to kayak tag) | Tag/colour map matches P25 and P27 (runabout lime, houseboat teal, yacht lime-green, hovercraft salmon). Weakness: heads are end-on balls; the houseboat tag sits over the longship shaft end. |
| P20 | B054 | CONFIRMED | no | no | yes | yes | n.a. | no | n.a. | n.a. | n.a. | exact yes · 1 · clear yes | One narrow bundle from one origin, not a V; pink slightly apart at the bottom. |
| P21 | B055 | CONFIRMED | no | no | yes | yes | n.a. | no | n.a. | n.a. | n.a. | exact yes · 1 · clear yes | Thicker warm-white average arrow in the middle; 13 coloured heads. |
| P22 | B055 | CONFIRMED | no | no | yes | yes | n.a. | no | yes (glowing boatness tag at the white tip) | n.a. | n.a. | exact yes · 2 · clear yes (grey head ≈14 px, cutter/cyan ≥55 px) | v9 0-px fault fixed. Coloured arrows dimmed, white bright. |
| P23 | B055 | CONFIRMED | no | no | yes | yes | n.a. | no | yes — "a made-up word" now right beside the boatness tag, crosses no shaft | n.a. | n.a. | exact yes · 2 · clear yes (lilac ≈19 px) | v9 fault fixed. |
| P24 | B055 | CONFIRMED | no | no | yes | yes | n.a. | no | yes ("boat · ness"; kind·ness above, dark·ness below, both in clear space) | n.a. | n.a. | exact yes · 1 · clear yes (cyan ≈18 px) | No cropped heads. |
| P25 | B055 | CONFIRMED | no | no | yes | yes | n.a. | no | yes — no two leaders cross; carrack head now visible with its own leader | n.a. | n.a. | exact yes · 2 · clear yes (~40 px) | v9 fault fixed. Weakness: the houseboat tag sits on top of the runabout (lime) shaft, and the hovercraft/yacht shafts run along its lower edge — slightly busy. |
| P26 | B056 | CONFIRMED | no | no | yes (41%, thin) | yes | n.a. | no | n.a. | n.a. | n.a. | exact yes · 1 · clear yes (~13 px to teal head) | Looking back down the white average arrow (big end-on head) to the origin at the centre; 13 heads + average. Weaknesses: the balloon says "local origin" while the picture shows the far origin; shafts ~7 px. |
| P27 | B056 | CONFIRMED | no | no | yes | yes | n.a. | no | yes — 13 tags at their own heads, consistent with P19/P25 | yes — back on axis, same pattern as P10/P11 | n.a. | exact yes · 1 · clear yes (~12 px to kayak tag) | Weakness: the white average arrow from P26 vanishes without explanation. |

## Totals

**CONFIRMED 25/27. OFF 2/27: P8, P9.**

Versus v9 (21/27, OFF P8 P9 P11 P22 P23 P25): P11, P22, P23 and P25 are fixed and verified. P8 and P9 remain OFF, each for a new reason. The fixes from v9 did land: P8's blob heads are gone, and P9 is now a real other-side view.

## OFF panels — concrete fixes

- **P8:** The lower-left cluster is unreadable. Separate canoe from kayak: nudge the camera azimuth or elevation about 10–15° so the teal canoe cone clears the pink kayak shaft, or move the canoe tag below-right of the teal cone (e.g. ~(520,700)) so its leader ends ON the teal cone, not on the pink shaft. Re-anchor the kayak leader to the pink cone body, not to the cone-tip/coracle-shaft junction. Acceptance: every leader ends on its own coloured cone, and no cone is more than ~30% hidden.
- **P9:** (1) Remove the two stray strokes, the "____" right of "history" and the "\|" under "size", or redraw them as real leaders that touch their axis heads. (2) Fix the balloon reading order: put "Size, history, and speed show how one differs from the next." on the left or top tier, and "But what makes them all boats?" on the right or lower. Swapping the two balloon positions is enough. Optional: give the grey axes a distinct treatment so the size axis stops reading as a 14th arrow.

## Honest opinion: would a strict director now call this "clear, high-quality 3D"?

Clear 3D: yes, nearly. Every fault he circled on v3 is gone:
- no planes, shaded areas or rectangle;
- the right photograph;
- tags at the tips;
- a genuine slow reveal from P12 to P16;
- one stem bending at a local origin in P17.

The arrows are measurably lit tubes with cone heads, in the dark-void style he ticked. The P10/P11 → P12 → P27 arrangement holds with no colour jumps. The two OFFs are cheap. P9 has stray marks and reversed balloons, and he would notice those on sight. P8 has a mislabelled canoe.

"High-quality" is less certain. These would still draw comments:
- many heads read as beads on pins (P12, P16, P19, P26, P27);
- the shafts are thin, especially in P26;
- runabout changes from orange to lime after P9;
- P17's long downward arms spread a little like a fan instead of curling inside a tight 3D ball;
- P18's heads pile up in one cluster.

Fix P8 and P9 and I would expect it to pass as "clear 3D". The quality verdict will turn on the bead heads and shaft thickness.
