# U4-NAMING-EMPHASIS-AUDIT (read-only prep, Dec 26 2026)

Standard: when narration names, defines or compares something, the
picture acknowledges it; a long still while a named thing is discussed
is a gap; only necessary animation; question stillness may be
deliberate (section_zero_standards, Missing animation).

Method: census of every naming row of beats B036-B048 (locked texts;
beat windows from u4-v2.json onsets), each named thing mapped to an
anchored, case-insensitive dump-name pattern over unit4-build/dump v3,
or named UNJUDGED with reason. Emphasis inside the beat window vs the
frames just before: APPEARS (first drawn in window), MOVES, GROWS,
COLOUR (object colour). Drawn = pres>0 and basis norm over the
story-order floor. Evidence: audit.py, naming.csv, known-bad.log,
run.log, rerun.log (re-run diff-empty), spans.log.

Known-bad first (known-bad.log): planted still naming STILL, planted
moving naming EMPHASIS, planted absent naming ABSENT, through
classify()+judge() together. Locked Unit 3 reference B027 "Now draw
an arrow": EMPHASIS APPEARS+GROWS+MOVES, objects 15, drawn_in 9.

Result (run.log): rows 34, EMPHASIS 19, STILL 6, ABSENT 2, UNJUDGED 7.

Decisions written into U4-GEN-INPUTS:
1. B038 f338-534 names size and history while both are ABSENT: Size
   axis and History axis drawn 93, last f93, in-window 0 (spans.log);
   only the speed axis is drawn, and it is STILL while the speedboat
   rises. GEN build: restore or emphasise the size/history axes for
   "without touching size or history", or declare the rise carries
   the naming.
2. B041 f775-898 "Which two arrows" STILL (question beat), then B042
   houseboat and cutter both GROWS. Declare question-stillness with
   the answer beat carrying emphasis, or add a necessary pulse.
3. B043 f980-1172 cutter STILL, houseboat STILL, size/history/speed
   STILL for the whole comparison beat. Add necessary emphasis
   (reused glow/lift) or declare why still.
4. B044 f1173-1323 houseboat STILL while purpose is questioned.
   Declare deliberate stillness or emphasise.
5. Colour emphasis is unjudged here: col.f32 is object colour and
   never fired; material colour keys are judged in the GEN build
   focus-colour pass, not from this dump.
6. B037 MOVES rows may be scene lift rather than per-thing emphasis;
   GEN build confirms the named things themselves acknowledge.

Named limits: beat window is the whole beat, not the exact word
moment (no word timings in the dump); movement of a parent/scene
counts as MOVES; abstract named things (map, pattern, purpose,
coast, room) are UNJUDGED rows, not silently dropped; emphasis
quality (necessary vs noise) is Hadi's taste on the draft.
