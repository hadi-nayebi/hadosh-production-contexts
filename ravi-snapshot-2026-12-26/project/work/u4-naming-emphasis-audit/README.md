# U4-NAMING-EMPHASIS-AUDIT redo (read-only prep, Dec 26 2026)

Standard: when narration names, defines or compares something, the
picture acknowledges it; a long still while a named thing is discussed
is a gap; only necessary animation; question stillness may be
deliberate (section_zero_standards, Missing animation). Movement
contradicting the words is CONTRADICTS, never emphasis.

Redo of the shortcut round (pre/ holds it): boat rows now classify
every dump key carrying the boat name -- arrow, card, leader, pin,
Model and Fleet shape members, suffix variants -- census speedboat
keys 17, houseboat keys 18, cutter keys 25, count_outside 0 each
(run.log). Per-member drawn/absence is in members.csv (member_rows
373) and absent members are named in naming.csv, so aggregation
cannot mask ABSENT members; size, history and speed are separate
rows. The two-arrows row judges arrow members and names excluded
shape/card members in naming.csv. Drawn = pres>0 and basis over the
story-order floor; non-finite present frames are flagged per member.
Evidence: audit.py, naming.csv, members.csv, known-bad.log, run.log,
rerun.log (re-run diff-empty), spans.log.

Known-bad first (known-bad.log), through metrics_for+classify+judge
on a synthetic dump: planted Fleet-shape naming EMPHASIS with the
absent card member named, planted still STILL, planted absent
ABSENT, planted stays-put mark rising CONTRADICTS, planted
NaN-basis ABSENT with nonfinite flagged. Locked Unit 3 reference
B027 "Now draw an arrow": EMPHASIS, objects 15, drawn_in 9.

Result (run.log): rows 36, EMPHASIS 20, CONTRADICTS 1, STILL 4,
ABSENT 4, UNJUDGED 7.

Decisions written into U4-GEN-INPUTS:
1. B038 f338-534 names size and history while both are ABSENT: Size
   axis and History axis last f93, in-window 0 (spans.log); speed
   axis STILL, Indicator | SPEED absent, while the speedboat rises.
   GEN build: restore or emphasise the size/history axes for
   "without touching size or history", or declare the rise carries
   the naming.
2. B038 mark on the tray CONTRADICTS: Map pin | speedboat rises
   z 2.147..2.403 (pos 0.2560) while narration says "Its mark on
   the tray stays put." GEN build: keep the pin on the tray mark
   (plan position only) or declare/change the words; the rise is
   not emphasis.
3. B041 f775-898 "Which two arrows" STILL, objects 8, drawn 8
   (question beat), then B042 houseboat and cutter both GROWS.
   Declare question-stillness with the answer beat carrying
   emphasis, or add a necessary pulse.
4. B043 f980-1172 cutter EMPHASIS: Fleet | Cutter appears f983,
   grow 0.972, pos 0.2813 -- the picture acknowledges the cutter.
   Houseboat STILL, objects 18, drawn 12, absent members named in
   naming.csv. Size ABSENT and history ABSENT (axis and Indicator
   each, drawn 0, spans.log), speed STILL with Indicator | SPEED
   absent: same absence class as decision 1. GEN build: emphasise
   the houseboat and restore/emphasise size/history, or declare.
5. B044 f1173-1323 houseboat EMPHASIS: Fleet | Houseboat.001
   appears f1176, grow 0.983, pos 0.0446 -- the picture
   acknowledges the houseboat while purpose is questioned. Confirm
   the shape entrance is the intended acknowledgement.
6. Colour emphasis is unjudged here: col.f32 is object colour and
   never fired; material colour keys are judged in the GEN build
   focus-colour pass, not from this dump.
7. B037 MOVES rows may be scene lift rather than per-thing emphasis;
   GEN build confirms the named things themselves acknowledge.

Named limits: beat window is the whole beat, not the exact word
moment (no word timings in the dump); movement of a parent/scene
counts as MOVES; abstract named things (map, pattern, purpose,
coast, room) are UNJUDGED rows, not silently dropped; emphasis
quality (necessary vs noise) is Hadi's taste on the draft.
