# ESC-AUD-PACE-B042-1430 (row 53489) — 2026-12-14 14:39 EST

## STATS
- Before: live B042_ravi.wav 9 syl / 1.992 speech-s = 4.519 syl/s OUT of band 4.8-5.4 (pace_counter.py speech-only, re-measured on work/ag46314-live). Staging already held a speed-104 retake at 5.047 IN (blob 0b7a7438).
- Retake: Ravi TTS speed 115 (110 = 4.827 IN, 120 = 5.678 OUT), never time-stretched, no clone. Final 48 kHz pcm_s24le mono, dur 2.240917 s, speech window [0.076, 2.047], pace 9 / 1.735 = 5.187 syl/s IN.
- Loudness matched to prior staging take: LUFS -20.19, TP -2.94 dB. sha256 c8ed3155b85a53cd22943930dfbd2c70741933ee90e8c0d7c53435a5dbcf8524.
- ASR faster-whisper base.en and small.en (beam 5): both "Look at the houseboat and the cutter." word-exact vs locked line.
- Stage queue 1797277157048-ESC-AUD-PACE-B042-1430, 2 files, based 2, --base-from work/53489/pristine. Spool != base both: B042_ravi.wav eb3b48be != 0b7a7438; unit-04.json 6b161e9a != 62c285f9 (asset sha256/dur_s/speech_s/note updated, voices len untouched).

## CLAIMS
- Row check met: pace 5.187 in 4.8-5.4 speech-only + ASR base/small word-exact on the replacement take.
- Landed via stage_writer.py enqueue only; live branch untouched, promotion carries it. Ear check is FINAL-RUN and holds nothing.
- Caveat: staging was already in band before this retake; the defect was live-only, so film gain arrives at promotion either way. Different-worker review owes verdict.
