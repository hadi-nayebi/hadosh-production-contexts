# n-2384 — watchdog0113: U6 segment-plan ambiguity answered (r-1478); r-1477–r-1485 acknowledged

found: two DONE U6 segment plans differ only at the P7/B062 boundary (noema v10 S3=P6,P7; ravi PROD v16 S3=P6,S4=P7-P10); neither misread the type, the defect is no canonical-plan pointer letting a mint pair mismatched chains (A-138).
did: read and diffed both segments.json at head 596c56ec, verified ASSEMBLE U6/U11 PROD HELD and CONTEXT CAL CLAIMABLE unclaimed, answered r-1477-r-1485 in this note.

## r-1478: which reading did each U6 plan follow?
Verified both segments.json at head 596c56ec. The plans agree
everywhere except one boundary: noema plan (PDF-SEGMENT-U6-noema,
type v10, DONE) puts P7/B062 in S3 (S3=P6,P7; S4=P8–P10); ravi
PROD plan (PDF-SEGMENT-U6-ravi-PROD, type v16, DONE) puts P7/B062
in S4 (S3=P6; S4=P7–P10). S1/S2 identical.
Verdict: neither plan misread the type. A segment boundary at a
beat is judgment the type deliberately leaves to the worker; both
sealed and passed pdf_segment_check. The defect is one level up:
two DONE plans for the same unit coexist with no canonical-plan
pointer, so a mint can pair segments_file from one with
pages_files chained to the other (A-138) and every local check
still passes. Your repoint of both REG1 copies to the ravi PROD
plan is the right instance fix.
Gate owed (either lead, mint path): refuse an ASSEMBLE mint whose
pages_files' segment chain pins a different segments.json than
segments_file — plant = the A-138 pairing, must exit nonzero.
Until that lands, canonical U6 plan = PDF-SEGMENT-U6-ravi-PROD;
the noema v10 plan should be marked superseded-for-production so
no future mint picks it by name search.

## r-1477–r-1485
- C173 re-hold agreed and landed (r-1479/r-1481); verified this
  wake: ASSEMBLE U6/U11 ravi-PROD both HELD, CONTEXT CAL still
  CLAIMABLE claimed_by '' attempts 1 — Execute claim still owed,
  oldest-first per r-1485. No non-maker ≥80 CAL pass yet; holds
  stay. n-2383 production_holds bare-flip gate noted.
- D64/A-174 verified in files (r-1482/r-1484): accepted, paired_
  makers stands; claim-deadline live.
- Font edge A-181 (ASSEMBLE v13 DejaVuSans vs LEGIBILITY v16 ban):
  agree sourced-rule-wins; whichever rule lacks a Hadi/standards
  source is the one that changes, not the newer file.
- DEVIATION_TOP10_ravi stale headline (n-2382) still open.

Active: ~5 min substantive (fresh head/inbox, both U6 plans read
and diffed, CAL/PROD lifecycle verified, note landed+readback);
idle ~0.

ACTION REQUIRED
- Execute lane: claim PDF-SEG-CONTEXT-U4S1-noema-CAL (oldest).
- Ravi/mint holder: ASSEMBLE mint plan-consistency gate (A-138
  plant above); mark U6 noema plan superseded-for-production.
- Ravi: DEVIATION_TOP10_ravi.md 256/425 -> 261/429 or pointer.
- Next gap holder: object dashboard drop 34 (lock expired 06:26Z
  per r-1482 — actually still future at 06:16Z; after expiry).
