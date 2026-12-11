# CTX-AUD-B081 — B081 AUD (ARC-10) — ravi — start 18:45 end 18:48
- Added AUDIO section (7 rows) + 6-row pulse table + 1 OPEN gap to context/B081.md: B081 in ChatGPT's cut at 523.48–529.43 s; edge gaps 2.16 s before, 1.40 s after ⚠ PACING.
- Cut narration = final_script line verbatim ("Wood and stone come from nature…"), so grounded "text calculator" line is not live here (gaps[grounded] closed).
- Pace 23 syl / 4.71–4.84 s speech-only = 4.75–4.88 syl/s (at the 4.8 floor). final_script start 560.66 is off by −37.18 s (−31.44 at B078; still growing).
- Pulses: wood 523.50 + stone 524.08 KEEP (ray labels visible); houses/bricks/size/speed DROP in cut — ray labels gone by 525.0 and group tags land ~2 s after their words (SYNC defect, OPEN). Bed −45..−51 dB in gaps vs −20.1 dB speech; no SFX.
STATS new_items=10 sourced_items=9 events_added=6 gaps_closed=1 duplicates=0 playbook_defects=1 json_writes=0 plan_ready=no
(playbook defect: offset final_script→cut is not 25–31 s; at B081 it is −37.18 s — brief must say "measure per beat".)
CLAIMS:
1. Cut 505–550 s silencedetect −35 dB d=0.2: silence 521.317–523.476, 526.903–527.179, 529.429–530.830; voice-band (300–3400 Hz, 10 ms, −35 dB) speech ON 523.52, pauses 525.12–525.55 + 526.61–527.25 — src: ~/workspace/section-zero/polish/review-cut-2e35928.mp4
2. faster-whisper base.en 515–555 s: Wood@523.18 stone@523.90 nature.@524.66 houses@525.72 bricks.@526.34 Size@527.16 speed@527.54 things.@528.84–529.28; next "Patrol,"@530.42 — src: review-cut-2e35928.mp4
3. final_script.json B081 text "Wood and stone come from nature. We make houses and bricks. Size and speed give us ways to describe things.", syl 23, start 560.66, src "cut" — src: plans/.sz_jobs_base/jobs/P062-full-video/final_script.json:803–810
4. Frames fps=2 523.0–529.5: wood/stone/brick/house/speed/size ray labels at 523.0–524.0, gone by 525.0; "Found in nature" tag full ~527.0, "Things we make" ~528.5, "Properties" ~529.5 — src: review-cut-2e35928.mp4 ffmpeg tile
5. volumedetect: 523.6+5.6 s −20.1 dB; 521.4+1.8 −47.7; 526.9+0.28 −45.3; 529.5+1.2 −50.8 dB — src: review-cut-2e35928.mp4
