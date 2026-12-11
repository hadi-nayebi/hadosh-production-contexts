# CTX-CLK-B042 — CLK pass, B042 (ARC-4), row 2347 — start 18:42 end 18:44
- Pasted 7 rows into context/B042.md ## CLOCK (above ## STABLE): waveform voice start/end, CLOCK.md defect, derived green/ring times, film shell times, cut→film delta, ARC tag.
- Cut voice by waveform 271.87–273.56 s (CLOCK.md says 271.54–273.46: ASR "Look" 0.33 s early). final_clock "42" 271.833 is within 0.04 s → OPEN-1 (which anchor) closed in favour of final_clock.
- B042 NOT live; film from local TEMP shell F5 b041-045.json: voice 285.288–287.727 → delta +13.42 s start / +14.17 s end (shell take 0.75 s longer than cut).
STATS new_items=7 sourced_items=7 events_added=4 gaps_closed=1 duplicates=0 playbook_defects=1 json_writes=0 plan_ready=no
playbook defect: CLOCK.md (CLK-ALL ASR +0.10) can be 0.3 s+ early on a soft "L" onset — CLK rows must confirm voice start by RMS waveform scan, not ASR alone (B042: 271.54 vs 271.87).
CLAIMS:
1. Cut RMS (10 ms) ≤34 to 271.85, 837 at 271.87, 12,499 at 271.92 — src: ffmpeg -ss 270.5 -t 4 -ac 1 -ar 16000 polish/review-cut-2e35928.mp4
2. CLOCK.md:12 B042 271.54 / 273.46, "Look" 271.44 → "cutter," 273.36, final_clock 271.833 (+0.29) — src: context/CLOCK.md:12
3. final_clock.json "42" = 271.8333–274.0667 — src: ~/workspace/section-zero/assets-intake/review/final_clock.json key "42"
4. F5 shell B042 beat 285.088–287.977, voice-b042 [285.287591, 287.727341], TEMP true — src: plans/jobs/F5/wt/system/scenes/section-zero/b041-045.json beats[id=B042], audio_runs.audio-9
5. words.json [271.44,271.96,"Look"], [273.16,273.36,"cutter,"], next [273.96,274.2,"this"] — src: plans/jobs/CLK-ALL/words.json
