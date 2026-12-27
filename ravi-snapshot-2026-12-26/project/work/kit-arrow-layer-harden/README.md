# KIT-ARROW-LAYER-HARDEN — code-done evidence

Task (jobs.json): harden `kit/arrow_layer.py` verify/audit corners from REV-KIT-BUILD-ARROWS-GRID-2:
verify_grid refuses NaN hub/grid matrix entries by name; spec-list audit refuses or cross-checks
leaders.defaults.keys value, defaults.seat.surface, extra keys in boats_map boat rows and
history_axis_placement entries, and DOC_KEYS values that are lists of items. Known-bads for each.
Report-tier, pipeline freeze: no pins/manifests/delivery touched, no Blender, heavy steps under cpulock.

## Known-bad first (before.log, rc 1, 18 FAILs)
Probe on copies of the live Unit 3 spec (overlap_episodes dropped on the copy only: its live value is an
unfilled TODO string, already refused by name, other owner):
- verify_grid: hub NaN scale/origin, grid NaN scale, hub last-row NaN all returned `[]` (NaN compares
  false against every tolerance); inf/bool named only as rotation/scale, never finite; string entry crashed.
- leaders.defaults.keys as list / other prose / dict: silently dropped.
- defaults.seat.surface 'floor' / ['tray'] / 3: silently dropped.
- boats_map row extra key 'colour', placement entry extra key 'z': silently dropped.
- DOC_KEYS list of items (arrows patterns/known_bad, leaders rules): silently dropped.
Honest live shapes accepted before and after: seat.surface 'tray', leaders keys
'none (assert refuses scale/rotation/length keys)', boat rows {boat, angle_deg, length},
placement {start, end}, patterns list of strings.

## Change (kit/arrow_layer.py + kit/test_arrow_layer.py only; pre/ copies beside this file)
- verify_grid: hub/grid matrices must be 4x4 with finite numeric entries (bool/string/NaN/inf/huge-int
  named by position, e.g. `hub matrix entries not finite numbers: ['[0][0]=nan']`); malformed shape named,
  no crash; plan hub point and planned grid size finite-checked too.
- leaders.defaults.keys: only `none` (optionally `none <reason>` / `none (<reason>)`) — the kit rig keys
  nothing; anything else refuses by name.
- defaults.seat.surface: only `tray` — the kit seats heads on the tray floor (surface_z) and builds no
  other surface; another name refuses by name. Absent stays allowed.
- boats_map boat rows: keys audited to {boat, angle_deg, length}; history_axis_placement entries to
  {start, end}; extra keys refuse by name via the existing _keys_problems.
- DOC_KEYS values (_status/layer/patterns/kit/rules/known_bad in arrows.json and leaders.json) must be
  prose: string, list of strings, or dict of prose (recursive). A list of items refuses by name.
- Same-class container shapes: arrows/boats_map/defaults/seat/leaders-defaults non-object and
  boats_map.boats non-list refuse by name instead of crashing or defaulting.

## Proof (re-run right before code-done, under cpulock)
- from PROJ `python3 work/kit-arrow-layer-harden/probe.py` rc 0, 22 PASS, FAILS [] (probe.log).
- from PROJ `python3 work/kit-arrow-layer-harden/hostile.py` rc 0, 15 PASS, FAILS [] (hostile.log):
  container shapes, keys 'none-ish', nested doc list-of-items, doc number, None/short/NaN-plan/huge-int
  matrices refused by name; keys None value, surface absent, doc dict-of-prose accepted.
- from PROJ `python3 kit/test_arrow_layer.py` rc 0, ARROW LAYER TESTS PASS 166/166 (test.log;
  17 new hardening checks at the end).
- Chunk copies still plan (chunks.log): all 7 unit3-build/spec-chunk-* plan_layer OK
  (arrows 2/2/2/7/14/14/14, leaders 0/0/0/0/3/3/3).

## Named limits
- seat.surface vocabulary is {tray} only because that is the one surface the kit seats on today; a future
  unit seating on another surface needs the kit route first, then this vocabulary widens with it.
- leaders.defaults.keys prose after `none` is not parsed; `none <anything>` is accepted as the reason.
- boats_map top-level keys (pattern/rule prose) are not audited here — outside this job's enumerated
  corners; boat rows are.
- Consumer scanner (unit3-build/spec/consumers.py) not re-run: known sibling drift (477, other owner)
  would swamp this diff; new reads are plain .get under already-staged roots.
