# Unit 6 storyboard: fresh independent check, v1
Checker: fresh subagent (did not build the panels), 2026-12-13 ~01:45 EST.

**Method.** I compared each `out/lettered/pNN.jpg` (1606×903, scaled to 1280×720) with `groundtruth/v1/nocap_p/pNN.jpg` side by side. I looked at each pair at normal brightness and at 3.5× brightness, then zoomed into suspect regions at 2–3× (scratch files in /tmp/u6c). I read the balloons against `desc_v1.json` `panels[].balloons`. For the NEW VISUAL panels I judged against the intended content in the task (B059.1 slot machine, B060 dials/axes, B063 step copy at the origin and its growth, B065 cluster of 13 around the average). All coordinates below are in the 1280×720 frame.

**Balloon text.** All 21 panels match desc_v1.json word for word, punctuation included. P13 uses a linked split ("…both…" / "…make room…") of its one sentence, which is allowed. P14 has the 2 balloons listed in the desc. No panel has more than 2 balloons. No balloon is clipped by the panel edge.

| Panel | Verdict | Issues |
|---|---|---|
| 01 | OFF (minor) | An invented dark smudge and a white hairline "sparkle" sit at the bottom (houseboat/cutter) arrow tip, ≈x550–600, y510–535. The FRAME tip is clean. Otherwise 13 arrows, colours and positions match. Balloon is clear of the fan. |
| 02 | CONFIRMED | Fan, the speed/size/age axes, and the houseboat/cutter chips with their leaders all match. Balloon is clear. |
| 03 | CONFIRMED | Wireframe houseboat (still hollow), wire, and salmon "home" all match. |
| 04 | OFF | (a) An invented extra yellow-green arrowhead at ≈(652,522), below the fan near the start of the patrol wire. It is not in the FRAME. (b) Geometry drift: the fan is drawn ~5–8% larger, with tips pushed outward (e.g. the white up arrow tip at y≈210 vs 228 in the FRAME). The arrows are doubled with heavy hatching and drop shadows, and the bottom tip is a split "II" (≈560–575, 505–530). The wire cutter and lime "patrol" are correct. |
| 05 | CONFIRMED | Matches. Balloon sits in the top-right empty area. |
| 06 | OFF (minor) | The balloon's left scallops clip the right border of the 4th "?" chip (≈x905–912, y90–125). All four chips are otherwise present. Text OK. |
| 07 | CONFIRMED | Matches. |
| 08 | CONFIRMED-NEW | The slot strip has 3 blurred spinning windows and the lever, along the top. The axis words are gone, and the faint ghost arrows swinging toward the new pose are kept. Reads clearly. Minor: the houseboat/cutter leader lines have a small gap next to the bottom tip (≈x560–600, y515–525). |
| 09 | OFF | The intent is right: the dials show price / carrying / time on board, the same words sit at the three axis ends, and purpose is NOT one axis. But the panel lost base content: (a) the "time on board" axis line (≈x410–530, y380–405); (b) the "carrying" axis line (≈x845–940, y382–390); (c) the houseboat/cutter leader segments at the tip (≈x560–600, y515–525). Also, the balloon's top-left scallop touches the long yellow arrowhead (≈x855–875, y412–425). |
| 10 | OFF | (a) The Patrol, Sport and Transport leaders, and the houseboat/cutter leaders, are drawn as dark/black lines. In the FRAME they are coloured light lines, so in the comic they are almost invisible at normal brightness. (b) An invented ringed origin marker at (640,358); the FRAME has a soft glow with a tiny dot, and the comic's glow is weaker. (c) The yellow "Staying aboard" arrow is notched by the label's dark box (≈x835–850, y185–200). The four bundles, labels and chips are correct. Balloon is clear. |
| 11 | MISSING | (a) The long pink Sport arrow running down-left to ≈(440,530) is replaced by a blurred pink smear. (b) The two long green stems continuing past the heads (to ≈(722,545) and (800,537)) are cut short and replaced by a teal smear (≈x700–720, y510–540). Also has P10's issues: dark leaders, origin ring, and the yellow arrow notched at the label (≈x835–870, y175–200). |
| 12 | MISSING | Same as P11: the long pink arrow and the long green stems are lost to smears, the leaders are dark, there is an origin ring, and the yellow arrow is broken in a stair-step at the label box (≈x842–882, y150–175). The faint cruise-ship ghost is present. |
| 13 | OFF | (a) A large invented opaque disc with a dark ring at the origin (≈x616–664, y328–376); the FRAME has only a soft glow. (b) Both yellow arrows are broken in a stair-step by the label box (≈x835–900, y150–175). (c) The long green stems are lost (teal smear ≈(705,525)). The ceramic cruise ship and houseboat, labels and leaders are fine. The two linked balloons are clear of the arrows. |
| 14 | CONFIRMED | Purpose fan, boatness arrow, dashed step, labels and origin glow all match. The 2 balloons are left of the fan and clear. |
| 15 | CONFIRMED | Matches (held frame). |
| 16 | CONFIRMED-NEW | A dashed copy of the step sits at the common origin, parallel to and the same length as the step (dx≈130, dy≈−113 vs the step's ≈128, −111). Two fainter in-between copies sit along the slide path. Reads well. Look: an olive half-disc artefact at the origin (≈x535–550, y375–415). |
| 17 | CONFIRMED-NEW | A solid cream arrow from the origin, in the same direction, ≈1.75× the step's length. The step itself stays dashed. Look: a ringed origin disc (≈(550,395)). Note: the "faint dashed copy marking where it started" in the desc is not in the base either, so this is not a comic fault. |
| 18 | CONFIRMED | Matches (house arrow, labels, bundle, step). The balloon touches the "house" label tightly (≈2 px gap at x≈343) but does not cover it. |
| 19 | OFF | The balloon's left scallops (≈x418–425, y195–250) overlap the right side of the house arrowhead (≈403–420, 213–240) and the end of the house leader line. |
| 20 | CONFIRMED-NEW | A cluster of thin house arrows around one thick arrow, with the white tip dot and the "house" label. Reads as "the arrow resolves into a cluster". Look: the thick arrow is saturated yellow (the base is pale cream) and has a posterized dark-navy band around it (≈x590–680, y420–720). The base also has a stray leader stub right of the "house" label (≈x950–975, y235–255). |
| 21 | CONFIRMED-NEW | The 13 thin arrows spread around the thick one, which sits in their middle. The average idea reads, and the label is correct. Minor: the same saturated yellow on the thick arrow as P20. |

TOTAL: 12 CONFIRMED (incl. NEW confirmed: 7 built + 5 new) / 21

**Look (systemic, not counted).** The comic restyle is light: ink outlines and hatching on the arrows over a mostly photographic void. Wherever arrows are thick (P04, P10–P13) the filter doubles them with drop shadows. The void haze is mildly posterized, as in Unit 5. Wireframe boats stay hollow, which is correct. Text labels are pixel-legible on every panel.

**Fixes needed**
1. P10–P13: keep the leader lines in their source colours (Patrol blue, Sport pink, Transport green, chip leaders white), not dark. Remove the ringed origin marker, and the big disc on P13; keep the soft glow. Stop the label boxes from cutting the yellow arrow(s): re-composite the arrows over the label box, or restore the box region from the frame.
2. P11–P12 (and P13 green): bring back the long pink arrow and the long green stems. They are being turned into blurred smears, so restore those strokes from nocap_p (restore_boxes) and do not let the filter treat them as motion blur.
3. P04: remove the invented arrowhead at ≈(652,522), and re-register the fan to the frame geometry (no scale-up). Tone down the doubled/hatched arrows.
4. P09: restore the "time on board" and "carrying" axis lines and the chip leaders near the tip. Nudge the balloon down or right a few px so it clears the yellow arrowhead.
5. P19: move the balloon right by ≥15 px (or shrink it) so it clears the house arrowhead and leader.
6. P06: shift the balloon right by ~8 px to clear the 4th "?" chip.
7. P01: remove the smudge and sparkle at the bottom arrow tip (≈x550–600, y510–535).
8. Optional look: P16/P17 origin disc; P20/P21 saturated thick arrow and the navy band; P08/P09 leader gaps at the bottom tip.

## Recheck v1b (2026-12-13 ~02:10 EST)
Checker: a second fresh subagent (did not build or fix the panels). **Method:** I put each `out/lettered/pNN.jpg` (scaled to 1280×720) next to `groundtruth/v1/nocap_p/pNN.jpg`, at normal brightness and at 3–3.5×. I zoomed 2–5× into every region the v1 report flagged and into any new suspect area. Scratch files are in /tmp/u6r. Coordinates are in the 1280×720 frame. Balloon text was checked against desc_v1.json.

| Panel | Verdict | Issues |
|---|---|---|
| 01 | OFF (minor) | **Not fixed.** The white hairline "sparkle" arcs and the dark smudge are still at the bottom arrow tip (≈x558–592, y514–524). The frame tip is clean. Everything else matches. |
| 04 | OFF | (a) **Not fixed.** The invented yellow-green arrowhead is still on the patrol wire (≈x642–662, y519–545). (b) **New/remaining:** a doubled white ghost arrowhead and smear sits beside the speed (up) arrow tip (≈x620–645, y209–242). There is also a pink/green offset doubling at the bottom tip (≈x560–590, y505–535). The fan scale now matches the frame (up tip y≈228 in both). |
| 06 | OFF | The 4th "?" chip is now clear. **New:** the balloon moved down-right and its top scallops now cover the bottom of the "size" label (≈x950–1030, y397–405). Its left edge clips the yellow arrowhead tip (≈x857–873, y403–422). Text OK. |
| 09 | CONFIRMED-NEW | All three axis lines are back: time on board, carrying, and price. The houseboat/cutter leaders at the tip are intact. The dials and axis words are correct. The balloon is now a linked split ("Try price, how much a boat can carry…" / "…and the time people spend on board."), which is allowed; the comma before "and" becomes the ellipsis. Both balloons are clear of the arrows, labels and chips. |
| 10 | CONFIRMED | The leaders are back in their source colours, the origin ring is gone (soft glow only), and the yellow arrow is intact at the label. The balloon (y≈545–655) is clear of the Transport tips (y≤525). Look only: the systemic dark drop-shadow and hatching along the yellow arrow, plus a faint dark doubled shard at its head (≈x895–905, y125–140). |
| 11 | CONFIRMED | The long pink Sport arrow (to ≈440,530) and the two long green stems (to ≈722,545 and ≈800,537) are restored. The leaders are coloured, there is no ring, and the yellow arrow is intact. The balloon is clear. Look only: the systemic hatched drop-shadows on the pink/green arrows, and the same faint dark shard at the yellow head as P10. |
| 12 | OFF | The long pink and green strokes are restored, the leaders are coloured, and the ring is gone. **New:** invented detached yellow "ghost" stripes run parallel to the Staying-aboard arrow, offset to its upper-left, and they show at normal brightness: ≈x665–737, y270–327; ≈x780–828, y180–207; ≈x843–873, y130–153. The frame has a single clean arrow. |
| 13 | OFF | The origin disc is gone, the green stems are restored, and the label box no longer cuts the arrows. **New:** (a) invented ghost shards and a doubled offset arrowhead around the two yellow tips under the cruise ship: ≈x850–870, y150–172; x882–893, y152–168; x905–940, y147–175. (b) An invented yellow vertical bar at the right end of "Staying aboard" (≈x1192–1200, y189–228). Both balloons have the exact text and are clear. |
| 19 | OFF (minor) | The balloon moved to the bottom-left and is clear of the house arrowhead and leader (fixed). **New:** an invented black ring with a white centre at the common origin (≈x273–286, y505–517), with an enlarged bright halo. The frame has only a soft glow there. This is the same class as the old P10 ring. |

RECHECK TOTAL: 3/9 CONFIRMED (P09, P10, P11)

**Fixes still needed**
1. P01: clean the bottom tip (x558–592, y514–524), for example by restoring that box from nocap_p.
2. P04: remove the arrowhead at x642–662, y519–545 and the ghost at the speed tip (x620–645, y209–242), using a restore box from the frame.
3. P06: place the balloon so it clears both the 4th chip (x≤912, y≤142) and "size" plus the yellow tip (y≥425 or x≥1040). The lower-right empty area below y≈430, right of x≈880, works.
4. P12/P13: restore the yellow Staying-aboard arrow region from nocap_p: P12 x660–880, y125–330; P13 x780–945, y120–230 (keep the ship). Remove the bar at x1192–1200 on P13.
5. P19: remove the origin ring and restore the soft glow (x260–300, y490–530 from nocap_p).

## Recheck v1c (2026-12-13 ~02:40 EST)
Checker: a third fresh subagent (did not build or fix the panels). **Method:** I scaled each `out/lettered/pNN.jpg` (1606×903) to 1280×720 and set it beside `groundtruth/v1/nocap_p/pNN.jpg`. I zoomed every v1b-flagged box 3–6× at 1.0×, 1.3–1.6× and 2.5–3× brightness, then swept each whole fan for anything new. Scratch files are in /tmp/u6c. Coordinates are in the 1280×720 frame. Balloon text was checked against desc_v1.json. As before, the systemic hatched or dark drop-shadow along strokes (the style already accepted on P10/P11) is not counted. Distinct detached ghost shapes are counted.

| Panel | Verdict | Issues |
|---|---|---|
| 01 | OFF (minor) | **Fixed:** the bottom tip (x558–592, y514–524) is now clean and matches the frame. **New:** three faint white hairline "axis ghosts" that the frame does not have (P01 has no axes yet): a vertical hairline just right of the speed-arrow tip (≈x638–642, y220–248), a short dash left of the purple tip (≈x508–518, y382–387), and a short dash right of the orange tip (≈x845–853, y380–384). They are faint but visible at 2.5×. The balloon text is exact and clear. |
| 04 | OFF | **Fixed:** the invented arrowhead at x642–662, y519–545 is gone (only a faint dark smudge remains at ≈x605–630, y518–524). The ghost at the speed tip is gone. The bottom pink/green double now matches the frame, which also has an orange+yellow pair there. **Remaining/new:** detached dark ghost arrowheads sit offset beside several tips, and the frame has single clean tips. Orange tip: a second brown arrowhead at ≈x837–862, y367–395. Yellow tip: a curved olive ghost at ≈x866–885, y400–430. Cyan tip: a teal ghost arc at ≈x550–575, y193–212. Lighter versions appear at the pink (≈x405–425, y220–240), purple (≈x508–525, y370–392) and green tips. There is also a dark-green dashed ghost stripe beside the bottom yellow-green stem (≈x592–615, y445–488). These are distinct shapes, not a uniform shadow, and P01/P06 have none. The balloon text is exact and clear. |
| 06 | CONFIRMED | **Fixed:** the balloon top (≈y425) now clears the bottom of "size" (≈y405) and the yellow arrowhead (bottom ≈y420, so the gap is about 5 px, tight but clear). It also clears all four "?" chips, the houseboat/cutter labels and the leaders. The text is exact. Look only: there is a faint restore-box seam on the size leader at ≈x935, y360–395 (the line is ink-outlined to the left and pale to the right). |
| 12 | OFF | **Partly fixed:** the ghost at x665–737, y270–327 is gone. **Still there, visible at normal brightness:** two detached olive/yellow ghost bars run parallel to the Staying-aboard arrow, offset to its upper-left, at ≈x742–802, y214–262 and ≈x844–866, y159–174. The frame shows one clean arrow. Everything else matches (pink/green strokes, coloured leaders, no ring). The balloon text is exact and clear. |
| 13 | OFF (minor) | **Fixed:** the yellow bar after "Staying aboard" is gone (the label end matches the frame), and the tips under the cruise ship are clean, with no shards or doubled head. **New:** thin detached olive ghost hairlines run parallel to both yellow Staying-aboard arrows, offset upper-left, at ≈x767–832, y189–245 and ≈x798–832, y220–245. There is also a dark notch at ≈x830–834, y203–213. They are visible at 1.0×, and the frame has none. Look only: dark doubled drop-shadow tips on the blue/pink/green arrows, the same systemic style as P10/P11. Both balloons have the exact linked-split text ("A cruise ship and a houseboat both…" / "…make room for people to stay aboard.") and are clear of the ships, labels and arrows. |
| 19 | OFF (minor) | **Fixed:** the black ring with the white centre is gone. **New:** in its place there is a visible rectangular restore patch around the origin, ≈x258–303, y483–530. It is a darker square with grey edges, plus two grey wedge slivers at ≈x295–303, y493–502 and ≈x297–303, y517–526. At normal brightness it reads as a dark blob behind the origin. The frame has only the soft round glow. The balloon text is exact and clear of the arrows and labels. |

RECHECK v1c TOTAL: 1/6 CONFIRMED (P06)

**Fixes still needed**
1. P01: restore the boxes from nocap_p at x632–648, y215–250; x504–522, y378–390; x842–858, y376–388.
2. P04: restore the tip regions from nocap_p (orange/yellow x830–890, y362–432; cyan x545–580, y188–215; pink, purple and green tips) and the strip x588–618, y440–490. Or re-run the restyle without the offset-shadow pass on this panel.
3. P12: restore x738–806, y210–266 and x840–870, y155–178 from nocap_p.
4. P13: restore x762–836, y185–248 from nocap_p. Keep the label's "S" intact by restoring the stroke region only.
5. P19: restore the origin with a feathered (round, soft-edged) mask, not a hard rectangle, from nocap_p x255–305, y480–532.

## Recheck v1d (2026-12-13 ~02:55 EST)
Checker: a fourth fresh subagent (did not build or fix the panels). **Method:** I scaled each `out/lettered/pNN.jpg` (1606×903) to 1280×720 and set it beside `groundtruth/v1/nocap_p/pNN.jpg`, at 1× and 3× brightness. I zoomed the v1c-flagged boxes, the origins, the leaders and the Staying-aboard shafts at 2–4× and 1.6–3× brightness. I also ran a pixel diff, tolerant to ±2 px, for "frame bright / panel dark" and the reverse. Scratch files are in /tmp/u6d. Coordinates are in the 1280×720 frame. Balloon text was checked against desc_v1.json.

**Systemic finding (deterministic cel pass):** the ink-edge step turns 1-px light leader/axis lines into dark ink lines. They come out at about 45 brightness against the frame's ≈140, the source colour is lost, and they are close to invisible on a phone. Often there is a hard seam where the line switches back to the frame's colour. On P12/P13 the posterize step also bands the soft origin glow into concentric dark rings, the same defect class as the old P10/P19 rings.

| Panel | Verdict | Issues |
|---|---|---|
| 01 | CONFIRMED | **Gone:** the sparkles and hairline axis ghosts. All 13 arrows match the frame in count, position and colour. The diff shows nothing outside the balloon. The balloon text "Our workshop map had a limit." is exact, and the balloon sits top-left, clear of the arrows. Look: a light cel look (ink-outlined, slightly hatched strokes), distinct from the raw frame. |
| 04 | OFF (minor) | **Gone:** the ghost arrowheads and the dashed stripe. Arrows, labels and the patrol wireframe match. **New:** three leaders are darkened from the frame's light grey to a dark ink dash. These are the patrol leader (≈x580–822, y518–550, with a hard seam at x≈822 where it turns light again), the age leader (≈x411–519, y381–407) and the size leader (≈x846–937, y378–394). The diff flags all three as lost. The balloon text is exact and clear. |
| 12 | OFF | **Gone:** the olive ghost bars beside Staying aboard. **New:** (a) concentric dark rings around the origin glow (≈x595–690, y310–405, plus a faint outer band at r≈140), visible at 1× and absent in the frame. (b) The Patrol, Sport and Transport leaders are darkened to near-black dashes, where the frame has blue, pink and green lines. (c) The Staying-aboard shaft has dark mottled bands with hard seams, plus a dark smudge just below the shaft at ≈x873–883, y157–173. The balloon text is exact and sits at the bottom-left, clear of the pink arrow tip (≈440,530). |
| 13 | OFF | **Gone:** the olive hairlines and the notch. Ships, labels and arrow count match. **New:** (a) the same concentric dark rings at the origin (≈x595–690, y310–405). (b) The Patrol, Sport and Transport leaders are darkened to dark dashes. (c) A dark patch beside the left yellow shaft under the cruise ship (≈x873–887, y147–173), and both yellow shafts are banded with seams near x≈830. Both linked-split balloons have the exact text and are clear. |
| 19 | OFF (minor) | **Gone:** the rectangular origin patch. The origin is now a clean soft glow that matches the frame. Arrows and labels match. **New:** the leaders are darkened. The lower half of the house leader is dark. The houseboat leader is dark (diff ≈x964–991, y272–382). The boatness leader is dark from the fan down to ≈x850, then turns light at a hard seam. The balloon text is exact and sits at the bottom-left, clear of the arrows and labels. |

RECHECK v1d TOTAL: 1/5 CONFIRMED (P01)

**Fixes still needed (one systemic change covers all four)**
1. Keep the frame's thin lines: after the ink pass, composite `max(panel, frame)` wherever the frame has a thin light line (a mask of frame pixels clearly brighter than their 7-px median), or leave those lines out of the edge/ink mask. This covers the P04, P12, P13 and P19 leaders and the P12/P13 shaft banding.
2. Don't posterize low-saturation smooth gradients (the origin glow). Restore a feathered disc of r≈60 at the origin from nocap_p on P12/P13, or posterize with more levels or dithering.
3. P12/P13: after 1–2, recheck the dark smudges at x≈873–887, y≈147–173.

## Recheck v1e (2026-12-13 ~03:00 EST)
Checker: a fifth fresh subagent (did not build or fix the panels). **Method:** I scaled each `out/lettered/pNN.jpg` to 1280×720 and set it beside `groundtruth/v1/nocap_p/pNN.jpg`, at 1× and 3.5× brightness. I zoomed P12/P13 at 2× (origin glow plus the Staying-aboard shafts, x560–920, y100–420) and P19 at 5×. I ran a tolerant pixel diff against the frame's 5-px min/max: panel more than 20 darker, or more than 25 brighter, in connected blobs over 15 px. Scratch files are in /tmp/u6e. Coordinates are in the 1280×720 frame.

**Diff result:** no panel has a darkened region anywhere except one 20-px sliver on P19, described below. The only brighter regions are the balloons themselves. All of the v1d leader darkening is gone.

| Panel | Verdict | Issues |
|---|---|---|
| 01 | CONFIRMED | All 13 arrows match the frame (count, position, colour). There are no ghosts or sparkles. The balloon "Our workshop map had a limit." is exact, sits top-left, is clear of the arrows and is not clipped. Look: very close to the frame. |
| 04 | CONFIRMED | **Gone:** the darkened patrol, age and size leaders. All three are light grey lines again, with no seam (the diff is clean). The arrows, labels and patrol wireframe match. The balloon "The other was built to patrol." is exact and clear. |
| 12 | CONFIRMED | **Gone:** the concentric origin rings. The glow is smooth, and the faint outer halo matches the frame's own halo. **Gone:** the dark Patrol, Sport and Transport leaders, now back to blue, pink and green. **Gone:** the banded/seamed Staying-aboard shaft and the smudge at x873–887, y147–173. The shaft is one clean line. The balloon "Others are built for sport or patrol." is exact, sits bottom-left and is clear of the pink tip. |
| 13 | CONFIRMED | **Gone:** the origin rings, the dark leaders, the patch at x873–887, y147–173 and the banding on both yellow shafts. The ships, labels and arrows match. The two balloons are the exact linked split ("A cruise ship and a houseboat both…" / "…make room for people to stay aboard.") and are clear of the ships, labels and arrows. |
| 19 | CONFIRMED | **Gone:** the darkened house, houseboat and boatness leaders. All are light again with no seam. The origin is a clean soft glow. Look note only: a 1-px dark/teal ink edge along the lower edge of the bottom white shaft at ≈x543–568, y492–499 (20 px, visible only at 5×). The balloon "It is part of what makes the houseboat a boat you can live on." is exact and clear. |

RECHECK v1e TOTAL: 5/5 CONFIRMED
