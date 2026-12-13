# Unit 11 desc check — UPDF-CTX-U10V9-0413 (row 11632, 2026-12-13 04:20 EST)

Measured version: TRANSCRIPT_v2.md (16 beats B095-B098.3, lines 7-22). Verified programmatically after anchoring: 16/16 v2 narration cells verbatim in their beat files, 0 missing. Before this row 12 of 16 beat files did not exist.

| beat | narration in beat file? | file | defects |
|---|---|---|---|
| B095 | yes, verbatim (src: units/unit-11/TRANSCRIPT_v2.md:7) | existing, anchor appended | older narration in file superseded/history under this anchor |
| B095.1 | yes, verbatim (src: units/unit-11/TRANSCRIPT_v2.md:8) | created | beat file was MISSING — created stub this row (3 OPEN gaps) |
| B095.2 | yes, verbatim (src: units/unit-11/TRANSCRIPT_v2.md:9) | created | beat file was MISSING — created stub this row (3 OPEN gaps) |
| B095.3 | yes, verbatim (src: units/unit-11/TRANSCRIPT_v2.md:10) | created | beat file was MISSING — created stub this row (3 OPEN gaps) |
| B095.4 | yes, verbatim (src: units/unit-11/TRANSCRIPT_v2.md:11) | created | beat file was MISSING — created stub this row (3 OPEN gaps); visual cell empty in transcript |
| B095.5 | yes, verbatim (src: units/unit-11/TRANSCRIPT_v2.md:12) | created | beat file was MISSING — created stub this row (3 OPEN gaps) |
| B096 | yes, verbatim (src: units/unit-11/TRANSCRIPT_v2.md:13) | existing, anchor appended | older narration in file superseded/history under this anchor |
| B096.1 | yes, verbatim (src: units/unit-11/TRANSCRIPT_v2.md:14) | created | beat file was MISSING — created stub this row (3 OPEN gaps) |
| B097 | yes, verbatim (src: units/unit-11/TRANSCRIPT_v2.md:15) | existing, anchor appended | older narration in file superseded/history under this anchor |
| B097.1 | yes, verbatim (src: units/unit-11/TRANSCRIPT_v2.md:16) | existing, anchor appended | none |
| B097.2 | yes, verbatim (src: units/unit-11/TRANSCRIPT_v2.md:17) | created | beat file was MISSING — created stub this row (3 OPEN gaps); visual cell empty in transcript |
| B097.3 | yes, verbatim (src: units/unit-11/TRANSCRIPT_v2.md:18) | created | beat file was MISSING — created stub this row (3 OPEN gaps) |
| B098 | yes, verbatim (src: units/unit-11/TRANSCRIPT_v2.md:19) | created | beat file was MISSING — created stub this row (3 OPEN gaps) |
| B098.1 | yes, verbatim (src: units/unit-11/TRANSCRIPT_v2.md:20) | created | beat file was MISSING — created stub this row (3 OPEN gaps) |
| B098.2 | yes, verbatim (src: units/unit-11/TRANSCRIPT_v2.md:21) | created | beat file was MISSING — created stub this row (3 OPEN gaps); visual cell empty in transcript |
| B098.3 | yes, verbatim (src: units/unit-11/TRANSCRIPT_v2.md:22) | created | beat file was MISSING — created stub this row (3 OPEN gaps) |

## Defects (named, main chat owns transcript/container)
1. **Stale container**: unit-11.json beats B082.4-B086.4 barely overlap v2 B095-B098.3 (consolidation_check below) — re-anchor before desc/PDF. Not edited by this row.
2. Empty visual cells: B095.4, B097.2, B098.2 (picture undecided in v2).
3. Ravi picks awaiting Hadi ear-check, per transcript line 24: B095.5 "every page ever written"; B098.3 attention hinge placed in Unit 11 (src: units/unit-11/TRANSCRIPT_v2.md:24).

## Checker runs (2026-12-13 ~04:21 EST, after anchoring)
- `python3 context/transcript_check.py context/units/unit-11` exit 1: `transcript_check: missing desc in context/units/unit-11` — expected, no desc yet.
- `python3 context/consolidation_check.py context/units/unit-11` exit 1: 2 defects — stale unit-11.json container; no consolidation*.json (no score to quote). Before anchoring it reported 14 defects (12 missing beat files); those 12 are fixed by the stubs created this row.
