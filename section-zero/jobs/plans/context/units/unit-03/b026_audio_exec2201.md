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
