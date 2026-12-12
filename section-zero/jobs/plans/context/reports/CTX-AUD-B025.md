CTX-AUD-B025 B025 AUD observe 2026-12-11 21:25-21:33 EST. Pasted into context/B025.md FIRST: ## AUDIO 11 rows, ## SOURCES READ 5 rows, CLOCK measured row, 1 PROPOSED idea (ARC-3), 2 GAPS rows, PASSES line.
Method: 10 ms RMS scan of review-cut-2e35928.mp4 148-168, fixed -35 dB, -40 dB cross-check (edges agree <=0.06 s), pause >=0.2 s; ASR segment text only to identify lines, never for times.
Finding: B025 cut speech 150.89-158.08, 36 syl/5.55 s = 6.5 syl/s (above 4.8-5.4 band), gaps 1.06 s before / 0.90 s after (in PACING band), comma pauses 0.32/0.33 s (below band), density 77%, 225 wpm. Neighbour conflict: B026 actually starts 158.98, 166.10 is B027 (B026.md needs correcting pass).
STATS new_items=19 sourced_items=19 events_added=0 gaps_closed=1 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. B025 cut speech 150.89-158.08 in 4 segments 150.89-152.19 / 153.18-154.23 / 154.55-156.51 / 156.84-158.08 — src: review-cut-2e35928.mp4 10 ms RMS scan -35 dB (-40 dB edges within 0.06 s), pause >=0.2 s
2. Line is 36 syllables (9 + 27 word-by-word in B025.md AUDIO) = final_script syl 36, pace 6.5 syl/s over 5.55 s speech — src: .sz_jobs_base/jobs/P062-full-video/final_script.json id B025 + cut scan; band knowledge/PACING.md rule 9
3. Gaps 1.06 s before (149.83-150.89) and 0.90 s after (158.08-158.98), both in 0.6-1.2 s band — src: cut scan + knowledge/PACING.md rule 1
4. B026 cut speech starts 158.98 ("On the line...") and 166.10 is B027 "Now draw an arrow...", contradicting B026.md onset 166.1 — src: cut scan segments 158.98-165.13 / 166.10-167.96 + ASR segment identification 148-174
5. Scene-time yacht pulse onset 158.380, planned cue 158.210 -> peak 158.360, not a cut time — src: observe/PULSE_ONSETS_B021-035.md:10
