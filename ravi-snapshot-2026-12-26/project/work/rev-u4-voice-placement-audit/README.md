# REV-U4-VOICE-PLACEMENT-AUDIT verdict: right way

No must-fix. Critical list covered:

- Known-bad re-run from scratch copy diff-empty (known-bad-rerun.log):
  voice EARLY/OVERRUN/NO-SPEECH/NONFINITE, effect OFF-BEAT/NONFINITE,
  controls PASS, near-miss spellings named — through classify+judge.
- Audit re-run diff-empty (run-rerun.log), placement.csv byte-identical:
  voice beats 13 PASS 13, onset offset rest 2.1..3.0 f, first-beat
  lead-in 11.4 f, end margin 22.5..51.4 f, unplaced speech hops 0;
  thresholds 0.015/0.06 verdicts unchanged PASS 14.
- Shutter re-derived independently at sample level (census.log):
  effects wav 48000 Hz, 65.400 s, onset f698.03, end f724.19,
  peak f701.50; voice wav 65.400 s = 1962.0 frames. Offset +6.03 f
  after B040 f692, same as locked Unit 3 shutter (U3-REF voice 17
  PASS 17, onset offset 2.1..10.5 f, shutter off +6.03 f PASS).
- Census: beats+effects 14 judged 14 named_unjudged 0; files 11
  judged 2 (exactly u4-v2-voice.wav + u4-v2-effects.wav) named
  unjudged 9. Reviewer synonym census (census.py/census.log):
  count_outside 1 (u4-v2-mix.wav typed other, named; consumer
  decision (4) exact-inputs/do-not-use covers it). Take ids 13 all
  voice-beat.
- Decisions (1)-(4) verified in U4-GEN-INPUTS task text, depends_on
  includes the audit: retimed-frame assembly + prove offsets, never
  shift bed silently; first-beat 11.4 f declare/trim; shutter moves
  with the photo +7 f shift, never alone; exact two GEN audio inputs.

Archive (2 rows, archive_report.py --check rc 0):
1. Windowed measurement: speech is sliced per beat window, so
   OVERRUN is unreachable in the live path and EARLY fires only via
   hop rounding when speech fills the first hop (census.log
   WINDOW-PLANT: continuous overrun B040 margin 0.00 PASS, B041
   onset_off +0.00 PASS; early voice B039 margin 0.10 PASS, B040
   EARLY at -0.10). Detection rests on the offset/margin numbers,
   which the consumer carries (rest 2.1..3.0, margin 22.5..51.4,
   unplaced 0 prove no early/overrun live) plus decision (1) prove
   offsets in GEN. Lesson folded into worker_research Lessons.
2. Synonym/other forms: plants B040.1, B36, dialogue.wav,
   speech-stem.wav type other UNJUDGED (named in census form),
   effect-segment-x types effect (internal generated names only, no
   live input); count_outside 1 named above. Lesson already in
   worker_research census line.

Named limits accepted on builder evidence: RMS-hop edges not word
alignments, effect owning beat assigned from story, music/pause
scope elsewhere.
