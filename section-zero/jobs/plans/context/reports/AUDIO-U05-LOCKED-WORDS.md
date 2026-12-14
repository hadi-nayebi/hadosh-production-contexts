# AUDIO-U05-LOCKED-WORDS (row 44771) — producer report 2026-12-14 06:52 EST

## STATS
- Staging byte-exact vs stage state.json rem (sz-next head 0d241fc5): unit-05.json blob 246e0192, unit-04.json 62c285f9, all 10 U05 take blobs == rem (tree work/41331/root; its root final.json differs from rem).
- Live tree work/37717-u04live = live commit a56ea088 (06:02 EST), unit-05.json blob cc407f4b; no GitHub call per brief.
- ASR faster-whisper small.en beam 5 vs unit-05/TRANSCRIPT_LOCKED.md: B049 0/24, B050 0/21, B051 0/27, B052 0/24, B052.1 0/24, B053 0/9, B053.1 0/52, B054 0/24, B055 0/70, B056 0/25 errors (WER 0 all 10). base.en 8/10 exact; B049 "boatward" 2 err, B052 "And here" 1 err = base.en mishears.
- validate_compartments: staging 0 errors 0 warnings 195 beats 1201.482607 s; live 0/0 195 beats 1211.314963 s.
- json_writes 0; no retake, no stage_writer enqueue (spool would equal base), no clone, live untouched. Evidence work/44771/asr.json, asr_check.py, compare.txt, validate_staging.out, validate_live.out.

## CLAIMS
- live == staging, no promotion needed: all 10 takes byte-identical live vs staging, file sha256 == JSON sha256 both sides (B049 0c9a8ebde693, B050 cffba5000b03, B051 e245fc7f6be2, B052 4059f03b0952, B052.1 6514b5a3cd2e, B053 1af1f3950a94, B053.1 bd30c1ff92ff, B054 39ee15b48c55, B055 7ef544154c88, B056 1c3f987a0443); only unit-05.json diffs are timing (B049.1 hold_s 2.5 live vs 2.0 staging, B051/B056 tail_s 0.2 vs 0.4). No PROMOTE-U05-AUDIO-LIVE row minted.
- B049.1 silent both sides: no asset, no audio_run, hold_s only; parenthetical in written.narration only (strip = row 40931).
- B048 retake file located by sha: staging sha256 749206ec69ab2f45e96a3c950a939de387aaad957f6009800b9599c857edc5a0 at work/41331/root/system/scenes/assets/audio/voice/placeholder-ravi/B048_ravi.wav (blob 35856cdd == rem). Live B048 take differs (6c280df52b34), Unit 4 hinge, outside this row's takes, noted for main.
