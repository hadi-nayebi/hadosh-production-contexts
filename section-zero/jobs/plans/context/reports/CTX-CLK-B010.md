# CTX-CLK-B010 row 1883 — producer report

## STATS
- Fresh 10 ms RMS scan review-cut-2e35928.mp4 40-53s fixed -35dB: B010 runs 44.14-46.23 + 46.79-48.31 (pause 0.56s); -40dB 44.14-46.24 + 46.78-48.31, same span 44.14-48.31.
- Live fragment b006-010.json beats[B010] 46.112-50.812, voice-10 clip 46.0567-50.8117; neighbours B009/B011 CLOCK checked; final_clock #10 43.967-48.667.
- Output 4 CLOCK rows in B010.md, grep pass: CTX-CLK-B010 = 5 incl. 1 non-blocking gap opened. json_writes=0, no GitHub.

## CLAIMS
- Cut authority ASR 44.34-48.32 CLOCK.md:15, RMS onset 44.14 offset 48.31 (this scan agrees exactly).
- Film-cut window offset +2.145s at both ends (= B009/B011); clip-vs-cut-voice +1.92s start / +2.50s end, window shift is not a speech shift.
- Neighbours: B009 ends 43.26 (gap 0.88s), B011 starts 49.05 -35dB / 48.98 -40dB (gap 0.74/0.67s).
- counts: sourced=4 gaps_closed=0 gaps_opened=1 json_writes=0
