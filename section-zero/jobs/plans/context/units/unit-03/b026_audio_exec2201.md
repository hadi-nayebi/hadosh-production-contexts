# B026 audio slice — exec2201-1213 (22:01 EST, row 28137 AUDIO-U03-B026-RAVI, dl22:25)

Defect-diff first (s141 existing-take-before-generate, r-420): row says generate Ravi take;
finding: a Ravi take ALREADY EXISTS — plans/context/audio/onsets/B026.json clip voice-026
voices.ravi asset ravi-b026 src assets/voice/lines/placeholder-ravi/B026_size-and-history.wav.
Generating a second TTS take would duplicate it. Remaining step is the staging swap
clone->ravi-b026 in system/scenes/section-zero/b026-030.json via stage_writer enqueue;
no stage spool on Noema VM (hidden_files/stage absent, checked 22:03 EST).

Code-computed from onset table: words=23, ASR sequence == locked text modulo punctuation
(TRANSCRIPT_LOCKED_ALL.md:43, onset locked_text identical), incl. 'compare both' with NO
'in' — the clone defect ('compare in both', row 28137) is absent in the Ravi take. min p=0.922.
Span 0.768->7.188s dur=6.420s pace=23/6.420=3.583 w/s (named, ear gate decides).
NEW GAP: lead=0.768s and speech end 7.188s exceeds beat dur 7.100s by 0.088s (tail=-0.088);
staging swap must shift clip earlier (clip_start_local 0.713 -> lead ~0.25 gives end ~6.67,
tail ~0.43) or extend pause_after_s; do not swap at current offset blindly.
Sentence gap size.->On =0.54s; other gaps <=0.32s. Voices: ravi only, zero clone in take.
NOT claimed: staging swap landed, validator 0, loudness vs neighbours, ear/music/live —
owner ravi-stage enqueue dl22:25, live proof dl23:00. Clone re-take parked FINAL-RUN row 28177.
Check: grep exec2201-1213 plans/context/units/unit-03/b026_audio_exec2201.md plans/jobs/ctx/28137.md >=1 each AT POST-COMMIT HEAD.

## Redo checks b026-ravi-r-1213 (2026-12-14 02:33 EST, row AUDIO-U03-B026-RAVI-R)
Loudness (ffmpeg loudnorm input_i, staged takes): B025 ravi -20.19 LUFS, old B026 ravi
-20.53 (sha256 0bb18a0b), B027 ravi -20.36; deltas -0.34/-0.17 dB, within +/-1 dB, no gain fix.
Pace old take: 27 syl / 6.420 s span = 4.21 syl/s, below 4.8-5.4 band -> Ravi retake
(never clone, FINAL-RUN): tts speed 135 exact locked text, lead trimmed to 0.055 s,
loudnorm linear to neighbours, 192 kHz mono pcm_s16 like neighbours. New take
sha256 d081296d, dur 5.828 s, speech 0.055->5.675 s span 5.620 s, pace 27/5.620 =
4.80 syl/s (in band), loudness -20.40 LUFS TP -2.00 (vs B025 -0.21 dB, B027 -0.04 dB).
Staging: stage_writer enqueue 1797233575899-AUDIO-U03-B026-RAVI-R, spool sha d081296d
!= base 0bb18a0b, rel system/scenes/assets/voice/lines/placeholder-ravi/B026_size-and-history.wav;
clip at 0.195 unchanged, lead stays 0.25, tail grows (shorter take, no overlap risk).
NOT claimed: ASR on new take (no faster-whisper on VM; words = exact TTS input, sentence
gap 2.377->2.689 s), onset table regen for new take, ear/music/live, staging landed
(enqueued only). Check: grep b026-ravi-r-1213 in this file + row >=1 each.
