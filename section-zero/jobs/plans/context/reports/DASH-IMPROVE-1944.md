# DASH-IMPROVE-1944 (row 59480) producer report — 2026-12-14 19:44 EST

STATS: collector v166 -> v167; snapshot917 -> 918 pushed (gen19:41:58 EST, errors[]); staged read 19:26 head5cd0c38 stale -> read19:41 head4f66fcb stale=false; workers face 110 -> 38 chars; lessons stamp L-854 -> L-862, dashboard_missing L-862 -> applied; ghost6 -> ghost1 (53729); flags opened1 (dash-flag-20261214-1944-1, check20:15).

CLAIMS:
- collect.py _staged_refresh_needed: staging-head change re-reads staged runtime at any read age (was age>15 AND head moved); test_v167 planted PASS.
- Workers face_label = slots/ghost/STATUS only; rows/agents detail stays deep.
- L-862 Dashboard Applied-by row in plans/hq/LESSONS.md; stamp L-862.
- HQ dash-flag-20261214-1944-1 (Dispatcher, 5 ESC dl19:45-19:46 + ghost53729), dashboard-rec-20261214-1944 keep NORMAL, dash-20261214-1944 report — each exactly once in HQ.json.
- Ship efde38b in dashboard git (mirror deferred, reader cap).

consumer-check: python3 hidden_files/dashboard/test_v167.py -> test_v167 PASS; snapshot918 film_pipeline staged_head==staging_head 4f66fcb
