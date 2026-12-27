# U4-BEAT-TIMING-AUDIT (Dec 26 2026)

Read-only Unit 4 prep. Per beat: frames allotted vs narration speech,
beat share, every timed visual event (entrance, exit, camera segment)
assigned to beat and to speech or pause, and named entrances timed
against their naming word. Pause lengths are out of scope (pause
audit); story-order verdicts belong to the story audit, this audit
prints the landing offsets the GEN build must land or declare.
Evidence: audit.py, beats.csv, events.csv, named.csv, known-bad.log,
run.log, rerun.log (rerun diff-empty, CSVs unchanged).

## Known-bad first

Plants through classify()+judge together: entrance finishing after
its naming word LATE-FINISH, landing control LANDS-ON-WORD, settled
long before LANDS-BEFORE-WORD, NaN/bool/settle-before-first
NONFINITE, beat speech overrun/early SPEECH-OVERRUN, silent beat
NO-SPEECH, NaN margin NONFINITE, control PASS, lowercase/duplicate/
synonym spellings near-miss named. Locked Unit 3 reference beats
through the same beat judge: PASS 17, end_margin min 5.2. Named-event
judge reference scope is the synthetic control; no Unit 3 named-object
table is re-derived here (named limit).

## Census

Beats: source_count 15, judged_count 13, named_unjudged_count 2
(the Unit 3 duplicate rows B035.1 and B036, near-miss named).
Events: source_count 956, judged_count 956, named_unjudged_count 0;
every entrance, exit and camera segment in the dump is assigned a
beat and speech-or-pause, events outside beats 0.

## Findings

Beat budget: unit frames 1962, allotted sum 1962, share_pct sum
100.0, words sum 180, speech_f sum 1484.1, pause_f sum 477.9.
Beat verdicts PASS 13: speech sits inside every beat, onset_off
2.1 to 11.4, end_margin 22.5 to 51.4. Pause-heavy beats 0.
Largest beat B047 allotted 208 share 10.6%; smallest B042 allotted
81 share 4.13%. B036 carries the long lead-in: onset_off 11.4,
pause_f 62.8, share 7.24%.

Events: total 956, entrance 446, exit 508, camera-segment 2;
when speech 631, pause 325. Entrances speech 338 pause 108; exits
speech 293 pause 215; camera segments speech 0 pause 2 (both camera
moves start in a pause). Event load is uneven: B036 total 259
(speech 124 pause 135), B039 total 248 (speech 235 pause 13),
B047 total 126, B038 total 94 with pause 84, while B042 total 0 and
B041 total 4 (exit 4 only) have no entrance or camera event at all.

Named entrances, rows 11: LANDS-ON-WORD 3, LANDS-BEFORE-WORD 7,
LATE-FINISH 1.
- Lands on the word: B036 | Speed axis settle_off 0 on pointing;
  B037 | Lift houseboat settle_off 7 inside houseboat;
  Fleet | Cutter settle_off 0 on cutter.
- Settled just before the word (lead-in shape): the three B045
  highlights settle_off -2 each on size, history, speed;
  Trial | Segment.006 settle_off -2 on arrow;
  B048 | Phosphor settle_off -12 on computer.
- Settled long before the word: B037 | Parallel to size
  settle_off -80 on grid; B046 | FOURTH underline settle_off -62
  on fourth. These match the story audit's early groups; the timing
  offset is the GEN declaration size.
- Late finish: Photo | rim first 708 on picture word_onset 708,
  settle 718 against word_end 717, settle_off 10, LATE-FINISH.

## Decisions written into U4-GEN-INPUTS

1. Beat allotments are the retimed table as measured; GEN assembly
   re-proves per beat onset_off and end_margin non-negative and
   pause-heavy 0, never shifting a beat silently.
2. Named entrances land their settle inside the naming word, or the
   lead is declared per asset: grid settle_off -80 and fourth
   underline settle_off -62 are declared early or delayed to their
   words; highlight/trial settle_off -2 and phosphor settle_off -12
   are declared land-on-word lead-in or shifted.
3. Photo settle lands by word_end 717 or the late finish is declared;
   GEN check re-proves zero LATE-FINISH among named rows.
4. Pause-timed events are declared per beat or retimed under speech:
   pause 325 of 956, exits pause 215, B038 pause 84, B036 pause 135.
   Camera moves starting in pause (camera-segment pause 2) are
   declared with their beats.
5. Still beats are declared or given naming emphasis: B042 total 0
   timed events and B041 total 4 exits only; grow-only emphasis is
   not an entrance event and must be named as the beat's motion.

## Named limits

Speech per beat is one span from first to last speech hop, so pauses
inside a beat count as speech for event placement. Word end is the
next word onset, not a measured word offset. Settle is a basis proxy
(first frame at the settled-basis threshold stated in audit.py), not
a perceptual landing. Named rows are exact representative objects,
not every named thing; a renamed object refuses by name. Events are
drawn-state transitions plus camera segments; grow/move inside a
drawn span is timed only for named rows. Unit 3 reference covers the
beat judge only.
