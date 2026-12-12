# PLAN-VERT-B044-B047 (row 2450) — report, 2026-12-11 19:00–19:17 EST
Plan: plans/plan/PLN-B044-047-v2.md · BEFORE: plans/jobs/PLAN-VERT-B044-B047/before_sheet.jpg (43 cut slots 280.0–301.0 @0.5 s, ours NOT BUILT), cut_diff_0p5.txt, cut/c_*.jpg. json_writes 0.

- Landed: 0 of B044–B047 live/merged/rendered. Only B41-A4 hull (1 view + lit + shadow) exists, job dir only. BA-B044/45 keys wrong vs code (B044 `?` belongs to B046; B045 moves the image, code moves only the arrow). No b046-050 fragment anywhere.
- Code is the timetable (workshop/ending.py:50,78–113,125–132; beat41.py:78–93): strip out at B044 line start, hull in on "houseboat" with green leader (= support, fixes old defect 4), cabin light on "home", hull out before B045, strip back, three arrow-only gestures, slot 4 `?` on "fourth", corner strokes on "perpendicular", strip out before B048.
- Correction found: cabin-glow onset ≈282.45 cut (on "home"), not 283.11 (B044.md:80/:138).
- Cut defect to fix: 4.0 s still 295.0–298.5 (B047) → arrow pulse on "arrow" (D8). B045 travel too small → k-scale ≥30 px.
- Execution: 11 rows (T1, J0, A1, A2, J1–J5, V1; one writer per fragment), metric M1–M9 (BEFORE M1 0/43, M2 0/43), verification list, census loads stated (not runnable: 0 nodes).
- OPEN: G-B1 strip hand-off wording in PLN-B040-043-v2 J5 (code = B044 line start −0.53, owned here) → sibling needs r2 line; G-H1 hull + houseboat plate vs Hadi no-duplicate-names (kept, reversible); G-C2 B046/B047 RMS starts missing; G-T1 BA group clock unchecked.
- Depends on PLN-B040-043-v2 T0/J6/A1/J5 first.
