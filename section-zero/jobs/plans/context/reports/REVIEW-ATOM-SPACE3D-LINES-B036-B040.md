# REVIEW-ATOM-SPACE3D-LINES-B036-B040 (row 5564, Ravi reviewer, 23:45–23:48 EST)
Target: ATOM-SPACE3D-LINES-B036-B040 row 5448 · queued 1797050582214 · b036-040.json blob 44ce9f22 on base 5265ca8.
Verdict: **effective yes** · verified_ok 5 · verified_wrong 0 · new_facts 4 · duplicates 0 (FIX-2155-6 novelty gate: all 4 changes absent from base).

Structural JSON diff base 5265ca8 → 44ce9f22: 37 changed paths, ALL inside the job's scope (15 leader width+_why, 2 axis width+tracks.width.base+_why, +spaces.b036.camera.lens). Nothing else touched.

1. OK — leaders 2→3 px, n=15 (b036-world: houseboat, speedboat; b039-map: 13). space3d_census on both files: leaders [2] 0.64 → [3] 0.97 phone px.
2. OK — axis-arrow-size + axis-arrow-history width 3→4 AND tracks.width.base 3→4; speed-axis already 4. Census axes [3,4] → [4] 1.29 phone px.
3. OK — camera.lens fovY_deg 21 keys, 35.638°→10.164°, every key = 2·atan(360/f) of tracks.f at the same time (0 mismatches >0.002°); authority "tracks.f".
4. OK — player.js:434 (system/compiler/v2/player.js): `f = s('f') !== undefined ? s('f') : h/2/tan(fovY/2)` → f wins; player has 0 reads of `lens`, so the record is documentary, picture unchanged.
5. OK (critical) — EXEC-B040 preserved: base mirror work/exec-b040-mirror b036-040.json sha256 626dd2c635fa… = blob 5265ca8 = the EXEC-B040-REPLACE-SKEL package (reports/EXEC-B040-REPLACE-SKEL.md Files). Diff shows no change to print-b040 (4 refs), flash-b040, sfx-shutter-b040, b040-snapshot (2), snapshot-b040.webp — counts identical base/new.
- Validator: validate_scene.py --no-smooth on full tree (exec-b040-mirror + swapped file): 0 errors, 40 warnings, sorted output IDENTICAL to the unchanged base tree (worker wrote 39 at 23:31; base also reads 40 now — same set, count drift from other files, not this job).
- Landed: stage LOG `23:43:22 BATCH 4e9026a on muse/sz-next: 3 jobs`; ledger stage-20261211-234322.json lists this job landed-staging; state.json rem for b036-040.json = 44ce9f22 at head 4e9026a. NOT live.

Follow-ups: leaders 3 px = 0.966 phone px < 1 px and SPACE3D.md floor is leaders ≥4 px; rays 8 px (2.58 phone) < floor ≥10 px; SPACE3D.md "rays 14 px OK" stale → proposed ATOM-SPACE3D-LINES2-B036-B040 row 5573 (pending). Job met its own written objective (leaders ≥3) but the objective under-quoted the standard (≥4).
Duplicate check: worker's stage_writer base-at-enqueue defect is already owned by STAGE-WRITER-BASE-GUARD row 5566 (running) — not re-raised.
playbook fix: ATOM objectives that cite a knowledge standard must copy the floor number from the standard file (SPACE3D.md says leaders ≥4, objective said ≥3), so a job that meets its objective also meets the standard.
Owed: phone-width render of B036 drop + B039 map (visual VERIFY), not done in this review.
