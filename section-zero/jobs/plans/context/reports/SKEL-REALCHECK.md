# SKEL-REALCHECK — measured audio/timing audit of skeleton B040–B109

Run 2026-12-11 ~22:00 EST, read-only, on local worktree `skel-wt` (mirror of muse/sz-next@fa19b6f). Script: /tmp/skelcheck (check.py, music.py). No JSON/asset/git changes.

**Methods.** silencedetect −35 dB / 0.2 s on each placeholder wav; speech span = wav minus leading/trailing silence; pace = heuristic English syllables ÷ (speech span − internal pauses ≥0.2 s) (gross pace over the whole span also listed); loudness = ffmpeg ebur128 integrated LUFS (file level, before the clip gain 0.891 = −1 dB); gaps = next speech onset − previous speech end in film time, from audio_runs clip times + measured silences; caption = beat narration vs final_script text (quote-normalised); caption node time + 2.133333 must equal the beat span; clip length ≥ wav length and clip inside beat. Music = numpy re-render of the score bus exactly per compiler/v2/audio.js musicSegments (equal-power xfades, gain 0.06), **without ducking/voice**; level = RMS dB over 1 s before vs 1 s after each edit point.

**ASR not run**: whisper/faster-whisper not installed, no local CTranslate2 model under ~/workspace/models, and no transcription connector available (connector search returned none); sending audio to an outside ASR service was not authorised. So word-level correctness of the *audio* is unverified; only the caption/narration text was checked against final_script.

## Per-batch result

| batch | beats | PASS | pace out of band | gaps >0.8 s | overlaps | cut-off/clip | caption mismatch | music jump | LUFS range | pace (net) range |
|---|---|---|---|---|---|---|---|---|---|---|
| b040-045 | 6 | FAIL | 6 | 5 | 0 | 0 | 0 | 0 | -20.2…-20.1 | 4.17…7.02 |
| b046-050 | 5 | FAIL | 1 | 3 | 0 | 0 | 0 | 1 | -20.4…-20.1 | 4.73…5.28 |
| b051-055 | 5 | FAIL | 3 | 3 | 0 | 0 | 0 | 0 | -20.3…-20.1 | 4.29…5.49 |
| b056-060 | 5 | FAIL | 4 | 0 | 0 | 0 | 0 | 0 | -20.2…-19.9 | 4.53…5.04 |
| b061-065 | 5 | FAIL | 3 | 2 | 0 | 0 | 0 | 0 | -20.2…-20.1 | 4.66…5.74 |
| b066-071 | 4 | FAIL | 4 | 1 | 0 | 0 | 0 | 0 | -20.2…-20.0 | 3.11…4.63 |
| b072-075a | 5 | FAIL | 2 | 2 | 0 | 0 | 0 | 0 | -20.2…-20.1 | 4.49…6.15 |
| b076-080 | 6 | FAIL | 3 | 3 | 0 | 0 | 0 | 1 | -20.4…-20.2 | 4.63…5.0 |
| b081-082d | 6 | FAIL | 4 | 1 | 0 | 0 | 0 | 0 | -20.4…-20.1 | 3.63…4.9 |
| b083-086a | 5 | FAIL | 2 | 1 | 0 | 0 | 0 | 1 | -20.4…-20.1 | 3.51…5.48 |
| b086b-087 | 5 | FAIL | 4 | 0 | 0 | 0 | 0 | 1 | -20.3…-20.0 | 4.26…4.85 |
| b088-092b | 5 | FAIL | 3 | 2 | 0 | 0 | 0 | 0 | -20.4…-19.9 | 4.11…5.18 |
| b093-094d | 6 | FAIL | 2 | 1 | 0 | 0 | 0 | 0 | -20.4…-20.0 | 4.7…5.09 |
| b094e-094j | 6 | FAIL | 3 | 0 | 0 | 0 | 0 | 0 | -20.3…-20.0 | 4.55…5.14 |
| b095-099 | 5 | FAIL | 0 | 2 | 0 | 0 | 0 | 0 | -20.3…-20.0 | 4.97…5.33 |
| b102-109 | 6 | FAIL | 3 | 1 | 0 | 0 | 0 | 0 | -20.4…-20.1 | 4.52…5.19 |

## Summary counts (85 beats)

- Beats out of pace band 4.8–5.4 (speech-only): **47** (slow <4.8: 39, fast >5.4: 8); gross-span pace out of band: 68
- Speech overlaps between beats: **0**; voice cut off by clip: **0**; clip outside its beat: **0**; beat continuity breaks: **0**; missing wavs: **0**
- Gaps >0.8 s between consecutive speech: **27** (incl. B039→B040 1.675 s, known ~1.45 s; measured from B039 clip end, so true speech gap is ≥ this)
- Caption/narration text ≠ final_script: **0**; caption node timing off: **0**
- Leading silence >0.35 s: 2; trailing silence >0.5 s: 5
- Voice loudness: integrated -20.4 … -19.9 LUFS (spread 0.5 LU) — consistent, PASS. True peak max -2.0 dBFS.
- Music seams with |level jump| >3 dB: **5 of 7** edit points (pre-duck)

## Music edit points (score bus re-render, no duck)

| film s | bars | beat containing it | 1 s before dB | 1 s after dB | jump dB | flag |
|---|---|---|---|---|---|---|
| 240.052 | 45–66 | before B040 (live) | -49.69 | -40.33 | +9.36 | FAIL |
| 317.707 | 9–60 | B048 | -44.28 | -39.47 | +4.81 | FAIL |
| 501.253 | 45–68 | B078 | -45.33 | -40.12 | +5.22 | FAIL |
| 585.967 | 57–65 | B086 | -47.85 | -38.69 | +9.16 | FAIL |
| 617.734 | 9–37 | B087 | -44.63 | -39.08 | +5.55 | FAIL |
| 720.097 | 45–62 | B095 | -39.72 | -39.8 | -0.08 | ok |
| 783.632 | 69–74 | B108 | -38.74 | -39.93 | -1.19 | ok |

Reading: every jump-up seam leaves the score at bar 60/66/68 (the quiet section tail) and enters bar 9/45/57 at full level with only a 1–2-beat crossfade, so the music steps up 5–9 dB in about one beat. The anchors are also off their beats: bar 9 lands at 317.707 s while B049 starts 319.228 (−1.52 s); bar 9 at 617.734 vs B087 616.176 (+1.56 s); bar 45 at 720.097 vs B095 719.517 (+0.58 s); only B078 sits on its beat (501.253 vs 501.246). The 240.052 s seam is in the live B036–B039 stretch, so it is outside the skeleton batches. Duck (−6 dB under voice) will shrink the step when the seam falls under speech, so check by ear too.

## Per-beat failures

| beat | batch | check | value | threshold |
|---|---|---|---|---|
| B040 | b040-045 | trailing_silence | 0.55 | ≤0.5 s |
| B040 | b040-045 | gap | 1.675 | ≤0.8 s (known 1.45 s B039→B040) |
| B040 | b040-045 | pace | 7.02 | 4.8–5.4 syl/s (speech only, internal pauses ≥0.2 s removed) |
| B041 | b040-045 | gap | 1.0 | ≤0.8 s |
| B041 | b040-045 | pace | 4.56 | 4.8–5.4 syl/s (speech only, internal pauses ≥0.2 s removed) |
| B042 | b040-045 | leading_silence | 0.391 | ≤0.35 s |
| B042 | b040-045 | gap | 1.187 | ≤0.8 s |
| B042 | b040-045 | pace | 6.05 | 4.8–5.4 syl/s (speech only, internal pauses ≥0.2 s removed) |
| B043 | b040-045 | gap | 1.06 | ≤0.8 s |
| B043 | b040-045 | pace | 4.32 | 4.8–5.4 syl/s (speech only, internal pauses ≥0.2 s removed) |
| B044 | b040-045 | gap | 0.964 | ≤0.8 s |
| B044 | b040-045 | pace | 5.85 | 4.8–5.4 syl/s (speech only, internal pauses ≥0.2 s removed) |
| B045 | b040-045 | pace | 4.17 | 4.8–5.4 syl/s (speech only, internal pauses ≥0.2 s removed) |
| B046 | b046-050 | gap | 0.901 | ≤0.8 s |
| B048 | b046-050 | leading_silence | 0.378 | ≤0.35 s |
| B048 | b046-050 | gap | 1.105 | ≤0.8 s |
| B048 | b046-050 | music_level_jump | +4.81 dB at film 317.707 s (bars 9–60) | |jump| ≤3 dB over ±1 s |
| B050 | b046-050 | gap | 0.802 | ≤0.8 s |
| B050 | b046-050 | pace | 4.73 | 4.8–5.4 syl/s (speech only, internal pauses ≥0.2 s removed) |
| B051 | b051-055 | gap | 0.989 | ≤0.8 s |
| B052 | b051-055 | gap | 1.11 | ≤0.8 s |
| B052 | b051-055 | pace | 4.29 | 4.8–5.4 syl/s (speech only, internal pauses ≥0.2 s removed) |
| B053 | b051-055 | gap | 1.031 | ≤0.8 s |
| B053 | b051-055 | pace | 4.76 | 4.8–5.4 syl/s (speech only, internal pauses ≥0.2 s removed) |
| B054 | b051-055 | pace | 5.49 | 4.8–5.4 syl/s (speech only, internal pauses ≥0.2 s removed) |
| B056 | b056-060 | pace | 4.75 | 4.8–5.4 syl/s (speech only, internal pauses ≥0.2 s removed) |
| B057 | b056-060 | pace | 4.53 | 4.8–5.4 syl/s (speech only, internal pauses ≥0.2 s removed) |
| B058 | b056-060 | pace | 4.57 | 4.8–5.4 syl/s (speech only, internal pauses ≥0.2 s removed) |
| B060 | b056-060 | pace | 4.79 | 4.8–5.4 syl/s (speech only, internal pauses ≥0.2 s removed) |
| B061 | b061-065 | trailing_silence | 0.519 | ≤0.5 s |
| B061 | b061-065 | pace | 4.66 | 4.8–5.4 syl/s (speech only, internal pauses ≥0.2 s removed) |
| B062 | b061-065 | gap | 1.242 | ≤0.8 s |
| B062 | b061-065 | pace | 5.61 | 4.8–5.4 syl/s (speech only, internal pauses ≥0.2 s removed) |
| B063 | b061-065 | gap | 0.826 | ≤0.8 s |
| B065 | b061-065 | pace | 5.74 | 4.8–5.4 syl/s (speech only, internal pauses ≥0.2 s removed) |
| B066 | b066-071 | pace | 4.3 | 4.8–5.4 syl/s (speech only, internal pauses ≥0.2 s removed) |
| B067 | b066-071 | pace | 4.63 | 4.8–5.4 syl/s (speech only, internal pauses ≥0.2 s removed) |
| B068 | b066-071 | gap | 0.805 | ≤0.8 s |
| B068 | b066-071 | pace | 3.11 | 4.8–5.4 syl/s (speech only, internal pauses ≥0.2 s removed) |
| B071 | b066-071 | pace | 4.57 | 4.8–5.4 syl/s (speech only, internal pauses ≥0.2 s removed) |
| B073 | b072-075a | gap | 1.005 | ≤0.8 s |
| B073 | b072-075a | pace | 6.15 | 4.8–5.4 syl/s (speech only, internal pauses ≥0.2 s removed) |
| B074 | b072-075a | pace | 4.49 | 4.8–5.4 syl/s (speech only, internal pauses ≥0.2 s removed) |
| B075a | b072-075a | gap | 0.865 | ≤0.8 s |
| B077 | b076-080 | pace | 4.73 | 4.8–5.4 syl/s (speech only, internal pauses ≥0.2 s removed) |
| B078 | b076-080 | gap | 0.862 | ≤0.8 s |
| B078 | b076-080 | pace | 4.77 | 4.8–5.4 syl/s (speech only, internal pauses ≥0.2 s removed) |
| B078 | b076-080 | music_level_jump | +5.22 dB at film 501.253 s (bars 45–68) | |jump| ≤3 dB over ±1 s |
| B079 | b076-080 | trailing_silence | 0.632 | ≤0.5 s |
| B079 | b076-080 | gap | 1.1 | ≤0.8 s |
| B079a | b076-080 | gap | 1.082 | ≤0.8 s |
| B080 | b076-080 | pace | 4.63 | 4.8–5.4 syl/s (speech only, internal pauses ≥0.2 s removed) |
| B081 | b081-082d | pace | 3.63 | 4.8–5.4 syl/s (speech only, internal pauses ≥0.2 s removed) |
| B082 | b081-082d | pace | 4.52 | 4.8–5.4 syl/s (speech only, internal pauses ≥0.2 s removed) |
| B082a | b081-082d | gap | 0.902 | ≤0.8 s |
| B082b | b081-082d | pace | 4.28 | 4.8–5.4 syl/s (speech only, internal pauses ≥0.2 s removed) |
| B082c | b081-082d | pace | 4.6 | 4.8–5.4 syl/s (speech only, internal pauses ≥0.2 s removed) |
| B083 | b083-086a | pace | 5.48 | 4.8–5.4 syl/s (speech only, internal pauses ≥0.2 s removed) |
| B084 | b083-086a | gap | 1.006 | ≤0.8 s |
| B084 | b083-086a | pace | 3.51 | 4.8–5.4 syl/s (speech only, internal pauses ≥0.2 s removed) |
| B086 | b083-086a | music_level_jump | +9.16 dB at film 585.967 s (bars 57–65) | |jump| ≤3 dB over ±1 s |
| B086b | b086b-087 | pace | 4.44 | 4.8–5.4 syl/s (speech only, internal pauses ≥0.2 s removed) |
| B086c | b086b-087 | pace | 4.69 | 4.8–5.4 syl/s (speech only, internal pauses ≥0.2 s removed) |
| B086d | b086b-087 | pace | 4.68 | 4.8–5.4 syl/s (speech only, internal pauses ≥0.2 s removed) |
| B086e | b086b-087 | pace | 4.26 | 4.8–5.4 syl/s (speech only, internal pauses ≥0.2 s removed) |
| B087 | b086b-087 | music_level_jump | +5.55 dB at film 617.734 s (bars 9–37) | |jump| ≤3 dB over ±1 s |
| B088 | b088-092b | trailing_silence | 0.543 | ≤0.5 s |
| B089 | b088-092b | gap | 1.307 | ≤0.8 s |
| B092 | b088-092b | gap | 0.924 | ≤0.8 s |
| B092 | b088-092b | pace | 4.11 | 4.8–5.4 syl/s (speech only, internal pauses ≥0.2 s removed) |
| B092a | b088-092b | pace | 4.75 | 4.8–5.4 syl/s (speech only, internal pauses ≥0.2 s removed) |
| B092b | b088-092b | pace | 4.73 | 4.8–5.4 syl/s (speech only, internal pauses ≥0.2 s removed) |
| B094 | b093-094d | gap | 0.826 | ≤0.8 s |
| B094 | b093-094d | pace | 4.79 | 4.8–5.4 syl/s (speech only, internal pauses ≥0.2 s removed) |
| B094d | b093-094d | pace | 4.7 | 4.8–5.4 syl/s (speech only, internal pauses ≥0.2 s removed) |
| B094e | b094e-094j | pace | 4.79 | 4.8–5.4 syl/s (speech only, internal pauses ≥0.2 s removed) |
| B094f | b094e-094j | pace | 4.56 | 4.8–5.4 syl/s (speech only, internal pauses ≥0.2 s removed) |
| B094g | b094e-094j | pace | 4.55 | 4.8–5.4 syl/s (speech only, internal pauses ≥0.2 s removed) |
| B097 | b095-099 | trailing_silence | 0.537 | ≤0.5 s |
| B097 | b095-099 | gap | 0.965 | ≤0.8 s |
| B097a | b095-099 | gap | 0.987 | ≤0.8 s |
| B107 | b102-109 | gap | 1.079 | ≤0.8 s |
| B107 | b102-109 | pace | 4.52 | 4.8–5.4 syl/s (speech only, internal pauses ≥0.2 s removed) |
| B108 | b102-109 | pace | 4.55 | 4.8–5.4 syl/s (speech only, internal pauses ≥0.2 s removed) |
| B109 | b102-109 | pace | 4.52 | 4.8–5.4 syl/s (speech only, internal pauses ≥0.2 s removed) |

## Per-beat measurements

| beat | beat s | wav s | lead | trail | speech | int.pause | syl | pace net | pace gross | LUFS | gap before |
|---|---|---|---|---|---|---|---|---|---|---|---|
| B040 | 2.65 | 2.2 | 0.225 | 0.55 | 1.425 | 0.0 | 10 | 7.02 | 7.02 | -20.2 | 1.675 |
| B041 | 3.41 | 2.96 | 0.0 | 0.346 | 2.614 | 0.203 | 11 | 4.56 | 4.21 | -20.2 | 1.0 |
| B042 | 2.89 | 2.44 | 0.391 | 0.396 | 1.652 | 0.0 | 10 | 6.05 | 6.05 | -20.1 | 1.187 |
| B043 | 7.209 | 6.759 | 0.214 | 0.3 | 6.245 | 0.456 | 25 | 4.32 | 4.0 | -20.1 | 1.06 |
| B044 | 3.851 | 3.401 | 0.214 | 0.0 | 3.187 | 0.279 | 17 | 5.85 | 5.33 | -20.2 | 0.964 |
| B045 | 6.76 | 6.31 | 0.21 | 0.451 | 5.65 | 0.608 | 21 | 4.17 | 3.72 | -20.2 | 0.66 |
| B046 | 3.85 | 3.4 | 0.0 | 0.0 | 3.4 | 0.0 | 17 | 5.0 | 5.0 | -20.1 | 0.901 |
| B047 | 5.651 | 5.201 | 0.266 | 0.277 | 4.658 | 0.0 | 24 | 5.15 | 5.15 | -20.4 | 0.716 |
| B048 | 4.05 | 3.6 | 0.378 | 0.0 | 3.222 | 0.0 | 17 | 5.28 | 5.28 | -20.3 | 1.105 |
| B049 | 8.569 | 8.119 | 0.272 | 0.353 | 7.495 | 0.805 | 34 | 5.08 | 4.54 | -20.3 | 0.722 |
| B050 | 6.45 | 6.0 | 0.0 | 0.298 | 5.702 | 0.0 | 27 | 4.73 | 4.73 | -20.2 | 0.802 |
| B051 | 7.051 | 6.601 | 0.241 | 0.441 | 5.918 | 0.316 | 27 | 4.82 | 4.56 | -20.1 | 0.989 |
| B052 | 5.409 | 4.959 | 0.218 | 0.313 | 4.428 | 0.0 | 19 | 4.29 | 4.29 | -20.3 | 1.11 |
| B053 | 7.249 | 6.799 | 0.268 | 0.216 | 6.315 | 0.642 | 27 | 4.76 | 4.28 | -20.2 | 1.031 |
| B054 | 6.424 | 5.974 | 0.0 | 0.226 | 5.749 | 0.462 | 29 | 5.49 | 5.04 | -20.2 | 0.666 |
| B055 | 7.683 | 7.234 | 0.0 | 0.0 | 7.234 | 0.365 | 34 | 4.95 | 4.7 | -20.1 | 0.675 |
| B056 | 6.595 | 6.145 | 0.0 | 0.25 | 5.895 | 0.0 | 28 | 4.75 | 4.75 | -20.1 | 0.45 |
| B057 | 5.85 | 5.4 | 0.0 | 0.321 | 5.079 | 0.0 | 23 | 4.53 | 4.53 | -20.0 | 0.7 |
| B058 | 6.96 | 6.51 | 0.0 | 0.0 | 6.51 | 0.383 | 28 | 4.57 | 4.3 | -19.9 | 0.771 |
| B059 | 6.83 | 6.38 | 0.217 | 0.302 | 5.86 | 0.309 | 28 | 5.04 | 4.78 | -20.2 | 0.667 |
| B060 | 6.3 | 5.85 | 0.0 | 0.0 | 5.85 | 0.0 | 28 | 4.79 | 4.79 | -20.2 | 0.753 |
| B061 | 8.191 | 7.741 | 0.0 | 0.519 | 7.222 | 0.357 | 32 | 4.66 | 4.43 | -20.1 | 0.45 |
| B062 | 6.53 | 6.08 | 0.273 | 0.376 | 5.431 | 0.439 | 28 | 5.61 | 5.16 | -20.1 | 1.242 |
| B063 | 6.88 | 6.43 | 0.0 | 0.0 | 6.43 | 0.425 | 29 | 4.83 | 4.51 | -20.2 | 0.826 |
| B064 | 6.09 | 5.64 | 0.225 | 0.0 | 5.415 | 0.315 | 27 | 5.29 | 4.99 | -20.2 | 0.675 |
| B065 | 6.02 | 5.57 | 0.0 | 0.216 | 5.354 | 0.474 | 28 | 5.74 | 5.23 | -20.1 | 0.45 |
| B066 | 6.73 | 6.28 | 0.0 | 0.0 | 6.28 | 0.0 | 27 | 4.3 | 4.3 | -20.2 | 0.666 |
| B067 | 5.33 | 4.88 | 0.0 | 0.356 | 4.525 | 0.424 | 19 | 4.63 | 4.2 | -20.1 | 0.45 |
| B068 | 5.531 | 5.081 | 0.0 | 0.251 | 4.83 | 0.0 | 15 | 3.11 | 3.11 | -20.0 | 0.805 |
| B071 | 6.141 | 5.691 | 0.0 | 0.0 | 5.691 | 0.0 | 26 | 4.57 | 4.57 | -20.1 | 0.701 |
| B072 | 7.85 | 7.4 | 0.0 | 0.315 | 7.085 | 0.555 | 33 | 5.05 | 4.66 | -20.1 | 0.45 |
| B073 | 5.81 | 5.36 | 0.24 | 0.278 | 4.843 | 0.614 | 26 | 6.15 | 5.37 | -20.1 | 1.005 |
| B074 | 6.01 | 5.56 | 0.0 | 0.231 | 5.329 | 0.209 | 23 | 4.49 | 4.32 | -20.2 | 0.728 |
| B075 | 5.18 | 4.73 | 0.0 | 0.415 | 4.315 | 0.0 | 21 | 4.87 | 4.87 | -20.1 | 0.681 |
| B075a | 5.046 | 4.596 | 0.0 | 0.0 | 4.596 | 0.288 | 22 | 5.11 | 4.79 | -20.2 | 0.865 |
| B076 | 6.719 | 6.269 | 0.0 | 0.339 | 5.931 | 0.454 | 27 | 4.93 | 4.55 | -20.3 | 0.45 |
| B077 | 6.59 | 6.14 | 0.0 | 0.202 | 5.939 | 0.445 | 26 | 4.73 | 4.38 | -20.4 | 0.788 |
| B078 | 6.27 | 5.82 | 0.211 | 0.374 | 5.235 | 0.204 | 24 | 4.77 | 4.58 | -20.2 | 0.862 |
| B079 | 7.33 | 6.88 | 0.276 | 0.632 | 5.972 | 0.377 | 28 | 5.0 | 4.69 | -20.2 | 1.1 |
| B079a | 5.59 | 5.14 | 0.0 | 0.0 | 5.14 | 0.394 | 23 | 4.85 | 4.47 | -20.3 | 1.082 |
| B080 | 7.295 | 6.845 | 0.242 | 0.0 | 6.603 | 0.335 | 29 | 4.63 | 4.39 | -20.2 | 0.692 |
| B081 | 6.82 | 6.37 | 0.0 | 0.0 | 6.37 | 0.303 | 22 | 3.63 | 3.45 | -20.2 | 0.45 |
| B082 | 5.951 | 5.501 | 0.0 | 0.452 | 5.049 | 0.404 | 21 | 4.52 | 4.16 | -20.4 | 0.45 |
| B082a | 7.66 | 7.21 | 0.0 | 0.0 | 7.21 | 0.269 | 34 | 4.9 | 4.72 | -20.2 | 0.902 |
| B082b | 6.803 | 6.353 | 0.0 | 0.0 | 6.353 | 0.517 | 25 | 4.28 | 3.94 | -20.1 | 0.45 |
| B082c | 4.581 | 4.131 | 0.0 | 0.0 | 4.131 | 0.0 | 19 | 4.6 | 4.6 | -20.2 | 0.45 |
| B082d | 5.299 | 4.849 | 0.0 | 0.0 | 4.849 | 0.291 | 22 | 4.83 | 4.54 | -20.2 | 0.45 |
| B083 | 6.21 | 5.76 | 0.23 | 0.341 | 5.189 | 0.44 | 26 | 5.48 | 5.01 | -20.4 | 0.68 |
| B084 | 7.13 | 6.68 | 0.215 | 0.0 | 6.464 | 0.769 | 20 | 3.51 | 3.09 | -20.1 | 1.006 |
| B085 | 6.49 | 6.04 | 0.274 | 0.319 | 5.447 | 0.0 | 27 | 4.96 | 4.96 | -20.3 | 0.724 |
| B086 | 4.34 | 3.89 | 0.0 | 0.0 | 3.89 | 0.0 | 19 | 4.88 | 4.88 | -20.1 | 0.769 |
| B086a | 4.994 | 4.544 | 0.0 | 0.0 | 4.544 | 0.594 | 19 | 4.81 | 4.18 | -20.2 | 0.45 |
| B086b | 5.184 | 4.734 | 0.0 | 0.0 | 4.734 | 0.0 | 21 | 4.44 | 4.44 | -20.3 | 0.45 |
| B086c | 5.683 | 5.233 | 0.0 | 0.0 | 5.233 | 0.332 | 23 | 4.69 | 4.39 | -20.1 | 0.45 |
| B086d | 5.368 | 4.918 | 0.0 | 0.0 | 4.918 | 0.0 | 23 | 4.68 | 4.68 | -20.1 | 0.45 |
| B086e | 5.932 | 5.482 | 0.0 | 0.0 | 5.482 | 0.319 | 22 | 4.26 | 4.01 | -20.2 | 0.45 |
| B087 | 4.69 | 4.24 | 0.252 | 0.264 | 3.724 | 0.422 | 16 | 4.85 | 4.3 | -20.0 | 0.702 |
| B088 | 4.89 | 4.44 | 0.0 | 0.543 | 3.897 | 0.423 | 18 | 5.18 | 4.62 | -20.3 | 0.714 |
| B089 | 3.331 | 2.881 | 0.314 | 0.223 | 2.344 | 0.0 | 12 | 5.12 | 5.12 | -20.4 | 1.307 |
| B092 | 7.731 | 7.281 | 0.251 | 0.0 | 7.03 | 0.217 | 28 | 4.11 | 3.98 | -19.9 | 0.924 |
| B092a | 7.279 | 6.829 | 0.0 | 0.0 | 6.829 | 0.301 | 31 | 4.75 | 4.54 | -20.2 | 0.45 |
| B092b | 5.313 | 4.863 | 0.0 | 0.0 | 4.863 | 0.0 | 23 | 4.73 | 4.73 | -20.1 | 0.45 |
| B093 | 8.449 | 7.999 | 0.275 | 0.377 | 7.348 | 0.612 | 34 | 5.05 | 4.63 | -20.4 | 0.725 |
| B094 | 5.376 | 4.926 | 0.0 | 0.0 | 4.926 | 0.542 | 21 | 4.79 | 4.26 | -20.2 | 0.826 |
| B094a | 4.834 | 4.384 | 0.0 | 0.0 | 4.384 | 0.455 | 20 | 5.09 | 4.56 | -20.2 | 0.45 |
| B094b | 6.354 | 5.904 | 0.0 | 0.0 | 5.904 | 0.305 | 28 | 5.0 | 4.74 | -20.0 | 0.45 |
| B094c | 4.341 | 3.891 | 0.0 | 0.0 | 3.891 | 0.0 | 19 | 4.88 | 4.88 | -20.1 | 0.45 |
| B094d | 5.001 | 4.551 | 0.0 | 0.0 | 4.551 | 0.292 | 20 | 4.7 | 4.4 | -20.3 | 0.45 |
| B094e | 6.383 | 5.933 | 0.0 | 0.0 | 5.933 | 0.291 | 27 | 4.79 | 4.55 | -20.1 | 0.45 |
| B094f | 4.838 | 4.388 | 0.0 | 0.0 | 4.388 | 0.442 | 18 | 4.56 | 4.1 | -20.1 | 0.45 |
| B094g | 5.707 | 5.257 | 0.0 | 0.0 | 5.257 | 0.861 | 20 | 4.55 | 3.8 | -20.3 | 0.45 |
| B094h | 6.129 | 5.679 | 0.0 | 0.0 | 5.679 | 0.974 | 24 | 5.1 | 4.23 | -20.1 | 0.45 |
| B094i | 5.696 | 5.246 | 0.0 | 0.0 | 5.246 | 0.768 | 23 | 5.14 | 4.38 | -20.0 | 0.45 |
| B094j | 6.999 | 6.549 | 0.0 | 0.0 | 6.549 | 0.638 | 29 | 4.91 | 4.43 | -20.1 | 0.45 |
| B095 | 6.97 | 6.52 | 0.272 | 0.0 | 6.248 | 0.566 | 29 | 5.1 | 4.64 | -20.3 | 0.722 |
| B096 | 6.69 | 6.239 | 0.227 | 0.288 | 5.724 | 0.348 | 27 | 5.02 | 4.72 | -20.1 | 0.677 |
| B097 | 8.45 | 8.0 | 0.226 | 0.537 | 7.238 | 0.478 | 35 | 5.18 | 4.84 | -20.2 | 0.965 |
| B097a | 8.324 | 7.874 | 0.0 | 0.0 | 7.874 | 0.834 | 35 | 4.97 | 4.45 | -20.3 | 0.987 |
| B099 | 8.035 | 7.585 | 0.0 | 0.0 | 7.585 | 0.64 | 37 | 5.33 | 4.88 | -20.0 | 0.45 |
| B102 | 8.508 | 8.058 | 0.215 | 0.0 | 7.843 | 0.489 | 37 | 5.03 | 4.72 | -20.1 | 0.665 |
| B105 | 4.611 | 4.161 | 0.0 | 0.0 | 4.161 | 0.332 | 19 | 4.96 | 4.57 | -20.3 | 0.45 |
| B106 | 5.13 | 4.68 | 0.257 | 0.377 | 4.046 | 0.386 | 19 | 5.19 | 4.7 | -20.1 | 0.707 |
| B107 | 5.25 | 4.8 | 0.252 | 0.35 | 4.199 | 0.213 | 18 | 4.52 | 4.29 | -20.4 | 1.079 |
| B108 | 9.444 | 8.994 | 0.0 | 0.0 | 8.994 | 0.641 | 38 | 4.55 | 4.23 | -20.2 | 0.799 |
| B109 | 11.93 | 10.48 | 0.0 | 0.0 | 10.48 | 0.528 | 45 | 4.52 | 4.29 | -20.2 | 0.45 |

## Caveats
- Syllable count is a vowel-group heuristic (±1–2 per line vs hand count); final_script `syl` fields are stale for changed lines (e.g. B082b 14, B082c 13 vs ~25/19 real) so they were not used.
- Gaps include TTS-internal silence at clip edges (GAP_IN 0.25 + GAP_OUT 0.20 = 0.45 s floor by construction, plus leading/trailing silence in the wavs).
- These are Ravi TTS placeholders; pace failures mean the placeholder takes are mostly slower than the approved band, not that the clone takes will be.
- No ear/phone listen was done (subagent cannot play audio); no ASR.
