# Unit 8 anchor check — row 11078 UPDF-CTX-U08-0243 (2026-12-13 02:48 EST)
Locked source: units/unit-08/TRANSCRIPT_LOCKED.md:1 (Hadi lock 02:18, =v10). Method: exact-string search of each locked narration cell in context/<beat>.md.
panels_v1 at check time: 17 panels (p01–p17) for 15 locked beats — main chat building, not rebuilt here.
transcript_check.py units/unit-08 → exit 0: '24 sentences, 17 panels panels_v1.json, 0 defects (TRANSCRIPT_LOCKED.md)'.
consolidation_check.py units/unit-08 → exit 1: '1 defect(s), no consolidation*.json … (no score to quote)' — expected while panels_v1/PDF v1 still building; no score quoted.

| beat | verdict | locked | beat-file evidence |
|---|---|---|---|
| B079.1 | present exact | TRANSCRIPT_LOCKED.md:34 | context/B079.1.md:17 (UNIT anchor, UNIT8-LOCK 02:25) |
| B079.2 | present exact | TRANSCRIPT_LOCKED.md:35 | context/B079.2.md:16 (UNIT anchor, UNIT8-LOCK 02:25) |
| B079.3 | present exact | TRANSCRIPT_LOCKED.md:36 | context/B079.3.md:16 (UNIT anchor, UNIT8-LOCK 02:25) |
| B079.4 | present exact | TRANSCRIPT_LOCKED.md:37 | context/B079.4.md:16 (UNIT anchor, UNIT8-LOCK 02:25) |
| B079.5 | present exact | TRANSCRIPT_LOCKED.md:38 | context/B079.5.md:16 (UNIT anchor, UNIT8-LOCK 02:25) |
| B079.6 | present exact | TRANSCRIPT_LOCKED.md:39 | context/B079.6.md:16 (UNIT anchor, UNIT8-LOCK 02:25) |
| B080 | present exact | TRANSCRIPT_LOCKED.md:40 | context/B080.md:16 (UNIT anchor, UNIT8-LOCK 02:25) |
| B080.1 | present exact | TRANSCRIPT_LOCKED.md:41 | context/B080.1.md:16 (UNIT anchor, UNIT8-LOCK 02:25) |
| B082.1 | present exact | TRANSCRIPT_LOCKED.md:42 | context/B082.1.md:17 (UNIT anchor, UNIT8-LOCK 02:25) |
| B082.2 | present exact | TRANSCRIPT_LOCKED.md:43 | context/B082.2.md:17 (UNIT anchor, UNIT8-LOCK 02:25) |
| B082.4 | present exact | TRANSCRIPT_LOCKED.md:44 | context/B082.4.md:17 (UNIT anchor, UNIT8-LOCK 02:25) |
| B082.5 | present exact | TRANSCRIPT_LOCKED.md:45 | context/B082.5.md:16 (UNIT anchor, UNIT8-LOCK 02:25) |
| B082.6 | present exact | TRANSCRIPT_LOCKED.md:46 | context/B082.6.md:16 (UNIT anchor, UNIT8-LOCK 02:25) |
| B082.7 | present exact | TRANSCRIPT_LOCKED.md:47 | context/B082.7.md:16 (UNIT anchor, UNIT8-LOCK 02:25) |
| B082.8 | present exact | TRANSCRIPT_LOCKED.md:48 | context/B082.8.md:16 (UNIT anchor, UNIT8-LOCK 02:25) |

## Counts
- 15/15 locked lines present exact (13 spoken + 2 silent B082.4/B082.7); 0 missing; 0 older-wording anchors.
- Anchors were already inserted 02:25 by UNIT8-LOCK with superseded-history preamble; no anchor fix needed this row.
## Defects / notes
- B082.2.md:32 still carries pre-lock narration ('Other steps do the same: … sail becomes sailed', src: none) below the anchor; preamble marks it superseded, and this row appended an explicit superseded row citing TRANSCRIPT_LOCKED.md:43 so no reader takes it as current. Sail→sailed was dropped at lock (TRANSCRIPT_LOCKED.md:27).
- Numbering gaps are intentional, not missing lines: B081 (family lines moved to Unit 7 A5) and B082.3 (alias B082c, no UNIT anchor, not in locked table) have no locked Unit-8 line.
- B082.4 silent beat has no duration in the locked table (vs B082.7 '~3 s'); weakest beat → PROPOSED curiosity row appended to context/B082.4.md.
- consolidation_check exit 1 (no consolidation*.json yet) is the only check defect; belongs to the PDF builder, not this anchor row.
