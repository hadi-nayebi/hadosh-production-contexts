# Unit 1 — fresh independent panel check v5, third check (2026-12-12 14:49 EST, row 7091 UPDF-CTX-1443)

Checker: fresh subagent, did not build the PDF. Compared groundtruth/v1/pNN.jpg
(player frames, 1280x720) with comic_test/asp/pNN.jpg (2048x1152) side by side,
desc_v3.json for context, fresh_check_v4b.md for the prior issue list.
Classes: **CONTENT** = would mislead about what the video shows. **STYLE** = minor look.
Verdict CONFIRMED = no CONTENT issue. Ink lines / cel shading ignored.

Panel-source verification: asp is current, not stale. The five redone panels
(p05, p06, p08, p10, p13) carry mtime 14:33 EST, after fresh_check_v4b (~14:20)
and before the v5 PDF (14:47 EST); changelog_v5.txt states v5 uses the same
panels as v4 (collage layout only). I rendered the v5 PDF with pdftoppm and
matched pages 3 (storyboard 2/4: p05 glare streak, p06 card/ivory numbers) and
5 (storyboard 4/4: p12 cream CRT + god rays, p13 grey-cream tray) against the
asp panels — same artwork, collage-cropped. Verdicts below are on the asp panels.

Scope: the 6 v4b content-issue panels (p05, p06, p08, p10, p12, p13) + spot-checks
p02 and p11 (previously CONFIRMED).

## p05 (12.3 s) — CONFIRMED
Evidence: groundtruth/v1/p05.jpg vs comic_test/asp/p05.jpg.
- v4b CONTENT (jagged crack-like glare) FIXED: the flash is now a smooth diagonal
  white glare band across the green LLM screen, matching the frame's soft band.
- v4b STYLE (orange starburst in upper panes) gone; window tree view visible.
- OFF (STYLE): book pages blank (frame has faint lines); WORDS a deeper green.

## p06 (15.9 s) — CONFIRMED
Evidence: groundtruth/v1/p06.jpg vs comic_test/asp/p06.jpg.
- v4b CONTENT ("1, 2, 3…" golden yellow) FIXED: numerals are ivory/off-white again.
- v4b CONTENT (orange light rays hiding windows) FIXED: no rays; golden tree view
  shows in both windows. Card, smooth dark-grey pencil stroke, green pencil ✔.
- OFF (STYLE): brush jar/bowl blue (frame cream speckled); WORDS deeper green;
  LLM flat green, less glow than frame.

## p08 (22.8 s) — CONFIRMED
Evidence: groundtruth/v1/p08.jpg vs comic_test/asp/p08.jpg.
- v4b CONTENT (all jars orange-brown/amber) FIXED: back unit and right shelves
  show the frame's blue-grey/tan/grey mix.
- v4b CONTENT (CRT bezel/base/keyboard tan-brown) FIXED: bezel, base and keyboard
  cream, only top/back shell brown. CRT fork (no dot) and card fork + ring ✔.
- OFF (STYLE): junction ring still has a dark X-like fill (frame: open orange ring);
  pencil blue-grey (frame teal-green).

## p10 (29.5 s) — CONFIRMED
Evidence: groundtruth/v1/p10.jpg vs comic_test/asp/p10.jpg.
- v4b CONTENT (window view washed out, trees missing) FIXED: dense golden foliage
  back in both windows. LANGUAGE MODELS spelled right, bulb lit on CRT, fork+dot ✔.
- OFF (STYLE): sill/brush jars saturated blue; wall crack lines stronger than frame.

## p12 (35.0 s) — 3 CONTENT (unchanged, panel kept from v3)
Evidence: groundtruth/v1/p12.jpg vs comic_test/asp/p12.jpg (mtime 14:04 EST, not redone).
- OFF (CONTENT) NOT FIXED: CRT shell all cream incl. top/back; frame has brown top/back.
- MISSING (CONTENT) NOT FIXED: four sailboat drawings on right wall absent; empty frames.
- NEW (CONTENT) NOT FIXED: strong golden god-ray beams from windows across left wall;
  frame has none.
- Correct otherwise: Google on screen, LANGUAGE MODELS, shrunk WORDS/"1, 2, 3…",
  lamp/card/pencil gone.
- OFF (STYLE): book lies flatter/more open with visible text lines (frame: angled,
  half-closing); crack lines on lower-left wall.

## p13 (38.3 s) — CONFIRMED
Evidence: groundtruth/v1/p13.jpg vs comic_test/asp/p13.jpg.
- v4b CONTENT (tray interior pale mint) FIXED: tray interior warm grey-cream with
  green rim, matching frame (and p14). Empty table, closed book, sailboats ✔.
- OFF (STYLE): book deeper red than frame's terracotta; screen near-black (frame
  dark teal); tray surface speckled (frame smooth).

## p02 (4.0 s) — CONFIRMED (spot-check)
Evidence: groundtruth/v1/p02.jpg vs comic_test/asp/p02.jpg.
- WORDS green front-left, NUMBERS ivory centre, LLM on green, CRT brown top/cream
  bezel, sailboats, mixed jars ✔. No CONTENT issue.
- OFF (STYLE): book pages blank; LLM letters brighter green than frame.

## p11 (32.8 s) — CONFIRMED (spot-check)
Evidence: groundtruth/v1/p11.jpg vs comic_test/asp/p11.jpg.
- Google on screen, LANGUAGE MODELS, bulb unlit on CRT, card fork, window tree
  view, sailboats, CRT shell ✔. No CONTENT issue.
- OFF (STYLE): window foliage greener than frame's golden; bulb glass clear,
  no faint warm residual glow.

## Summary

| panel | verdict | v4b content issues | now |
|---|---|---|---|
| p05 | CONFIRMED | 1 | fixed |
| p06 | CONFIRMED | 2 | fixed |
| p08 | CONFIRMED | 2 | fixed |
| p10 | CONFIRMED | 1 | fixed |
| p12 | ISSUES | 3 | all 3 remain |
| p13 | CONFIRMED | 1 | fixed |
| p02 | CONFIRMED (spot) | 0 | — |
| p11 | CONFIRMED (spot) | 0 | — |

**This check: CONFIRMED 7/8.** All 7 v4b content issues on the five redone panels
are fixed; no new CONTENT issue found on any checked panel. Combined with v4b's
8/14 and the 5 redone panels now confirmed, the unit stands at 13/14 panels
CONFIRMED, with p12 the only panel carrying CONTENT issues.

## Remaining CONTENT issues (3, all p12)
1. p12: make the CRT top/back brown (currently all cream).
2. p12: draw the four sailboat drawings on the right wall (currently empty frames).
3. p12: remove the golden god-ray beams from the windows.
