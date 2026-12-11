# CTX-AUD-B075 — B075 AUD (ARC-9) — ravi — start 18:46 end 18:50
- Added AUDIO section + 10-row table to context/B075.md: B075 in ChatGPT's cut at 481.92–486.20 s (pauses 0.28/0.25 s; 0.38 s gap from B074 ⚠ PACING, 1.01 s gap to B076 ✓).
- Cut narration = final_script B075 text verbatim → grounded "A vessel made to travel on water…" line not live here (gaps[grounded] closed for audio). B075a ("So even inside one category…") is NOT in the cut: B075 runs straight into B076 "We can read the house map…" @487.21.
- Pulses: steps 482.62, sport 484.38, transport 485.48 (gaps 1.76/1.10 s); "boats" not pulsed (only arrows on screen). Labels sport/transport appear ~1.4/~1.0 s before the words.
- Pace from own count: 21 syl / 3.75 s speech-only = 5.60 syl/s → FAST vs 4.8–5.4 (OPEN). final_script.json start 507.99 is −26.07 s off. Bed −48.7..−52.2 dB in pauses vs −19.4 dB speech; no SFX. Takes R-104/R-105 not opened = gap.
STATS new_items=12 sourced_items=12 events_added=10 gaps_closed=1 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. silencedetect −35 dB d=0.2 on cut 474–502 s: silences 481.54–481.92, 483.54–483.82, 484.85–485.09, 486.20–487.21 — src: ~/workspace/section-zero/polish/review-cut-2e35928.mp4
2. faster-whisper base.en on cut 479–496 s: "The"@481.94, "steps"@482.64, "sport,"@484.40, "transport."@485.50–485.84, "We"@487.04 (B076 text follows) — src: review-cut-2e35928.mp4
3. final_script.json B075 start 507.99, syl 21, speech 4.7, src "est>cut", same text — src: plans/.sz_jobs_base/jobs/P062-full-video/final_script.json:723–730
4. Frames fps=2 481.5–487.0: arrow fans 481.5–482.5; "sport" label faint 483.0, clear 483.5; "transport" + "house" + "boatness" labels by 484.5; reduced to 5 single arrows by 484.0 — src: review-cut-2e35928.mp4 ffmpeg tile
5. volumedetect: 481.92+5.0 −19.4 dB; 483.56+0.24 −50.4; 484.86+0.22 −48.7; 486.25+0.90 −52.2 dB — src: review-cut-2e35928.mp4
