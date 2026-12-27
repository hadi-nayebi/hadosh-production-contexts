# REV-U4-C3-ROWS — verdict: right way (no must-fix)

Independent probe: from PROJ `python3 work/rev-u4-c3-rows/rev_probe.py` (log rev_probe.log,
REV BAD 0), heavy runs under render-slot/cpulock --job REV-U4-C3-ROWS -- nice -n 15.
Builder check/probe rerun live: check_rc=0 ROWS BAD 0, probe_rc=0 PROBES ALL OK cases 8
(check_rerun.log, probes_rerun.log).

## Critical list covered (own derivations, not builder predicates)
- Word frames from spec sound.json placements + take WAV onsets + locked u4.json offsets
  (residual 0): B045 size/history/speed f1363/1420/1469, B046 fourth f1599. v3 FOURTH
  full f1538 = 61f early, defect real.
- Sibling grammar from spec anim/hide: SIZE/HISTORY/SPEED grow 8f, full exactly on word,
  hide start word-7 (holds 16/12/18f). Filled FOURTH keys 1591(0)/1599(1)/1615(1)/1622(0)
  + bracket 1791/1799 kept = exact sibling shape (SIZE hold/shrink). Indicator | FOURTH is
  parented to the underline, so it rides the retimed scale; presence 1592-1621.
- Register: 12 members presence 1325-1902, all under Coordinate register (scale carrier,
  grow 1324-1343); B045 take f1324, "Move" f1326. No label before the beat.
- Census own recount from pres/mw arrays: 1060 drawn objects, 661171 object-frames in
  1299-1962, 85 first appearances at 19 frames, 975 continuity, 0 continuity re-entries
  in C3 (the bucket hole does not occur live), unjudged 0. Right-angle family own-array
  runs 1748-1815 inside B047 answer (perpendicular f1778).
- Cutter both options, own splice, ALL 30 cutter look channels incl ink: option A dim =
  f1298 context value exact 1299-1962, option B focus = f1299 focus value exact, both
  unchanged 1-1298, bad 0. Ink 6 channels constant across the join (dark word, label
  standard), correctly outside the 24.
- f1865: 10 channels constant before f1865, NaN tail, owners absent from ALL 19 spec
  JSON files (builder checked 4). Requirement entry routes values to GEN evaluated dump.
- Pause: B047 halves, silence 48f = 1.60s at -40/-45 dB (49f at -35 dB threshold),
  researched rhetorical-question value. No edit correct.
- Plants: last-frame-only cutter drift caught at f1962; FOURTH full f1600 rejected;
  census first-appearance frame set closed; spelling census 24 claimed / 6 ink outside.

## Cutter recommendation judgment: option A (dim), Hadi decides
Houseboat edge in C3 is exactly the focus RGB and all 11 other map boats sit at exactly
the cutter's context RGB (rev_probe.log). C3 narration B044-B047 discusses the houseboat;
cutter last named B043. Option B leaves two focus boats and an unexplained colour pop at
the C2/C3 join f1299. Option A keeps one focus boat, no pop. Both variants declared,
choice flagged for Hadi in U4-GEN-C3 CHUNK-NOTES; build A + flag if unchosen. Not silent.

## Archive (no must-fix)
1. Fill status "(check_c3.py asserts every was value)" overclaims: check derives cutter
   want from the live base, so a drifted base still passes; build_c3 asserts was key
   frames, not cutter values. No a/b/c today (live spec verified matching; fill entries
   themselves carry ctx/foc values the applier can compare). Disposition: job U4-GEN-C3
   (applier compares base 1298/1299 to entry values before splice).
2. Register reason "full on way f1342" vs scale key full f1343. Prose off by one frame;
   picture correct. Dropped.
3. Census bucket "B048 inside beat" for B048 | Interior f1950 carries no word anchor in
   evidence (outside this job's five items, no timing change claimed). Disposition: job
   U4-GEN-C3 chunk notes.
