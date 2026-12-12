# REVIEW CTX-S-B038 + CTX-S-B039 — reviewer CTX-REVIEW-B038/B039-R2076, 2026-12-11 20:40 EST
Note: job 2076 file carried no objective note (only "pending (timed-out 14:59)"); target identified as the two unreviewed jobs done at its creation, CTX-S-B038 (0410, 14:26) + CTX-S-B039 (0411, 14:25), neither with a review block. Beat bullets already carried maturity checked from REVIEW-S-B038-B039-CLOSE-1337.
B038 sampled 5 claims (1,3,6,7,9): content 5/5 true, cites stale on 3 — verified_ok=2 verified_wrong=3 effective=no (wrong >1/5).
- claim1 teaches speed independent: OK (B038 STORY/CONCEPTS).
- claim3 split +0.78/-1.14: content OK at glaze/scene/scene.py:158, cited :127-134 WRONG (grid lines there).
- claim6 camera yaw .86/dist 29.45/pitch 5/focal: OK scene.py:14-19 (cited 17-28, values present).
- claim7 grid lift height 2.07977 z=2.21: content OK at scene.py:113, cited :81 WRONG (:81 = def render) — known error, carried by reviewed work, FIXED in B038.md.
- claim9 foot line/brackets: content OK at scene.py:163-173, cited :137-148 WRONG.
All three stale cites fixed in context/B038.md (S bullets + PICTURE rows) this job.
B039 sampled 5 claims (1,3,5,6,8): verified_ok=5 verified_wrong=0 effective=yes.
- claim1 narration flower/checkpoint38.json:8 speech exact; claim3 2.20deg + claim5 teaching values: flower/README.md exact; claim6 reveal E(t,.28,1.55) flower.py:25, blend :50; claim8 11 new rays start .65+.315*(i-2) grow 1.05 flower.py:29, names order flower.py:17.
playbook fix: S-pass cites copied from PICTURE rows without re-reading the source line (FIX-1906 already says re-read; B038 PICTURE cites were stale by ~+32 lines) — reviewers must sed the cited line, prior CLOSE-1337 11/11 missed all three.
STATS json_writes=0 plan_ready=no
