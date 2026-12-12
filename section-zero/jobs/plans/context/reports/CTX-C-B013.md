# CTX-C-B013 report
start 20:59 end 21:01 EST. Cut frames 59.0-67.5 every 0.5s + frame-diff 58.5-67.5 + 10ms level scan 55-70s (-35/-40dB). No PICTURE/code exists for B010-B020 (SOURCE_MAP.md:8), so rows are NEW cut observations, no prediction check.
Key: arithmetic first (brass rule 0-4 at 59.0-59.7, second copy extends to 0-8 at 60.1-60.8, hold to 62.4), boats after (galleon 62.5, yacht 63.7, canoe 65.1 unmentioned), trade lift 66.0 = B014 edge; no twice token/pulse/camera move in cut. Clock conflict OPEN (OBS 59.51 vs speech 58.46 vs final_script 62.17).
STATS new_items=11 sourced_items=11 events_added=8 gaps_closed=0 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. Brass rule lands 0-4 at cut 59.0-59.7 — src: review-cut-2e35928.mp4 frames 59.0/59.5 + frame-diff 0.64-1.60
2. Second rule copy extends span to 0-8, seam at 4, 60.1-60.8 — src: cut frames 60.0/60.5/61.0 + frame-diff
3. Galleon drops above 8 at 62.5-63.0, yacht above 4 at 63.7-64.2 — src: cut frames 62.5-64.0 + frame-diff
4. Canoe drops above 2 at 65.1-65.5 though unmentioned in B013; trade lift 66.0 — src: cut frames 65.0-66.5 + frame-diff
5. Cut speech groups 58.46-58.91/59.69-60.70/61.28-62.88/63.49-63.83/65.18-66.54 conflict with OBS span 59.51-66.81 — src: level scan 55-70s + observe/OBS_values-vs-directions.md:13
