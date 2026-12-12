CTX-AUD-B050 B050 AUD observe 21:27-21:31 EST. Rows pasted FIRST into context/B050.md ## AUDIO (+PROPOSED x2, GAPS, PASSES).
Measured: 10ms RMS scan review-cut 310-330s, fixed -35dBFS, -40 cross-check, pause>=0.20s; voice46.wav scan.
Speech 317.91-319.46 / pause .45 / 319.91-320.69 / pause .23 / 320.92-323.49; gaps 2.53s before, 1.70s after; 28 syll, 5.0 syl/s span; density 67%, 173wpm.
Conflict: CLOCK whisper onset 317.62 is ~0.29s before waveform speech 317.91 (take placement 317.773+0.14) - pulses must use waveform.
STATS new_items=14 sourced_items=14 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. Speech segments/pauses above - src: level scan review-cut-2e35928.mp4 310-330s -35/-40dBFS
2. voice46.wav 6.00s speech 0.14-5.72 placed 317.773 ncc0.985 - src: assets-intake/INTAKE.md:236; ffprobe+scan
3. Whisper onset 317.62 vs waveform 317.91 conflict - src: context/CLOCK.md:20; INTAKE.md:236
4. Gaps 2.53/1.70s exceed 0.6-1.2 band, need why tags - src: level scan; knowledge/PACING.md rules 1/5/6
5. Pulse anchors speed~318.40 above~321.70 below~323.09 - src: assets-intake/computer/review-word-timing.json beat 46
