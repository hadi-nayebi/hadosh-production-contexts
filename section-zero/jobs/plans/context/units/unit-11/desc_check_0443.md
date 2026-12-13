# Unit 11 desc/anchor check — UPDF-CTX-U10U11-0443 (row 11889, 2026-12-13 04:49 EST)

Measured: TRANSCRIPT_LOCKED.md v3 locked 04:37 EST (16 beats B095-B098.3, lines 10-25) vs beat files context/B*.md — src: units/unit-11/TRANSCRIPT_LOCKED.md:10
Supersedes desc_check_0413.md (measured TRANSCRIPT_v2, now stale). No desc*.json exists in unit-11 yet (v1work/ builder files only), so this is an anchor check, not a panel check.

| beat | locked line | narration verbatim in beat file | src cite | visual cell | defects |
|---|---|---|---|---|---|
| B095 | 10 | yes | units/unit-11/TRANSCRIPT_LOCKED.md:10 | zoom out from ness to the whole exploded token space; map slides left, space opens right | none |
| B095.1 | 11 | yes | units/unit-11/TRANSCRIPT_LOCKED.md:11 | words appear right, each with its own arrow beneath | wording changed v2->v3; v2 anchor marked PRE-LOCK superseded in file |
| B095.2 | 12 | yes | units/unit-11/TRANSCRIPT_LOCKED.md:12 | arrows add into one total; boat's family lights up on the map | none |
| B095.3 | 13 | yes | units/unit-11/TRANSCRIPT_LOCKED.md:13 | definitions stack beside the phrase | none |
| B095.4 | 14 | yes | units/unit-11/TRANSCRIPT_LOCKED.md:14 | (empty) | visual cell empty in locked transcript |
| B095.5 | 15 | yes | units/unit-11/TRANSCRIPT_LOCKED.md:15 | many small equations flicker; map settles | none |
| B096 | 16 | yes | units/unit-11/TRANSCRIPT_LOCKED.md:16 | "travel on" swaps to "store"; total swings | none |
| B096.1 | 17 | yes | units/unit-11/TRANSCRIPT_LOCKED.md:17 | container's family lights up | none |
| B097 | 18 | yes | units/unit-11/TRANSCRIPT_LOCKED.md:18 | sentence arrows stack into one | none |
| B097.1 | 19 | yes | units/unit-11/TRANSCRIPT_LOCKED.md:19 | one more sentence joins; total turns | none |
| B097.2 | 20 | yes | units/unit-11/TRANSCRIPT_LOCKED.md:20 | (empty) | visual cell empty in locked transcript |
| B097.3 | 21 | yes | units/unit-11/TRANSCRIPT_LOCKED.md:21 | stacks grow; map zooms further out | none |
| B098 | 22 | yes | units/unit-11/TRANSCRIPT_LOCKED.md:22 | prompt joins the window's total | none |
| B098.1 | 23 | yes | units/unit-11/TRANSCRIPT_LOCKED.md:23 | total tilts | none |
| B098.2 | 24 | yes | units/unit-11/TRANSCRIPT_LOCKED.md:24 | (empty) | visual cell empty in locked transcript |
| B098.3 | 25 | yes | units/unit-11/TRANSCRIPT_LOCKED.md:25 | hold → Unit 12 (attention, bank) | wording changed v2->v3; v2 anchor marked PRE-LOCK superseded in file |

## Measured results
- Anchor: 16/16 locked narration cells verbatim in their beat files with correct src line cites (verified programmatically this row). Anchoring itself landed 04:40 under UNIT11-LOCK row 11812, before this row claimed; this row verified it and fixed the defects below — no beat file was missing (12 created earlier by row 11632, 4 pre-existing B095/B096/B097/B097.1).
- v2->v3 wording changes are exactly 2 (diff of table rows): B095.1 opening expanded ("Take a whole phrase." -> boat+ness bridge) and B098.3 ending ("mean the same thing" -> "point the same way"). Both files carry the v2 line under PRE-LOCK UNIT ANCHOR (superseded by UNIT11-LOCK); no other beat wording changed.
- Sentences: 15 spoken beats, 1 silent (B095); spoken sentence count by terminal punctuation = 27 (B095.1 carries 4). No desc yet to cover them.

## Defects (named)
1. **Invented picture text in 3 anchors (FIXED this row)**: B095.4/B097.2/B098.2 anchors said "picture: narration over the token-space map" citing the locked line, but those visual cells are empty in TRANSCRIPT_LOCKED.md (lines 14/20/24) — anchor text not in its cited source. Changed to "picture: (visual cell empty in locked transcript)" in all three beat files this row.
2. **Empty visual cells**: B095.4, B097.2, B098.2 — picture undecided in locked transcript; desc builder must decide and mark as builder decision (as unit-10 desc did for B087.2/B087.4).
3. **No desc, no consolidation**: transcript_check exit 1 (missing desc), consolidation_check exit 1 (no consolidation*.json, no score to quote) — expected pre-PDF, named so no score is quoted for Unit 11.
4. Picks awaiting ear-check per locked file line 27: B095.5 "every page ever written"; B098.3 attention hinge placed in Unit 11 (revertible).

## Checker runs (2026-12-13 ~04:46 EST)
- `python3 context/transcript_check.py context/units/unit-11` exit 1: `transcript_check: missing desc in .../units/unit-11`
- `python3 context/consolidation_check.py context/units/unit-11` exit 1: `consolidation_check: 1 defect(s), no consolidation*.json in .../units/unit-11 (no score to quote)`

## Curiosity (PROPOSED, in context/B098.2.md)
Weakest landing: B098.2 series plug (empty visual, between prompt payoff and catch hinge) — PROPOSED alternate totals fan out while it plays, then fade into B098.3 (ARC-15).

