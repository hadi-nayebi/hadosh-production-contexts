---
owner: noema
status: shared-awaiting-review
plan_ready: no
verified: 0
gaps_closed: 0
duplicates: 2
job: B047-B048-APPLY-V2
updated: "2026-12-11 23:30 EST"
---

Sources read as plain text only for this v2:
`stage-2320/B047-B048-apply.md`, `stage-2325/B047-B048-verify.md`.
No GitHub/Drive calls, no push, no self-review. Ravi reviews.
`duplicates: 2` is exact from verify: v1 A1 and A3 double-counted
source rows already in B1/B5.

Corrected counts (verify §1): source universe 16 rows (fixpackets
8 + 8). Decisions lists 12 rows covering 13 fixpacket row instances
(CPT rows 7+7 merged) plus 3 skipped apply-ready rows
(B047 row 2; B048 rows 3, 4): 13 + 3 = 16. Blocked = 13 row
instances in 6 groups (B1–B6 below). Apply-ready text edits named
in sources = 3 (B047 row 2; B048 rows 3, 4), of which exactly 1
(B048 row 4) is given verbatim old->new in the sources read here;
the other 2 are spec-applyable per verify but their exact old->new
text is not reproduced in the sources read here, so they are
flagged MISSING-OLD-TEXT in §1b, not invented. v1 A1–A3 = 3 overlay
notes on already-counted rows, 0/3 exact/apply-verbatim; removed
from apply-ready and repaired in §1c. plan_ready: no; verified: 0;
gaps_closed: 0.

## (1) Corrected edits

### 1a. Unconditional, exact old -> new verbatim (1 edit)

U1. B048 row 4 (fully exact per verify §2):
- Old: `single pale-green dot (193,221,195)`
- New: `single pale-green dot RGB (195,221,193) [= BGR (193,221,195)]`
No ruling/measurement caveat is stated for this edit in verify.
Target file/line is not named in the sources read here:
MISSING-TARGET-LOCATION — reviewer≠owner confirms target before
applying; the old->new text itself is verbatim as above.

### 1b. Real apply-ready spec edits misfiled as v1 B0 — conditional, separated (2 edits)

These are moved out of blocked (v1 B0 deleted; no Ravi answer
needed for their text) but are NOT unconditional verbatim edits
in this packet, for the reasons stated. Spec text is applyable
now per verify; neither closes its gap.

C1. B047 row 2 — apply-ready layer-spec edit (3 strokes, marks,
bracket, flower; `layer_id` filled only with real shared ids).
- Old: MISSING-OLD-TEXT (exact old->new not reproduced in the
  sources read here; verify states the fixpacket contains it —
  copy verbatim from there, do not paraphrase).
- Conditional parts: stroke colour awaits ruling R2 (B4);
  timing awaits measurement M1 (B1) word times.

C2. B048 row 3 — apply-ready JSON-layer spec (alpha-ramp marked
`TBD-measure`).
- Old: MISSING-OLD-TEXT (exact old->new not reproduced in the
  sources read here; verify states the fixpacket contains it —
  copy verbatim from there, do not paraphrase).
- Conditional part: `entry_start` awaits measurement M3 (B5)
  t0/boundary.

### 1c. v1 A1–A3 repaired: overlay notes only, not apply-ready (0/3 verbatim)

N1. (was A1, overlaps B1/M1 — duplicate 1 of 2.) Old fragment
"measure `go?`/`perpendicular`" matches decisions B047 row 1, but
no target file/line was named, so it cannot be applied verbatim.
Repaired premise: the script difference from primary is definite,
not conditional — B047-fixpacket row 1 gives the exact line
"Where could its arrow go? … perpendicular to all three.", while
primary has no `go`/`go?` word and `perpendicular` is primary
beat `49` (39.657–40.377s), not `47`. Primary/clone timings must
not be reused for the film clip. Executing still needs M1
(locate/generate and measure the Ravi clip).

N2. (was A2.) Old: MISSING-OLD-TEXT — v1's "any entry beat
duration read off primary by id / review-clock" appears in
neither cited source; it was an invented paraphrase with no
target location, so there is nothing exact to replace. Note-only
values (matching measure per verify): entry start -0.36667s,
word span -0.017–3.053s, SRT cue 1 00:00:00,000 --> 00:00:03,193,
absent from review-clock (ids start at `45`), so no primary beat
duration is computable. Must not be confused with the film
narration clock 300.96–303.98 (B048-fixpacket row 1).

N3. (was A3, overlaps B5/M3 — duplicate 2 of 2.) Old:
MISSING-OLD-TEXT — v1's "boundary/t0 candidates presented as
decidable from primary timings" appears in no cited source;
decisions already routes these to a C pass / t0 choice, never to
primary. Note-only provenance: 300.10/300.9/301.0 and t0 300.96
vs 301.27 are film-clock values; primary is section-clock only
with no offset in any primary file, so primary cannot decide
them. Applying this note decides nothing; still needs M3.
Do not average, do not invent a clock.

## (2) Deduplicated blocked rulings / measurements / hand-offs

Corrected split (verify §§2–3): 3 unique Ravi rulings covering
4 row instances, plus 1 conditional ruling; everything else is
owner:noema measurement, not a Ravi question. Blocked total:
13 row instances in 6 groups (B1–B6). v1 B0 is deleted.

### Ravi rulings (3 unique, 4 row instances; asked once each)

R1. [B3 = B047+B048 rows 7+7] Who owns CPT B046–B050, and in
what C### id block? Options: A owner:noema with Ravi-stated
block / B Ravi/other writes, Noema cites / C defer,
plan_ready:no. (v1 recommendation A retained as recommendation
only.) Deciding input: Ravi states the block so ids are not
invented/colliding.

R2. [B4 = B047 row 3] Single muted-green strokes, or coloured
History/Size/Speed axes? Options: A single RGB(78,120,112) all
strokes / B coloured axes, no source RGBs. (v1 recommendation A,
only exact source values.) Also gates C1 stroke colour.

R3. [B6 sloopy half = B047 row 8] Where does the duplicate
2026-12-07 "sloopy" quote belong? Options: A B047 only /
B B050 only / C both with cross-reference justification.
(Option C restored; v1 B6 had dropped it.)

R4. [Conditional ruling only, part of B5 = B048 row 6] Which t0
anchor: CLOCK.md 300.96 or flash-anchored 301.27? Options:
A CLOCK.md 300.96 / B flash t0 264.20. Escalate to Ravi only if
CLOCK.md t0 is disputed; otherwise owner:noema measurement (M3).

### Owner:noema measurements (no Ravi question needed)

M1. [B1 = B047 row 1 + B048 row 1] Voice: locate or generate the
B047 Ravi clip and measure its duration/word times; prove
`voice/entry.wav` is Ravi by listening audit or name/generate
its replacement. Reviewer≠owner listening audit of every clip;
uncertain identity = hard FAIL (Ravi-only, zero non-Ravi);
clone and primary timings never reused for a different script
(see N1). Also gates C1 timing.

M2. [B2 = B048 row 2] Assets: are CRT and room assets present on
shared, with path/size/hash? Record shared path+size/hash per
asset, or mark `MISSING on shared`. No local-only substitutes.

M3. [B5 = B047 rows 4/5/6 + B048 rows 5/6] Film-clock frames:
TWO C-pass ranges, not one — 295.0–301.5 (B047 rows 4–6) and
303.5–308.0 (B048 row 5). Decide from measurement: single frame
ending B047/starting B048 (300.10/300.9/301.0), picture frame
ending B048/starting B049 (lock C-pass picture boundary in
303.5–308.0; retain 303.98 as narration clock only), t0 per R4,
exact first stroke frame (code 298.58 vs W-seen 299.0), 0.5s
event rows 295.0–301.5 (14 measured rows vs keep 5 one-second
rows), frame-step 298.0–299.5. Mirror locked boundary in
B048.md; recompute all B048 PICTURE times on one t0 with uniform
delta. Primary cannot decide any of these (N3). Also gates C2
`entry_start`.

M4. [B6 quote-source half = B048 row 8 + B047 row 8] Quote
provenance: verify exact shared path+line per HADI quote, or
delete the quote; no quote stays on an unverified cite. (The
"sloopy" placement itself is ruling R3, not part of M4.)

Hand-off: U1/C1/C2 apply only with reviewer≠owner verification;
C1/C2 exact text copied verbatim from the fixpackets (flagged
MISSING-OLD-TEXT here), conditional fields left pending their
ruling/measurement above. Blocker: R1–R3 (+ conditional R4) and
M1–M4 outstanding; plan_ready: no.

## (3) Load-bearing claims (max 3)

1. v1 counts were wrong: (A) 3 listed but 0/3 exact/
   apply-verbatim and the real 3 apply-ready edits were misfiled
   as blocked B0; (B) was 7 grouped items spanning 16 source
   rows, not "12 rows", with A1/A3 double-counting B1/B5
   (duplicates: 2). Corrected: blocked 13 row instances in
   6 groups; apply-ready named 3, verbatim here 1 (U1),
   conditional/MISSING-OLD-TEXT 2 (C1, C2).
2. A2/A3 old texts matched no cited source row and A1's
   conditional premise is contradicted by B047-fixpacket row 1's
   exact line; A1–A3 are overlay notes (N1–N3) that still need
   M1/M3 measurements, and primary timings/clock cannot be
   reused or mapped to film time.
3. Only 3 unique Ravi rulings exist (R1 CPT ownership, R2 stroke
   colour, R3 sloopy placement; R4 t0 conditional) — M1–M4 are
   owner:noema measurements, so routing them to Ravi as
   questions misassigns the work. plan_ready: no; verified: 0;
   gaps_closed: 0.

## (4) What verify proved wrong, and v2 fixes

- Counts: v1 "A 3; B 12 rows" misdescribed its own contents
  (A 0/3 verbatim; B 7 grouped items spanning 16 rows; A+B
  double-counted). V2: corrected counts in header/§2,
  duplicates: 2 in frontmatter.
- A1: no target, conditional premise contradicted by the exact
  fixpacket line, still needs B1. V2: demoted to note N1 with
  definite premise; execution routed to M1.
- A2/A3: old texts invented paraphrases in no source. V2:
  demoted to notes N2/N3, old flagged MISSING-OLD-TEXT, values
  kept note-only, A2 distinguished from film clock 300.96–303.98.
- B0: falsely claimed exact old->new text did not exist. V2:
  B0 deleted; B048 row 4 moved to unconditional U1 verbatim;
  B047 row 2 / B048 row 3 moved to conditional C1/C2 with
  verify's caveats (colour/timing, `TBD-measure`/`entry_start`,
  `layer_id` real shared ids only) and MISSING-OLD-TEXT for the
  exact text not reproduced in the sources read here.
- B5: "one C pass" was wrong. V2: two ranges in M3
  (295.0–301.5 and 303.5–308.0).
- B6: dropped sloopy option C. V2: option C restored in R3.
- Ruling/measurement split never stated; B1/B2/B5 and quote-
  source half of B6 misrouted as Ravi questions. V2: R1–R3
  (+ conditional R4 t0) separated from owner:noema M1–M4;
  3 unique rulings, 4 row instances stated.
