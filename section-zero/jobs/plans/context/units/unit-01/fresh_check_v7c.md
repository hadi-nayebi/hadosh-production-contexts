# Unit 1 storyboard v7 — fresh re-check v7c (canonical summary)

Date: 2026-12-12 ~16:15 EST. Row 7714 (UPDF-CTX-1613, CTXREV-1613), non-builder verifier.
Full check: `comic_test/v7/fresh_check_v7c.md` (fresh worker, panels
`comic_test/asp_v7h/p01–p14.jpg` vs frames `groundtruth/v1/p01–p14.jpg`).
This file is the canonical location next to `fresh_check_v7.md`; the full check
again landed only in `comic_test/v7/` (second time — consolidation_check.py now
refuses evidence citing a fresh_check with no canonical copy).

## Verdicts (from the full check)

12 CONFIRMED · 2 LOOK (p10, p14) · 0 OFF content. Every word, sign, bulb,
object and wall material matches; no ivy on the pillar, no stone/brick walls.
Whole-image luma within ±1.6 of frame on all 14 panels.

## Independent verification (this run, images read directly)

- **P10 lower-left wall — CONFIRMED LOOK.** Frame `groundtruth/v1/p10.jpg`:
  smooth mottled plaster below the sill. Panel `comic_test/asp_v7h/p10.jpg`:
  dense vertical board-like scratch strokes at x 0–130, y 300–560 (1280 scale),
  visible at 1x side-by-side. Region mean matches (frame RGB 74.7/47.8/27.4 vs
  panel 74.1/47.3/27.2) — texture defect, not grade.
- **P14 tray flecks — CONFIRMED LOOK.** Frame `groundtruth/v1/p14.jpg`: tray
  floor smooth grey-beige. Panel `comic_test/asp_v7h/p14.jpg`: small cream/dark
  specks scattered across the tray floor (crop `comic_test/v7/check_c/p14_tray.jpg`).
  Tray mean matches (frame 175.7/164.0/140.3 vs panel 175.6/163.6/140.1) and
  whole-image mean matches (142.7/97.3/61.8 vs 142.5/97.3/62.6) — the v7b
  +16 brightness defect is fixed; only the flecks remain.

## Redo list (only these two; then re-check = fresh_check item can close)

1. p10: smooth lower-left wall below sill to plaster; even upper-wall blotches.
2. p14: remove tray-floor flecks, keep brightness and far-table front.

## consolidation.json evidence line it should carry (main chat owns the file)

"fresh_check_v7c.md: 12/14 CONFIRMED, p10/p14 LOOK only (wall strokes, tray
flecks), 0 content; canonical units/unit-01/fresh_check_v7c.md verified 16:15;
item closes when p10/p14 redos pass re-check"
