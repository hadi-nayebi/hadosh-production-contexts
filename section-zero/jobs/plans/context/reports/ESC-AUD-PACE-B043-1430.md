# ESC-AUD-PACE-B043-1430 (row 53529) — 2026-12-14 14:42 EST

## STATS
- Before: live B043_ravi.wav 24 syl / 5.182 speech-s = 4.631 syl/s OUT of band 4.8-5.4 (pace_counter.py speech-only, work/ag46314-live). Prior staging take already 5.363 IN at band edge (blob 54a03732, dur 5.1085).
- Retake: Ravi TTS speed 108 (candidates 108=5.183 raw, 112=4.975, 116=5.398, 120=4.619 OUT), silences trimmed only, never time-stretched, no clone. Final 48 kHz pcm_s24le mono, dur 5.347917 s, pace 24 / 4.660 = 5.151 syl/s IN.
- Loudness: -22.39 LUFS, TP -2.65; voice-b043 gain 0.932 (loudness rule -23.0 LUFS adj). sha256 012047de60df479642c73def381374f8a02ea43844602aabca69553a53707ffe.
- ASR faster-whisper base.en and small.en (beam 5): both word-exact vs locked line "This cutter patrols the coast. On our map, it comes close to the houseboat in size, history, and speed."
- Stage queue 1797277359960-ESC-AUD-PACE-B043-1430, 2 files, based 2, --base-from work/53529/pristine. Spool != base both: B043_ravi.wav 140e8ce6 != 54a03732; unit-04.json e33a0e41 != 6b161e9a (base = sibling ESC-AUD-PACE-B042-1430 queued copy after stale-base refusal; B042 change preserved). Spool == root 2/2.

## CLAIMS
- Row check met: pace 5.151 in 4.8-5.4 speech-only + ASR base/small word-exact on the replacement take.
- Landed via stage_writer.py enqueue only; live branch untouched, promotion carries it. Ear check is FINAL-RUN and holds nothing.
- Caveat: staging was already in band (5.363, band edge) before this retake; defect was live-only, film gain arrives at promotion either way; new take sits mid-band. Root final JSON sequence_cache/duration not in enqueue, regenerate on promotion. Different-worker review owes verdict.
