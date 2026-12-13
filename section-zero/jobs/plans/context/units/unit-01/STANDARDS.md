# Unit 1 — STANDARDS (breaches only, for the PDF builders)

Row 10018 LEARN-UNIT01-STANDARDS, 2026-12-12. Unit 1 = B001–B008,
Hadi-approved v9 PDF (`unit-01-APPROVED-v9.pdf`, approved 2026-12-12
18:26 EST per `plans/context/B008.md`). Source:
`plans/knowledge/BREACHES.md`, counts verified 2026-12-12 by
`grep -c "^| B0xx |"`, total **35**: B001 4 · B002 2 · B003 7 · B004 7 ·
B005 8 · B006 3 · B007 4 · B008 0.

How to read: **HARD** = hard cap (caption CPS/time, pacing density/gap,
sync entry, voice pace syl/s) — timings that must not be drawn as-is in
any re-description of the unit. **EXEMPT** = named exemption, not a fix
(see §Exemptions). Everything else is a soft breach. This file never
edits the PDF/JSON/beat files; fixes ride ATOM rows (verified pending
ones cited per beat). The approved v9 PDF outranks every number below:
nothing here proposes cutting, moving or re-timing approved content —
breaches are recorded for the film build, not for re-opening Unit 1.

## B001 (4)
- HARD `std.pacing.density` **88.9%** speech, worse mode ravi (4.680 s
  speech / 5.267 s beat, 0.000–5.267 s) vs ≤75% — 13.9 pts over, the
  unit's second-densest beat. **Pending ATOM row 6784
  ATOM-B001-DENSITY** (verified pending, owner ravi).
- HARD `std.pacing.gap` / `std.pacing.min_gap` 0.405 s (voice-01 end
  4.895 s → voice-02 start 5.3 s) vs 0.6–1.2 s (≥0.6), and
  `std.pacing.key_idea_hold` 0.405 s after the opening question vs
  ~1.2 s — one short pause counted three ways, one fix. **Pending ATOM
  row 6845 ATOM-B001-MIN-GAP** (verified pending): shift voice-02 chain
  to a 0.65 s gap (~1.2 s key-idea hold if runtime budget allows).

## B002 (2)
- HARD `std.pacing.density` 79.5%, worse mode ravi (3.260 s speech /
  4.100 s beat, 5.267–9.367 s) vs ≤75%. **Pending ATOM row 6473
  ATOM-B002-DENSITY** (verified pending): lengthen beat window to
  ≥4.35 s, coordinated with row 6471's chain shift.
- EXEMPT (wpm, see §Exemptions) `std.narration.speech_wpm` 234 wpm
  (16 words / 4.10 s) vs ≤140, flag >170.

## B003 (7)
- HARD `std.pacing.density` **92.8%**, worse mode ravi (4.390 s speech
  / 4.733 s beat, 9.367–14.100 s) vs ≤75% — the unit's densest beat.
  No pending ATOM row covers B003 density (row 6471 covers the gap).
- HARD `std.pacing.gap` / `std.pacing.min_gap` 0.307 s (voice-02 end
  9.06 s → voice-03 start 9.3666 s) vs 0.6–1.2 s, and
  `std.pacing.key_idea_hold` 0.41 s after the task line (voice-03 end
  14.1566 s → voice-04 start 14.5666 s) vs ~1.2 s. **Pending ATOM row
  6471 ATOM-B003-MIN-GAP** (verified pending): shift voice-03 chain to
  a 0.65 s gap.
- `std.clutter.at_a_glance` 5 elements (4 layers + 1 text) vs ≤4.
- `std.legibility.label_words` 7 words and `std.legibility.label_chars`
  59 chars in the raw `on_screen_text` string vs ≤3 words / ≤20 chars —
  raw-string measure; check what is actually rendered as one label
  before treating as a drawn-label breach.

## B004 (7)
- HARD `std.legibility.caption_cps` 20.1 CPS (22 chars / 1.1 s) vs
  ≤17 target / **20 hard cap** — just over the cap. No pending ATOM
  row covers B004 caption CPS (row 6900 covers B005).
- HARD `std.sync.entry_lead` card-reveal 14.71 s starts 0.143 s AFTER
  word onset 14.5666 s (pencil-entry 14.82 s, 0.253 s after) vs entry
  start ≤ word − 0.2 s — picture arrives after the word that names it.
  **Pending ATOM row 6822 ATOM-B004-ENTRY-SYNC** (verified pending):
  card-reveal ≤14.37 s, pencil-entry ≤14.47 s.
- HARD `std.pacing.gap` 0.410 s before (voice-03 end 14.1566 s →
  voice-04 start 14.5666 s; 1.060 s after is in band) and
  `std.pacing.min_gap` 0.410 s vs 0.6–1.2 s — same pause as B003's
  key-idea hold, counted from the other side.
- HARD `std.density.event_spacing` 0.11 s between card-reveal 14.71 s
  and pencil-entry 14.82 s vs ≥0.5 s.
- `std.motion.stagger` 110 ms between the same two entries vs 30–80 ms
  apart, run ≤0.5 s; `std.motion.settle` 0.156 s between fork-motion
  16.1 s and junction-trace 16.2564 s vs ≥0.5 s at rest (same settle
  gap re-counted in B005).

## B005 (8)
- HARD `std.pacing.voice_pace` **5.81 syl/s** (worst playing take,
  B005 mixed) vs governing band 4.8–5.4 syl/s, fail >5.5 — a real
  pace breach under Hadi's metric, not a wpm artefact. No pending
  ATOM row: rows 6037 ATOM-B005-VOICE-PACE (blocked-asset) and 6176
  ATOM-VOICE-PACE-B005-RAVI (blocked) cover it but are blocked, not
  pending (verified front matter) — slower re-take, never time-stretch.
- HARD `std.legibility.caption_cps` **21.0 CPS** (69 chars / 3.28 s;
  placed span 3.15 s gives 21.9) vs ≤17 target / **20 hard cap**.
  **Pending ATOM row 6900 ATOM-B005-CAPTION-CPS** (verified pending):
  extend/split caption span to ≤17 CPS, no wording change.
- HARD `std.pacing.gap` 0.353 s after (voice-05 end 19.8166 s →
  voice-006 start 20.17 s; 1.06 s before is in band),
  `std.pacing.min_gap` 0.353 s vs 0.6–1.2 s, and
  `std.pacing.key_idea_hold` 0.353 s after the trouble line vs ~1.2 s.
- HARD `std.density.event_spacing` 0.128 s between fork-upper 18.83 s
  and fork-lower 18.9578 s vs ≥0.5 s apart, ≤2/s.
- `std.motion.stagger` 128 ms between the same fork entries vs
  30–80 ms; `std.motion.settle` 0.156 s fork-motion 16.1 s →
  junction-trace 16.2564 s vs ≥0.5 s (the B004 settle gap landing
  into B005 — one fix, counted twice).

## B006 (3)
- HARD `std.pacing.min_gap` 0.21 s and `std.pacing.key_idea_hold`
  0.21 s after the "find the next move" line (voice-006 speech end
  23.480 s → voice-07 speech start 23.685 s) vs ≥0.6 s / ~1.2 s —
  the unit's shortest measured pause, tied with B007's gap_min.
- `std.clutter.at_a_glance` 7 elements (6 layers + 1 text,
  20.3–23.9 s) vs ≤4 — the unit's most cluttered frame by count.

## B007 (4)
- HARD `std.pacing.gap_min` 0.21 s vs ≥0.6 s (line start 23.9 s) —
  same B006→B007 pause counted from this side.
- HARD `std.pacing.density` 75.1% (7.195 s speech / 9.578 s beat,
  23.900–33.478 s) vs ≤75% — marginal, 0.1 pts over.
- HARD `std.sync.lip_sync_fence` / `std.sync.err_late` +107 ms
  (picture late / sound leads, pulse-numbers-b007 26.195 s) vs detect
  +45/−125 ms, accept +90/−185 ms — outside even the accept fence.
  Row 6036 ATOM-B007-SYNC-107MS is **done** (verified front matter),
  not pending; if the +107 ms still measures on staging it needs a
  verify/re-open, not a new citation here.

## B008 (0) — absence of BREACH rows, not a clean pass
0 rows in `BREACHES.md` for B008. That is absence of a recorded
breach, not proof of a pass: the beat file `plans/context/B008.md`
does carry a `## STANDARDS` section (STD-v2 compact, 2026-12-12
18:50 EST, full measurements in `plans/knowledge/std_full/B008.md`)
and it is WATCH-only, no BREACH lines — but the WATCH items are real
measurements above target: `std.pacing.gap_before` 0.25 s,
`std.pacing.gap_after` 0.21 s (both under the 0.6 s gap floor the
other beats breach on), `std.pacing.running_wpm` 212 wpm (18 words /
5.10 s beat; EXEMPT metric, see below), `std.pacing.voice_pace`
5.50 syl/s worst playing take — exactly at the >5.5 fail line, above
the 4.8–5.4 governing band. OK-folded in that section: density,
caption CPS/time, clutter chunks/labels, music and attention rules.
So B008 is measured and breach-free in BREACHES.md, with four WATCH
numbers that a stricter census could promote; do not cite B008 as
"passes all standards".

## Exemptions (named, not fixes)
1. **wpm vs syl/s.** `std.narration.speech_wpm` B002 234 wpm (and the
   B008 WATCH `running_wpm` 212) is measured in words/min, but Hadi's
   governing pace metric is **syllables/s over speech only, band
   4.8–5.4** (approved 2026-12-11; re-takes, never time-stretch).
   Short-word lines inflate wpm without breaking the syl/s band. No
   wpm breach becomes a fix until re-measured in syl/s and found
   outside 4.8–5.4. Note the converse: B005 5.81 syl/s and B008
   5.50 syl/s ARE measured in the governing metric and are not exempt.
2. **Hadi-approved Unit 1 v9 PDF wins.** Unit 1 is approved and is the
   gold-standard anchor; where a doc number conflicts with the
   approved PDF/transcript, the PDF stands and the doc/number is what
   changes. Nothing in this file proposes cutting, moving, stretching
   or re-wording approved Unit 1 content; HARD flags above are for
   the film build's timing/caption layer (gaps, caption spans, cue
   leads, re-takes) and for future units' descriptions, never a
   re-opening of the approved unit.
3. **Story setup plants.** No `std.story.*` breach is recorded for
   B001–B008 in BREACHES.md, and none should be manufactured: the
   opening question (B001), the tray-as-tool promise landing in B008
   ("one of our tools throughout the rest of the series", paying off
   at the tray/map beats later) and the fork/junction pictures in
   B004–B005 are deliberate plants. Short payoff distances inside the
   opening movement are the lesson landing, not a defect; never
   propose cutting or stretching them to satisfy a setup/payoff band.

## Verified pending Learning ATOM rows covering B001–B008
Checked 2026-12-12 in `plans/jobs/ctx/` front matter (id ATOM-…B00x,
status pending, owner ravi): **6784** ATOM-B001-DENSITY · **6845**
ATOM-B001-MIN-GAP · **6473** ATOM-B002-DENSITY · **6471**
ATOM-B003-MIN-GAP · **6822** ATOM-B004-ENTRY-SYNC · **6900**
ATOM-B005-CAPTION-CPS. Not pending, not cited as such: 6037
ATOM-B005-VOICE-PACE (blocked-asset) and 6176
ATOM-VOICE-PACE-B005-RAVI (blocked) for B005's 5.81 syl/s; 6036
ATOM-B007-SYNC-107MS (done) for B007's +107 ms.
Hard breaches with no pending row yet: B003 density 92.8%, B004
caption CPS 20.1 and event spacing 0.11 s, B005 voice pace 5.81 syl/s
(blocked rows only), gap after 0.353 s and event spacing 0.128 s,
B006/B007 0.21 s pause, B007 density 75.1%.
