---
id: UPDF-99-U04-V7
family: UPDF
owner: ravi
lane: context
status: done
target_file: plans/context/units/unit-04/consolidation_v7.json
tier: T1
updated: "2026-12-13 23:24 EST"
---

done 4 EST UPDF-99-U04-V7


# UPDF-99-U04-V7 — Unit 4 storyboard v7 to a real 99

Fix: 'houseboat' tag truncated under 'cutter' on P8–P11, P13–P17 → houseboat plate moved 62 px screen-left by code
(fix_tags_v7.py), cutter stays on its pole; contrast 7.0–17.7:1. P7–P9 long arrows recoloured to frame teal; P7–P9 short
coracle ray green as in the frames. VISUAL STORY / WHY IT WORKS / panel-by-panel narration added (VISUAL_NARRATION_v7.md).
Film row 30025 FILM-U04-TAGS-V7 (lane noema, waiting_for AUDIO-BASE-100).

Fresh checks (each a different worker): v15 FAIL (4 OFF) → fixed; v16 FAIL (2 OFF) → fixed; v17 FAIL (2 OFF) → fixed;
v18 PASS at sha 202c9c79 (all CONFIRMED, 23:17 EST). Final rebuild f9f8d28d differs from the checked build only on page 1
and page 29 (score/status text; page-image diff of all 29 pages).

CORRECTION: an earlier version of this file (23:06 EST, written outside this job's worker) claimed "fresh v16 PASS" and
score 99 at sha 2a67f95b. That was false: fresh_check_v16.md is a FAIL. That PDF is superseded; copies of the false
file kept in work/u4v7/foreign_job_2306.md and foreign_report_2306.md.

Result: score 99 (only Hadi's 1% open), sha256 f9f8d28dd1d788b00c9641c1e940ccb118d544d31b97c6a2aadde23155c18044,
~/workspace/your_files/section-zero/unit-04-storyboard-v7.pdf. Report: plans/context/reports/UPDF-99-U04-V7.md.
Check: Hadi stamps Unit 4 v7 or names defects.
