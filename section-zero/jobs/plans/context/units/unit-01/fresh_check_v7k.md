# Unit 1 storyboard v8 — fresh re-check v7k (canonical summary)

Date: 2026-12-12 ~16:47 EST. Row 7859 (UPDF-CTX-1643), non-builder verifier.
Full checks: `comic_test/v7/fresh_check_v7d.md` (p10+p14, 16:20) through
`comic_test/v7/fresh_check_v7k.md` (p10, ~16:45); panels
`comic_test/asp_v7h/p01–p14.jpg` vs frames `groundtruth/v1/p01–p14.jpg`.
This file is the canonical copy at unit root (the v7d–v7k checks landed only
in `comic_test/v7/`; consolidation_check.py refuses buried evidence).
consolidation.json is v8, fresh_check item 0.929 (13/14).

## Verdicts

13/14 CONFIRMED · 1 LOOK (p10, 2 look defects) · 0 content issues on all 14.
p14 moved LOOK → CONFIRMED at v7d (tray flecks gone, far-table front visible).
p10 stayed LOOK through six re-checks (v7e–v7k); content is clean (bulb,
LANGUAGE MODELS sign, fork on green screen, plaster walls, ivy top-left only,
all props present, nothing added/missing).

## Independent verification (this run, PIL, both images at 1280×720)

Panel measured: `comic_test/asp_v7h/p10.jpg` (2048×1152, newest p10 panel,
updated 16:41 EST) vs `groundtruth/v1/p10.jpg` (1280×720).

- **P10 LOOK-2 top-left window/ivy — CONFIRMED, hazy + dark.** Top-left cell
  (x 0–320, y 0–240) luma: frame 102.53, panel 91.04, **Δ −11.49** (v7k said
  −11.5 — exact). Whole-image Δ is only −1.25 (77.27 → 76.02), so this is a
  local defect, not grade. Sharpness (mean |Δx| gradient) in x 0–320, y 0–250:
  frame 15.36, panel 11.23 (−27%); luma std 56.75 → 48.15. The corner lost
  brightness AND contrast — a haze/blur patch, not ink style.
- **P10 LOOK-1 lower-left pillar strokes — CONFIRMED.** Region x 0–110,
  y 290–395: luma frame 80.01, panel 77.67 (Δ −2.34, near grade), but dark
  pixels (luma <40) 6.57% frame → 10.06% panel and mean |Δx| gradient
  8.43 → 9.65: extra dark vertical scratch/board strokes on plaster the frame
  shows as faint cracks. Below the step (y 395–565) is fixed: Δ +0.82.
  Texture defect, not brightness.
- **P14 CONFIRMED — spot-verified.** Whole-image luma frame 106.81, panel
  106.89 (Δ +0.08); all 12 grid cells within ±1.5. Top strip (y 0–45, far
  table front) Δ −4.70 (64.34 → 59.64), inside the ~5 limit as v7d reported.

## Redo list (only p10; then re-check closes the fresh_check item)

1. p10 top-left window/ivy (x 0–320, y 0–250 at 1280 scale): re-restyle to
   P9/P11 crispness and raise brightness ~+11 luma to match frame cell 102.5.
2. p10 left pillar face (x 0–110, y 290–395): smooth vertical board-like
   strokes to plain shadowed plaster; keep the ledge line only where the
   frame has a step. Do not touch below y 395 (already fixed, Δ +0.82).

## consolidation.json evidence lines it should carry (builder owns the file)

fresh_check item: "fresh_check_v7k.md: 13/14 CONFIRMED, p10 LOOK x2 only
(top-left window Δ−11.5 luma + haze, pillar strokes x0–110 y290–395),
0 content on all 14; canonical units/unit-01/fresh_check_v7k.md verified
16:47 EST row 7859; item closes when p10 redo passes re-check"

comic item: replace the buried `comic_test/v7/fresh_check_v7d.md` cite with
"fresh_check_v7k.md (canonical at unit root, row 7859)" — v7d/v7c cites are
superseded and consolidation_check.py flags both items until updated.
