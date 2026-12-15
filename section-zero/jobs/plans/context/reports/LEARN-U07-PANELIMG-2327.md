# 66390 LEARN-U07-PANELIMG-2327 producer report
## STATS
- files changed: plans/context/units/unit-07/desc_v7.json (20 occ_path values rewired to relative panels_v7/pNN.jpg + clock_note), plans/context/units/unit-07/panels_v7/ (20 jpg copies of panels_v7off renders, binaries local only), plans/jobs/ctx/66390.md (status done-unreviewed), this report.
- measured: panels 20, occ_path exist 20/20, panels_v7 distinct md5 20/20; jobstats --json unit_panel_image_gap=2, ids [unit-01:images0/panels14, unit-05:images0/panels53] — unit-07 no longer listed (was images0/panels20).
## CLAIMS
- Cause was naming, not missing images: all 20 renders existed in panels_v7off/ with desc occ_path pointing there, but the jobstats counter (jobstats.py:222) only counts panels_v<version>/ (or out/lettered_v7/).
- No PDF rebuild; no GitHub, staging, or live changes. Panel binaries remain local only, not shared; no 99 claim.
