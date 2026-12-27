# REV-U4-C1-ROWS-A — review of U4-C1-ROWS-A (spec-rows-A-fill.json)

Verdict: **shortcut** — 1 must-fix (OG-4 pulse members left behind). Everything else right way.

The live spec was already merged by U4-SPEC-MERGE (look/anim 15:43:44 EST), so the builder's `check_rows_a.py` live
run now refuses rc 2 (`add_param target exists`). Its `--probes` then report 18/18 "caught", but all 10 mutants are
caught only by that unrelated refusal (vacuous). So I judged the live merged spec directly, and the pre-merge copy
`work/u4-spec-merge/spec-before` as the v3 baseline.

## Commands (cwd PROJ, heavy ones under cpulock --job REV-U4-C1-ROWS-A -- nice -n 15)
- from PROJ `python3 work/u4-c1-rows-a/check_rows_a.py` -> check-live.log (REFUSED rc 2, spec merged)
- from PROJ `python3 work/u4-c1-rows-a/check_rows_a.py --probes` -> check-probes.log (18/18, vacuous: 10 via unrelated refusal)
- from PROJ `python3 work/u4-c1-rows-a/consumer_proof.py` -> consumer.log (rc 1, same cause: merged)
- from PROJ `python3 work/rev-u4-c1-rows-a/rev_rows_a.py` -> rev.log: LIVE 6/6 PASS, PRE 6/6 FAIL, PRE+fill 6/6 PASS; merge 510 rows, 0 mismatched; post-f680 key lists changed 0
- from PROJ `python3 work/rev-u4-c1-rows-a/words.py` -> words.log (word frames from take onsets, residual 0/1)
- from PROJ `python3 work/rev-u4-c1-rows-a/census_pulse.py` -> census_pulse.log (2 pulse members outside the claimed set)
- from PROJ `python3 work/rev-u4-c1-rows-a/plant.py` -> plant.log (2 unseen plants, both pass check_og4)
- from PROJ `python3 work/rev-u4-c1-rows-a/og6_perframe.py` -> og6_perframe.log (per-frame camera + hide runs: worst 46.54 px)
- from PROJ `python3 work/rev-u4-c1-rows-a/vis.py 'Focus ring' 'B037 | Radial light'` -> vis.log
- focusring.log, camera.log and ne2-leader.log came from inline `python3 -` runs. The code is in this review's transcript; the logs hold the output.

## Critical list
- Word timings: speedboat f216, houseboat f277, 'speed.' f185 ('reference speed'), 'Speed' f443 ('Speed changes'), B038 onset f338, B039 onset f535. These match the decisions' cited words. PASS.
- BC-1/NE-7: focus on each word, 20 f ease, speedboat F f236-535, houseboat F f297-338, C elsewhere. The audit beats.csv puts both boats as discussed in B037, so the overlap at f297-338 is right. PASS.
- BC-2: all 13 tablets follow focus, cutter dim. PASS. (The B039 brighten was dropped; the builder named it as a taste call.)
- OG-4 glow peaks f189/f447 = word + 4, ring and edge runs shifted. **MUST-FIX**, see below.
- OG-6: the 38 lines stay inside graphics-safe. Builder's number: 0.21 px. Mine, with per-frame camera and hide runs: 46.54 px. No end outside. PASS (a factor note is archived). The dissolve is owned by U4-KIT-GRID-AXES (running).
- NE-2: pin z is static 0.0350 = the Unit 3 GEN value, with world z range 0 over f1-680. PASS.
- Story order: the grid is shown from f143 (B037 onset, "Let this grid" f151/157) and the ring from f182 (on 'speed' f185). PASS.
- Undeclared change (RD-J28 mode): the fill changes no key after f680 (0 lists). In C1, only the declared rows change (BC-2 78, BC-1 30, OG-4 18). The exception is the hide-run sibling below.

## MUST-FIX 1 (a + b + c): Focus ring / Focus ring.001 not moved with their pulse
In the pre-merge spec (and in v3: dump drawn f154-206, the same as the ring), `Focus ring` shares the pulse's hide run [[221,274]], and `Focus ring.001` shares [[463,515]]. Both are children of `B037 | Radial light edge(.001)`. The fill shifted ring and edge to [[182,235]] / [[440,492]], but left the Focus rings on the old runs (live u4-hide-render.json).
- What the viewer sees: at the peak f189 the focus ring is hidden. It pops in at f221, mid-expansion, and is gone at f236, when its parent scale drops to 0. The second pulse does the same: hidden f440-462 (peak f447), pops in at f463.
- The README claims "the whole pulse (glow keys, ring scale keys, hide runs) moves rigidly". That claim is false.
- It is merged into live spec and feeds the C1 build.
- Why the check missed it: check_og4 judges only the ring. Census: 6 pulse members, 2 outside the builder's claimed set.
- Redo: add `replace_runs` rows `Focus ring` -> [[182,235]] and `Focus ring.001` -> [[440,492]]. U4-SPEC-MERGE applies them, then C1 is re-drafted. check_og4 must collect pulse members by membership (same runs or descendants of ring/edge), and the planted stale Focus ring must FAIL.
- Birthplace: the OG-4 shift took its members from a hard-coded (ring, edge) pair, not from membership. Source fix: worker_build rule 10 now carries a timing-by-membership line.

## Archive (written to ops/review-archive.jsonl)
1. check_og4 reads the peak by max(): a planted glow plateau to f228 passes. Also, probes count any Refused as caught, so on the merged spec all 10 mutants are "caught" by an unrelated refusal. Lesson to worker_build rule 9.
2. The OG-6 factor was found by bisection over f76-680 with the f300 camera, including f76-142, where the lines are hidden by hide runs. The camera moves until f96. With per-frame camera and hide runs, the worst margin is 46.54 px, so the grid is shrunk more than needed. Job: U4-KIT-GRID-AXES, which re-derives the size together with the dissolve.
3. NE-2 side effect: the B039 fine leader speedboat (leaders.json, enters f608) anchors on the pin. Its pin end moves from v3 world z 2.403 down to the tray mark (0.119), and the README does not say so. Dropped: the tray mark is where the other 12 boats' leaders anchor, which is what NE-2 decides.
