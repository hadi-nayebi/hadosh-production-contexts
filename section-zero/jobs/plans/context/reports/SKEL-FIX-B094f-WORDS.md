# SKEL-FIX-B094f-WORDS (row 5407) — start 23:50 end 00:21 EST 2026-12-11/12
- Before: staging take B094f_ravi.wav blob 460bcac3 (4.388 s), faster-whisper small.en re-run: "Take boat away, and the nest part is left. Move that part to house, house-ness." (nest p=0.867) — same as SKEL-ASR WER 20%; pace 17 syl manual / 3.507 s speech = 4.85 syl/s at -35 dB (d=0.05).
- New Ravi TTS take, same final_script words, comma-pause pronunciation hint ("the ness, part ... to house, houseness"), tts speed 130, never stretched, no clone; +1.0 dB + limiter, 48 kHz s24 mono, 4.477958 s, -20.85 LUFS, peak -1.47 dBFS. Plain/quotes/nes/nehss/caps/period/ellipsis variants all still heard as nest/nass/nesh (19 tries, work/skelfix-b094f-words/tries/); trimming lead silence or loudnorm flipped the winning take back to nest, so lead/trail kept.
- After: ASR "Take Boat Away and the Ness part is left. Move that part to House, House Ness." (Ness p=0.49; houseness split = tokenisation only); pace 5.11 syl/s at -35 dB (net 3.325 s), 4.57 at -40 dB disclosed.
- JSON (b094e-094j.json only, rebuilt on pristine2 blob faf9ea45 after B094j landed 4e32541; B094j values kept): 4 leaves — voice-b094f end 694.785792->694.875958 + why, asset sha256 6636c007... + note. Validator overlay 0 errors, 48 warnings. Enqueued 1797052875612-SKEL-FIX-B094f-WORDS, base-from pristine2, exit 0. Zero GitHub, never live. Ear/phone check owed at VERIFY.
STATS new_items=5 sourced_items=5 events_added=0 gaps_closed=1 duplicates=0 playbook_defects=1 json_writes=1 plan_ready=no
CLAIMS:
1. Old take misheard ness->nest p=0.867 — src: faster-whisper small.en on staging blob 460bcac381606dcab7293faa57552654606b0c26
2. New take ASR hears Ness/House Ness — src: work/skelfix-b094f-words/conv130f_g10.wav ASR run 00:20 EST
3. New pace 5.11 syl/s speech-only at -35 dB d=0.05 (17 syl by hand, net 3.325 s) — src: work/skelfix-b094f-words/measure.py on conv130f_g10.wav
4. Timing change limited to b094e-094j.json 4 leaves on base faf9ea45 — src: diff work/skelfix-b094f-words/pristine2 vs mirror2
5. Validator 0 errors 48 warnings; enqueue 1797052875612-SKEL-FIX-B094f-WORDS — src: work/skelfix-b094f-words/validate.out; stage_writer.py enqueue output
