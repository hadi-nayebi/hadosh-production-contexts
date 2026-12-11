# CTX-AUD-B079a — B079a AUD (ARC-10) — ravi — start 18:45 end 18:48
- B079a is NEW: not in ChatGPT's cut. Cut B079 voice ends 513.84 s, 1.03 s silence (513.93–514.96, bed −48.5 dB), then B080. Insert point = that gap.
- Measured the only takes: archived Ravi TTS J0084 (5.14 s, speech 0.05–5.09, pause 1.59–1.98) and older J0048 (6.08 s). Both placeholders in the reset archive, wording unapproved.
- Pace: 23 syl (counted per word; 22 if "every"=2) / 4.65 s speech-only = 4.95 syl/s ✓ (J0048 4.16 ✗). final_script speech 5.6/dur 6.4 ≠ take 5.04/5.14.
- Pulse table (local clock, conditional on PLAN building tips/ball — cut join shows only static 13-arrow fan): arrow 2.98, tips 3.96, ball 4.70; concept/points dropped. No SFX; score re-fill after insert, duck −6 dB.
- Skipped R-073/R-090: they are B079 takes ("three directions"), not B079a wording — not opened.
STATS new_items=7 sourced_items=7 events_added=17 gaps_closed=0 duplicates=0 playbook_defects=1 json_writes=0 plan_ready=no
(playbook defect: CTX.md AUD line points B079-family jobs at R-073/R-090, which hold B079 wording only; B079a's takes are J0084/J0048 in plans/_archive-2026-12-11-reset — add them to RESOURCES.)
CLAIMS:
1. Cut 505–518 s silencedetect −35 dB d=0.2: silence 513.930–514.958 (1.03 s) between B079 and B080 — src: ~/workspace/section-zero/polish/review-cut-2e35928.mp4
2. faster-whisper base.en cut 510–519 s: "…room for many more."@513.52–513.84, "These are a few examples from English."@514.58–516.20; no B079a words — src: review-cut-2e35928.mp4
3. J0084 B079a_voice.wav: 5.1397 s, silence 1.5888–1.9828; whisper "arrow"@3.00 "tips"@3.98 "ball"@4.72 — src: plans/_archive-2026-12-11-reset/jobs/J0084-voice-ravi-full/wav/B079a_voice.wav
4. J0084 res.json: speed 118, speech 5.04, pace 4.92, syllables 23, lufs −20.3 — src: plans/_archive-2026-12-11-reset/jobs/J0084-voice-ravi-full/tmp/B079a.res.json
5. final_script B079a kind "new", syl 23, speech 5.6, dur 6.4, start 546.76 src "est" — src: plans/.sz_jobs_base/jobs/P062-full-video/final_script.json:783-791
