# U3-NO-ZAXIS-LEADER evidence (Dec 26 2026, Hadi 01:02 + 01:05 EST)

## Edits
1. Z spindle out of Unit 3: `kit/arrow_layer.py` plan_grid now requires per-grid
   `sets.grid.instance.z_axis` (bool) + `z_axis_reason`; grid_occurrence passes it (was hard-coded
   z_axis=True). Unit 3 spec sets z_axis false (third direction first introduced Unit 4:
   "We need a third number, pointing straight up from the tray.", U4-01/U4-06).
2. Leader | galleon removed entirely: leaders.json more_items empty + rules note; hide-render
   entry removed. Kept leaders (word-label stage, 0 boat shapes, 9-13 word labels, v6 dump):
   Leader thread | carrack 2541-4084, Leader thread | houseboat 2561-4084, B035 | Copper line
   2570-4084. Galleon leader v6 203-2469 had 1-5 boat shapes, 0 word labels throughout.
3. compare_gen_u3.py: declared story removals judged (removed_v6 / must_not_draw_gen in
   intended-differences: z-axis-not-introduced, leader-only-when-needed); drawn on any GEN frame
   FAILs. NOTE: script is e60ccf72, not e14bff32: my removed route (498eac7a) + U3-C3-MAP-ARROWS-PREP
   boat-arrow edit 01:29. Both pins re-done on e60ccf72.
4. Skill lines: section_zero_standards "Story order" section; section_zero_unit_upgrade
   arrow/grid/leader bullet.

## Proof
- kit/test_arrow_layer.py 149/149 PASS (incl. z_axis missing/non-bool/no-reason refused;
  false/true reach Occurrence). Pre-existing fake missing .library fixed.
- dryrun c01 1-842 PASS, c02 843-1300 PASS, --selftest PASS, Unit 2 dryrun PASS.
  test_arrow_logic FAIL 1/807: K6 arrows.json B023 shaft_d (file untouched by this job).
- Known-bads: old c01/c02 GEN dumps FAIL compare (spindle + leader drawn-but-removed).
- Rebuilt Picture-03-GEN-c01.blend 08698d12, c02 6d5caa57 (blender.lock session 01:19-01:31).
  New dumps: GridZ | spindle and Leader | galleon absent (old: spindle drawn c01 1-842,
  c02 813-1330; leader c01 203-842, c02 813-1330).
- Compare PASS 0 fails c01 1-842 and c02 813-1330 (covers re-snapped c02 843-1302);
  C1 pin --write draft/u3/compare.json 01:37:41 script e60ccf72; C2 traced pin
  work/u3-gen-c2/compare-pin-c02.json refreshed (note 843-1302).
- Drafts step3 40% samples1: c01 281 frames, c02 154 rendered frames end 1302 (460 output).
  Film checks PASS beside both: draft-frames, every-frame-compare(-c02), unit-gate
  (c02 gate range 843-1302).
- Full-res still draft/u3/c01/still_0211.png viewed: no spindle at hub, no line from
  galleon card to galleon.

## f_0370 / draft-frames (parent check 01:41)
No hole: draft/u3/c01/f_0370.png is 315,500 B, mtime 01:35:02 EST (after blend 01:23:05);
the 0-byte placeholder is in _superseded/20261226-045733-46002/. Prep moved all 281 old
frames (blend SHA changed) before redraw. Audit: all 281 c01 + 154 c02 PNGs non-zero and
postdate their rebuilt blends. Probe: frame_problems refuses 0-byte ('tiny 0 B'); a valid
PNG with old mtime is NOT refused by frame_problems alone (provenance is prep quarantine +
manifest blend/input SHA) — a manually planted old valid PNG after prep would pass
draft-frames. Reported as check limitation/escape for review; no such frame exists here.

## Units 1-2
No grid/spindle: Unit 1 GEN dump 831 objects, Unit 2 GEN dump 1,315 keys frames 1-2748,
no grid/spindle/axis objects; specs have no grid instance. No follow-up job needed.

## Limits
- extract_spec_u3.py still writes the galleon leader into more_items if re-run (flagged).
- Not assembled/delivered (DAILY jobs).
