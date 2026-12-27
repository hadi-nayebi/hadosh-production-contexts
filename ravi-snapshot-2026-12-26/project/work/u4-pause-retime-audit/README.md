# U4-PAUSE-RETIME-AUDIT — evidence

> SUPERSEDED by U4-PAUSE-RETIME-AUDIT-2 (work/u4-pause-retime-audit-2/README.md):
> this round's intra-beat classification used a duration floor, so its
> census kinds/verdicts and under-range counts are wrong. The over-bound
> list stands. Read the redo README for corrected numbers.

Read-only prep the first Unit 4 build consumes. No Blender, spec, pins or
delivery touched. Reproduce (cwd PROJ):
`nice -n 15 python3 work/u4-pause-retime-audit/audit.py --known-bad` →
known-bad.log; `nice -n 15 python3 work/u4-pause-retime-audit/audit.py` →
run.log + pauses.csv (23 rows). Re-run diff-empty (rerun.log).
Threshold sensitivity: sensitivity.log.

## Sources (primary, re-derived)
- `unit4-ravi-v2/work/audio/u4-v2-voice.wav` — voice only, 65.40 s = 1962 f.
- `unit4-ravi-v2/work/audio/u4-v2.json` — beat take onsets + retime edits
  (10 edits, +54 f, 1908 → 1962; same list the retime map derived).
- Beat texts B036–B048: locked lines (Transcript.md).
- Reference: locked Unit 3 take set (`unit3-build/audio/u3-gen.json`).
- Bounds (section_zero_standards, Hadi Dec 24 12:40): sentence 0.7–0.95 s,
  idea/section 1.1–1.5 s, rhetorical question ~1.6 s, never above bound.
  Beat boundary = idea break; phrase (comma) pauses have no researched
  bound in the standard: named, unjudged.

## Known-bad first
Planted sentence 2.00 s → OVER; controls sentence 0.85 OK, idea 1.30 OK,
idea 1.90 OVER, rhetorical 1.60 OK, rhetorical 2.20 OVER. KNOWN-BAD PASS.

## Census
Voice span 0.38–64.63 s of 65.40 s. Gaps ≥0.20 s: 23 — idea 9, rhetorical 4,
sentence 4, phrase 6 (unjudged). Verdicts: OVER 4, OK 4, UNDER 9,
UNJUDGED-phrase 6. Every gap classified; none arbitrary/unplaced.
Sensitivity (sensitivity.log): at a stricter silence threshold durations
shrink; 3 of the 4 OVERs stand, B044→B045 flips (1.71 → 1.59 s).

## Over bound — decide before spec fill
1. **B036 → B037, 1.81 s idea OVER** (f91, "...straight up from the tray. |
   Let this grid mark..."). Robust at both thresholds (1.78 s). Trim ~0.3 s
   in GEN audio (pause edit moves voice only) or declare the visual running
   under it (camera lands, Z axis grows) with a meaning line — never
   narrate the picture.
2. **B039 → B040, 1.65 s rhetorical OVER** (f644, "...number for speed? |
   Let's keep a picture..."; 1.62 s at stricter threshold). Marginal:
   trim ~0.1 s to the ~1.6 s bound or declare.
3. **B044 → B045, 1.71 s rhetorical OVER, threshold-sensitive** (f1274,
   "...purpose show up? | Move it this way..."; 1.59 s stricter). Measure
   exact word onset in GEN; trim to ≤1.6 s if it stands.
4. **B047 intra-take, 1.62 s rhetorical OVER** (f1673, "Where could its
   arrow go? | There's no direction left..."; 1.61 s stricter). This is
   the U4-47 inside-take pause call owed to Hadi: the retime edit
   deliberately added +28 f of silence here (u4-v2.json item22). Options:
   keep at ~1.6 s (trim 1–2 f, trial-direction picture settles in the
   pause) or shorten toward idea range. Hadi decides; do not silently
   carry 1.62 s.

## Under range (named, not defects to splice away)
- Inter-beat idea pauses 0.84–1.03 s ×5 (B037→B038 0.85, B038→B039 0.85,
  B042→B043 1.03, B043→B044 0.84, B046→B047 0.86): below the 1.1 s idea
  floor, inside/near sentence range. Natural beat pace; lengthening only
  if the picture needs it, visual under narration first.
- Intra-take sentence pauses 0.40–0.46 s ×4 (B037, B038 ×2, B045): inside
  recorded takes; cannot lengthen without splicing. Visual runs under.
- OK: B040→B041 1.16 idea, B041→B042 1.57 rhetorical, B045→B046 1.20
  idea, B047→B048 1.25 idea.

## Reference finding: locked Unit 3 does not pass these bounds
Unit 3 inter-take pauses (15): OVER 8, OK 4, UNDER 3 — rhetorical
1.63–1.87 s, idea up to 1.87 s. The claim_proof reference ("locked Unit 3
pause set passes") is false as measured; the bounds postdate those takes
and Hadi locked Unit 3 watching it. Unit 4 is already closer (OVER 4 of
17 judged). GEN decision: apply Hadi's Dec 24 bounds to Unit 4 as above;
do not cite Unit 3 precedent to carry an over-bound pause silently.

## Named limits
Silence threshold 3% of peak hop RMS, 10 ms hops: durations ±~0.1 s
(sensitivity.log); marginal OVERs named as such. Intra-beat gap→sentence
mapping is by order within the beat (counts match: 4 sentence + 1
rhetorical intra gaps vs 8 intra sentence boundaries, rest phrase/short).
Unit 3 reference is inter-take only (intra-take pauses not in that set).
Music/effects not judged (voice track only). Nothing here starts Unit 4:
LOCK-U3 + Hadi first.
