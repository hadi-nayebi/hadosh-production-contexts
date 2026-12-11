# CTX-AUD-B073 — B073 AUD (ARC-9) — ravi — start 18:42 end 18:45
- Added AUDIO section + 10-row table to context/B073.md: B073 in ChatGPT's cut at 468.73–473.69 s (two inner pauses 0.37/0.39 s, 1.32 s gap from B072, 2.56 s gap to B074 at 476.25).
- Pulses: houseboat 468.74, homes 469.84, cutter 470.76, step 472.92 (gaps 1.10/0.92/2.16 s); second "cutter" and "purpose" not pulsed.
- Pace from own syllable count: 26 syl / 4.20 s = 6.19 syl/s → FAST vs 4.8–5.4 (OPEN, re-take at band, no stretch).
- final_script.json B073 start 494.49 (tagged "cut") is −25.76 s off; music bed −48.6..−53.9 dB vs −20.6 dB speech; no SFX; no clean B073 take locally.
STATS new_items=14 sourced_items=14 events_added=10 gaps_closed=1 duplicates=0 playbook_defects=1 json_writes=0 plan_ready=no
(playbook defect: final_script.json `src: "cut"` tag is untrustworthy here too — B073 is tagged "cut" yet 25.76 s off; AUD line should say "measure from cut audio always".)
CLAIMS:
1. silencedetect −35 dB d=0.2 on cut 458–490 s: silence end 468.734, silences 470.378–470.751 and 472.087–472.479, silence 473.689–476.252 — src: ~/workspace/section-zero/polish/review-cut-2e35928.mp4
2. faster-whisper base.en (whisper-venv) on cut 466–478 s: "houseboat"@468.76, "homes."@469.86, "cutter"@470.78, "cutter"@472.78, "step"@472.94, "point?"@473.28–473.56 — src: review-cut-2e35928.mp4
3. final_script.json id B073 start 494.49, src "cut", text "The houseboat pointed us toward homes. The cutter has a different purpose. Where does the cutter's step point?" — src: plans/.sz_jobs_base/jobs/P062-full-video/final_script.json lines 703–711
4. Frames 469.0 (yellow "house" arrow + "boatness" label, blue step at white tip), 471.0 (labels gone, blue steps), 473.0 (reframed, blue steps up) — src: review-cut-2e35928.mp4 ffmpeg -ss
5. astats RMS: 467.5+1.1 −49.46, 470.40+0.33 −48.60, 472.12+0.33 −53.95, 473.8+2.3 −51.43, speech 469.0+4.5 −20.55 dB — src: review-cut-2e35928.mp4
