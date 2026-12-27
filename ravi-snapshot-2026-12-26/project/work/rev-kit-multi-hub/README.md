# REV-KIT-MULTI-HUB: verdict right way (code); Blender proof still owed

Reviewed `kit/arrow_layer.py` against `work/kit-multi-hub/arrow_layer.py.before` and the spec shape in
`work/kit-multi-hub/README.md`. No must-fix. One archive item below. The real-Blender proof has NOT run and is
not passed here (see "Still owed").

## Top check: Units 1–4 identical
Reran myself after KIT-SETS-OPTIONAL-2's dryrun_build.py edit landed (file stable since 14:54 EST; that job
registered code-done 15:14 EST; sha256 b8feebb7… unchanged before, during and after my run):
- PROJ `render-slot/cpulock --job REV-KIT-MULTI-HUB -- nice -n 15 python3 work/kit-multi-hub/equiv.py work/rev-kit-multi-hub/frozen-rev`
- PROJ `python3 work/kit-multi-hub/compare.py work/kit-multi-hub/baseline/frozen-before work/rev-kit-multi-hub/frozen-rev`
- Result: all five frozen specs (u1-full, u2-full, u3-full, u3-c1, u4-full) same, IDENTICAL
  (`compare.log`, `equiv.log`). Default single-hub `Hub | tray` path unchanged, including plan dict shape
  (no `hub` key added to single-mode arrow plans).

## Covered
- Builder probes rerun: `probe_multi.py` 69/69 (`probe_multi.log`); `kit/test_arrow_layer.py` 172/172;
  `kit/selftest_grid_asset.py` SELFTEST PURE PASS; `kit/dryrun_build.py --selftest` PASS (0 failures).
- Own known-bads on the live `plan_layer` path, 16/16 (`probe_rev.py`, `probe_rev.log`): Z window opening
  exactly at `z_story_frame` plans, 1 frame before refused by name; same-hub windows touching at one frame
  refused, cross-hub touching plans (slide); env `"Computer"` and hub name `"Hub|tray"` refused (unseen
  spellings); unhashable grid/arrow hub refused by name, not a crash; NaN/bool hub point and bool
  `z_story_frame` refused; hub fill point off by 1e-3 refused; declared hub with no grid/arrow refused;
  arrow naming `Hub | distant` tails on the distant point; grid-only unit (no arrows.json) plans its grids;
  leaders.json without arrows.json refused.
- Code read: named hubs + per-window grids in plan/build/verify read one plan shape (`hubs`/`grids`);
  `verify_grids` judges each window on its own hub, unplanned/missing grids, linked node group, arrow tails;
  hub fill must carry the same names/points (1e-6); duplicate JSON keys refused; `grid` + multi keys refused;
  grid `origin` key refused (one copy, on the hub); unused hub refused. Consumers checked: build_unit
  L2c/L6c/verify_layer call the layer unconditionally and branch on `plan['hubs']`; no other kit consumer
  reads `plan['hub']`/`plan['grid']` outside arrow_layer; classify_u4_props' `Hub | tray` is Unit 4
  single-mode only.
- Census (`census.log`): live spec hub names are only `Hub | local`/`Hub | distant` (unit5-build/spec/sets.json,
  the one multi spec); no live env spellings outside the claimed set yet.

## Archive (1, dropped)
- Hub name with trailing space (`"Hub | local "`) is accepted by `plan_hubs`. Dropped: every consumer matches
  the name exactly (hub fill, grid hub, arrow hub), so it cannot silently split into two origins; live census
  holds no such name. Row appended to review-archive.jsonl.

## Still owed (named limit, not passed)
- **Blender proof NOT run**: `work/kit-multi-hub/blender_proof.py` (two named hubs, computer-env grids, Z on
  the distant window, judged by verify_grids on evaluated matrices) queues after the Unit 4 v5 dump and the
  Unit 6 dump. The dry-run fake cannot run the computer-env Z ruler path, so that path is unproven in Blender
  until the proof runs. Owner: Ravi's Blender-slot admission, before the Unit 5 build relies on a Z-on
  computer grid.
- Builder-named limits stand: arrows moving between hubs and 3D (d4) arrow directions are the Unit 5 arrow
  builder's job; collection name `U3 | arrows` cosmetic.
