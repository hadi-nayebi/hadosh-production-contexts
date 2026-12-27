# U4-PAUSE-RETIME-AUDIT-2 — evidence (redo)

Redo of U4-PAUSE-RETIME-AUDIT after REV-U4-PAUSE-RETIME-AUDIT
(shortcut): round 1 classified intra-beat gaps with a duration floor,
so short sentence pauses were labelled phrase and the census and
consumer counts were wrong. This redo classifies every intra-beat gap
by boundary order and position in the locked beat text (monotonic
assignment to punctuation boundaries by span fraction; phrase only at
a comma/clause boundary or an unmatched hesitation gap, named).
Duration never decides the kind. The over-bound list is unchanged;
the census, verdicts and under-range counts below are corrected.

Read-only prep the first Unit 4 build consumes. No Blender, spec, pins
or delivery touched. Reproduce (cwd PROJ):
`nice -n 15 python3 work/u4-pause-retime-audit-2/audit.py --known-bad`
→ known-bad.log; `nice -n 15 python3 work/u4-pause-retime-audit-2/audit.py`
→ run.log + pauses.csv (23 rows). Re-run diff-empty (rerun.log).
Threshold sensitivity: sensitivity.log.

## Sources (primary, re-derived)
- `unit4-ravi-v2/work/audio/u4-v2-voice.wav` — voice only, 65.40s.
- `unit4-ravi-v2/work/audio/u4-v2.json` — beat take onsets + retime edits.
- Beat texts B036 to B048: locked lines (Transcript.md).
- Reference: locked Unit 3 take set (`unit3-build/audio/u3-gen.json`).
- Bounds (section_zero_standards pause ceiling): sentence 0.7-0.95 s,
  idea/section 1.1-1.5 s, rhetorical question 1.6 s, never above bound.
  Beat boundary = idea break; phrase (comma/clause) pauses have no
  researched bound in the standard: named, unjudged.

## Known-bad first (through classify+judge together)
Planted short sentence pauses in a no-comma beat (gaps 0.46 and 0.37,
the B037 live shape) classify sentence UNDER, not phrase. Planted
sentence pause 2.00 s OVER; sentence 0.85 s OK. Comma+sentence beat
with gaps at the sentences (0.42 and 0.39, B045 live shape) classify
sentence; sentence-then-comma boundaries classify sentence then
phrase; comma-only and no-boundary hesitation gaps classify phrase;
question inside a beat at 1.62 s rhetorical OVER; inter-beat plants
rhetorical 2.20 OVER and 1.60 OK, idea 1.90 OVER and 1.30 OK; unseen
kind spelling refused by name. KNOWN-BAD PASS (known-bad.log).

## Census (corrected)
Voice span 0.38-64.63s of 65.40s (1962f). Gaps of 0.20 s or more: 23
— kinds sentence 7, phrase 3, idea 9, rhetorical 4. Verdicts OVER 4,
OK 4, UNDER 12, UNJUDGED-phrase 3; judged 20 of 23. Every gap
classified with its boundary basis in pauses.csv; none unplaced. The
phrase rows are B036 and B046 at comma boundaries and B048 an
unmatched hesitation gap (that beat text has no internal punctuation
boundary), named in the basis column. Sensitivity
(sensitivity.log): at a stricter silence threshold durations shrink;
3 of the 4 OVERs stand, B044 to B045 flips (1.71 to 1.59 s).

## Over bound — decide before spec fill
1. **B036 to B037, 1.81 s idea OVER** (frame 91, "...straight up from
   the tray. | Let this grid mark..."). Robust at both thresholds
   (1.78 s). Trim about 0.31 s in GEN audio (pause edit moves voice
   only) or declare the visual running under it (camera lands, Z axis
   grows) with a meaning line — never narrate the picture.
2. **B039 to B040, 1.65 s rhetorical OVER** (frame 644, "...number for
   speed? | Let's keep a picture..."; 1.62 s at stricter threshold).
   Marginal: trim to the 1.6 s bound or declare.
3. **B044 to B045, 1.71 s rhetorical OVER, threshold-sensitive**
   (f1274, "...purpose show up? | Move it this way..."; 1.59 s
   stricter). Measure exact word onset in GEN; trim to bound if it
   stands.
4. **B047 intra-take, 1.62 s rhetorical OVER** (f1673, "Where
   could its arrow go? | There's no direction left..."; 1.61 s
   stricter). This is the U4-47 inside-take pause call owed to Hadi:
   the retime edit deliberately added +28 f of silence here. Options:
   keep at the bound (trial-direction picture settles in the pause)
   or shorten toward idea range. Hadi decides; do not silently carry
   1.62 s.

## Under range (named, not defects to splice away)
- Inter-beat idea pauses 0.84 to 1.03 s, count 5 (run.log): below the
  idea floor, inside/near sentence range. Natural beat pace;
  lengthening only if the picture needs it, visual under narration
  first.
- Intra-take sentence pauses 0.37 to 0.46 s, count 7 (B037 twice,
  B038 twice, B044, B045 twice): inside recorded takes; cannot
  lengthen without splicing. Visual runs under. (Round 1 wrongly
  reported only the longer subset of these as sentence pauses.)
- OK rows are named in run.log and pauses.csv.

## Reference finding: locked Unit 3 does not pass these bounds
Unit 3 inter-take pauses, rows 15: OVER 8, OK 4, UNDER 3. The
claim_proof reference ("locked Unit 3 pause set passes") is false as
measured; the bounds postdate those takes and Hadi locked Unit 3
watching it. GEN decision: apply the researched bounds to Unit 4 as
above; do not cite Unit 3 precedent to carry an over-bound pause
silently.

## Named limits
Silence threshold 0.03 of peak hop RMS, 10 ms hops: marginal OVERs
named threshold-sensitive (sensitivity.log). Intra-beat mapping is by
boundary order/position: gap-mid span fraction against boundary char
fraction, monotonic assignment, basis printed per row in run.log and
pauses.csv; a beat whose speech rate varies strongly inside the beat
could misassign a gap between a comma and a nearby sentence boundary
— the live assignments sit close to their boundaries (basis column).
Gaps under 0.20 s are not rows: no over-bound pause can hide there,
under-range only. Unit 3 reference is inter-take only. Music/effects
not judged (voice track only). Nothing here starts Unit 4: LOCK-U3
plus Hadi first.
