# SKEL-FIX-B041 — B041 skeleton pace/gap fix on muse/sz-next

Run 2026-12-11 22:06–22:11 EST. Commit 3bff5807ecbae4814ea0b51c0d36768db4bc4304 on muse/sz-next (parent dacffb7, SKEL-FIX-B040; head re-read immediately before commit, rebased onto it; never live/force).

## Before (SKEL-REALCHECK 22:02, re-measured same method: silencedetect -35 dB/0.2 s, pace = 11 syl / (speech span − internal pauses ≥0.2 s))
- pace 4.56 syl/s (span 2.614, internal pause 0.203, net 2.411) — FAIL band 4.8–5.4
- gap before 1.0 s — FAIL ≤0.8; lead 0.0, trail 0.346, LUFS -20.2, wav 2.96 s, clip 281.807–284.767

## Fix
- New Ravi TTS take, SAME final_script words "Which two arrows still point almost the same way?", tts speed 148 (speed 138 measured 4.80, rejected borderline), never time-stretched; trimmed -50 dB, loudness -20.1 LUFS, peak -2.7 dBFS, head pad 0 / tail pad 0.25, 48 kHz 24-bit mono, sha256 3d485ec450ec92bc29fe89be3a9f43c1d00671d1fccadf665867fdb8d33f322f.
- JSON timing only in b040-045.json: B041 clip 281.173–283.609 at beat start; B041 beat start 281.557→281.173 and B040 beat end 281.557→281.173 (contiguity kept), caption nodes skel-cap-b040 end / skel-cap-b041 start shifted to match. Beat end/B042 unchanged. Rebased on dacffb7: B040's new take ends speech 280.523, so start = 280.523+0.65.

## After (re-measured, same REALCHECK method)
- pace 5.06 syl/s (11 / net 2.175, internal pause 0) — PASS 4.8–5.4
- gap before 0.65 s (onset 281.173 − B040 speech end 280.523) — PASS ≤0.8
- lead 0.0 s — PASS ≤0.35; trail 0.261 s — PASS ≤0.5; LUFS -20.1; wav 2.436 s; clip inside beat 281.173–284.967
- validator: SUMMARY 1 errors, 41 warnings — the 1 error pre-exists on dacffb7 (beat B040 starts 278.237 but B039 ends 278.907, from SKEL-FIX-B040); this commit adds no new error. On pre-B040 head b03b1e1 the same edit validated 0 errors.

## Flags for HQ / next jobs
- Downstream: B041 speech now ends 283.348, so B042 gap before is 2.260 s (was 1.187) — SKEL-FIX-B042 must shift B042 beat start earlier the same way (chain compression), it cannot pass inside its current beat window.
- B039/B040 contiguity error on sz-next needs EXEC-B039-R or a B039-end shift before VERIFY-SKEL-b040-045 can flip.

STATS new_items=3 sourced_items=3 events_added=0 gaps_closed=2 duplicates=0 playbook_defects=0 json_writes=1 plan_ready=no
CLAIMS:
1. B041 pace 4.56→5.06 syl/s, gap 1.0→0.65 s, lead 0.0, trail 0.261 — src: own silencedetect -35 dB/0.2 s re-measure 2026-12-11 22:10 EST, method = context/reports/SKEL-REALCHECK.md.
2. New take words == final_script B041, tts speed 148, not time-stretched, -20.1 LUFS — src: plans/.sz_jobs_base/jobs/P062-full-video/final_script.json B041; ffmpeg ebur128 on B041_ravi.wav sha256 3d485ec4.
3. Commit 3bff580 on muse/sz-next parent dacffb7, 2 files (b040-045.json + B041_ravi.wav) — src: GitHub ref readback 22:11 EST.
4. Validator adds no new error; 1 pre-existing B039/B040 contiguity error on dacffb7 — src: tools/validate_scene.py --no-smooth run 22:10 EST.
5. B042 gap before now 2.260 s, needs beat-start shift in SKEL-FIX-B042 — src: b040-045.json voice-b042 285.217 + lead 0.391 (REALCHECK) − B041 speech end 283.348.
