# U4-DRAWN-INVENTORY-AUDIT (Dec 26, 2026)

Read-only Unit 4 drawn-inventory audit: every object in the
Unit 4 dump judged for drawn frames, never-drawn, brief and
duplicate family. Evidence: `inventory.csv` (1516 rows),
`audit.py`, `known-bad.log`, `run.log`, `rerun.log` (re-run
diff-empty).

## Method

Census universe is every dump key, never keyword-bound.
Drawn is presence with max world basis norm over the story-order
floor stated in `audit.py` (absence by scale below it);
EMPTY rows are rigs, CAMERA and LIGHT their own classes,
MESH/FONT/CURVE renderables. A duplicate family strips the
numeric copy suffixes from the name. Judge refuses wrong-type
and out-of-range counts by name, then NONFINITE, NEVER-DRAWN,
BRIEF (drawn under 5), else PASS-CARRY.

## Known-bad first (PASS)

Plants through classify()+judge() together: never-drawn boat
and lowercase boat NEVER-DRAWN, two-frame flash BRIEF, drawn
boat and extra member PASS-CARRY, never rig NEVER-DRAWN,
nonfinite/string/bool counts NONFINITE, over-range/negative/
drawn-over-pres FAIL-COUNT, unknown type near-miss classed and
still judged, mixed duplicate family counted. Reference:
locked Unit 3 GEN union over its chunk dumps, keys 1651,
verdicts PASS-CARRY 1568, NEVER-DRAWN 74, BRIEF 9 (drawn
summed over chunks, so a summed brief is brief in truth;
declared never-drawn named by the same verdict).

## Findings

- Census keys 1516 judged 1516, named unjudged 0. Types
  MESH 1022, EMPTY 201, FONT 193, CURVE 98, CAMERA 1,
  LIGHT 1. Verdicts PASS-CARRY 1354, NEVER-DRAWN 156,
  NONFINITE 6, BRIEF 0.
- Carry list: renderable 1166, rig 186, camera 1, light 1.
  Drawn-zero rows total 160: NEVER-DRAWN 156 plus the
  nonfinite Echo rows below.
- Never-drawn: pres_never 45 (the Clear plate family, named
  row by row in `run.log`) and tiny_absent 111 (present only
  at absence scale: early-beat title/leaf/lamp/models/ray
  families, each named in `run.log`). Never families 110.
  The LANGUAGE MODELS sign family is never-drawn here, as the
  sign audit already decided; clean inventory does not
  licence carrying it.
- Brief: 0. Minimum drawn is 8 frames (the opening
  coordinate ink rows, first 1 last 8), so no flash object
  hides under the brief threshold.
- Nonfinite 6 duplicate rows, each nonfinite 98 frames:
  the two FONT duplicates drawn 1864 and four Echo CURVE
  duplicates drawn 0. Never carried, as already decided.
- Duplicate families: families 697, duplicate_families 208
  holding duplicate_members 1027, max_family 81 (Garden
  canopy, all drawn), mixed_families 0: every duplicate
  family is all-drawn or all-never, none half-carried.
- Episodes: 1 episode 1298 rows, 2 episodes 58 rows,
  0 episodes 160 rows. Two-episode rows are named in
  `inventory.csv` (register headings and returning cards
  among them); re-entry is real, not flicker, at these spans.

## Decisions for U4-GEN-INPUTS

(1) GEN carry list is PASS-CARRY only: renderable 1166 plus
declared rig/camera/light; NEVER-DRAWN 156 and NONFINITE 6
never carried, by family name, never by silent omission.
(2) GEN inventory check re-proves BRIEF 0 or declares each
brief object with its reason; minimum drawn stays named.
(3) Duplicate families generate from kit lists with declared
member counts; no numeric-suffix member is carried by
default, and a mixed family in GEN is declared per member.
(4) Two-episode objects declare their re-entry beat; GEN
check re-proves episode counts per carried object.
(5) Rigs carry only where a carried object needs them
(parent structure is that audit's read); a never-drawn rig
is dropped with its family.

## Named limits

Drawn is presence at visible scale in the dump, not pixels
on screen: framing and occlusion are their audits' reads.
The basis floor is the story-order floor; an object present
only below it reads never-drawn here and is named
tiny_absent, not hidden. Reference brief counts sum chunk
drawn frames (overlap double-counts), stated in Method.
