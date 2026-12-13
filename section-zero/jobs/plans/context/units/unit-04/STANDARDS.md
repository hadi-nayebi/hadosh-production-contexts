# Unit 4 standards — breaches only (B036 s2–B048)

Source: `plans/knowledge/BREACHES.md`, verified by grep 2026-12-12 21:46 EST:
31 breach rows for B036–B040 (B036 8 · B037 4 · B038 5 · B039 10 · B040 4),
0 rows for B041–B048. For the Unit 4 PDF (row 8484); this file does not edit
the PDF, scene JSON, or beat files. Hard caps (caption CPS/time, pacing
density, entry sync) are listed first within each beat and marked **HARD**.

## Exemptions — named, not fixes (Hadi wins)

- **13-arrow labels, early:** Hadi's 13-arrow rule shows all 13 labels early,
  5–8 later. The B036–B040 label-count rows below (`std.clutter.labels`,
  `std.attention.new_labels`, label side of `std.space3d.arrows_labels`) are
  therefore **not** fixed by cutting labels in this unit; they are recorded so
  the PDF shows the intended picture, not a defect to remove.
- **wpm vs syl/s:** `std.narration.speech_wpm` rows (207–273 wpm vs 140–170)
  are inflated by monosyllable-heavy lines. Pace is judged by syllables/s,
  band 4.8–5.4, not wpm alone — do not slow a take on the wpm number alone.
  (B038 is separately measured at 4.68 syl/s in row 6197, below band.)

## B036 (8 breaches)

- **HARD** `std.pacing.density` 78.4% (5.870 s speech / 7.487 s beat) — band ≤75%.
- **HARD** `std.legibility.caption_time` 7.19 s voice/caption span (122 chars) — band ≥0.83 / ≤7 s.
- `std.clutter.chunks` 12 name chips + 18 grid polylines + 3 axes + 2 boats + values chip at beat start — band ≤8 chunks, >12 defect.
- `std.clutter.labels` 12 chip labels at start, fading out by 252.333; 0 axis labels live (History/Size missing) — band ≤6 labels. *(13-label side exempt, see above; missing axis labels are not.)*
- `std.motion.interior_stops` sb/sbChip 21 interior stops each (23 keys, 16.782 s), sbBase/hbBase 19 each — band 0.
- `std.space3d.arrows_labels` rays n=13 width 10 px (halos 15), axes n=3 width 4 px, leaders n=15 width 4 px — band 13 arrows, 5–8 labels, rays ≥10 px / axes ≥4 px.
- `std.narration.speech_wpm` 225 wpm (22 words / 5.870 s speech) — band 140–170 wpm. *(wpm exemption above.)*
- `std.narration.new_term` "third number"/"perpendicular" at 176 wpm running / 225 wpm speech — band new term ≤140 wpm + ≥0.6 s pause.

## B037 (4 breaches)

- **HARD** `std.sync.entry` speed-label fade starts film 260.000, 0.14 s **after** "SPEED" onset 259.86 (fade 260.0–260.3) — band entries start ≥0.2 s before the word. A panel/line showing the label arriving with the word breaks this cap.
- `std.space3d.arrows_labels` rays n=13 width 14 px, axes n=3 widths 3–4 px, leaders n=13 width 2 px, 3 axis labels live (History/Size/SPEED) — band 13 arrows, 5–8 labels, rays ≥10 px / axes ≥4 px.
- `std.narration.speech_wpm` 218 wpm (17 words / 4.67 s speech) — band 140–170 wpm. *(wpm exemption above.)*
- `std.narration.new_term` "reference speed" at 168 wpm running / 218 wpm speech, no ≥0.6 s pause before "reference" — band new term ≤140 wpm + ≥0.6 s pause.

## B038 (5 breaches)

- **HARD** `std.pacing.density` 80.6% (7.260 s speech / 9.012 s beat 264.205–273.217) — band ≤75%. Covered by pending ATOM row **6197** (ATOM-B038-DENSITY, pending, owner ravi).
- **HARD** `std.legibility.caption_time` 8.56 s voice/caption span (139 chars) — band ≥0.83 / ≤7 s.
- `std.motion.interior_stops` sb/sbChip 21 interior stops each, sbBase/hbBase 19 each — band 0.
- `std.space3d.arrows_labels` rays n=13 width 14 px, axes n=3 widths 3–4 px, leaders n=13 width 2 px, 1 axis label live, FOV not in JSON — band 13 arrows, 5–8 labels, rays ≥10 px / axes ≥4 px.
- `std.narration.speech_wpm` 207 wpm (25 words / 7.260 s speech) — band 140–170 wpm. *(wpm exemption above; syl/s 4.68 per row 6197.)*

## B039 (10 breaches)

- **HARD** `std.density.new_elements` 11 new rays + 11 new chips staggered in — band ≤3–4.
- **HARD** `std.density.event_spacing` ray starts every 0.315 s (274.117 canoe → 277.267 cutter), chip fades interleaved — band ≤2/s, ≥0.5 s between events.
- `std.clutter.chunks` ~16 chunks ungrouped at flower complete (13 rays + 11–13 chips + tray/stem) — band ≤8 chunks, >12 defect.
- `std.clutter.labels` 13 name chips on staging — band ≤6 labels. *(Exempt: 13-arrow rule.)*
- `std.clutter.moving` ~6 concurrent (up to 4 rays growing + up to 2 chip fades) — band ≤4–5.
- `std.clutter.spacing` plate boxes overlap (galleon–carrack), 5 px pairs (longship–trireme, yacht–longship) — band ≥1 cap-height clear space min.
- `std.motion.interior_stops` sb/sbChip 21 interior stops each, sbBase/hbBase 19 each — band 0.
- `std.motion.settle` flower completes after beat end: ray-cutter full film 278.317, chip-cutter full 278.467 — band ≥0.5 s at rest.
- `std.attention.new_labels` 13 new name chips on staging — band ≤2 (target 1). *(Exempt: 13-arrow rule.)*
- `std.narration.speech_wpm` 273 wpm (15 words / 3.300 s speech) — band 140–170 wpm. *(wpm exemption above.)*

## B040 (4 breaches)

- **HARD** `std.legibility.caption_cps` 20.6 CPS (42 chars / 2.036 s voice clip) — band ≤17 target / 20 cap. Over the hard cap.
- `std.clutter.chunks` ~14 chunks (13 labelled rays + print card) — band ≤8 chunks, >12 defect.
- `std.clutter.labels` 13 name plates (speedboat…carrack) — band ≤6 labels. *(Exempt: 13-arrow rule.)*
- `std.narration.speech_wpm` 259 wpm (8 words / 1.850 s speech, monosyllable-heavy) — band 140–170 wpm. *(wpm exemption above.)*

## B041–B048 — unmeasured, targets only

Plainly: **0 BREACH rows** in `plans/knowledge/BREACHES.md` for B041–B048.
Each beat file `plans/context/B041.md` … `B048.md` carries only a
`## STANDARDS TARGETS` section (verified by grep; no measured
`## STANDARDS` section), so there are no measured numbers or times to carry
into the PDF for these beats yet — targets, not breaches.

Pending Learning ATOM rows already covering this stretch (front matter
checked 2026-12-12, all `status: pending`, owner ravi):

- **6197** ATOM-B038-DENSITY — B038 density 80.6% → ≤75% (above).
- **6227** ATOM-B046-LABEL-CAP — B046 label cap height / readable labels 13 → 5–8 (13 arrows stay).
- **6992** ATOM-B042-DIM-OPACITY — B042 dimmed-context opacity → 0.25–0.45, single accent hue.
- **6993** ATOM-B043-HIGHLIGHT-EVENT — B043 highlight as one attention event, ≥0.5 s from neighbours.
