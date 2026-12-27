# U4-VOICE-PLACEMENT-AUDIT (Dec 26 2026)

Read-only. Where each narration beat's voice starts and ends against
the retimed beat frames, and where the shutter effect sits against
its beat. Pause durations are out of scope (pause audit owns them).

Sources: `unit4-ravi-v2/work/audio/u4-v2.json` beat frames,
`u4-v2-voice.wav`, `u4-v2-effects.wav`, every file under that audio
folder (recursive), locked Unit 3 GEN takes and shutter as
reference, and the inventory photo critique as a source document.
Speech is measured in short RMS hops over a small fraction of peak;
sensitivity rows in run.log show the verdicts do not flip at the
neighbouring thresholds. Onset offsets are reported, not
thresholded: no researched bound exists for them, so the locked
reference range is printed beside the Unit 4 range instead of
inventing one. A row fails only structurally: speech before its
beat frame, speech ending after the next beat frame, a silent beat,
a non-finite measurement, or an effect onset outside its beat.

## Known-bad first

known-bad.log: PASS. Plants through classify+judge together: voice
a beat early EARLY, voice overrunning the next beat OVERRUN, silent
beat NO-SPEECH, NaN onset NONFINITE, effect a beat early and effect
after its beat OFF-BEAT, infinite effect onset NONFINITE, controls
PASS. Near-miss spellings are named, never judged: lowercase beat
id, extra beat id, synonym narration file, synonym shutter file,
uppercase voice file.

## Census

- Beats and effects: source_count 14, judged_count 14,
  named_unjudged_count 0 (voice beats 13, effects 1).
- Audio files: source_count 11, judged_count 2,
  named_unjudged_count 9 (near-miss 2, other 7). Judged files are
  exactly `u4-v2-voice.wav` and `u4-v2-effects.wav`; the near-miss
  composite and reviewfix variants and every other file are named
  in run.log and are not GEN inputs.
- Unplaced speech hops 0: no voice sounds outside a beat window.

## Findings

- Voice beats 13, verdicts PASS 13. Onset offset min 2.1 max 11.4
  frames; the first beat carries the 11.4 lead-in, the rest sit at
  min 2.1 max 3.0. End margin min 22.5 max 51.4 frames before the
  next beat. No beat starts early, none overruns.
- Locked reference: voice 17, verdicts PASS 17, onset offset min
  2.1 max 10.5 frames. Unit 4 placement sits inside the locked
  range apart from the first-beat lead-in.
- Effects 1, verdict PASS. Shutter onset f698.03, off +6.03 frames
  after its beat f692, peak f701.50, end f724.19. The locked
  reference shutter sits at the same +6.03 offset after its beat.
- Inventory photo critique: snap f711, shift +7 frames. The shutter
  sound as built starts before that snap frame, so the photo shift
  decision and the shutter placement are one decision, not two.

## Decisions written into U4-GEN-INPUTS

1. Assemble voice and picture on the retimed beat frames as built;
   prove onset offsets in the GEN assembly check, never shift the
   voice bed against the picture silently.
2. First-beat lead-in 11.4 frames: declare it as the unit-opening
   lead or trim it deliberately; the rest of the bed does not move
   with that choice.
3. Shutter stays locked to the flash picture moment at its built
   offset; if the photo block takes the inventory shift, the
   shutter moves by the same shift, never alone. Decide before
   spec fill.
4. GEN audio inputs are exactly the two judged files; near-miss
   composites and older variants are do-not-use.

## Named limits

- Speech edges are hop-quantised RMS edges, not word alignments;
  which word the flash lands on is not judged here.
- The effect's owning beat is assigned from the story (the picture
  beat); a second effect segment would need its own assignment.
- Music placement and pause durations are other audits' scope.

Evidence: audit.py, known-bad.log, run.log, rerun.log
(diff-empty), placement.csv.
