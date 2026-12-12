# SKEL-FIX-B042 — B042 skeleton pace/silence/gap fix
22:08–22:13 EST. Staging muse/sz-next a70474b11e04ca60ab04f347e6d0b1ce949098ac (parent a8f80f5 ALT-FORK, rebased after B040 dacffb7 + B041 3bff580; ref re-read before non-force update; never live).
New Ravi TTS take speed 124, same final_script words "Look at the houseboat and the cutter." (10 syl), not time-stretched, 48 kHz s24, gain-matched -20.2 LUFS, peak -1.9 dBFS, sha256 67216198f1f8a7058950dd842aeec4046e3153f928dbf01d82a7535bd5cbd585.
Re-measured (SKEL-REALCHECK method, silencedetect -35 dB/0.2 s, from branch copy): pace 6.05→4.96 syl/s (band 4.8–5.4 PASS), leading 0.391→0.00 s (≤0.35 PASS), trailing 0.396→0.00 s (≤0.5 PASS), wav 2.016 s.
JSON timing only: B042 beat/voice/caption start 284.967→284.000, B041 beat end + caption boundary likewise (contiguity kept); voice clip [284.0, 286.015917]. Gap B041→B042: B041 speech ends 283.348, onset 284.000 = 0.652 s (≤0.8 PASS; was 1.187 at REALCHECK, 2.260 after B041 fix).
Gap B042→B043 now 2.305 s, owed by SKEL-FIX-B043 (chain compression, same pattern as B040→B041→B042). Validator 0 errors, 38 warnings, 124 beats. No ear/phone/ASR (subagent cannot listen); Ravi checks before live.
STATS new_items=2 sourced_items=2 events_added=0 gaps_closed=3 duplicates=0 playbook_defects=0 json_writes=1 plan_ready=no
CLAIMS:
1. Pace 4.96 syl/s in band — src: ffmpeg silencedetect -35dB/0.2s on branch B042_ravi.wav, 10 syl / 2.016 s speech.
2. Leading/trailing silence 0.00/0.00 s — src: same silencedetect, no silence ≥0.2 s in take.
3. Gap B041→B042 0.652 s — src: b040-045.json at a70474b voice-b041 [281.173,283.608667] trail 0.261 → speech end 283.348; voice-b042 onset 284.0 lead 0.
4. Words unchanged — src: final_script.json B042 text == narration == TTS input.
5. Validator 0 errors — src: tools/validate_scene.py --no-smooth on root final.json with head fragments, 2026-12-11 22:12 EST.
