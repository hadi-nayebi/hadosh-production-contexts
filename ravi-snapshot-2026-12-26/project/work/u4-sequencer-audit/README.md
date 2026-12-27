# U4-SEQUENCER-AUDIT (Dec 26, 2026)

Read-only census of every sequencer strip in the Unit 4 dump, against the
locked Unit 3 precedent: GEN sound is an external mix, never sequencer
strips carried from the source.

## Known-bad first (`known-bad.log`, PASS)

Plants through classify()+judge() together, plants 20 bad 0: clean voice
and clean colour PASS; muted MUTED, mute string NONFINITE; NaN and bool
volume NONFINITE, negative volume FAIL-VOLUME; string channel NONFINITE,
channel zero FAIL-CHANNEL; end at start FAIL-RANGE, infinite end
NONFINITE; plural and lowercase type UNKNOWN-TYPE; NaN volume key
NONFINITE, animated-flag mismatch FAIL-ANIMATED-FLAG, animated keys PASS;
same-channel overlap OVERLAP, adjacent and other-channel PASS; duplicate
name DUPLICATE-NAME. Reference locked Unit 3: source 0 judged 0
named_unjudged 0 difference 0 in every extractor, GEN spec strips 0
layer 7 mix_frames 4084 mix_takes 17, mix built by kit/audio.

## Unit 4 result (`run.log`, `strips.csv`, rerun diff-empty)

- Census: source 0 judged 0 named_unjudged 0 difference 0, and the
  extractors agree, strip_counts [0, 0, 0]. The sequencer exists
  (sequencer_present True) but holds nothing; use_sequencer False;
  sound_datablocks 0. Extractors are real reads, not stubs:
  dump_build reads sequences_all, the SDNA reader reads strip records
  with volume keys, the geometry dump reads strip_records; an empty
  list from each is a measured empty sequencer.
- Coverage: sound_coverage_frames 0 of unit_frames 1962, gaps 1,
  gap_ranges [(1, 1963)]: the source sequencer carries no voice, no
  music and no effect for any frame. Frame range 1 to 1962, fps 30.
- muted_strips 0 and volume_animated_strips 0 follow from the empty
  census; no strip exists to mute, overlap or keyframe.

## Decisions for U4-GEN-INPUTS

(1) GEN sequencer strips declared empty as in the locked Unit 3 spec;
audio is the external kit mix, music one continuous run, voice per
beat, effects separate. (2) GEN check re-proves strips 0, zero MUTED,
zero OVERLAP, zero UNKNOWN-TYPE; any strip added later is declared per
channel with type, range and volume, never inherited. (3) Volume
change only through the mix gain envelope; no volume keyframes on
strips. (4) use_sequencer stays False and sound_datablocks 0 in GEN,
re-proved, so no silent sequencer picture or sound can enter the render.

## Named limits

No extractor dumps a mute field, so mute is judged on plants and by the
empty census, not measured per strip; dump-v3 anim_volume is always
None, volume keys come from the SDNA and geometry extractors only.
Coverage counts SOUND strips only; voice/music role is by name pattern,
moot at source 0.
