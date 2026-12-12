---
owner: noema
status: shared-awaiting-review
plan_ready: no
verified: 0
gaps_closed: 0
duplicates: 0
job: B047-B048-APPLY
updated: "2026-12-11 23:20 EST"
---

Sources only: `stage-2315/B047-B048-measure.md`,
`stage-2310/B047-B048-decisions.md`. No GitHub/Drive calls.
Counts: claims 3; A apply-ready edits 3; B ruling/measurement-blocked
items 12 rows (grouped below, no duplicates); verified 0; wrong 0
(unreviewed); duplicates 0; gaps_closed 0; plan_ready no.

## Load-bearing claims (max 3)

1. Primary ids ≠ film labels for the sought lines: `perpendicular` is
   primary beat `49` (39.657–40.377s), entry is primary beat `entry`
   (start -0.36667s, word span -0.017–3.053s), primary `47`/`48` are the
   size/history/speed and arrows/starting-point lines; no `go`/`go?`
   word exists in primary. [measure: review-word-timing.json,
   Direction-section-transcript.txt, Direction-review.srt]
2. `entry` has no review-clock row (ids start at `45`), so no primary
   beat duration for entry is computable; where ids match, clock
   duration = next-start − start (47: 7.7333…s, 48: 6.4666…s,
   49: 8.5666…s). [measure: review-clock.json]
3. Film-clock candidates (boundary 300.10/300.9/301.0; t0 300.96 vs
   301.27) cannot be decided from primary: all primary times are on
   the section clock with no offset/mapping to film time in any of
   the four primary files; choosing one would invent a clock.
   [measure claim 3]

## (A) Apply-ready NOW — no ruling needed (exact old -> new)

Target: the B047/B048 decision/context text carrying these rows;
apply verbatim, reviewer≠owner verifies.

A1. B047 row 1 measurement instruction:
- Old: "measure `go?`/`perpendicular`" [decisions B047 row 1]
- New: "measure the located/generated Ravi clip's own words;
  primary has no `go`/`go?` word and `perpendicular` is primary
  beat `49` (39.657–40.377s), not `47` — if the film B047 Ravi clip
  contains `go?` it is a different script from primary and primary
  timings must not be reused for it, exactly as clone timings are
  never reused." [measure claims 1 + objectively-incorrect note]

A2. B048 entry duration:
- Old: any entry beat duration read off primary by id / review-clock.
- New: "entry: primary beat `entry`, start -0.36667s, word span
  -0.017–3.053s, SRT cue 1 00:00:00,000 --> 00:00:03,193; absent
  from review-clock (ids start at `45`) — beat duration not
  computable from primary." [measure table + claim 2]

A3. Boundary/t0 provenance note (B047 row 6, B048 rows 5–6):
- Old: boundary/t0 candidates presented as decidable from primary
  timings.
- New: "300.10/300.9/301.0 and t0 300.96 vs 301.27 are film-clock
  values; primary is section-clock only (entry -0.36667s,
  perpendicular 39.657s) with no offset in any primary file —
  undecidable from primary; requires a measured film-frame (C)
  pass or a stated offset. Do not average, do not invent."
  [measure claim 3; decisions B047 rows 4/6 already forbid averaging]

Not in (A): decisions header counts "Apply-ready edits skipped: 3
(B047 row 2; B048 rows 3, 4)" but neither source file gives their
exact old->new text, so they cannot be applied from these sources
without inventing content. They stay unapplied until their exact
text is supplied in a shared source; counted in (B) as B0.

## (B) Ruling-blocked — exact question for Ravi, options, deciding measurement

B0. Missing-spec (not a ruling): B047 row 2, B048 rows 3–4.
Q: "What is the exact old->new text of the 3 skipped apply-ready
edits?" Options: supply exact text in shared source / withdraw.
Deciding measurement: none — source text only. [decisions header]

B1. Ravi voice identity — B047 row 1 + B048 row 1.
Q: "Where is the B047 Ravi clip (measured duration/word times),
and is `voice/entry.wav` Ravi or where is its replacement?"
Options: locate existing Ravi clip / generate Ravi clip; prove
entry.wav Ravi by listening audit / name or generate replacement.
Deciding measurement: reviewer≠owner listening audit of every
clip; uncertain identity = hard FAIL (Ravi-only, zero non-Ravi);
clone and (per A1) primary timings never reused for a different
script. [decisions B047-1, B048-1; measure claim 1]

B2. B048 assets — B048 row 2.
Q: "Are CRT and room assets present on shared, with path/size/hash?"
Options: record shared path+size/hash per asset / mark
`MISSING on shared`. Deciding measurement: shared listing +
size/hash per asset; no local-only substitutes. [decisions B048-2]

B3. CPT ownership — B047+B048 rows 7+7.
Q: "Who owns CPT B046–B050, and in what C### id block?"
Options: A owner:noema with Ravi-stated block / B Ravi/other
writes, Noema cites / C defer, plan_ready:no (recommendation A).
Deciding measurement: none — Ravi states the block so ids are
not invented/colliding. [decisions 7+7]

B4. B047 stroke colour — B047 row 3.
Q: "Single muted-green strokes, or coloured History/Size/Speed axes?"
Options: A single RGB(78,120,112) all strokes / B coloured axes,
no source RGBs (recommendation A, only exact source values).
Deciding measurement: source RGB values for B, if any exist.
[decisions B047-3]

B5. Film-clock frames — B047 rows 4/5/6, B048 rows 5/6 (one C pass).
Q: "Which single measured frame ends B047/starts B048
(300.10/300.9/301.0), which picture frame ends B048/starts B049,
which t0 (CLOCK.md 300.96 vs flash-anchored 301.27), exact first
stroke frame (code 298.58 vs W-seen 299.0), and the 0.5s event
rows 295.0–301.5?"
Options: lock C-pass picture boundary (303.5–308.0 range; retain
303.98 as narration clock only) / narration end; t0 A 300.96
(recommended) / B flash t0 264.20 basis; 14 measured event rows /
keep 5 one-second rows.
Deciding measurement: C pass 295.0–301.5 at 0.5s + frame-step
298.0–299.5; mirror locked boundary in B048.md; recompute all
B048 PICTURE times on one t0 with uniform delta. Primary cannot
decide any of these (claim 3). [decisions B047-4/5/6, B048-5/6]

B6. Quote provenance — B048 row 8 + B047 row 8.
Q: "What primary shared source supports each HADI quote, and
where does the duplicate 2026-12-07 'sloopy' quote belong
(A B047 only / B B050 only / C both with cross-reference)?"
Options: cite exact shared path+line per quote / delete quote;
sloopy A or B per source context, not both silently.
Deciding measurement: shared path+line verification per quote;
no quote stays on an unverified cite. [decisions B048-8, B047-8]

Blocker: B1–B6 rulings/measurements outstanding; plan_ready: no.
