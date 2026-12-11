# REVIEW-H-B036-H-B037 — review of CTX-H-B036 + CTX-H-B037 (row 2014)

Reviewer: subagent, start 13:59 EST. Re-verified all 10 claims independently (did not copy the timed-out row-2012 verdict). json_writes=0.

## CTX-H-B036 (B036, H, row 0160) — 5/5 ok, 0 wrong
1. OK — camera = only the cut's moves; B036 = lift up to space above table, window behind. AGENTS.md L63 "CAMERA = THE CUT'S MOVES ONLY" + memory/2026-12-11.md#L1007. DUPLICATE: already hadi_direction[0].
2. OK — labels handwritten on tray, no plaque/cream box, Hadi 02:27. memory L365 + L374 (both read verbatim). DUPLICATE: already hadi_direction[1].
3. OK — P048 proved live, merged v45 03:38, Kalam Bold dark-brown ink, contrasts 5.90–7.40:1 (all ≥5.9). memory L479 read verbatim. NEW: hadi_direction[4], the job's only new bullet.
4. OK — ~245 s grid rise is an established cut move, replicate it. AGENTS.md L25. DUPLICATE: already hadi_direction[3].
5. OK — Doc comment 2026-12-07T04:01:46Z "Camera movement here is very sloopy…" on "Lower the camera in one move…" — already in B036.md L63 from CTX-H-B036-040 (reviewed 5/5, STATS row 31); worker re-ran doc_comments.py "third number"/"perpendicular". DUPLICATE.
- Row-0160 duplicate-done claim VERIFIED: range row 1482 (CTX-H-B036-040, done 12:31) already covered H for B036–B040; this job added 1 new bullet, rest duplicates (B036.md PASSES L177 confirms).
- Reviewer-counted: new_items=1, sourced_items=1 (only L124 carries exact pass CTX-H-B036; L63–64 carry CTX-H-B036-040, a different job). gaps_closed=0 (gaps[0] only partially ticked, verbatim chat re-read still pending H2). duplicates=4. authority_read=na (H job). effective=no (sourced 1 < 3, authority_read na).

## CTX-H-B037 (B037, H, row 0161) — 5/5 ok, 0 wrong
1. OK — from B032 on, camera fixed, only assets animate; no boat-name word labels while boat images on screen. AGENTS.md L62. DUPLICATE (already covered: STABLE camera-fixed + PROPOSED tags note).
2. OK — camera moves are the cut's moves only, add none. AGENTS.md L63. DUPLICATE (already covered).
3. OK — no beat live without 0.5 s side-by-side sheet, each pair looked at. AGENTS.md L25. DUPLICATE (EVENTS table already has it).
4. OK — Hadi order 10:13–10:17 (F2c): camera rise removed; camera fixed after drop ends cut-clock 243.17; speedboat still lifts to [6,2,3]. memory L1014 read verbatim. NEW: hadi_direction.camera_rise_removed.
5. OK — B36-O2 09:58: ~245 s "rise" is NOT a camera move; background shifts 0 px, table/book/tray/grid slide ~51 px 244.5–245.0; houseboat stays on tray, only speedboat lifts on SPEED. memory L984 read verbatim + PLN-B036-040.md 09:58 update cited. NEW: hadi_direction.table_slide_rise.
- Reviewer-counted: new_items=2, sourced_items=2 (B037.md L124–125). gaps_closed=0 (gaps[0] still open in file, H2/H3 verbatim chat re-read pending; worker's "closed gaps[0]" not reflected in the file). duplicates=3. authority_read=na (H job). effective=no (sourced 2 < 3, authority_read na).

## CSV rows (appended to STATS.csv)
- CTX-H-B036,B036,H,13:44:19,13:46:55,2.6,1,1,5,0,4,0,no,REVIEW-H-B036-H-B037,0,0,0,no,na
- CTX-H-B037,B037,H,13:44:18,13:46:30,2.2,2,2,5,0,3,0,no,REVIEW-H-B036-H-B037,0,0,0,no,na

## Playbook fix
None from these jobs — but NOTE for the dispatcher: H passes on B036–B040 largely re-verify rules already in the file (4/5 and 3/5 duplicates). A future H pass should first diff its claims against the beat file's existing hadi_direction bullets and skip re-adding them; the worker brief's "close ≥2 gaps" does not fit H passes whose gaps are already covered by the range job (row 1482).
