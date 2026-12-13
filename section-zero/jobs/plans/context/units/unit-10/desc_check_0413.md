# Unit 10 desc check — UPDF-CTX-U10V9-0413 (row 11632, 2026-12-13 04:20 EST)

Measured version: TRANSCRIPT_v9.md (21 beats, lines 6-26; slow reveal, Hadi 04:11 — src: units/unit-10/TRANSCRIPT_v9.md:30). Verified programmatically after anchoring: 21/21 v9 narration cells verbatim in their beat files, 0 missing.

| beat | narration in beat file? | file | defects |
|---|---|---|---|
| B087 | yes, verbatim (src: units/unit-10/TRANSCRIPT_v9.md:6) | existing, anchor appended | older narration in file superseded/history under this anchor |
| B087.1 | yes, verbatim (src: units/unit-10/TRANSCRIPT_v9.md:7) | existing, anchor appended | none |
| B087.2 | yes, verbatim (src: units/unit-10/TRANSCRIPT_v9.md:8) | existing, anchor appended | visual cell empty in transcript |
| B087.3 | yes, verbatim (src: units/unit-10/TRANSCRIPT_v9.md:9) | existing, anchor appended | none |
| B087.4 | yes, verbatim (src: units/unit-10/TRANSCRIPT_v9.md:10) | existing, anchor appended | visual cell empty in transcript |
| B090 | yes, verbatim (src: units/unit-10/TRANSCRIPT_v9.md:11) | existing, anchor appended | none |
| B090.1 | yes, verbatim (src: units/unit-10/TRANSCRIPT_v9.md:12) | existing, anchor appended | none |
| B091 | yes, verbatim (src: units/unit-10/TRANSCRIPT_v9.md:13) | existing, anchor appended | none |
| B091.1 | yes, verbatim (src: units/unit-10/TRANSCRIPT_v9.md:14) | existing, anchor appended | none |
| B091.2 | yes, verbatim (src: units/unit-10/TRANSCRIPT_v9.md:15) | existing, anchor appended | none |
| B091.3 | yes, verbatim (src: units/unit-10/TRANSCRIPT_v9.md:16) | existing, anchor appended | none |
| B091.4 | yes, verbatim (src: units/unit-10/TRANSCRIPT_v9.md:17) | existing, anchor appended | none |
| B091.5 | yes, verbatim (src: units/unit-10/TRANSCRIPT_v9.md:18) | existing, anchor appended | none |
| B094 | yes, verbatim (src: units/unit-10/TRANSCRIPT_v9.md:19) | existing, anchor appended | older narration in file superseded/history under this anchor |
| B094.2 | yes, verbatim (src: units/unit-10/TRANSCRIPT_v9.md:20) | existing, anchor appended | none |
| B088 | yes, verbatim (src: units/unit-10/TRANSCRIPT_v9.md:21) | existing, anchor appended | older narration in file superseded/history under this anchor |
| B088.1 | yes, verbatim (src: units/unit-10/TRANSCRIPT_v9.md:22) | existing, anchor appended | none |
| B088.2 | yes, verbatim (src: units/unit-10/TRANSCRIPT_v9.md:23) | existing, anchor appended | none |
| B088.3 | yes, verbatim (src: units/unit-10/TRANSCRIPT_v9.md:24) | created | beat file was MISSING — created stub this row (3 OPEN gaps) |
| B088.4 | yes, verbatim (src: units/unit-10/TRANSCRIPT_v9.md:25) | created | beat file was MISSING — created stub this row (3 OPEN gaps) |
| B094.1 | yes, verbatim (src: units/unit-10/TRANSCRIPT_v9.md:26) | existing, anchor appended | older narration in file superseded/history under this anchor |

## Defects (named, main chat owns transcript/container)
1. **LOCKED stale**: TRANSCRIPT_LOCKED.md is v7 on hold (its line 1 says so) beside v9 — gates preferring LOCKED check superseded text. Not edited by this row.
2. **Version churn during this run**: TRANSCRIPT_v10.md (04:16), v11 (04:18) and v12 landed while anchoring v9; v10 splits B088.2-B088.4 and adds B088.5, so B088.3/B088.4 anchors above are already superseded — re-anchor to the settled version before desc/PDF. Not chased here.
3. **Dropped beats still on disk**: B087.5 (line moved into B087.4) and B089 (dropped, src: units/unit-10/TRANSCRIPT_v9.md:28) — both marked STALE under v9 in their beat files this row; files kept as history.
4. **Retired container**: unit-10.json retired (beats=[]) beside the live transcript (consolidation_check below).
5. Empty visual cells: B087.2, B087.4 (picture undecided in v9).

## Checker runs (2026-12-13 ~04:21 EST, after anchoring)
- `python3 context/transcript_check.py context/units/unit-10` exit 1: `transcript_check: missing desc in context/units/unit-10` — expected, no desc yet.
- `python3 context/consolidation_check.py context/units/unit-10` exit 1: 3 defects — retired unit-10.json; TRANSCRIPT_LOCKED.md stale beside newer TRANSCRIPT_v12.md (20 vs 25 rows); no consolidation*.json (no score to quote). No missing-beat-file defects for v9 beats after this row created B088.3/B088.4.

## Curiosity (PROPOSED, in context/B088.3.md)
Weakest landing: B088.3 "every neighborhood gets its own origin" is abstract before it is shown — PROPOSED light boat/house family origins first, then generalize (ARC-14).
