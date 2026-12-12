# SKEL-FIX-B043 — B043 skeleton pace/gap fix on muse/sz-next
22:15–22:19 EST. Staging muse/sz-next 7840c142bb2c2c86eea6f12c0160012b8b10ed23 (parent cbaf3bb EXEC-B039; ref re-read before non-force update; never live).
New Ravi TTS take speed 132, same final_script words "This cutter patrols the coast. On our map, it comes close to the houseboat in size, history, and speed." (25 syl REALCHECK heuristic; 26 in final_script), never time-stretched, trimmed -50 dB, 48 kHz s24 mono, -20.1 LUFS, peak -2.0 dBFS, sha256 1f057cd740ed18b9332609a210a175f9099a6e86967e19df26205f4a6c1bf0b2.
Re-measured from branch copy (SKEL-REALCHECK method, silencedetect -35 dB/0.2 s): pace 4.32→5.16 syl/s (25 syl / 4.844 s speech, internal pause 0; band 4.8–5.4 PASS; 5.37 at 26 syl, also PASS), leading 0.214→0.000 s (≤0.35 PASS), trailing 0.300→0.265 s (≤0.5 PASS), wav 5.109 s.
JSON timing only: B043 beat/voice/caption start 287.857→286.666, B042 beat end + caption boundary likewise (contiguity kept); voice clip [286.666, 291.7745]. Gap B042→B043: B042 speech ends 286.016, onset 286.666 = 0.650 s (≤0.8 PASS; was 1.06 at REALCHECK, 2.305 after B042 fix).
Gap B043→B044 now ~4.02 s (B043 speech ends 291.510, B044 onset 295.530), owed by SKEL-FIX-B044 chain compression. Validator 0 errors, 41 warnings, 124 beats (head fragments + EXEC-B039 assets fetched into wt). No ear/phone/ASR (subagent cannot listen); Ravi checks before live.
PROPOSED (ARC-4): pulse size/history/speed strip words on their spoken mentions in the new take (~3.6/4.1/4.6 s into the line, to pin by ear) when LAYER-B043 lands — src: context/B043.md HANDOFF strip rows; hadi pulse rule 2026-12-10.
STATS new_items=3 sourced_items=3 events_added=0 gaps_closed=2 duplicates=0 playbook_defects=0 json_writes=1 plan_ready=no
CLAIMS:
1. Pace 5.16 syl/s in band — src: silencedetect -35dB/0.2s on branch B043_ravi.wav at 7840c14, 25 syl / 4.844 s.
2. Leading/trailing 0.000/0.265 s — src: same silencedetect, only silence [4.844,5.109].
3. Gap B042→B043 0.650 s — src: b040-045.json at 7840c14 voice-b042 [284.0,286.015917] trail 0, voice-b043 onset 286.666 lead 0.
4. Words unchanged — src: final_script.json B043 text == narration in fragment == TTS input.
5. Validator 0 errors — src: tools/validate_scene.py --no-smooth on root final.json with head fragments, 2026-12-11 22:18 EST.
