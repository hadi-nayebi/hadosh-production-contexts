# CLK-ALL report — start 12:06:51 end 12:08:58 EST (2.1 min)
Measured cut start/end by offline ASR (faster-whisper base.en, +0.10 s applied) on cut audio 230–312 s: B036–B048 full, B049 start only, B050 remaining (outside window). Output plans/context/CLOCK.md; raw words plans/jobs/CLK-ALL/words.json.
Findings: final_clock.json tracks the cut within ±0.5 s on all 14 measured beats; spec.json/HANDOFF run 3.1–3.8 s early on every beat from B036 (not only B041+). Film−cut drifts: voice offset 12.25/14.33/13.82/13.33 for B036–B039; the 10.43 picture offset ≠ voice offset. Workshop takes (+264.20) agree within 0.0–0.38 s.
playbook defects: 1) CTX v11 lessons say spec is early "from about B041 on" — it is early from B036; 2) the brief named ~/workspace/tools/venv-capture python, but whisper lives in ~/workspace/tools/whisper-venv (faster_whisper; pass numpy audio, the av file path breaks).
STATS new_items=15 sourced_items=15 events_added=0 gaps_closed=14 duplicates=0 playbook_defects=2 json_writes=0 plan_ready=no
CLAIMS:
1. B036 cut start 238.48: ASR "You" 238.38 (+0.10). src: plans/jobs/CLK-ALL/words.json
2. B041 cut start 267.66: ASR "Which" 267.56; final_clock "41" start 267.667. src: words.json; assets-intake/review/final_clock.json "41"
3. spec.json puts B036 at 3:54.640 = 234.64, 3.84 s before the cut's "You" at 238.48. src: assets-intake/review/spec.json beats."36"; words.json
4. Live B037 voice run starts at film 258.372 (voice-b037), cut B037 "Let" at 244.04 → film−cut 14.33 (B036: 250.733−238.48 = 12.25). src: live b036-040.json audio_runs.audio-8[voice-b036/voice-b037]; words.json
5. Workshop take "fourth" start 27.427 + first word 0.13 + 264.20 = 291.76 = ASR "To" 291.66+0.10. src: assets-intake/workshop/ending-cues.json takes.fourth; words.json
