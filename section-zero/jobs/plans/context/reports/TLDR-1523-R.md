# TLDR-1523-R (row 10174) — redo of TLDR-1523 row 7300

Fixes the 2 wrong stamps in plans/context/reports/REVIEW-TLDR-1523.md (effective no, 4 ok / 2 wrong). Original gaps_closed restated as 5, not 6 (B019 clock line was already CLOSED pre-stamp); this redo corrects/verifies the 2 wrong stamps, it does not add new gap closures beyond them.

## 1. B008 clock stamp corrected (plans/context/B008.md:98)
Prior local edit was present on re-check; its camera/scene cites were not exact, so the cite suffix was corrected in this run:
- tray-landing opacity 37.53-37.66 — plans/context/units/unit-01/CLOCK_TABLE.md:57 + plans/context/units/unit-01/groundtruth/TIMELINE.md:148 (opacity 0→1)
- tray-contact-shadow scale 37.53-37.93 — plans/context/units/unit-01/CLOCK_TABLE.md:59 + plans/context/units/unit-01/groundtruth/TIMELINE.md:146 (scale 1.13→1)
- tray-landing y 350→405 37.53-38.08 — plans/context/units/unit-01/CLOCK_TABLE.md:60 + plans/context/units/unit-01/groundtruth/TIMELINE.md:147
- camera-push pose 38.74-41.10 — plans/context/units/unit-01/CLOCK_TABLE.md:64 + plans/context/units/unit-01/groundtruth/TIMELINE.md:154
- scene proven equal to live for B001-B008 — plans/context/units/unit-01/HASH_PROOF.md:11 (verdict line; :6 is the root-≠ note and is not cited)

## 2. B019 ours-frames verified, not waiver-closed (plans/context/B019.md:94)
Prior local edit was present on re-check and was re-verified visually this run from plans/jobs/CTX-P-B019/sheet_ours.jpg:
- green 4 badge left of yacht in ours o03-o07, yacht label highlighted o04-o06, badge rises/fades o07, gone o08
- cut frames show no 4 plaque
- sources: plans/jobs/CTX-P-B019/sheet_ours.jpg + plans/jobs/CTX-P-B019/ours/o03.jpg + plans/jobs/CTX-P-B019/ours/o07.jpg + plans/jobs/CTX-P-B019/ours/o08.jpg + plans/jobs/CTX-P-B019/sheet_cut.jpg (all exist)

## Measured check (score_beat, plans/context/completeness.py)
- B008: gaps_open 0, needed_gaps 0, plan_ready True, score 0.909, dup_gap_copies []
- B019: gaps_open 0, needed_gaps 0, plan_ready True, score 0.818, dup_gap_copies []

No scene JSON touched. No GitHub/gh.py called; enqueue only via jobcommit.py.
