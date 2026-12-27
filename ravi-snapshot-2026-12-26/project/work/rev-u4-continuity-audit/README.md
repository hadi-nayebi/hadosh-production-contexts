# REV-U4-CONTINUITY-AUDIT (Dec 26, 2026)

Verdict: **right way** — no must-fix. Evidence: census.py/census.log
beside this file; builder evidence work/u4-continuity-audit/
(README, audit.py, known-bad.log, run.log, rerun.log, join.csv).

## Critical list covered

- Known-bad and live re-runs from a scratch copy diff-empty
  (known-bad.log, run.log, join.csv byte-identical): boat jump
  JUMP-POSITION, sign VANISH, card JUMP-SCALE, shaft
  JUMP-POSITION+SCALE, grid APPEAR, NaN/string NONFINITE,
  lowercase sign near-miss named, extra Arrowhead.099 judged.
  Locked Unit 2->3 reference through the same path: source 945
  judged 863 named_unjudged 82, CONTINUOUS 863, jump_total 0,
  camera delta 0.0000, only sides 41/41 named.
- Census re-derived from join.csv: rows 1008 = judged common 912
  + named unjudged 96 (VANISH 41 + APPEAR 55, every one named);
  verdicts CONTINUOUS 825, JUMP-POSITION 39,
  JUMP-POSITION+SCALE 27, JUMP-SCALE 21; families workshop 665,
  other 87, arrow 83, card 79, rig 48, grid 32, sign 12,
  near-miss 2. Drawn exclusions re-derived from the dumps:
  pres-nonfinite 0 both sides; pres-tiny-basis 8 (Unit 3 end) /
  486 (Unit 4 start, absence by scale); CAMERA keys 2 / 1,
  active judged by role.
- Findings spot-derived: camera pos/mat delta 0.0000, workshop
  665/665 continuous, light 1/1; sign vanish 12 common 0; arrow
  common 51 continuous 0 jump 51 vanish 18 appear 14, worst
  Shaft | galleon pos 0.6778; card jump 21 ratio 0.8211..0.9454;
  grid vanish 2 appear 30; col_max 0.0000. Decisions (1)-(7)
  verified in U4-GEN-INPUTS task text; depends_on includes the
  audit.
- Unseen-spelling census (census.py): synonym-token names
  outside sign/arrow/card/grid/near-miss count_outside 1
  (Language | glow on bezel, workshop, CONTINUOUS — a set glow,
  not the sign). Plants the builder did not contain: Sign |
  panel / Arrow | speedboat / Card | speedboat near-miss named;
  Gridline | speed grid APPEAR; reflection and 90-degree
  rotation plants CONTINUOUS (rotation named limit); flat
  basis-row plant NONFINITE (fail closed).

## Archive (3 rows, lesson folded into worker_research same hour)

1. judge() does not judge object colour: compare() computes
   col_delta and the log prints col_max, but the verdict comes
   from matrices only, so a colour jump at the join would read
   CONTINUOUS. Live col_max 0.0000 over all 912 common keys, so
   the look-exact conclusion stands; GEN join check must judge
   colour beside pos/scale.
2. Census exclusions are not counted in the log: pres-tiny-basis
   8 / 486 and the second CAMERA key (Camera | Wide -> Tray#2,
   Unit 3 end) leave the census unnamed in run.log (README names
   the basis limit, not the counts). All invisible or duplicate
   at the join; no decision moves.
3. CONTINUOUS is not exact for cards: 39 of 825 CONTINUOUS rows
   are non-exact, all card family, 9 with ratio under 0.99
   (kayak 0.9692, galleon 0.9703) inside the 5% tolerance, so
   the README "thresholds only separate exact from jumped"
   overstates; consumer card decision (4) covers card scale
   generically and the jump counts are exact as verdicts.

Named limits accepted on builder evidence (one frame each side,
object colour only, renamed counterparts named not matched,
rotation-only CONTINUOUS, drawn basis threshold).
