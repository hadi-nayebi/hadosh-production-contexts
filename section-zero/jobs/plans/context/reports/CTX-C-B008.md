# CTX-C-B008 B008 C 2026-12-11 20:56-20:59 EST
Cut frames 31.0-36.5 every 0.25s + frame-diff + 10ms audio scan (-35/-40dB). Voice 31.48-35.62; clearing/book-close 32.9-33.5; empty table 33.5-35.25; tray arrives 35.43-35.75 after line; B009 push 36.60. Key: 30.667-35.3 tray times in file are oned clock, not cut/live.
STATS new_items=14 sourced_items=14 events_added=9 gaps_closed=0 duplicates=0 playbook_defects=1 json_writes=0 plan_ready=no
CLAIMS:
1. cut voice 31.48-35.62 -35dB — src: review-cut-2e35928.mp4 10ms scan this pass
2. final_clock 8 = 31.333-36.433 — src: assets-intake/review/final_clock.json key "8"
3. oned sentence-08 firstFrame 920 frameCount 139 — src: assets-intake/oned/timeline.json:522-526
4. tray appears 35.43-35.75, held to 36.5 — src: cut frame-diff spike 35.43 + frames 35.5/35.75 this pass
5. book closed/sign gone/CRT swap by 33.5, empty centre to 35.25 — src: cut frames 33.5-35.25 this pass
