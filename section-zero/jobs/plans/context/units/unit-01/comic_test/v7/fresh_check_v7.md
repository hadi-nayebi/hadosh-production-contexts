# Unit 1 comic panels asp_v7: fresh check v7

Checker: a fresh read-only worker with no earlier involvement. Date: 2026-12-12, about 15:40 EST.
Inputs: `groundtruth/v1/p01–p14.jpg` (the frames) and `comic_test/asp_v7/p01–p14.jpg` (the panels, resized to 1280×720). Moments come from `desc_v4.json` → `moves`. I did not use the verdicts in `fresh_check_v6.md`.
Method: I put each frame and its panel side by side (`check/sbs_pNN.jpg`). I made zoomed crops of the CRT, book, right wall, left wall/windows and left cluster (`check/pNN_<region>.jpg`, combined in `check/sheet_pNN.jpg`), plus 3× CRT screens for p08–p11 (`check/screens_p08_p11.jpg`). I also measured region means with PIL; the numbers are in the notes.
Rules: ink outlines and cel shading were ignored. CONTENT = something that would mislead about what the video shows. LOOK = colour, brightness or texture drift a viewer would notice when comparing.

These checks passed on all 14 panels:
- On-screen words are spelled correctly: WORDS, NUMBERS, ENGLISH, "1, 2, 3…", LLM, LANGUAGE MODELS, Google.
- The CRT has round buttons, a cream shell and a brown top.
- There are four framed sailboat drawings on the right wall.
- The left wall has no stone blocks or bricks.
- The lamp (p10, p11) is a bare clear bulb on a brass base. It is lit in p10, unlit in p11 and gone in p12, all matching the frames.

## Set-wide drift (shown separately so the panel verdicts stay readable; this is not a per-panel redo)
These appear in every room panel (p01–p13). A single colour-grade pass would fix them; per-panel redos are not needed for these alone.
- G1: the whole room is lighter and paler than the frames. Mean brightness (V) of the table is +30 to +45, the right wall +30 to +50 and the left wall +30 to +75. The frames' warm mottled tan/brown plaster becomes cream, and the strong sun patches on the table flatten out. This is worst in p05, p06, p09, p12 and p13, and smallest in p11.
- G2: the jars on the back shelf and right wall read as light powder blue. In the frames they are deep muted navy, teal and grey-green.
- G3: the brush jar (front-left) and the vase on the back stool are white/cream with blue dots. In the frames they are tan with blue-grey speckles. (p07 is grey-blue glaze; p11 is brown.)
- G4: the CRT screen is slightly lighter green than the frame in p07–p11 (screen V +16 to +24). It is still dark green, and it is not counted per panel except p13.

## Per panel

### P01 (1.9 s, LLM awake, WORDS starting to rise): LOOK
- LOOK: the WORDS label on the book is copper-brown with a dark outline. In the frame, the rising WORDS is pale mint/teal (the same mint it has once landed).
- Everything else matches: LLM screen, CRT, book with faint page lines, right wall, left cluster, smooth windows wall.

### P02 (4.0 s, WORDS and NUMBERS landed): OFF
- CONTENT: an ivy vine has been added. It climbs the pillar between the two windows from the top to the sill. A second length of ivy also runs down the far-left wall edge to about y≈330. In the frame, ivy hangs only at the top-left corner, and that pillar is bare plaster.
- LOOK: the book pages are tinted blue/mint and sit on a black cover board. The frame shows warm grey pages with no dark board.
- LOOK: the brushes have grey/silver handles; in the frame they are warm wooden handles.
- LOOK: the top-right jar on the right wall is saturated blue with orange bands; in the frame it is muted grey-green.

### P03 (8.0 s, ENGLISH landed): LOOK
- LOOK: the book has heavy dark text columns on both pages. In the frame the pages are almost blank, with only faint thin lines.

### P04 (10.6 s, "1, 2, 3…" landed, curl arrow): LOOK
- LOOK: the book is covered in dense dark printed text, which is very visible. The frame has faint thin lines.
- LOOK: the lid of the pottery wheel on the left stool is slate grey; in the frame it is warm tan wood.
- (The curl arrow, "1, 2, 3…", WORDS and LLM all match. The faint reflection under "1, 2, 3…" is missing, which is too small to count.)

### P05 (12.3 s, second CRT flash): LOOK
- LOOK: the panel is clearly washed out compared with the frame. The walls are near white, and the table brightness is V 177 vs 132, the largest gap in the set beyond G1. The flash on the screen (lighter green with glare streaks) is a fair match.

### P06 (15.9 s, card and pencil, first line): LOOK
- LOOK: orange diagonal sun-ray beams cross the left wall and the second window. There are no beams in the frame.
- LOOK: the room is washed out, with near-white walls (strong G1).
- (Card, pencil and curve match. The panel's curve stroke is a little thinner, which is not counted.)

### P07 (19.0 s, route drawing, junction ring): LOOK
- LOOK: the right page of the book has heavy black text dashes; the frame has faint lines.
- LOOK: the brush jar is grey-blue glaze; in the frame it is tan speckled.
- This is the closest room panel to the frame in warmth.

### P08 (22.8 s, fork diagram on CRT): LOOK
- LOOK: orange sun-ray beams sit on the left wall above and beside the windows. They are not in the frame.
- LOOK: WORDS is dark, saturated green with a dark-green shadow. In the frame it is pale mint.
- LOOK: the pencil is light blue; in the frame it is teal-green.
- LOOK: the right page of the book has heavy dark dashes.
- (The CRT fork diagram matches the frame: green lines, no dot yet.)

### P09 (26.26 s, WORDS pulse, "1, 2, 3…" reflection sweep): OFF
- CONTENT: an orange/red ring has been added at the junction of the CRT fork diagram. In the frame the screen shows no ring; the only extra mark is a faint pale dot on the upper branch. The orange ring belongs to the paper card, not the screen, so the panel suggests the junction ring appears on the CRT.
- LOOK: the screen diagram lines are cream/white; in the frame they are pale green.
- LOOK: the room is washed out with near-white walls (strong G1), and the stool by the window is greyed.

### P10 (29.5 s, LANGUAGE MODELS sign, bulb lit): LOOK
- LOOK: the CRT diagram has saturated bright-green, thick lines and a solid green dot. The frame has thin pale lines and a faint, soft dot.
- LOOK: the pencil is light blue; in the frame it is teal-green.
- LOOK: the book has heavy dark text streaks.
- LOOK: the left and right walls carry heavy vertical streak hatching that reads like weathered boards, not smooth mottled plaster.
- (The lamp is a correct bare clear bulb on a brass base, lit. The sign is spelled right and placed on the back bench.)

### P11 (32.8 s, Google on CRT, lamp unlit): LOOK
- LOOK: the right page of the book has heavy black dashes and the left page is blank white. The frame has two faint pages.
- LOOK: the walls carry dark, grimy vertical streak hatching (same as P10).
- (Google is spelled right and is a good colour match. The unlit clear bulb is correct. Overall warmth is the closest in the set.)

### P12 (35.0 s, handoff: labels fading, book closing, lamp gone): LOOK
- LOOK: WORDS is a solid slate-blue with a full dark outline. In the frame it is a fading, semi-transparent mint, so the panel doesn't read as fading.
- LOOK: the book pages are tinted blue.
- LOOK: the room is washed out with near-white walls (strong G1).
- (Content matches: no lamp, card and pencil gone, the book mid-close, Google still on, "1, 2, 3…" shrunk.)

### P13 (38.3 s, tray landed, screen dark): LOOK
- LOOK: the CRT screen is near black (V 66). In the frame the dark screen is a dull grey-green (V 95, visibly green).
- LOOK: the closed book's cover is pink; in the frame it is terracotta/rust red (P14 has it right).
- LOOK: orange sun-ray beams cross the left wall by the window. They are not in the frame.
- (Minor and not counted: the tray interior is whiter than the frame's warm grey.)

### P14 (39.9 s, camera push onto tray): CONFIRMED
- Book (terracotta, gold rules), tray (teal rim, speckled pale interior), CRT corner, keyboard and the bench edge at the top all match in place and colour. The keyboard has faint letters on the keys where the frame's keys are blank, which is too small to count.

## Summary

| Panel | t (s) | Verdict | Content | Look | Main issue |
|---|---|---|---|---|---|
| P01 | 1.9 | LOOK | 0 | 1 | WORDS copper-brown, not mint |
| P02 | 4.0 | OFF | 1 | 3 | added ivy on window pillar/left wall |
| P03 | 8.0 | LOOK | 0 | 1 | heavy book text |
| P04 | 10.6 | LOOK | 0 | 2 | dense dark book text; grey wheel lid |
| P05 | 12.3 | LOOK | 0 | 1 | whole panel washed out |
| P06 | 15.9 | LOOK | 0 | 2 | sun-ray beams; washed out |
| P07 | 19.0 | LOOK | 0 | 2 | heavy book text; grey-blue brush jar |
| P08 | 22.8 | LOOK | 0 | 4 | rays; dark-green WORDS; blue pencil; book text |
| P09 | 26.26 | OFF | 1 | 2 | orange ring added on CRT diagram |
| P10 | 29.5 | LOOK | 0 | 4 | neon-green CRT diagram; blue pencil; book; wall streaks |
| P11 | 32.8 | LOOK | 0 | 2 | heavy book text; grimy wall streaks |
| P12 | 35.0 | LOOK | 0 | 3 | WORDS solid slate-blue, not fading mint |
| P13 | 38.3 | LOOK | 0 | 3 | black screen; pink book; rays |
| P14 | 39.9 | CONFIRMED | 0 | 0 | none |

Totals: 1 CONFIRMED, 11 LOOK, 2 OFF. Set-wide drift G1–G4 applies to p01–p13 on top of this.

## Panels that need a redo (most visible first)
1. **P09**: the CONTENT error is on the screen, the focal point (orange ring added on the CRT diagram). Lines also need to be green. Also fix the wash.
2. **P02**: CONTENT (added ivy on the window pillar and left wall), plus the blue book, grey brushes and striped jar.
3. **P13**: the screen must be dull grey-green, not black; the book cover terracotta, not pink; remove the rays.
4. **P08**: remove the rays; WORDS pale mint; pencil teal-green; faint book lines.
5. **P12**: WORDS a fading translucent mint; warm pages; less wash.
6. **P10**: thin pale-green diagram with a faint dot; teal pencil; faint book lines; smooth plaster walls.
7. **P06**: remove the rays; less wash.
8. **P05**: less wash, keeping the flash.
9. **P04**: faint book lines; tan wood wheel lid.
10. **P01**: rising WORDS in pale mint.
11. **P11**: faint book pages; smoother plaster.
12. **P03**: faint book lines.
13. **P07**: faint book lines; tan speckled brush jar.

The most common panel-level fix is the book page text (P03, P04, P07, P08, P10, P11), which should be faint thin lines. A single global grade pass (G1–G4: warmer and darker plaster, muted navy/teal jars, tan speckled brush jar) would raise every room panel at once.
