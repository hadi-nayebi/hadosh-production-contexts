# CTX-AUD-B032 — B032 audio+pulse (2026-12-14 03:31-03:34 EST)
Rows pasted into context/B032.md FIRST: ## AUDIO 15 pass rows (heading normalized from "## AUDIO (TLDR-2122)", old TLDR rows kept below) + 1 GAPS closed line + PASSES line.
Own 10 ms RMS scan of review-cut-2e35928.mp4 (190-212 s, 16 kHz mono), fixed -35 dB, -40 dB cross-check, pause >=0.20 s. Five sentence segments: S1 196.94-199.43, S2 199.91-201.63, S3 202.32-203.84, S4 204.29-205.84, S5 206.38-207.45. Pauses 0.48/0.69/0.45/0.54 s; gaps in 1.48 s / out 1.01 s. Syllables 13/12/11/10/4 = 50; pace 5.22/6.98/7.24/6.45/3.74 syl/s — cut S2-S4 breach 4.8-5.4 band, cut timing must not transfer to our build (our takes pace differently). Pulse: canoe S1 peak +10 ms (corrected -20 ms, keep, only S1 pulse), kayak +70 ms dropped (<0.5 s spacing), canoe S3 -10 ms removed (capsule), hovercraft no pulse (capsule -0.20 s). Ducked bed in gaps, no SFX in B032.
Verify: grep -c 'pass: CTX-AUD-B032' context/B032.md = 15 (>=3); python3 context/completeness.py --gaps B032 -> counted_gaps=0.
STATS new_items=17 sourced_items=17 events_added=0 gaps_closed=1 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=yes
CLAIMS:
1. Five voice segments S1-S5 cut 196.94-199.43 / 199.91-201.63 / 202.32-203.84 / 204.29-205.84 / 206.38-207.45 at -35 dB — src: review-cut-2e35928.mp4 own 10 ms RMS scan 2026-12-14 + plans/context/CLOCK.md:37
2. Pauses between sentences 0.48/0.69/0.45/0.54 s, only internal >=0.20 s gap S1 0.23 s at -35 dB vanishing at -40 dB — src: same level scan
3. Gaps in 1.48 s (195.46->196.94) / out 1.01 s (207.45->208.46); between-line band 0.6-1.2 s — src: same scan + plans/knowledge/PACING.md rules 1/6
4. Syllables 13/12/11/10/4=50, pace 5.22/6.98/7.24/6.45/3.74 syl/s vs band 4.8-5.4 — src: plans/context/units/unit-03/TRANSCRIPT_LOCKED.md:22 + plans/knowledge/PACING.md rule 9
5. Pulse peaks: canoe +10 ms corrected to -20 ms keep, kayak +70 ms drop, canoe 2nd -10 ms removed, hovercraft capsule 0.20 s before onset — src: plans/observe/PULSE_ONSETS_B021-035.md:15-18 + plans/knowledge/SYNC.md rules 1/6/9
