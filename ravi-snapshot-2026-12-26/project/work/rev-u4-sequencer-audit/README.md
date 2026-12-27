# REV-U4-SEQUENCER-AUDIT verdict: right way (Dec 26, 2026)

No must-fix. Critical list covered:
- Known-bad and live re-runs from a scratch copy (symlinked dumps,
  csv written in scratch) diff-empty, strips.csv byte-identical:
  muted/mute-string/NaN+bool volume/negative volume/string+zero
  channel/end-at-start/inf end/plural+lowercase type/NaN volume
  key/animated-flag mismatch/same-channel overlap/duplicate name
  refused by name through classify()+judge(); clean voice, clean
  colour, adjacent, other-channel, animated-keys PASS.
- Extractor verified in source: dump_build.py writes sequencer
  from sequence_editor.sequences_all with s.type/s.channel/
  frame_final_start/end/volume (anim_volume always None, named);
  empty list is a measured empty sequencer, not a stub.
- Census re-derived independently (census.py/log): Unit 4 strips
  0 in dump-v3/sdna-v3/geom-v3, types [] count_outside 0;
  sequencer_present True, use_sequencer False, sound_datablocks
  0, frames 1-1962 fps 30, sound coverage 0 of 1962. Reference
  Unit 3 strips 0 in all three extractors; GEN spec strips 0
  layer 7 mix_frames 4084 mix_takes 17 kit/audio.
- Decisions (1)-(4) verified in U4-GEN-INPUTS task text; its
  depends_on includes U4-SEQUENCER-AUDIT.
- Unseen-spelling census: live strip types outside KNOWN_TYPES
  count_outside 0 (no strips). Reviewer plants the builder did
  not contain: AUDIO, MULTICAM and trailing-space SOUND types
  UNKNOWN-TYPE; mute int NONFINITE.

Archive: 3 rows, lesson folded into worker_research same hour --
(1) judge() raises TypeError on unhashable type (list) instead
of refusing by name (live strips 0, crash fail-closed);
(2) declared dimensions never judged: volume 1e9, negative
volume-key value, key outside strip range, channel 10^6,
fractional start PASS (live strips 0, consumer declares strips
empty and any later strip per channel with type/range/volume);
(3) duplicate/overlap peer identity assumed: duplicate missed
when peers excludes self, equal self-copy reads OVERLAP (live
census passes the strip list itself, strips 0).
