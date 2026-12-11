# CND-7: REVIEW lessons condensed (7 jobs, 06:22–07:09 EST 2026-12-11) · J0207 · live v73 [e7f7fff](https://github.com/hadi-nayebi/hadosh-production-contexts/commit/e7f7fff)
1. **SHOWN TO HADI (verified + merged):** music whole film v70 b56a5e2 (J0186/J0195) · B036–B040 pulses on named words v71
   8bd1588 (J0194/J0201) · B078–B082 graph→sphere rough v72 a99033f (J0181→J0204) · B082a–d ball pulses + "houseboat" one
   word v73 e7f7fff (J0197). Live player at 412×915: v68–v70 phone check yes (06:23–06:46, sound blocked in that browser);
   v71–v73 **no** — still owed (8:34–9:42 and 4:08–4:20).
2. **EFFECTIVENESS** (7): effective **7** — J0186 music 0–240 s → 0–829.7 s continuous, 6 joins ≤ score p90 · J0195 rebuild
   delta proven 11/12 blobs = reviewed · J0194 pulses B036–040 0→5 · J0201 "mark" peak 35 ms earlier → 20 ms before /m/ ·
   J0197 ball pulse invisible → visible (dark px 11,026→23,230; 21,734→33,775) · J0181 3 fixes (double ball 1→0, 2 caption
   overlaps→0) merged by J0204 (slates→real build). No effect 0 · faked 0. Rate **7/7 = 100%** (CND-6 82%).
   - **Catches:** J0194's frames exposed J0179's node-clock pulses (all 5 fired 2.133 s early); J0197 caught pulses with
     right timing but no visible change. Both found only because a before/peak frame pair was rendered.
3. **LESSONS → INSTRUCTIONS, edited in place (read back):**
   - `REVIEW.md` Check C (l.41–49) rewritten as one clean rule: node keys vs film-time signals; onset method; **pulse proven
     only by a before/peak frame pair that visibly differs at phone size**; sphereDots needs ~1.5× dots + opacity (J0197).
   - `REVIEW.md` step 2 (l.57–60): one validator at a time (4 parallel → 7:45/run, one killed, J0204); check render runner +
     warm server alive before any frame request (VM replacement left runner stopped, J0192; P133).
   - `REVIEW.md` Expected duration (l.6–10): CND-7 medians; `job resume` refuses REVIEW → new REVIEW `--of --lock root` for
     the merge until P134. Lessons: `refresh_wt.py` doesn't delete files removed on live (l.110, J0204).
   - `JSON-M.md` step 2 (l.26–28): size pulse to what it scales (sphereDots) + frame-pair proof; step 4 (l.34): one validator
     at a time; step 5b (l.42–43): runner check after VM replacement. `PULSE-ADD.md` step 2: size + film-time line.
   - Already in place from the authors (kept, not duplicated): JSON-M step 2 film-time signals (J0188), 5b batched cold frames
     (J0189).
4. **NEXT-RUN CHECKS:** next pulse review attaches before/peak pairs per pulse at 412×915 (TOOK EFFECT if every pair
   differs visibly) · next job after a VM restart logs `pgrep render_runner` before its first frame · next integrate after
   a slate drop shows `ls-tree` live = wt (no stray files) · P051-M2 review runs validator alone.
5. **MEASURED TIME:** REVIEW median **9:40** (p25 2:03, p75 23:09, n=7; CND-6 5:20) — **lagging** vs single-change target
   1:29–5:20. Cause by row: J0197 25:40 (fix + re-render inside review), J0181 23:09 (root held by music) + J0204 4:32 of
   which 7:45 was one validator run under 4-way CPU contention. Delta reviews fast (J0201 0:21, J0195 2:03).
6. **NEW JOBS:** none new — P133 (runner autostart after VM replacement) and P134 (`job resume` for REVIEW +
   `refresh_wt` deletes) already queued 06:55/07:13 cover the tool causes; validator contention is a dispatch rule (above).
7. **TASTE ITEMS FOR HADI:** none.

Ledger fixes this run: J0181 effective "—" → "effective: 3 fixes merged via J0204 a99033f".
CONDENSE GATE — PASS (REVIEW.md Check C l.41–49 + step 2 l.57–60; JSON-M.md l.26–28; evidence J0194/J0197/J0204/J0192)
