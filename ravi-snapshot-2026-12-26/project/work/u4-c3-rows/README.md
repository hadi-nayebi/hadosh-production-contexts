# U4-C3-ROWS — Unit 4 chunk C3 inputs prep (frames 1299-1962)

Code-only. Live `unit4-build/spec/` untouched (C2 building); fills + proof on a spec copy.
Apply with U4-GEN-C3 after the C2 promote; the applier must refuse on was-value drift
(build_c3.py asserts every was value it replaces).

Fills:
- `unit4-build/spec-rows-C3-fill.json` — story fixes + cutter option A (dim, recommended)
- `unit4-build/spec-rows-C3-cutter-focus-fill.json` — cutter option B (focus as v3);
  apply INSTEAD of the CUTTER-DIM entries only if Hadi chooses it.

Commands (cwd PROJ):
- from PROJ `python3 work/u4-c3-rows/build_c3.py` (log build.log)
- from PROJ `python3 work/u4-c3-rows/check_c3.py` (log check.log)
- from PROJ `python3 work/u4-c3-rows/probe_c3.py` (log probes.log)
Heavy runs were under render-slot/cpulock --job U4-C3-ROWS -- nice -n 15.

## Findings

1. **FOURTH indicator (BT-2/TW-3, defect fixed in fill).** Word frames from the narration
   source (locked word list re-anchored to take onsets, rows_a_lib.word_frames; B047 split
   halves mapped in c3lib.word_frames): B046 "fourth" f1599. v3 Indicator | FOURTH +
   B046 | FOURTH underline drawn 1531-1602, grow 1530-1538, full 61f before the word
   (68f before it is first drawn). Siblings have no such defect: B045 SIZE/HISTORY/SPEED
   indicators grow 8f and are full exactly on size f1363 / history f1420 / speed f1469
   (hide start word-7, lead-in ok); B045 pills likewise grow-to-full on those words.
   Fix mirrors the siblings: grow 1591-1599 full on "fourth", hold to 1615, shrink to
   1622 (before B047 take f1639), presence 1592-1621; bracket episode 1792-1902 kept;
   underline enters at its final slot (make-room widening 1586-1602 opens it).
2. **C3 story-order census (check.log).** Every object drawn in 1299-1962 in the v3 dump
   (drawn = present & max world column > 1e-3, kit/chunk_scope) is classified;
   unjudged objects and unjudged object-frames are both 0. Two v3 defects: FOURTH above
   and the register (next). Right-angle family B047 | Right angle.001 + Right
   angle.002/.003 drawn 1748-1815 sits inside the B047 answer ("There's no direction left in this room
   that's perpendicular to all three", words f1723-1802; trial direction 1643-1779
   during the question/pause) — PASS, no timing change; flagged for Hadi in
   U4-GEN-C3 CHUNK-NOTES via a requirement entry in the fill.
3. **Register labels (SO-3, defect fixed in fill).** Coordinate register + labels drawn
   from f1305 in the B044 pause, before B045 (take f1324, "Move" f1326). Fill delays
   the build: grow 1324-1343 (full on "way" f1342, before the size pill f1346),
   presence from f1325 for the 12 register members. Copper rivet (full on "Move")
   unchanged.
4. **Cutter colour in C3 (both variants declared; Hadi decides).** v3 keeps the cutter
   in focus colour through 1299-1962; the C2 fill holds it context 1204-1298 and steps
   back to focus at f1299 — an unexplained pop exactly at the chunk join, while C3's
   narration is about the houseboat (B044-B047; cutter last named B043).
   Option A (recommended, in the main fill): cutter line/edge/tablet/glow (24 look
   channels) stay context through C3 — houseboat alone carries focus, no join pop.
   Option B (separate fill): focus as v3 through C3. check_c3.py proves both per frame
   (1299-1962 exact value, 1-1298 unchanged). Not decided silently: the choice is a
   CHUNK-NOTES flag for Hadi in U4-GEN-C3; if he has not chosen by build time, build
   option A and flag it.
5. **Values from f1865 (no guessing needed).** The 10 unreadable v3 dump channels
   (B001 | LLM#2|body_hash, B007 | Google#2|body_hash, Echo opening/fork/fork.001/
   junction #2 bevel_start+bevel_end) belong to #2 duplicate objects absent from the
   spec (0 hits in anim/look/layout/hide), are constant before f1865, and are NaN from
   f1865. C3 build needs no values for them; compare treats them late-unknown from
   f1865 and built-scene values come from the GEN evaluated dump only (requirement
   entry, owner U4-GEN-C3). 45 not_evaluated clear-plate objects are likewise named,
   never read as not-drawn.
6. **U4-47 pause (PASS, no edit).** B047 split takes in spec sound.json: speech ends
   f1673 (half a), next onset f1722 (half b) = 48f silence = 1.60s, the researched
   rhetorical-question pause. Retime edits [[119,-9],[1290,-3]] shift both halves
   equally, so the pause is unchanged in the retimed chunk.

## Limits

- Census judged on the v3 dump drawn definition; alpha-only fades below the scale
  threshold are the compare/gate's job on the GEN dump (owner U4-GEN-C3).
- Other C3 decision rows (CC-3-B exits, EX-2/EX-4/OG-3 grid leave, CM-3 rush, AR-1/AR-2,
  LB-4) were outside this job's five items and are not in these fills.
