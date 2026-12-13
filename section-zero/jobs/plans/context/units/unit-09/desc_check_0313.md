# Unit 9 desc check — UPDF-CTX-U09-0313 (row 11323, 2026-12-13 03:20 EST)

Locked source read line by line: src: units/unit-09/TRANSCRIPT_LOCKED.md:6 (table lines 6-17, one beat per line, beat id confirmed in each cited line). Sentence count = terminal . sentences in the locked narration cell; B085.1 is silent = 0. Total locked sentences: 21 across 12 beats (11 spoken + 1 silent).
Anchoring was already landed by UNIT9-LOCK 2026-12-13 03:08 (## UNIT (anchor) section in every beat file, pre-lock wording marked superseded/history); this row verified it verbatim + cite-line, rewrote nothing in the beat files except the PROPOSED row below.

| beat | locked sentences | beat file anchored? | defects |
|---|---|---|---|
| B083 | 1 | yes — verbatim in ## UNIT (anchor), cite line 6 correct | none |
| B083.1 | 2 | yes — verbatim in ## UNIT (anchor), cite line 7 correct | none |
| B084 | 2 | yes — verbatim in ## UNIT (anchor), cite line 8 correct | none |
| B085 | 1 | yes — verbatim in ## UNIT (anchor), cite line 9 correct | none |
| B085.1 | 0 | yes — verbatim in ## UNIT (anchor), cite line 10 correct | none |
| B086 | 1 | yes — verbatim in ## UNIT (anchor), cite line 11 correct | none |
| B086.1 | 1 | yes — verbatim in ## UNIT (anchor), cite line 12 correct | none |
| B086.2 | 3 | yes — verbatim in ## UNIT (anchor), cite line 13 correct | none |
| B086.3 | 4 | yes — verbatim in ## UNIT (anchor), cite line 14 correct | none |
| B086.4 | 2 | yes — verbatim in ## UNIT (anchor), cite line 15 correct | none |
| B086.5 | 1 | yes — verbatim in ## UNIT (anchor), cite line 16 correct | none |
| B086.6 | 3 | yes — verbatim in ## UNIT (anchor), cite line 17 correct | none |

Result: 12/12 beats anchored verbatim, 12/12 cites point at the correct locked line. No beat file contradicts the locked wording at its anchor; older wording below each anchor is explicitly marked superseded (history only, A/B for changes). No gaps invented.

## Checker runs (unit-09 dir, 2026-12-13 03:20 EST)
- `python3 context/consolidation_check.py context/units/unit-09` exit 1: `consolidation_check: 1 defect(s), no consolidation*.json in /home/hatch/workspace/section-zero/polish/plans/context/units/unit-09 (no score to quote)` — expected: PDF v1 / consolidation not built yet (main chat next); no score quoted.
- `python3 context/transcript_check.py context/units/unit-09` exit 1: `transcript_check: missing desc in /home/hatch/workspace/section-zero/polish/plans/context/units/unit-09` — expected refusal: no desc yet; not forced.

## Curiosity (PROPOSED, not a gap)
Weakest landing: B086.3 — longest beat (~14 s, 4 sentences) and the most abstract (equations/unknowns/training). PROPOSED row appended to context/B086.3.md: make one pair visibly tighten one wobbling direction before the millions arrive, so "millions can" is seen, not just said — src: units/unit-09/TRANSCRIPT_LOCKED.md:14; src: HADI_ARC_20261211-1635.md:35 (ARC-12).
