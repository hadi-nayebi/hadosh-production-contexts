# CTX-AUD-B001 B001 AUD observe 21:17-21:21 EST
10 ms RMS scan of review-cut-2e35928.mp4 0-7 s, fixed -35 dBFS, cross -40, pause >=0.20 s; voice-01.wav same scan; pause-audit rows 1-2.
Voice 0.06-4.85, internal pause 3.36-3.65 (0.29), B002 speech 5.35, end gap 0.50 s (below 0.6-1.2 band), near-silent (median -54 dBFS).
25 syllables word-by-word; pace 5.6 syl/s speech-only (5.2 incl. pause); density 85%; boundary 5.267 vs speech 5.35 resolved; STD clip-gap 0.405 corrected to waveform 0.50.
Rows pasted into context/B001.md ## AUDIO + NEIGHBOURS + PROPOSED ARC-1 + GAPS first.
STATS new_items=16 sourced_items=15 events_added=3 gaps_closed=1 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. Voice span cut 0.06-4.85 s — src: review-cut-2e35928.mp4 10ms scan -35/-40 dBFS
2. Internal pause 3.36-3.65 = 0.29 s — src: same scan; assets-intake/spatial/Section-Zero-pause-audit.csv row 1 (3.35-3.64)
3. End gap 4.85->5.35 = 0.50 s, below band — src: same scan; pause-audit row 2; plans/knowledge/PACING.md:8
4. 25 syllables, 5.6 syl/s speech-only — src: B001.md STABLE narration counted; scan spans; PACING.md:16
5. voice-01.wav 4.895 s speech 0.07-4.84 gap 3.36-3.65 = cut voice unretimed — src: assets-intake/oned/assets/voice-01.wav scan
