# SKEL-FIX-B094j-WORDS (row 5408) — start 23:52 end 00:14 EST 2026-12-11/12
- Before: staging take B094j_ravi.wav blob 0d0b1a0 (6.549 s), faster-whisper small.en: "Every nass arrow points one far away" — WER 9.1%; pace 30 syl / 5.080 s speech = 5.91 syl/s at -35 dB (d=0.05), also above the 4.8–5.4 band.
- New Ravi TTS take, same final_script words, tts speed 120 (tried 110–128 + 5 spelling hints at 110; plain text was best), never stretched, no clone; trimmed, loudnorm two-pass → -20.1 LUFS, peak -1.6 dBFS, 6.81275 s.
- After: ASR "Every Ness arrow points one far way, the quality of being. That's where boatness pointed all along." WER 0 (capitalisation only); pace 5.30 syl/s at -35 dB, 5.21 at -40 dB.
- JSON (b094e-094j.json only): voice-b094j 712.7–719.51275; B094i/B094j boundary 712.518→712.45; caption nodes 710.316667; asset sha + note. Validator overlay 0 errors, 48 warnings (same as before). Enqueued 1797052350104-SKEL-FIX-B094j-WORDS, base-from pristine (blob 444973ec / 0d0b1a0d), exit 0.
STATS new_items=5 sourced_items=5 events_added=0 gaps_closed=1 duplicates=0 playbook_defects=0 json_writes=1 plan_ready=no
CLAIMS:
1. Old take misheard ness→nass, way→away — src: faster-whisper small.en on staging blob 0d0b1a0de8db4113d899a6a3a8ec910df6625145
2. New take ASR WER 0 — src: work/skelfix-b094j-words/tries/F120.wav (sha256 7ccc3e9b1d8aedae01390f44cde3b2c6dc9686127f516bd9c72c5e7b4045b30d)
3. New pace 5.30 syl/s speech-only at -35 dB d=0.05 (30 syl by hand, net 5.656 s) — src: work/skelfix-b094j-words/measure.py on F120.wav
4. Timing change limited to b094e-094j.json audio_runs.audio-skel-b094e-094j voice-b094j, beats B094i/B094j boundary, nodes.film skel-cap-b094i/b094j — src: diff pristine vs mirror under work/skelfix-b094j-words/
5. Validator 0 errors after overlay — src: tools/validate_scene.py --no-smooth on /tmp overlay of work/alt-wt + the 2 files
