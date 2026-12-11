# CTX-AUD-B108 — B108 AUDIO table (ARC-18) — start 18:32 end 18:35
- B108 is absent from ChatGPT's cut (cut ends 736.03 s after B107); only audio = Ravi TTS placeholder B108_voice.wav 8.994 s.
- Pasted 9 AUDIO rows into context/B108.md: cut state, take, voice span/pauses, 19 word onsets, 4 pulse candidates, music OPEN, SFX none, ARC-END OPEN, old live_starts note.
- Onsets are whisper+RMS (±~50 ms), not SYNC.md consonant measurement → raw; stressed-syllable times inside words still to measure.
- Commits: none landed (jobcommit 403 at 18:32 ×2, then GitHub rate limit 18:33 → local only).

STATS new_items=9 sourced_items=9 events_added=19 gaps_closed=1 duplicates=0 playbook_defects=1 json_writes=0 plan_ready=no
(playbook_defect: CTX.md AUD line / task point at the cut for B108, but B108 is Ravi-drafted and not in the cut — AUD for B106+ new-ending beats should point to J0084 Ravi takes.)

CLAIMS:
1. review-cut-2e35928.mp4 duration 736.033 s — src: ffprobe ~/workspace/section-zero/polish/review-cut-2e35928.mp4
2. Last cut speech is B107 "…where would you go?" ending ~734.8 s; no B108 words — src: faster-whisper base.en on cut 706–736 s
3. B108_voice.wav duration 8.994, speech 8.894, 4.93 syl/s, speed 114, −20.2 LUFS — src: _archive-2026-12-11-reset/jobs/J0084-voice-ravi-full/tmp/B108.res.json lines 6–17
4. Sentence-break pause 2.82–3.20 s in the take — src: ffmpeg silencedetect n=-40dB d=0.12 on J0084-voice-ravi-full/wav/B108_voice.wav
5. final_script.json B108 has status "new-ending-attention", dur 8.4, no start — src: .sz_jobs_base/jobs/P062-full-video/final_script.json list index 122
