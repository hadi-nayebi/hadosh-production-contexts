# CTX-AUD-B075a — B075a AUDIO + pulse table (ARC-9) — start 18:46 end 18:49 EST
- B075a is absent from ChatGPT's cut (grounded B075 ends at 14.47 s = B076 start); measured the Ravi TTS placeholder J0084 wav/B075a_voice.wav (4.596 s) instead.
- Speech 0.08→4.43 s; 22 syllables (own count); 5.06 syl/s on voiced span (in band), 5.43 if the 0.30 s pause is stripped (borderline).
- Wording heard = P056 wording exactly. Pulse proposal: category 1.02 (optional) · boats 1.99 · directions 3.13 · kinds 3.92 s, all ≥0.5 s apart.
- Score: continuous workshop-score extension, −6 dB duck; insert means re-run music_fill.py. SFX none. Voice Ravi-only until clone of final wording.
- 1 OPEN gap: pulse targets depend on B075a picture; beat length estimates 4.0/4.4/5.2 vs take 4.60 s.
STATS new_items=10 sourced_items=10 events_added=4 gaps_closed=0 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. B075 grounded section offset 7.67 s, 6.8 s long; B076 offset 14.47 s — src: context/B075.md:30, context/B076.md:30 (grounded.timing.json:170/:266)
2. Take duration 4.596 s, 48 kHz; manifest pace 5.38, syllables 22, lufs −20.2 — src: _archive-2026-12-11-reset/jobs/J0084-voice-ravi-full/tmp/B075a.res.json
3. Final wording "So even inside one category, like boats, smaller directions sort them into kinds." est 4.0 (4.4) s, 14 words — src: plan/VOICE_BATCH_arc-v4.md:14
4. Whisper word times: category 1.04–1.48, smaller 2.64, directions 2.96–3.40, kinds 3.94–4.18 — src: faster-whisper base.en on J0084 wav/B075a_voice.wav
5. Voice-band (300–3400 Hz) speech 0.08→4.43 s, pause 2.45–2.75 s, peak −11.4 dB — src: 10 ms RMS on the same wav
