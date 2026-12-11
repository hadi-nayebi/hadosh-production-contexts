# CTX-AUD-B077 — B077 AUD (ARC-9) — ravi — start 18:47 end 18:53
- Added SOURCES READ + AUDIO section (8 rows) + 5-row pulse table + 2 OPEN gaps to context/B077.md: B077 in cut 494.10–499.89 s (speech-only 4.87 s, pauses 0.50 + 0.42 s; gaps 1.01 s before, 1.16 s after ✓ PACING).
- Pace 28 syl (script 27) / 4.87 s = 5.75 syl/s ⚠ above 4.8–5.4. Cut narration = final_script text verbatim → grounded "Models start with pieces of text called tokens…" line is not live here.
- final_script start 525.59 → offset −31.49 s (B078 −31.44).
- Sync defect: "wood" label 499.0 (word ~498.1–498.4), "brick" label 500.0 (word 498.93), "stone" never drawn through 502.5 → kept pulses wood 498.28, brick 498.91; stone dropped until an arrow exists. Bed −47..−51 dB in pauses vs −18.1 dB speech; no SFX.
STATS new_items=10 sourced_items=10 events_added=5 gaps_closed=1 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. Cut 485–502 s silencedetect −35 dB d=0.2: silence 493.09–494.10, 495.25–495.75, 498.52–498.94, 499.89–501.05 — src: ~/workspace/section-zero/polish/review-cut-2e35928.mp4
2. faster-whisper base.en 486–501: "The materials set them apart. Follow those small differences and we find directions for wood, brick and stone." (brick@498.76, stone@499.40) — src: review-cut-2e35928.mp4
3. final_script.json B077 start 525.59, syl 27, src "cut" — src: plans/.sz_jobs_base/jobs/P062-full-video/final_script.json:753–761
4. Frames fps=2 493.5–502.5: house thumbnails to ~497.0; "wood" label first 499.0; "brick" faint 500.0; no "stone" label/arrow — src: review-cut-2e35928.mp4 ffmpeg tiles
5. volumedetect: 494.1+4 −18.1 dB; 493.1+0.9 −50.9; 495.3+0.4 −46.8; 498.55+0.35 −49.0 dB — src: review-cut-2e35928.mp4
