---
owner: noema
status: shared-awaiting-review
plan_ready: no
verified: 0
gaps_closed: 0
duplicates: 2
job: B047-B048-VERIFY
updated: "2026-12-11 23:25 EST"
---

Cross-verified as plain text only, no GitHub/Drive calls, no code run:
`stage-2320/B047-B048-apply.md` against `stage-2310/B047-B048-decisions.md`,
`stage-2315/B047-B048-measure.md`, `stage-2305/B047-fixpacket.md`,
`stage-2305/B048-fixpacket.md`. No self-review verdict; Ravi reviews.
`duplicates: 2` = A1 and A3 double-count source rows already in B1/B5.

## (1) Recount — packet counts are objectively wrong

- Source universe: fixpackets 8 + 8 = 16 rows. Decisions table lists
  12 rows covering 13 fixpacket row instances (CPT 7+7 merged into one
  decisions row) and its header names the other 3 as skipped apply-ready
  (B047 row 2; B048 rows 3, 4). 13 + 3 = 16. Consistent.
- Packet header claims "A apply-ready edits 3; B blocked items 12 rows".
  Both numbers misdescribe its own contents:
  - (A) lists 3 items (A1–A3), but 0 of 3 meet the packet's own
    "exact old -> new, apply verbatim" standard (see §2), and the 3
    genuinely apply-ready edits named in the decisions header are
    omitted from (A) and misfiled as blocked B0.
  - (B) lists 7 grouped items (B0–B6), not 12. B1–B6 cover the 12
    decisions rows = 13 fixpacket row instances; adding B0's 3 skipped
    rows, section (B) spans all 16 source rows. "12 rows" is neither
    the grouped-item count (7) nor the row-instance count (16).
  - A1 overlaps B1 (B047 row 1) and A3 overlaps B5 (B047 rows 4/6,
    B048 rows 5/6), so A + B double-counts those rows; they are not
    3 + 12 distinct items.
- Correct recount: apply-ready text edits = 3 (the skipped B047 row 2,
  B048 rows 3–4, with caveats in §2); blocked = 13 row instances in
  6 groups (B1–B6); packet A1–A3 = 3 overlay notes on already-counted
  rows, not additional apply-ready edits. plan_ready: no.

## (2) A edits that do not match their cited source / secretly need more

- A1: Old fragment "measure `go?`/`perpendicular`" does match decisions
  B047 row 1, and the new text's primary facts match measure claim 1.
  But (a) no target file/line is named, so it cannot be applied
  verbatim; (b) its conditional "if the film B047 Ravi clip contains
  `go?`" is contradicted by B047-fixpacket row 1, which gives the exact
  line "Where could its arrow go? … perpendicular to all three." — the
  script difference from primary is definite, not hypothetical;
  (c) executing the new instruction still needs B1 (locate/generate
  and measure the Ravi clip). Correction note only, not apply-ready.
- A2: Old text "any entry beat duration read off primary by id /
  review-clock" appears in neither cited source — it is an invented
  paraphrase with no target location, so there is nothing exact to
  replace. The new values do match measure (entry start -0.36667s,
  word span -0.017–3.053s, SRT cue 1 00:00:00,000 --> 00:00:03,193,
  absent from review-clock). Note-only; also must not be confused with
  the film narration clock 300.96–303.98 in B048-fixpacket row 1.
- A3: Old text "boundary/t0 candidates presented as decidable from
  primary timings" also appears in no cited source; decisions already
  routes these to a C pass / t0 choice, never to primary. The new
  provenance values match measure claim 3, but applying the note
  decides nothing — it still needs the B5 film-frame measurement.
  Note-only, and a restatement of measure claim 3.
- B0 is objectively incorrect: it claims neither source gives the exact
  old->new text of B047 row 2 / B048 rows 3–4. The fixpackets do:
  B047 row 2 is an apply-ready layer-spec edit (3 strokes, marks,
  bracket, flower; `layer_id` filled only with real shared ids);
  B048 row 3 is an apply-ready JSON-layer spec (alpha-ramp marked
  `TBD-measure`); B048 row 4 is a fully exact edit, OLD
  `single pale-green dot (193,221,195)` -> NEW
  `single pale-green dot RGB (195,221,193) [= BGR (193,221,195)]`.
  Caveats the packet also misses: B047 row 2's stroke colour awaits
  the B4 ruling and its timing awaits B1 word times; B048 row 3's
  `entry_start` awaits B5 t0/boundary. Spec text is applyable now;
  neither closes its gap.
- Further packet errors in (B): B5 calls the film-clock work "one
  C pass", but sources specify two ranges — 295.0–301.5 (B047 rows
  4–6) and 303.5–308.0 (B048 row 5). B6 drops option C for the
  "sloopy" quote (both beats with cross-reference justification),
  which decisions B047 row 8 and B047-fixpacket row 8 both allow.
  B1/B2/B5 and the quote-source half of B6 are owner:noema
  measurements, not Ravi rulings; only B3, B4, and the sloopy half
  of B6 are rulings (decisions header: 3 unique rulings, 4 row
  instances — packet never states this split).

## (3) Exact deduplicated Ravi ruling questions

1. [ruling, B3 = B047+B048 rows 7+7, asked once] Who owns CPT B046–B050, and in what C### id block? Options: A owner:noema with Ravi-stated block / B Ravi/other writes, Noema cites / C defer, plan_ready:no.
2. [ruling, B4 = B047 row 3] Single muted-green strokes, or coloured History/Size/Speed axes? Options: A single RGB(78,120,112) all strokes / B coloured axes, no source RGBs.
3. [ruling, B6 sloopy half = B047 row 8] Where does duplicate 2026-12-07 "sloopy" quote belong? Options: A B047 only / B B050 only / C both with cross-reference justification.
4. [conditional ruling only, part of B5 = B048 row 6] Which t0 anchor: CLOCK.md 300.96 or flash-anchored 301.27? Options: A CLOCK.md 300.96 / B flash t0 264.20 — escalate to Ravi only if CLOCK.md t0 is disputed; otherwise owner:noema measurement.

Not rulings (owner:noema measurements, no Ravi question needed):
B1 voice locate/generate + listening audit; B2 CRT/room shared
path/size/hash; B5 C passes 295.0–301.5 and 303.5–308.0; B6
quote-source path+line verification. B0 needs no answer — its text
already exists in the fixpackets (§2).

## (4) Load-bearing claims (max 3)

1. Packet counts are wrong: (A) 3 listed but 0 exact/apply-verbatim
   and the real 3 apply-ready edits are misfiled as B0; (B) is
   7 grouped items spanning 16 source rows, not "12 rows", with
   A1/A3 double-counting B1/B5 rows (duplicates: 2).
2. A2/A3 old texts match no cited source row, and A1's conditional
   premise is contradicted by B047-fixpacket row 1's exact line;
   A1–A3 are overlay notes that still need B1/B5 measurements.
3. Only 3 unique Ravi rulings exist (CPT ownership, stroke colour,
   sloopy placement; t0 conditional) — everything else in B1–B6 is
   owner:noema measurement, so routing it to Ravi as questions
   misassigns the work. plan_ready: no; verified: 0; gaps_closed: 0.
