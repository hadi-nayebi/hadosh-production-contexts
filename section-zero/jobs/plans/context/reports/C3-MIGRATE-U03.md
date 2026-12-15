# C3-MIGRATE-U03 (row 52807) — producer report

2026-12-14 20:34 EST, owner ravi. No GitHub calls, never live.

## STATS
- identity max |dt| = 0.000000 s (every beat end vs current staging slot, src span + pause_after_s)
- unit total 131.108 s old = 131.108 s new; 16 beats B022-B036 (+B035.1)
- compartments_core check exit 0; scene_load exit 0, MAPPED duration 131.1080
- staged queue id 1797298438305-C3-MIGRATE-U03, 4 files, spool sha256 == local, base absent (new)
- B032 words 9 -> 36, B033 words 6 -> 22 (full transcripts restored)

## CLAIMS
- Root cause was not only dropped pauses: visual_audio_block.block() took clips[0], truncating
  multi-clip B032 (5 clips) / B033 (3 clips) to first sentence. Converter now raises on multi-clip
  (+planted selftest, exit 0); consumer-check: visual_audio_block.py B032 exit 1 refusal.
- B032/B033 Ravi clips concatenated at staging at/sourceStart/len with run gain; B025 trailing
  silence trimmed; pause_after_s per beat restores old slots; 4 carry layer ends clamped.
- Owed: root include swap (check 4) not enqueued — no pristine root matching staging blob and
  stretch files hold other units' beats; check (5) superseded by landed config path.
