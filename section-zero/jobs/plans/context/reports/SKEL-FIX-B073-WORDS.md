# SKEL-FIX-B073-WORDS (row 5404) — start 2026-12-11 23:57, end 2026-12-12 00:03 EST
Result: ASR spelling only — current B073 Ravi take says the script words; no new take, nothing staged, zero GitHub, live untouched.
- Take checked: system/scenes/assets/audio/voice/placeholder-ravi/B073_ravi.wav, git blob bb86036c6eff7acf3cb22828b995d0f2752aea6d (= stage state.json rem, head cedd9e4; no B073 path in STAGE_QUEUE.jsonl), copy work/skelfix-b073-words/current-B073_ravi.wav.
- skel_asr.py (faster-whisper small.en int8): "The houseboat pointed us toward Holmes. The cutter has a different purpose. Where does the cutter's step point?" WER 5.6%, only homes→Holmes.
- Word-level probe (work/skelfix-b073-words/probe.py): plain "Holmes" 1.20–1.48 s p=0.767; with domain prompt → "homes" at the same 1.20–1.48 s, rest identical. Control (fresh scratch Ravi TTS, same words, not landed) → "homes" plainly (p=0.576). Homes/Holmes are the same phonemes /hoʊmz/ → spelling choice of the language model, not a wrong word.
- Pace NOT fixed here (separate row 5326 SKEL-FIX-B073: realcheck 6.15 syl/s, gap 1.005 s); this worker measured −35 dB speech-only ≈6.9 syl/s (26 syl / 3.76 s). 5326's new take must ASR-verify "homes".
STATS new_items=1 sourced_items=1 events_added=0 gaps_closed=1 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. Staging blob of B073_ravi.wav is bb86036c… — src: goals/section-zero-polish-through-language-space/hidden_files/stage/state.json rem
2. Local copy hashes to the same blob — src: git hash-object work/alt-land-b016-mirror/system/scenes/assets/audio/voice/placeholder-ravi/B073_ravi.wav
3. Plain ASR hears "Holmes" (only error) — src: work/skelfix-b073-words/asr-current.json
4. Prompted ASR of the same audio gives "homes" at the same 1.20–1.48 s span — src: probe.py output (this report)
5. Fresh TTS control of the same words decodes "homes" — src: work/skelfix-b073-words/control-tts.wav + probe.py output
