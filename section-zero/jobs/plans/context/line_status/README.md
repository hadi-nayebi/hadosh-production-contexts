# Line status refresh (2026-12-19 22:15 EST)
Root cause of staleness: assets refresh_loop was finite (80 cycles) and died silently; pdf_line had no refresher and no owner rule.
Fix: named owner per line rewrites on change (assets_line/ASSET_BRIEF.md, pdf_line/BUILDER_BRIEF.md + REVIEWER_BRIEF.md in goal hidden_files); indefinite singleton refresh_loop.sh (flock + heartbeat) reruns both status_update.py every ~3 min as backstop. Both refreshers lock + atomic-write; counts/hashes recomputed from disk, never hand-edited.
Live files: goal hidden_files/assets_line/STATUS.json + pdf_line/STATUS.json. Copies here are the 22:15 snapshot + the refresher code, landed so the fix survives.

## Update 2026-12-19 23:41 EST — review_line added
review_line/STATUS.json went 134 min stale: it was the one line refresh_loop.sh
did not refresh, and the loop itself died in the ~23:10 VM restart (heartbeat
23:09 EST, pid gone; assets/pdf STATUS also ageing). Fix: loop restarted
(pid in assets_line/refresh_loop.pid) and now also reruns
review_line/review_status.py every cycle; owner rule added to
review_line/REVIEWER_BRIEF.md (verdict writer rewrites STATUS same run).
review_status.py now also snapshots vb_status U1–U7, plans verdict files, and
jobs-engine instances waiting review, and annotates queue requests with no
review-line verdict with any plans verdict naming them. Copies here:
review_status.py, review_STATUS.snapshot.json, updated refresh_loop.sh.
Live file: goal hidden_files/review_line/STATUS.json.
