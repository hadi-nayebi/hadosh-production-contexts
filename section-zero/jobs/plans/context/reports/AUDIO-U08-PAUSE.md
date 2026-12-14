# AUDIO-U08-PAUSE report (row 19313, 2026-12-14 02:00 EST, dispatcher worker)

## STATS
- B079.1 staging compartment: b076-080.json timing.src [579.004815, 583.359732], dur 4.354917 = lead 0.25 + take 3.904917 + tail 0.20; clip voice-b079.1 at 0.25.
- Entry silence before: B079 tail 0.20 + B079.1 lead 0.25 = 0.45s. Exit before: 0.20 + B079.2 lead 0.25 = 0.45s.
- Edit: B079 timing.pause_after_s = 0.35; B079.1 timing.pause_after_s = 0.35 (src windows preserved, B032 precedent; equivalent to exec2041 lead 0.6 / tail 0.55 simulation).
- Entry silence after: 0.20 + 0.35 + 0.25 = 0.80s. Exit after: 0.20 + 0.35 + 0.25 = 0.80s. Film duration 1200.782607 -> 1201.482607 (+0.70s, derived; no absolute film second stored).
- Checks on pristine staging copy (work/33458-pristine, root blob 8ba1739676a0): validate_compartments 0 errors 0 warnings (pristine also 0/0); audio_layout --check ok; music_fill --write 10 edits then --check current; sequence_cache --write.
- Enqueue: stage_writer 1797231657489-AUDIO-U08-PAUSE, 2 files, based=2; root blob 8ba1739676a0 -> 932c2cdc2d15, b076-080.json c205e3b2d445 -> 2004a91e2047 (spool != base).
- First enqueue attempt from live-branch copy refused exit 5 (stale base cdc3dd48 vs staging 8ba17396), nothing queued.

## CLAIMS
- Row 19313 flipped claimed -> done-unreviewed; staging enqueue only, live branch untouched.
- Ear check ?t=B079.1 and live promote still owed after staging lands and review passes; no live credit claimed.
- Remaining Unit 8 voice joins still 0.45s; per-beat pause rows still owed (exec2041).
