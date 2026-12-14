# AUDIO-PULSE-ANCHOR-REDO producer report (row 33211, 2026-12-14 01:07 EST)
STATS: new_items=7 sourced_items=7 gaps_closed=0 json_writes=1
CLAIMS:
1. Staging b036-040.json (base c9b629b8, enqueue 1797228436650-AUDIO-PULSE-ANCHOR-REDO):
   beat B038 words[18] {id,word,onset_s} from plans/context/audio/onsets/B038.json;
   7 pulses at={beat,word_id,offset_s} (w03 -0.024825, w06 +0.102675, w12 -0.022325 x2,
   w15 +0.150175, w16 -0.187325, w18 +0.105175), 7 say-*-b038 cues removed;
   resolved at diff vs old say-cue at = 0.0 s x7.
2. tools/validate_compartments.py ERRORs on planted word_id B038.w99 and on
   absolute/say-* pulse for a beat with a word table; validate_scene --no-smooth
   exit 0, 0 errors, anchored_pulses=7 legacy_pulses=23; test_compartments 45/45.
3. Resolvers scene_sequence.py + player.js resolve anchors identically
   (276.286325) and ERROR on B038.w99; consumer-check audio_anchor_check
   --selftest PASS 7/7, --scene b036-040 "7 word-anchored", 0 pulse errors.
4. Remainder: 23 legacy pulses on beats without word tables still absolute/say-*
   (INFO-counted); B038 done-when met, film-wide not yet.
