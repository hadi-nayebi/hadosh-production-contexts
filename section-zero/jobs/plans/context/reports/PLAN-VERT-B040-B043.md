# PLAN-VERT-B040-B043 — report (row 2428, 2026-12-11 18:52–19:00 EST)

Output: plans/plan/PLN-B040-043-v2.md (10 execution rows: T0, A1–A3, J1–J6, V1). json_writes = 0.

## Landed / not landed (B040–B043)
- 0 of 4 beats live; 0 merged. B040 held on muse/sz-beat-B040 (6bcf6c5 / last pushed 7fbc856) with 4 parity defects (shutter 1.70 s early vs "picture", 1 card bottom-right vs 2 bottom-left, speedboat/houseboat labels missing, grid + 2D sticker present).
- B041: BA-B041b glint sweep in test copy only (validator 0) — dim timing wrong (cut dims in B042).
- B042/B043: prep scripts only, validator 2 errors each (non-contiguous base). Tag assets (F3-A3) never made. F5 b041-045 shell = voice only, 0 nodes.
- Landed in job dirs only: F3-A2 chips (34 px), B41-A1 map.json, B41-A4 lit houseboat (B044).

## BEFORE
- Sheet: plans/jobs/PLAN-VERT-B040-B043/before_sheet.jpg (33 cut slots 264.5–280.5 @0.5 s; ours 8/33 rendered, 0/33 event match, camera 8/8).
- Cut stills >3 s: 266.6→271.4 and 273.6→277.9 (frame diff). Cut dim 271.5–272.5, strip in 277.5–278.0, cards depart 271.5–273.5.

## Key decisions
Camera fixed (code + cut); flash = "picture" −0.12 s; keep 13 labels B040–B041 (Hadi 13-arrow rule), dim non-pair from B042 on code window; B041 sweep kept, dim moved to B042; strip per ending.py; voice gap B040→B041 → 1.0 s via placement; no hull before B044.

## Boundary with PLN-B036-039-v2 (read 18:58)
Matches: camera fixed, boats fade in B039, speedboat/houseboat tags → map plates, ray weight 8/12 adopted (D10). OPEN: G1 lifted cyan grid has no exit time in the sibling plan (cut B040 has none); G2 MISMATCH sibling keys speedboat ray orange→ink at B039 end, cut B040 still orange. One writer at a time on b036-040.json (J1/J2 after sibling rows).

## Not done
No AFTER render (beyond 2-min cap); render command in plan §4.
