# A05 / B13 / C4-arrows: world-fixed arrow sizes (code done Dec 24 2026 ~15:48 EST, not yet run in Blender)

Rule (arrow_world_core.py): per arrow ONE world head radius, head length, shaft radius for its whole life,
chosen once at the shot's main camera distance (median apex depth, fully-on frames) so the delivered look
(doubled heads, standard proportion) is kept there. Head length/radius ratio measured only where the arrow
points across the view (removes camera view-fit lengthening). Tip fixed. Only world geometry changes size:
head <= half its arrow while drawing on. Overlap: one constant world factor per head (3D cone clearance,
pad = 3.3 px at main distance), no per-frame screen shrink. Straight shaft end re-met to the new head base.

Units 3/4 (tray): heads are already static world meshes (no per-frame camera scaling). Only the overlap
factor was screen-derived (and computed for the old radial() positions); c4_u34_tray_arrow_world.py
replaces it with a world-geometry factor (kit tie rule, floor 11 px / pad 3.3 px at 186 px/unit).

Run order (one slot session each, A_SAVE=<new>.blend, never over input/delivered):
- U5: after A00+A04 -> `blender -b <v7 after A04>.blend -t 2 --python a05_u5_arrow_world.py`
- U6: after B6 -> `blender -b <v5 after B6>.blend -t 2 --python unit6-ravi-v2/v5-prep/atomic/b13_u6_arrow_world.py`
- U3: after C1 -> `blender -b <v6-C1>.blend -t 2 --python c4_u34_tray_arrow_world.py -- --unit u3`
- U4: after C1b/C2/C3 -> same with `--unit u4`
Reports: reports/A05.json, reports/B13.json, reports/C4-u3.json, reports/C4-u4.json (changed_frames, flags).

Tests: test_mock_arrow_world.py (core, 10/10), test_mock_arrow_world_bpy.py (script end-to-end on mock bpy).
