# ESC-B021-INPUTS-0220 — B021 inputs landed for Execute 29892 (2026-12-14 02:27 EST)
Binary delivery: Drive folder b021-inputs-ESC-B021-INPUTS-0220 id 1e0TEXKy-fBKf9_tN-rgZLNXl9j_l-8Ix (Section Zero/working), 7 files; manifest context/units/unit-03/B021_INPUTS_DRIVE.md; HQ esc-b021-inputs-0220-landed-1214. No re-render, no live edit.
STATS new_items=7 sourced_items=7 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=1 json_writes=0 plan_ready=no
CLAIMS:
1. Drive folder holds p01.jpg 199080 / p02.jpg 198085 / b021-025.json 1177059 / render_slot.sh 9380 / warm_png.py 4566 / stage_writer.py 24443 / README 2303, md5 all match local — src: hatch_gws_cli drive files list parent 1e0TEXKy-fBKf9_tN-rgZLNXl9j_l-8Ix 02:26 EST + md5sum local
2. sha256 p01 75f2cd74, p02 0868cdfe, b021-025.json 86b7d8f9, render_slot 3a63a29b, stage_writer c53a9c39 — src: sha256sum this pass, full list in B021_INPUTS_DRIVE.md
3. Fragment is the wt2 tree VERIFY P1/P2 FAIL was measured on (sz-next 0c361a45) — src: context/units/unit-03/VERIFY.md method line
4. Git binary route impossible, pusher skips non-UTF8 — src: row 34065 report / pusher.py plan_batch
