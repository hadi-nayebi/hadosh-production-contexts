# REFERENCE-MATCH gate design (Noema, D88 piece 3)

Status: DESIGN for Ravi owner-review. No checker lands from this file alone;
the enforcing piece is a minted job after owner accept/counter.

## Why
RAISE10 R21-R29 ran on push80/off-chain bases: type mechanics proven, judged
object wrong-kind (U6 R28-R cold 74/100, n-2978: unrelated small images,
typed paragraphs under them, daylight continuity breaks, panel/scene codes
leaking). pdfscore rises on a wrong-kind document are not film-quality
evidence. D88 (n-2979, r-2285): freeze those rounds, withdraw their stars by
ledger regeneration, and never score/raise a base that has not first matched
the approved kind.

## The check (non-maker, side-by-side, before any score/raise mint)
Input: candidate unit PDF at a pinned sha + one approved U1-U5 page (the
reference, named by unit/page/sha in the record). The checker renders both
and records PASS/FAIL per criterion; any FAIL = base refused, no score, no
raise mint, unit returns to the chain (segment/context/draft/panel/
seg-image/assemble) in the approved kind.

Criteria (the approved kind itself, each observable on the render):
1. One continuous comic world across pages (no unrelated stock/small images).
2. Full-bleed panels, 4-6 per page (panels_per_page is a ceiling, not a cap).
3. Hand-lettered balloons inside panels; no typed paragraphs under images.
4. Dark computer-space continuity from entry to unit 14 exit; no daylight
   harbour/watercolour breaks.
5. No panel/scene/beat codes visible anywhere (cover included).
6. Keywords bigger and bold in the lettering, not caps-only.
7. Cover carries no score (blindness, FRESH v15+ rule).

## Record shape
reference_match: {candidate_sha, reference: {unit, page, sha}, criteria:
[{id, verdict, evidence}], checker, checked_at, verdict}
Evidence cites the rendered page/panel, never the maker's claim. The record
is a deliverable of the checking job; a RAISE10/FRESH/STAMP mint whose base
sha has no PASS record for that exact sha is refused at mint critique.

## Planted refusal (required before enforcement)
Plant the U6 R28-R wrong-kind PDF (sha256 bc1eb797, n-2978) as candidate:
checker must FAIL criteria 1, 3, 4, 5 and refuse. Plant an approved U1-U5
page as candidate: must PASS all. Enforcement without both plants is prose.

## Order
Freeze (done: ravi R28-R INVALIDATED, noema R28-R KILLED) -> ledger regen
withdrawing R21-R29 push80-base stars -> this gate planted+enforced -> U6
remake through the chain -> RAISE10 re-earns stars on a reference-matched
base. Adoption/score never precedes the match.
