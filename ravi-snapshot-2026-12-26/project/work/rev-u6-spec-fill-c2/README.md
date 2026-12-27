# REV-U6-SPEC-FILL-C2 — right way

Reviewed U6-SPEC-FILL-C2 staged full spec GEN 1-2323
(`unit6-build/spec-pending/spec-full-2323` + `spec-full-2323-pending`),
builder README `work/u6-spec-fill-c2/README.md`. Verdict: **right way**.
No must-fix. Archive items below; merge corrections for the coordinator.

## Critical list covered (evidence: probe.log, dryrun logs beside this file)

- Census exact, independently against the dump (not builder arithmetic):
  243 library + 112 kit_arrow + 60 axis_dash + 48 arc + 28 light_sweep +
  9 leader_removed + camera = 501, partition disjoint, declared-minus-dump
  empty, dump-minus-declared = camera only. Kept 243, later 0.
  First drawn <=GEN 1319: 136; >1319: 105; never drawn in GEN: 2
  (Drum 1 engraved 02 width / 03 length, hide runs empty, declared).
  So the 107-object declaration delta over the 136-object props blend is
  105 first-drawn-later + 2 never-drawn; re-extract owner U6-PROPS-LIB-2
  (scheduled).
- MF3 story order: house arrows (12 + house mean) drawn_runs start GEN 1892,
  home pins + house mean point first drawn GEN 1892, home drawings 2143+,
  ties 2219. Only house/home library object drawn before 1892 is the "House"
  word label growing from a ~3% dot GEN 1884 to full size at "house."
  GEN 1892 (MF5 landing on the word) — accepted, not the fan early.
- Camera rig preserved verbatim vs live `unit6-build/spec/camera.json`
  (rig dict equal), rig max key frame 1319; C3/C4 extension owner
  U6-CAM-RIG-C34 (scheduled), dolly ends 1319 declared in TODO-FILL.
- C1+C2 continuity: all 665 live anim channels identical at keys <=1319
  except the live scope-end 1319 key; layout common objects identical.
  Merge does not revert U6-SPEC-FONT-ROT.
- Pending declarations: fleet 13 + later 15 tip tracks, axis 60
  (U6-AXIS-DASH code-done), arcs 48 + mean edge fade (U6-ARROWS running),
  light sweep 28 with drawn runs (U6-LIGHT-SWEEP scheduled).
- TODO-FILL 35 rows; owners live at builder time. KIT-TEXT-FACING finished
  16:52 EST during this review, so `check_fill.py` rerun now fails on that
  one row alone ("TODO owner not live ... done") — the route landed, see
  merge corrections. Other owners: U6-ARROWS running, U6-AXIS-DASH
  code-done, U6-CAM-RIG-C34 / U6-LIGHT-SWEEP / U6-PROPS-LIB-2 scheduled.
- Dryruns rerun under cpulock (dump symlink added and removed, scoped chunk
  dirs removed): from PROJ `render-slot/cpulock --job REV-U6-SPEC-FILL-C2 -- nice -n 15 python3 kit/dryrun_build.py unit6-build/spec-pending/spec-full-2323 --range 1320-1835`
  and same with `--range 1836-2323`. Both: every layer ok except
  L4_anim/L4b_hide "no single editable object 'Average glint'",
  census assets objects=136 — the known props 136 vs declared 243 failure,
  owner U6-PROPS-LIB-2. No other in-range failure.
- Facing: staged declaration (9 labels) passes the landed kit
  `asset_place.facing_plan` against staged layout/anim; Follow/Use/Voyage/
  Boatness rotation is keyed in anim (rot change 3.1-16.6 deg full scope).

## Merge corrections (coordinator; builder README merge step, updated)

1. Copy staged spec jsons + TODO-FILL.tsv over `unit6-build/spec/`,
   excluding proof.json and spec-hub-fill.json (hub fill to
   `unit6-build/spec-hub-fill.json`) — builder step 1's "*.json" plus its
   parenthetical contradict; the exclusion wins.
2. Facing: KIT-TEXT-FACING landed and the builder reads
   `spec/*-facing.json`, so also copy staged `u6-facing.json` to
   `unit6-build/spec/u6-facing.json` (not only spec-pending), and drop the
   TODO-FILL kit_route row (owner done). Staged dryrun L6e_facing ok was
   vacuous: no facing file in the staged spec dir.
3. Copy staged arrows pending over `unit6-build/spec-pending/` as stated;
   rerun dryruns 1320-1835 / 1836-2323 on live spec; expected remaining
   failure L4/L4b props until U6-PROPS-LIB-2 lands.

## Archive

- Merge step stale within the hour (facing location + TODO owner done +
  *.json exclusion contradiction): no a/b/c against the builder — route
  landed after code-done; corrected merge above is the consumer record.
  Lesson added to section_zero_unit_upgrade dry-run rule.
- "107 first drawn after GEN 1319" prose and check_fill PASS line hardcodes
  later_objects=107 / props_library_now=136: 105 first-drawn + 2
  never-drawn; counts nothing downstream reads (declaration 243 is exact).
