# REVIEW-CTX-AUD-B106 — reviewer REVIEW-CTX-AUD-B106-RW — 18:46–18:51
Worker CTX-AUD-B106 (row 2363, B106, AUD). Block written first (provisional = report counts), confirmed by verification; no amend needed.
Method: re-extracted cut audio 714–736 s from review-cut-2e35928.mp4 (16 kHz mono), independent faster-whisper base.en word-timestamp run (whisper-venv), ffmpeg ebur128.

1. Speech 720.78→725.02 ("Take" start → "money." end) — OK (my run: 720.78 / 725.02, identical).
2. "bank." 721.44–721.72 — OK (identical).
3. Sentence pause 0.98 s (721.72→722.70, "bank." → "On") — OK (identical).
4. Pace ~5.8 syll/s — OK. My syllable count per word: Take1 the1 word1 bank1 On1 its1 own1 you1 might1 pic-ture2 a1 place1 where1 you1 keep1 your1 mon-ey2 = 19. Speech-only 4.24 − 0.98 = 3.26 s → 5.83 syll/s, above the 4.8–5.4 band (re-take question for clone pass, never time-stretch).
5. 4.7 s voiceless gap before B107 "Meet" at 729.70 — OK (725.02→729.70 = 4.68 s; next word "Meet" 729.70 in my run).

verified_ok 5 / verified_wrong 0.
Side note (not one of the 5): ebur128 absolute values differ with extraction (my 16 kHz mono windows 720.78–725.02 = −21.8 LUFS, 725.2–729.5 = −48.3 LUFS vs worker −18.9 / −43.6); the qualitative finding (speech span vs near-silent gap) holds, but the music_duck bullet's absolute LUFS numbers stay raw until measured on the full-band stereo mix with stated settings.

playbook fix: AUD playbook should require loudness rows to state extraction settings (sample rate, channels, exact window) so ebur128 numbers are reproducible across reviewers.
