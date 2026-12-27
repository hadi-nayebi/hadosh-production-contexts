# REV-KIT-ARROW-LAYER-HARDEN — verdict: right way (no must-fix)

Reviewed KIT-ARROW-LAYER-HARDEN (code-done) against its task, claim_proof and
work/kit-arrow-layer-harden/README.md. Diff vs pre/ confined to kit/arrow_layer.py +
kit/test_arrow_layer.py; pins/manifests/delivery untouched, no Blender, heavy steps under cpulock.

## Critical list covered
- Derived re-runs under cpulock identical to builder logs (probe-rerun.log, hostile-rerun.log,
  test-rerun.log diff clean modulo cpulock line): probe 22 PASS, hostile 15 PASS,
  kit/test_arrow_layer.py PASS 166/166. Chunk copies plan_layer arrows 2/2/2/7/14/14/14
  (chunks-rerun.log), matching builder chunks.log.
- verify_grid finite/shape: NaN/inf/bool/string/huge-int/Decimal-NaN entries, string row, 5-row
  matrix, None hub, NaN/bool/string plan size, bool plan-hub entry all named problems, no crash;
  honest hub+grid clean; reflected hub/grid still refused by existing rotation check.
- Vocabularies judged right: defaults.seat.surface {tray} — kit seats via numeric surface_z only
  (kit/arrow_seat.py), no other surface route exists; live copies all 'tray' (8/8). Absent/None
  surface = no claim, accepted. leaders.defaults.keys 'none'/'none <reason>'/'none (<reason>)' —
  rig keys nothing; live copies all 'none (assert refuses scale/rotation/length keys)' (8/8);
  'NONE', ' none', 'none-ish', list, other prose refused by name.
- Extra keys: boats_map rows {boat, angle_deg, length}, history_axis_placement {start, end},
  including doc-named keys (patterns/rules) refused by name.
- DOC_KEYS prose-only in arrows.json/leaders.json: list-of-items, nested dict-of-items, number,
  [[]] refused by name; string / list of strings / dict of prose / empty list accepted.
- Own plants 14 PASS + 15 NOTE (plants.py/plants.log), FAILS [].

## Archive (4 rows appended, archive_report.py --check rc 0)
- Falsy wrong-shape containers (defaults/seat/leaders-defaults []/0/'') silently default via
  `or {}` — builder hostile covered truthy lists only. No a/b/c: carries no values, plan identical
  to absent defaults; live shapes are objects. Owner KIT-ARROW-LAYER-FALSY-CONTAINERS
  (scheduled, system, est 10, depends LOCK-U3).
- boats_map top-level extra key / DOC list-of-items silently dropped (named limit, outside
  enumerated corners). Same owner.
- keys 'none <contradictory prose>' accepted (named limit) — dropped: parsing the reason is a
  spelling list; leading-token vocabulary is the structural gate.
- verify_grid plan missing hub/grid KeyError — dropped: sole live caller arrow_layer.py:1200
  passes internally built ap['plan']; unreachable from spec data.

## Named limits stand
seat.surface {tray} until a kit route seats elsewhere; keys reason prose unparsed; boats_map
top-level audit owned above; consumer scanner not re-run (sibling drift, other owner).
