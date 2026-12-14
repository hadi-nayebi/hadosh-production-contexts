# CTX-CLK-B007 row 1880 producer report
STATS: clock_rows=4 gaps_opened=1 gaps_closed=0 json_writes=0 grep_pass=5
CLAIMS:
- cut voice 24.05-30.72, 10ms RMS -35dB on review-cut-2e35928.mp4 22-34s; -40dB sustained same, blips 23.97-23.99 / 30.81-30.82; mid pause 26.46-26.83
- final_clock "7" 23.900-31.333 (assets-intake/review/final_clock.json); CLOCK.md:12 RMS 24.06/30.71 within one window
- film beat 23.9-33.478, placeholder speech 23.57-31.50 (unit-01 groundtruth TIMELINE.md:107-108, b006-010 fragment)
- film-cut offsets: beat start 0.00, beat end +2.145; voice -0.48/+0.78
- OPEN gap: CLOCK.md ASR end 30.88 vs RMS offset 30.72 (0.16s tail) in plans/context/B007.md GAPS
