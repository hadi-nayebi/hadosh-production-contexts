# CTX-AUD-B106 — B106 AUDIO table (ARC-16) — start 18:40 end 18:43
- B106 IS in ChatGPT's cut: voice92 "Take the word bank. On its own, you might picture a place where you keep your money." at 720.78–725.02 s (beat start 720.233).
- Pasted into context/B106.md: AUDIO table (9 timing rows) + 8 bullets: take/pace, bank pulse, conditional money pulse, music/duck, SFX none, caption CPS, OPEN 4.7 s post-line gap, no Ravi TTS draft found.
- Word times are whisper base.en (±~50 ms) → raw; consonant-level SYNC.md onsets still to measure.
- Commits: jobcommit queued (QUEUE MODE), exit 0 each.

STATS new_items=8 sourced_items=8 events_added=9 gaps_closed=1 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no

CLAIMS:
1. "Take" starts 720.78 s, "money." ends 725.02 s in the cut — src: faster-whisper base.en word timestamps on review-cut-2e35928.mp4 714–736 s
2. "bank." 721.44–721.72 s (beat 1.21 s), matching timeline.json 1.21–1.51 — src: same whisper run + B106.md take_timing/pulse_anchor rows
3. Sentence pause 721.72–722.70 s (0.98 s) — src: same whisper run (gap between "bank." and "On")
4. Speech span −18.9 LUFS, post-line gap 725.2–729.5 s −43.6 LUFS — src: ffmpeg ebur128 on cut
5. Next voice (B107 "Meet") at 729.70 s → 4.7 s voiceless after B106 — src: same whisper run
