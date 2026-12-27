# U4-TRANSCRIPT-WORDING-AUDIT — evidence

Read-only prep the first Unit 4 build consumes. No transcript edits
(locked), no fal spend, no Blender, spec, pins or delivery touched.
Reproduce (cwd PROJ):
`nice -n 15 python3 work/u4-transcript-wording-audit/audit.py --known-bad`
→ known-bad.log; `nice -n 15 python3 work/u4-transcript-wording-audit/audit.py`
→ run.log + beats.csv (13 rows). Re-run diff-empty (rerun.log).

## Sources (primary, re-derived)
- Locked transcript: `unit4-ravi-v2/work/project/Guide/Transcript.md`
  section 4, beats B036 to B048; md5 identical to the Cut 16 guide
  copy (run.log), so the locked text is the text judged.
- Beat table the retime consumed: `Guide/Cues.csv` Words column, plus
  `unit4-inventory/unit4-inventory.csv` Words-spoken fragments.
- Forced alignment: `Guide/Words.csv` grouped by cue.
- Spoken bed: `unit4-ravi-v2/work/audio/u4-v2-voice.wav`, each aligned
  word retime-mapped through the u4-v2.json pause edits; speech
  energy at every word onset, and uncovered-speech segments counted.
- Reference: locked Unit 3 beats through the same classify+judge.

## Known-bad first (through classify+judge together)
Planted dropped word in the beat table TEXT-MISMATCH; planted wrong
number (fourth for third) and added word in the alignment
WORDS-MISMATCH; silent number word NO-SPEECH; NaN energy NONFINITE;
missing transcript MISSING-SOURCE; duplicate B036 from Unit 3,
fractional B035.1, lowercase and synonym beat spellings
NEAR-MISS-NAMED; extra beat, missing beat and duplicate judged beat
named by the completeness assert. KNOWN-BAD PASS (known-bad.log).

## Census and verdicts
Transcript beats parsed 73 across sections 1 to 6; cues rows 73;
words rows 1443. Unit 4 census rows 15 = judged 13 + near-miss named
2 (the Unit 3-end duplicate B036 "You guessed it again." and
B035.1), extra, missing and duplicate all empty. Verdicts PASS 13,
NEAR-MISS-NAMED 2. Every beat's locked text, beat-table text and
alignment words agree word for word, and every aligned word sits on
speech energy in the retimed bed (minimum word energy per beat in
run.log, lowest 0.098 against the 0.02 threshold). Uncovered speech
hops 0 and uncovered segments 0: no added or dropped spoken word
shape anywhere in the bed. Inventory rows 53, Words-spoken fragments
39, empty named 14, fragments that are not transcript fragments 0.
Locked Unit 3 reference: beats 15, PASS 15 through the same judge
(text sources; its joined mix is not energy-judged, named limit).

## Numbers and vocabulary
Number words in Unit 4: third 1, two 1, fourth 1, three 1, total 4;
digit tokens none, so nothing spoken must match a written digit.
Terms first appearing in Unit 4: cutter, purpose, grid, room, home,
coast, patrols, pattern. Houseboat and speedboat were introduced in
Unit 3 (B034), vessel in B031, perpendicular in B035.1, tray in
B033, direction and arrow in B027, map and number and size and
history and computer earlier still. The words axis and z axis are
never spoken in Unit 4 (axis first appears in Unit 5, B050): the
third direction is introduced only as "a third number, pointing
straight up from the tray", so any on-screen axis naming in Unit 4
would precede its spoken introduction. Galleon is not named in
Unit 4. Photograph is first spoken in Unit 5 (B049); Unit 4 says
picture and pattern.

## Decisions written into U4-GEN-INPUTS
1. GEN narration inputs are exactly the locked B036 to B048 lines as
   judged here; the duplicate Unit 3-end B036 line and B035.1 are
   Unit 3 material, never carried into Unit 4, and beat ids in GEN
   inputs are unit-qualified so the duplicate id cannot collide.
2. No axis or z-axis wording appears on screen in Unit 4 before its
   spoken introduction in Unit 5; the third direction is named only
   as the narration names it (third number, straight up, speed).
3. Cutter and purpose are new spoken terms in Unit 4 (B042, B044):
   their naming emphasis is judged at those beats, not before.
4. Spoken word identity is not ASR-proved (named limit below): GEN
   assembly re-proves wording by ASR or Hadi's listen before lock;
   until then the three-source agreement plus speech-presence proof
   is the wording evidence, never silently upgraded.

## Named limits
- No ASR package or complete model is available on this machine
  (faster-whisper absent, cached model incomplete, install target
  too small), so spoken word identity (third versus fourth as
  actually voiced) is proved only by three-source text agreement
  plus speech energy at every aligned word and zero uncovered
  speech. A same-length word substitution inside a take would not
  be caught here; decision 4 carries that proof to GEN.
- Alignment word onsets are pre-retime local frames mapped through
  the pause edits; energy window is onset to onset+0.25 s and cover
  windows run to the next onset (capped), so a very short added
  word inside a long word window could hide; uncovered hops 0 at
  the 0.02 threshold with minimum word energy 0.098.
- Vocabulary census covers the listed term set, not every content
  word; first-appearance is by transcript section order.
- Unit 3 reference energy not judged (joined mix file).
