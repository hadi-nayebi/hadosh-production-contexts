# ESC-AUD-PACE-B047-1430 (row 53569) — 2026-12-14 14:44 EST

## STATS
- Before: live B047_ravi.wav 24 syl / 5.122 speech-s = 4.686 syl/s OUT of band 4.8-5.4 (pace_counter.py speech-only, re-measured on work/ag46314-live). Staging already held a speed-88 retake at 5.327 IN (sha256 82e38adc).
- Retake: Ravi TTS speed 105 (88 = 4.740 OUT slow, 95 raw 5.103 but OUT after loudness gain, 115 = 5.703 OUT fast), never time-stretched, no clone. Final 48 kHz pcm_s24le mono, dur 5.308333 s, speech window [0.085, 5.170], pace 24 / 4.599 = 5.219 syl/s IN (measured on final gained file).
- Loudness matched to prior staging take: LUFS -20.64, TP -1.43 dB. sha256 aa1a4db0926f9a84d9fe4a75b78b0e3012c028ebe86236bc9f4d7152e7c35754.
- ASR faster-whisper base.en and small.en (beam 5): both "Where could its arrow go? There's no direction left in this room that's perpendicular to all three." word-exact vs locked line.
- Stage queue 1797277432969-ESC-AUD-PACE-B047-1430, 2 files, based 2, --base-from work/53569/pristine (unit-04.json based on queued B043 copy e33a0e41). Spool != base both: B047_ravi.wav dd4b1041 != 89d25518; unit-04.json 9133e488 != e33a0e41 (asset sha256/dur_s/speech_s/note + voice why updated).

## CLAIMS
- Row check met: pace 5.219 in 4.8-5.4 speech-only + ASR base/small word-exact on the replacement take.
- Landed via stage_writer.py enqueue only; live branch untouched, promotion carries it. Ear check is FINAL-RUN and holds nothing.
- Caveat: staging was already in band before this retake; the defect was live-only, so film gain arrives at promotion either way. Different-worker review owes verdict.
