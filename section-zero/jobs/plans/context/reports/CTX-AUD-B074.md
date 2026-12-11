# CTX-AUD-B074 — B074 AUD (ARC-9) — ravi — start 18:44 end 18:47
- Added AUDIO section + 12-row table + 4 PROPOSED bullets + 1 OPEN gap to context/B074.md: B074 in ChatGPT's cut at 476.25–481.54 s (pauses 0.32/0.44 s; 2.56 s gap from B073; 0.38 s gap to B075 at 481.92 — below PACING 0.6–1.2 s).
- Live cut narration = final_script.json text ("At the same starting point… explains the difference."), not the grounded "barco" line → half of gaps[grounded] closed.
- Pulses: starting point ≈476.60, cutter ≈477.76 (1.16 s apart); step (<0.5 s, same arrow), patrol (no on-screen tag), job/difference (abstract) not pulsed.
- Pace from own count: 23 syl / 4.53 s speech-only = 5.08 syl/s → in band 4.8–5.4. Music bed −51.4 dB vs speech −20.5 dB; no SFX. final_script.json start 502.09 is +25.84 s off.
STATS new_items=16 sourced_items=16 events_added=12 gaps_closed=1 duplicates=0 playbook_defects=1 json_writes=0 plan_ready=no
(playbook defect: same as B073 — final_script.json starts unreliable (B074 tagged "est>cut", +25.84 s); AUD line should say "measure from cut audio always".)
CLAIMS:
1. silencedetect −35 dB d=0.2 on cut 473–489 s: silence end 476.252; silences 477.407–477.728, 479.516–479.963; silence 481.541–481.925 — src: ~/workspace/section-zero/polish/review-cut-2e35928.mp4
2. faster-whisper base.en on cut 474–490 s: "starting"@476.62, "point,"@476.88–477.30, "cutter's"@477.78 (conf 0.50), "step"@478.14, "patrol,"@478.92–479.18, "difference."@480.90–481.16, B075 "The"@481.94 — src: review-cut-2e35928.mp4
3. final_script.json id B074 text "At the same starting point, the cutter's step points toward patrol. Its job explains the difference.", syl 23, start 502.09, src "est>cut" — src: plans/.sz_jobs_base/jobs/P062-full-video/final_script.json lines 713–720
4. Frames 476.5 and 478.0 show a blue arrow labelled "cutter" in the arrow fan; 479.5 label gone, no patrol tag; 481.0 no named object — src: review-cut-2e35928.mp4 ffmpeg -ss
5. astats RMS: 474.0+2.0 −51.39 dB, speech 476.25+4.2 −20.47 dB — src: review-cut-2e35928.mp4
