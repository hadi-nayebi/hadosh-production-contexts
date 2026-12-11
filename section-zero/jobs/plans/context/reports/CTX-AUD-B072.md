# CTX-AUD-B072 — B072 AUD (ARC-9) — ravi — start 18:40 end 18:43
- Added AUDIO section (11-row table) + 3 PROPOSED rows to context/B072.md: B072 in ChatGPT's cut at 460.36–467.42 s (7.06 s, pauses 0.31 + 0.44 s), 1.02 s after B071, 1.32 s before B073.
- Pulses: homes 461.88, direction ≈464.93 (stress est), origin 466.12, boats 466.92 — gaps 3.05/1.19/0.80 s; objects confirmed on cut frames 461.9 (house bundle + "house" label) and 466.9 (origin + coloured boat arrows + "boatness" label).
- Pace 34 syl / 6.31 s = 5.39 syl/s (in band, top edge). Bed −49 dB in pauses vs −18.2 dB speech; no SFX.
- final_script.json start 486.19 is −25.83 s off the cut (B071 −25.32) → offset grows ~0.5 s per beat; no B072 clone/Ravi take found. HOLD doc R-012 (Drive) not read = gap.
STATS new_items=14 sourced_items=14 events_added=9 gaps_closed=1 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. Cut audio 458–476 s silencedetect −35 dB d=0.2: silence ends 460.362 (voice start), silences 461.168–461.478 and 463.466–463.908, silence 467.415–468.734 (voice end / B073 start) — src: ~/workspace/section-zero/polish/review-cut-2e35928.mp4
2. faster-whisper base.en words: "homes"@461.90, "direction"@464.84, "origin"@466.14, "boats."@466.94; text = final_script B072 text — src: review-cut-2e35928.mp4 458–476 s
3. final_script.json id B072: start 486.19, src "est>cut", syl 35, speech 7.5, dur 8.3 — src: plans/.sz_jobs_base/jobs/P062-full-video/final_script.json line 693
4. Frame 466.9 s shows yellow "house" arrow + origin lower-left + blue/yellow/pink/green arrow bundles with "boatness" label; frame 461.9 s shows tight yellow bundle under "house" — src: review-cut-2e35928.mp4 ffmpeg -ss
5. RMS: 467.5+0.9 s −49.1 dB, 463.5+0.35 s −49.9 dB, 464.2+2.5 s −18.2 dB — src: review-cut-2e35928.mp4 ffmpeg astats
