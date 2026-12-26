# B7 / B8 / B12 (Unit 6) — code only, Dec 24 2026 ~15:38–15:45 EST
Files: b_u6_core.py (pure numpy + asserts), b_u6_bpy.py (glue, reuses origin-grid/stability/atomic/bpy_tracks.py),
b7_u6_points_world.py, b8_u6_fleet_world.py, b12_u6_house_growth_world.py, run_b7_b8_b12.py, test_mock_b7_b8_b12.py (+ .log: 3/3 PASS).
Run (slot, one session): cd v5-prep && B_SAVE=Direction-06-Ravi-v5-b.blend blender -b -t 2 Direction-06-Ravi-v5.blend --python atomic/run_b7_b8_b12.py
 (or B_INPLACE=1 to update Direction-06-Ravi-v5.blend itself; v4b is refused). Order inside: B12 -> B8 -> B7; saves only if all PASS.
Order vs other jobs: run BEFORE rebake_u6_17.py (J65 fix_home_pins reads pin locations that B12 moves). B7 excludes Home pins (J65 owns them).
All object names verified present in Direction-06-Ravi-v5.blend (string scan of the zstd scene).
B7: Boatness end, Joint, Travel pin, House mean point, Average glint (+cores). radius = old * D_ref/depth(f) -> world r*D_ref/F; core along fixed B(ref).
B8: 5 vessels x 4 roles. Per span one ref frame; pose = ray at ref, at depth of M (Step • original • shaft loc), scale x D_M/1.4.
   FLAG: houseboat in step() (build t 44.15–66.0) spans the camera sweep (44.4–48.6) and the dolly-out (54.8–60.9): world-fixed it will
   move on screen and shrink ~10x during the dolly. Correct world behaviour, visible change for Hadi; override ref with a later span split only by decision.
B12: tail+scale law replaced by one homothety about fixed X, s = factor**reach (eased time), same first/last frames. Widths/head lengths untouched.
   Asserts the scene matches the build.py model (<=0.2%) before editing, and that no frame outside the travel window changes.
