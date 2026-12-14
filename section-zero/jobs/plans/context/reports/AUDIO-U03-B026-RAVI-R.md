# AUDIO-U03-B026-RAVI-R report (2026-12-14 02:33 EST, dispatcher worker) b026-ravi-r-1213

STATS: gaps_closed=0 json_writes=0 plan_ready=no stills=0 github_calls=0 enqueued=1

CLAIMS:
- Loudness ffmpeg loudnorm input_i: B025 ravi -20.19 LUFS, old B026 ravi -20.53
  (sha256 0bb18a0b), B027 ravi -20.36; deltas -0.34/-0.17 dB within +/-1 dB.
- Pace old: 27 syl / 6.420 s = 4.21 syl/s below 4.8-5.4 -> Ravi retake (no clone).
- Retake tts speed135 exact locked text, lead 0.055 s, loudnorm linear, 192kHz mono:
  sha256 d081296d, dur 5.828 s, speech span 5.620 s, pace 4.80 syl/s in band,
  loudness -20.40 LUFS TP -2.00 (B025 -0.21 dB, B027 -0.04 dB).
- Enqueued 1797233575899-AUDIO-U03-B026-RAVI-R spool d081296d != base 0bb18a0b.
- NOT claimed: ASR/onset-regen/ear/music/live/landed (enqueued only).
