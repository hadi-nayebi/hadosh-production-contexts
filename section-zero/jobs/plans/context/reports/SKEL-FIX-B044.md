# SKEL-FIX-B044 — B044 skeleton pace/gap fix on muse/sz-next
22:20–22:24 EST. Staging muse/sz-next 08cc7072e5531e3e0944d74e47d3b7c8623740b1 (parent 7840c14 SKEL-FIX-B043; ref re-read before non-force update; never live).
New Ravi TTS take speed 125, same final_script words "But the houseboat was designed to be a home. Where does that show up?" (17 syl REALCHECK heuristic; 18 in final_script), never time-stretched, trimmed -50 dB, 48 kHz s24 mono, -20.1 LUFS, peak -2.2 dBFS, sha256 32a70ce1cfd09315ef40f8817c76d357721dedd60c914e188fbe4191070ca1b5.
Re-measured from branch copy (SKEL-REALCHECK method, silencedetect -35 dB/0.2 s): pace 5.85→5.01 syl/s (17 syl / 3.395 s speech, internal pause 0; band 4.8–5.4 PASS; 5.30 at 18 syl, also PASS), leading 0.214→0.000 s (≤0.35 PASS), trailing 0.000→0.000 s (≤0.5 PASS), wav 3.395 s.
JSON timing only: B044 beat/voice/caption start 295.066→292.160, B043 beat end + caption boundary likewise (contiguity kept); voice clip [292.160, 295.555167]. Gap B043→B044: B043 speech ends 291.510, onset 292.160 = 0.651 s (≤0.8 PASS; was 0.964 at REALCHECK, 4.021 after B043 fix).
Gap B044→B045 now ~3.82 s (B044 speech ends 295.555, B045 onset 299.377), owed by SKEL-FIX-B045 chain compression. Validator 0 errors, 38 warnings, 124 beats (head fragments + EXEC-B039 assets fetched into wt). No ear/phone/ASR (subagent cannot listen); Ravi checks before live.
PROPOSED (ARC-4): pulse the houseboat/home point on its spoken mentions in the new take ("houseboat" ~0.4 s, "home" ~2.3 s into the line, to pin by ear) when LAYER-B044 lands — src: context/B044.md picture rows; hadi pulse rule 2026-12-10.
STATS new_items=3 sourced_items=3 events_added=0 gaps_closed=2 duplicates=0 playbook_defects=0 json_writes=1 plan_ready=no
CLAIMS:
1. Pace 5.01 syl/s in band — src: silencedetect -35dB/0.2s on branch B044_ravi.wav at 08cc707, 17 syl / 3.395 s, no silence ≥0.2 s.
2. Leading/trailing 0.000/0.000 s — src: same silencedetect, no silence ≥0.2 s in take.
3. Gap B043→B044 0.651 s — src: b040-045.json at 08cc707 voice-b043 [286.666,291.7745] trail 0.265 → speech end 291.510; voice-b044 onset 292.160 lead 0.
4. Words unchanged — src: final_script.json B044 text == narration in fragment == TTS input.
5. Validator 0 errors — src: tools/validate_scene.py --no-smooth on root final.json with head fragments, 2026-12-11 22:23 EST.
