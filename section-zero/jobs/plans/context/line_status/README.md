# Line status refresh (2026-12-19 22:15 EST)
Root cause of staleness: assets refresh_loop was finite (80 cycles) and died silently; pdf_line had no refresher and no owner rule.
Fix: named owner per line rewrites on change (assets_line/ASSET_BRIEF.md, pdf_line/BUILDER_BRIEF.md + REVIEWER_BRIEF.md in goal hidden_files); indefinite singleton refresh_loop.sh (flock + heartbeat) reruns both status_update.py every ~3 min as backstop. Both refreshers lock + atomic-write; counts/hashes recomputed from disk, never hand-edited.
Live files: goal hidden_files/assets_line/STATUS.json + pdf_line/STATUS.json. Copies here are the 22:15 snapshot + the refresher code, landed so the fix survives.
