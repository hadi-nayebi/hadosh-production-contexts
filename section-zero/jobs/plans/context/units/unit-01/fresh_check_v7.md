# Unit 1 storyboard v7 — fresh check (canonical summary)

Date: 2026-12-12 ~15:45 EST. Row 7431 (UPDF-CTX-1543, CTXREV-1543), non-builder verifier.
Full check: `comic_test/v7/fresh_check_v7.md` (fresh worker, ~15:40 EST; panels
`comic_test/asp_v7/p01–p14.jpg` vs frames `groundtruth/v1/p01–p14.jpg`, moments from
`desc_v4.json`). This file is the canonical location next to `fresh_check_v6.md`; the
full check was buried in `comic_test/v7/` and `consolidation.json` still called it
"pending" (stale evidence, L-299 class).

## Independent verification (this run, images read directly)

- **P02 ivy — CONFIRMED (content).** Frame `groundtruth/v1/p02.jpg`: ivy hangs only at
  the top-left corner; the pillar between the two windows is bare plaster and the
  far-left wall edge below the corner is bare. Panel `comic_test/asp_v7/p02.jpg`: an ivy
  vine climbs that pillar from top to sill, and a second length runs down the far-left
  edge to the windowsill plant. Added content, not in the video.
- **P09 orange ring on CRT — CONFIRMED (content).** Frame `groundtruth/v1/p09.jpg`: the
  CRT fork is thin pale-green lines with a plain junction (faint dot on the upper
  branch); the orange junction ring exists only on the paper card. Panel
  `comic_test/asp_v7/p09.jpg`: an orange/red ring sits at the CRT fork junction (plus a
  small ring on the upper branch), while the card keeps its own ring — the panel
  wrongly suggests the ring appears on the screen.
- **G1 washed-out room — CONFIRMED (set-wide look).** Both panels read cream/pale where
  the frames are warm mottled tan/brown, jars powder-blue where frames are deep
  navy/teal. Measured region means (RGB, this run): right wall frame (135,93,56) vs
  panel P02 (168,139,104) / P09 (179,151,119); table frame (135,69,27) vs panel P02
  (172,112,62) / P09 (176,115,71). Panel is +33–44 per channel brighter — consistent
  with the full check's G1 (+30–75 V). One global grade pass, not per-panel redos.

## Per-panel verdicts (from the full check, comic_test/v7/fresh_check_v7.md)

| Panel | t (s) | Verdict | Main issue |
|---|---|---|---|
| P01 | 1.9 | LOOK | WORDS copper-brown, not mint |
| P02 | 4.0 | OFF | added ivy on window pillar/left wall (verified above) |
| P03 | 8.0 | LOOK | heavy book text |
| P04 | 10.6 | LOOK | dense dark book text; grey wheel lid |
| P05 | 12.3 | LOOK | whole panel washed out |
| P06 | 15.9 | LOOK | sun-ray beams; washed out |
| P07 | 19.0 | LOOK | heavy book text; grey-blue brush jar |
| P08 | 22.8 | LOOK | rays; dark-green WORDS; blue pencil; book text |
| P09 | 26.26 | OFF | orange ring added on CRT diagram (verified above) |
| P10 | 29.5 | LOOK | neon-green CRT diagram; blue pencil; book; wall streaks |
| P11 | 32.8 | LOOK | heavy book text; grimy wall streaks |
| P12 | 35.0 | LOOK | WORDS solid slate-blue, not fading mint |
| P13 | 38.3 | LOOK | black screen; pink book; rays |
| P14 | 39.9 | CONFIRMED | none |

Totals: 1 CONFIRMED, 11 LOOK, 2 OFF. Set-wide drift G1–G4 (washed room, powder-blue
jars, white/blue-dot brush jar, lighter CRT green) applies to P01–P13 on top.

## Redo priority (from the full check)

1. P09 — content error at the focal point (ring off the CRT, lines pale green) + wash.
2. P02 — content (ivy removed), blue book, grey brushes, striped jar.
3. P13 — screen dull grey-green not black; book terracotta not pink; rays removed.
4. P08, P12, P10, P06, P05, P04, P01, P11, P03, P07 — look fixes as tabled above;
   commonest is book page text → faint thin lines (P03/P04/P07/P08/P10/P11).
Plus one global grade pass for G1–G4 (warmer/darker plaster, muted navy/teal jars,
tan speckled brush jar) raising every room panel at once.

## consolidation.json evidence is stale (do not edit here — main chat owns it)

`consolidation.json` item `fresh_check` (done=0.0) evidence currently reads:
"v7: 8 panels redone from frames (P01 P02 P03 P05 P06 P09 P12 P13); fresh_check_v7.md pending"
"pending" is wrong: the check exists (`comic_test/v7/fresh_check_v7.md`, ~15:40, plus
this canonical summary, independently verified 15:45). The item correctly stays
not-done until the P02/P09 redos (and look fixes) pass a re-check. Exact evidence line
it should carry:
"v7: fresh_check_v7.md done 15:40 (canonical units/unit-01/fresh_check_v7.md, verified 15:45): 1 CONFIRMED / 11 LOOK / 2 OFF content (P02 added ivy, P09 orange ring on CRT) + set-wide G1 washed-out room; item stays not-done until P02/P09 redos pass re-check"
