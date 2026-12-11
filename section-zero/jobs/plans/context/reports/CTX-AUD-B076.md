# CTX-AUD-B076 — B076 AUD (ARC-9) — ravi — start 18:47 end 18:50
- Added AUDIO section (7 bullets) + 6-row pulse table + 1 PROPOSED sync note + 1 OPEN gap to context/B076.md: B076 in ChatGPT's cut at 487.21–493.09 s; gaps 1.01 s before (B075) and 1.01 s after (B077) ✓ PACING.
- Cut narration = final_script text verbatim ("We can read the house map… direction for house."), not the grounded "Most people think of a boat…" line → gaps[grounded] closed.
- Pace from own count: 27 syl / 5.18 s speech-only = 5.21 syl/s ✓ band. final_script.json start 518.69 is −31.48 s off.
- Pulses kept: house 487.72, timber cabin 489.38, stone manor 490.62, house 492.54 (min 1.24 s apart); map/direction dropped (<0.5 s, same object). Defect: cabin icon only fading in at its mention (full at 490.0), both icons appear together → OPEN + PROPOSED raw. Bed −51/−52 dB vs speech −19.1 dB; no SFX.
STATS new_items=10 sourced_items=9 events_added=6 gaps_closed=1 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. silencedetect −35 dB d=0.2 on cut 481–502 s: silences 486.204–487.209, 488.969–489.346, 490.182–490.497, 493.095–494.097 — src: ~/workspace/section-zero/polish/review-cut-2e35928.mp4
2. faster-whisper base.en: "house"@487.74 "map"@487.94 "timber"@489.40 "cabin"@489.58 "stone"@490.64 "manner(manor)"@490.86 "direction"@491.98 "house."@492.56–492.78; B077 "The"@493.80 — src: review-cut-2e35928.mp4 481–502 s
3. final_script.json id B076 text "We can read the house map the same way. A timber cabin and a stone manor both share the direction for house.", syl 27, start 518.69, src "cut" — src: plans/.sz_jobs_base/jobs/P062-full-video/final_script.json:743–750
4. Frames fps=2 487.0–493.5: house/patrol/sport/transport/boatness labels at 487.0–488.0, gone 489.0; cabin+manor icons faint 489.4–489.5, full 490.0; house fan glyph from 490.5, "house" label at 492.6 — src: review-cut-2e35928.mp4 ffmpeg tile + -ss 489.4/492.6
5. volumedetect: 487.25+5.8 −19.1 dB; 486.25+0.9 −52.2 dB; 493.15+0.9 −50.9 dB — src: review-cut-2e35928.mp4
