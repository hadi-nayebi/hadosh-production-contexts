# CTX-AUD-B109 — B109 AUDIO table (ARC-20) — start 18:40 end 18:43
- B109 is absent from ChatGPT's cut (cut ends after B107 ~734.8 s); only audio = Ravi TTS placeholder B109_voice.wav 10.480 s, speed 102.
- Pace: reported 4.85 syl/s; net of 3 pauses 4.91 (in 4.8–5.4 band); gross 4.53 (below) — band is speech-only, take passes.
- Pasted 10 AUDIO rows into context/B109.md: cut state, take, pace, voice span/pauses, 24 word onsets, 3 pulse candidates, slot mismatch (+2.08 s vs dur 8.4; trimming the step-out tail per ENDING_MAP gives ≈7.0 s at a clean 6.98–7.50 silence), music OPEN, SFX none, old live_starts note.
- Onsets whisper+RMS (±50–80 ms), two whisper starts sit inside measured silences (to, step) → corrected to silence end; raw.
- Commits: queued via jobcommit (queue mode), exit 0.

STATS new_items=10 sourced_items=10 events_added=24 gaps_closed=1 duplicates=0 playbook_defects=1 json_writes=0 plan_ready=no
(playbook_defect: same as B108 — CTX.md AUD line points AUD at the cut/R-105 clones; B106+ new-ending beats need a pointer to J0084 Ravi takes.)

CLAIMS:
1. B109_voice.wav duration 10.4797 s — src: ffprobe _archive-2026-12-11-reset/jobs/J0084-voice-ravi-full/wav/B109_voice.wav
2. speed 102, speech 10.38, 47 syl, pace_syl_s 4.85, −20.2 LUFS; try speed 130 = 6.48 — src: _archive-2026-12-11-reset/jobs/J0084-voice-ravi-full/tmp/B109.res.json
3. Pauses 2.83–2.96, 6.98–7.50, 8.73–8.88 s — src: ffmpeg silencedetect n=-40dB d=0.12 on B109_voice.wav
4. final_script B109 dur 8.4, src "cut", status "new-ending-attention" — src: .sz_jobs_base/jobs/P062-full-video/final_script.json L1234–1239
5. ENDING_MAP row 17 drops "let's step back out of the computer" — src: context/ENDING_MAP_PROPOSAL.md L25
