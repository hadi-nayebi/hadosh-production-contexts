CTX-AUD-B028 B028 AUD observe 2026-12-14 03:30 EST. Pasted into context/B028.md FIRST: ## AUDIO 7 new rows (8 pass CTX-AUD-B028 incl. GAPS line), 1 GAPS opened.
Method: 10 ms RMS scan of review-cut-2e35928.mp4 165-180 s, 16 kHz mono, fixed -35 dB, -40 dB cross-check (edges move <=0.02 s), pauses >=0.2 s; neighbours B027/B029 AUDIO+CLOCK read first.
Finding: cut voice 170.18-175.83, segments 170.18-171.64 / 172.13-174.02 / 174.47-175.83, pauses 0.49+0.45 s, speech 4.71 s density 83%, 26 syl = 5.52 syl/s just above 4.8-5.4 (all excess in s1 6.85; gap opened to verify s1 wording/take), gaps 1.69 before / 1.34 after matching B027/B029, live AR-rows pulse peak +105 ms vs stressed onset, decision delete.
STATS new_items=8 sourced_items=8 events_added=0 gaps_closed=0 gaps_opened=1 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. B028 cut segments 170.18-171.64 / 172.13-174.02 / 174.47-175.83 at -35 dB (-40 dB edges within 0.02 s), pauses 0.49 and 0.45 s, speech 4.71 s — src: review-cut-2e35928.mp4 10 ms RMS scan this pass + context/CLOCK.md:33
2. 26 syllables word by word (10+9+7), pace 5.52 syl/s over 4.71 s speech, above 4.8-5.4 band; per sentence 6.85/4.76/5.15 — src: units/unit-03/TRANSCRIPT_LOCKED.md:18 + cut scan
3. Gaps 1.69 s before (168.49-170.18) and 1.34 s after (175.83-177.17), matching B027/B029 AUDIO rows — src: cut scan + context/B027.md ## AUDIO + context/B029.md ## AUDIO
4. Live AR-rows pulse peak 177.46 vs stressed onset 177.355 = +105 ms, outside -40..0 ms, decision delete — src: observe/PULSE_ONSETS_B021-035.md:11
5. Gap levels -52.1 dB before / -49.5 dB after, speech frame max -9.2 dB — src: cut scan this pass
