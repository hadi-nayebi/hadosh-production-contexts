# REVIEW-PLAN-VERT-B040-B043 — review of PLAN-VERT-B040-B043 (row 2428) · reviewer REVIEW-PLAN-VERT-B040-B043-RW (row 2449) · 2026-12-11 19:01–19:05 EST

**Verdict: PASS-WITH-FIXES.** 9 factual fixes written into plan/PLN-B040-043-v2.md in place, each marked `[REVIEW fix]`. Read-only otherwise: json_writes 0, no fragments, assets or branches touched. Clock note: the task brief said "voice B040 267.66–270.24". That span is **B041** (context/B041.md:17). B040 is 264.60–266.50 (B040.md:36), which is what the plan uses. The plan's clock is right.

## 5 verdicts
1. **Landed / not-landed — OK (one sub-row WRONG, fixed).**
   - B040 held, not live: OK. Evidence: jobs/BA-B040/pushed.json commit 7fbc856 (b036-040 + snapshot-b040.webp) and B040.md:39 (held 6bcf6c5). pushed.json does not name the branch, and the two shas differ; G3/T0 already covers this.
   - F5 shell: OK. jobs/F5/wt/…/b041-045.json has 5 beats (B041 281.478 … B045 305.748), nodes/signals/cues/tracks all `[]`, voice only (audio-9).
   - B043 start: OK. BA-B043/keys.json 287.927 vs F5 287.977.
   - BA-B042/BA-B043 validators: OK. Both show `SUMMARY 2 errors`.
   - **WRONG:** "F3-A3 tag PNGs: no files anywhere". jobs/F3-A2 holds tag_shs.png plus the size/history/speed highlight PNGs and tag_shsq.png (1150×150 @2x, cap 34.0, MANIFEST.json). Their palette is wrong vs ending.py:37–43: green highlight (28,92,62) and cream (224,216,179) instead of rust (149,70,32) and (238,231,209). A1 stays, re-scoped to a recolour via make_chips.py.
2. **BEFORE numbers — OK.**
   - before_sheet.jpg (1950×2200) has 33 slots from 264.5 to 280.5. 8 are rendered (B040 264.5–266.5 ×5, B041 268.0–269.0 ×3); 25 are red "NOT BUILT".
   - Camera matches the cut on all 8. 0/33 event match: B040 has its photo early and 1 card bottom-right, and the B041 frames have no cards.
   - Cut events re-measured from jobs/…/cut/c_*.jpg by frame diff. Stills 266.5→271.0 and 273.0→277.5 show 50–164 px of JPEG noise. Cards depart at 271.5, the dim runs 271.5–272.5, and the strip comes in 278.0–278.5.
   - Flash 265.133 confirmed: mean luma jumps 121.8→238.5 between frames 265.100 and 265.133.
3. **Execution rows — WRONG (2 fixes).**
   - Every row owns one fragment or asset set, has depends-on and a VERIFY check, and A/T rows are parallel.
   - **J1 was not gated on the sibling's last b036-040 row.** Only J2 was, so J1 could run while PLN-B036-039-v2 J1–J7 write the same file. Fixed: J1 now depends on sibling J7.
   - **J6 shift +0.23 s is computed from the 0.77 s projection.** On the F5 shell that T0 uses, voice-b041 starts at 281.878 against B040 voice end 281.278, a 0.60 s gap. Fixed: the shift is measured on the T0 waveform (+0.40 on F5).
   - Unfixed notes (no edit):
     - T0, which builds the base, fixes U04 and validates, may exceed 5 min under CPU load. Split it if the validator takes more than 2 min.
     - J6 also writes the root score through music_fill, so the root needs a single writer too.
     - A2 chips are a shared asset. Sibling J7 "tags → map plates" must consume A2's files, not make its own.
4. **Key decisions — OK on the decisions, one timing fixed.**
   - Flash at "picture" −0.12: backed by code (workshop/timeline.py:26). The cut measures flash 265.133 against the "picture" /p/ burst at ≈265.33–265.36 (300–3400 Hz level), a ≈0.20 s lead. That is 0.08 s past the code rule, within ASR/level error. Keeping the code rule with ±33 ms is fine.
   - Dim moved to B042: backed by the cut. Map rows are unchanged 271.0–271.8, start changing at 271.9 (B042 voice 271.87) and saturate by 272.5. The card exit at 271.3–271.6 matches ending.py:26.
   - **Dim timing fixed:** the window +0.20→+1.05 came from flower/pair.py, an older export. The cut follows ending.py:120 and the pixels, so J4 now eases from voice +0.0 to ≈+0.9.
   - Voice gap 1.0 s: backed by PACING.md row 1 (target 0.8–1.0) and row 9 (placement only). The cut's 1.16 is also inside the 0.6–1.2 band, so this is a standards choice, not a cut defect.
5. **PLAN.md census loads — WRONG (fixed).** The plan named none of the nine census results. DENSITY and ATTENTION were not mentioned at all; others (SYNC, MOTION, TRANSITIONS) appeared only as standards, never as census runs. Added §6a, which lists all nine as skipped by name (B041–B043 have 0 nodes; B040's held fragment is not local), and VERIFY item 9, which runs them on the T0 worktree.

## Boundary with PLN-B036-039-v2 (read 19:03)
- **G1 confirmed OPEN.** Sibling J2 lifts the cyan lattice (A1 grid_lift), but no sibling row clears it. Cut B040 has no grid, so the sibling lane needs an exit row (≥0.5 s dissolve before the B039 reveal ends).
- **G2 confirmed:** sibling J7 still keys the speedboat ray orange→ink.
- **Added G2b:** REVIEW-CTX-STYLE-B040-RW found the cutter ray AMBER (193,131,36) in the cut at 265.1/266.5. The plan's palette had no cutter colour for B040–B041. My own pixel scan could not isolate the shaft because the amber bokeh confounds it. J2 must sample both shafts before keying, and both lanes decide G2/G2b together.

## Fixes written to the plan (9 × `[REVIEW fix]`)
§2 F3-A3 row · §3.5 still noise · M8 BEFORE 0.60 · §6a census · J1 depends-on · J4 focus window · J6 shift formula · §8 item 9 · §9 G2b.

STATS reviewed_claims=5 verified_ok=3 verified_wrong=2 plan_fixes=9 json_writes=0 plan_ready=yes (after fixes)
playbook fix: PLAN.md step 1 should require a "## Census" section listing each of the 9 loads as run (with counts) or skipped (with reason). This plan, like the sibling, stated none by name.
