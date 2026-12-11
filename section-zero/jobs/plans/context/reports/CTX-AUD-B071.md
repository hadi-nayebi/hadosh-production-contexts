# CTX-AUD-B071 — B071 AUD (ARC-9) — ravi — start 18:26 end 18:31
- Added AUDIO section + 7-row pulse table to context/B071.md: B071 is in ChatGPT's cut at 453.97–459.34 s (speech 5.37 s, 0.50 s inner pause, 1.03 s gap to B072).
- Pulse candidates: homes 454.68, arrows 455.64, direction 457.34 (stress ≈457.45 est) → pulses ~20 ms earlier, all ≥0.5 s apart.
- final_script.json start 479.29 ("est>cut") is wrong by −25.32 s; calculator-beats.json key 71 is a different (language-space) line → numbering mismatch flagged.
- No B071 clone/Ravi take found (R-104/R-105 have none); pace 5.54 syl/s excluding pause (slightly above 4.8–5.4) OPEN. Music bed −49..−59 dB in pauses vs −17.8 dB speech; no SFX. HOLD doc R-012 not read (Drive only) = gap.
STATS new_items=13 sourced_items=13 events_added=7 gaps_closed=1 duplicates=0 playbook_defects=1 json_writes=0 plan_ready=no
(playbook defect: CTX.md AUD line points B071 to calculator-beats.json R-140, but its key 71 is old numbering = a different line.)
CLAIMS:
1. Cut audio 450–465 s, silencedetect −35 dB d=0.2: silence ends 453.965 (voice start), silence 455.086–455.590, silence starts 459.337 (voice end), next speech 460.362 — src: ~/workspace/section-zero/polish/review-cut-2e35928.mp4
2. faster-whisper base.en words in the cut: "homes."@454.68, "arrows"@455.64, "direction"@457.34, text = "Pull back from the homes. Their arrows draw together again and the direction they share comes back into view." — src: review-cut-2e35928.mp4 450–465 s
3. final_script.json id B071 has start 479.29, src "est>cut", same text — src: plans/.sz_jobs_base/jobs/P062-full-video/final_script.json lines 683–691; the cut at 470–481 s says B073/B074 (cutter / patrol) instead
4. calculator-beats.json /71/line = "Start from the English map. As we pull back, we can give other languages room for their own maps." — src: ~/workspace/section-zero/assets-intake/overlay/calculator-beats.json
5. RMS: 452.4+1.5 s −49.6 dB, 455.10+0.45 s −58.7 dB, 459.40+0.9 s −52.8 dB, 456.0+2.5 s (speech) −17.8 dB — src: review-cut-2e35928.mp4 ffmpeg astats
