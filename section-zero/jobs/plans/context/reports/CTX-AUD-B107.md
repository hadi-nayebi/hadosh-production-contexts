# CTX-AUD-B107 — B107 AUDIO table (ARC-16) — start 18:47 end 18:51
- B107 IS in ChatGPT's cut: voice93 "Meet me at the bank. If you heard that here by the river, where would you go?" at 729.70–734.17 s (beat start 727.633); last speech of the cut, 1.86 s tail to 736.03.
- Pasted into context/B107.md: ## AUDIO table (9 timing rows) + 8 bullets: take alignment (segment origin 728.76 resolves INTAKE 2.10 vs voice_start 0.98 lead-in mismatch), pace 5.29 (whisper) / 5.61 (−35 dB edges) syl/s borderline, 2 pulses (bank 730.46; river 732.90 only if on screen), level/music, SFX none, caption 17.7 CPS, voiceless gaps, OPEN inside-computer ending version.
- Word times whisper base.en (±~50 ms) → raw; consonant-level SYNC onsets still owed. Ending/runtime/stay-inside stay OPEN.

STATS new_items=8 sourced_items=8 events_added=9 gaps_closed=1 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no

CLAIMS:
1. "Meet" starts 729.70 s, "go?" ends 734.04 s in the cut — src: faster-whisper base.en word timestamps on review-cut-2e35928.mp4 726–736.03 s (/tmp/b107w.py)
2. "bank." 730.48–730.72 s and "river," 732.92–733.12 s — src: same whisper run; segment origin 728.76 + timeline.json river 4.16 = 732.92 (assets-intake/continuity/rel/timeline.json:2975-2980)
3. Non-silent spans (−35 dB/0.2 s) 729.97–730.86 and 731.85–734.17; sentence pause 0.99 s — src: ffmpeg silencedetect on cut 726–736.03
4. Speech span 729.5–735.0 −16.3 LUFS integrated; 735–736 −51.9 LUFS — src: ffmpeg ebur128 on cut
5. 18 syllables over 3.40 s speech-only = 5.29 syl/s (5.61 on −35 dB edges) — src: own syllable count + claims 1/3
