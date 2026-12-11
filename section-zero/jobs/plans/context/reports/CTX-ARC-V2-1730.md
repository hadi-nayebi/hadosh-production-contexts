---
job: CTX-ARC-V2-1730
row: 2306
updated: "2026-12-11 17:40"
src: hadi-chat 2026-12-11 17:29 ARC-END (main chat msg 151ae277-3135-4653-98e5-f7aec34075ae; verbatim in context/HADI_ENDING_20261211-1729.md)
---

# CTX-ARC-V2-1730 — ARC v2 draft: ending expanded to ARC-16…22

OBSERVE + instruction docs only. No scene JSON, fragments, assets, live, or beat files created.
Builds on CTX-ARC-END-1729 (row 2296: ENDING MAP v0 with sub-steps 16a/16b/16c/17/18/19, ENDING_MAP_PROPOSAL.md, SECTION_ONE_SOURCES.md). v2 keeps the same beat IDs and content and turns the sub-steps into whole step numbers in the main ARC table. That table is the one Dashboard arc.py parses and the one grids, trees and TLDRs band by.

## New step list (ARC-1…15 unchanged)
| Step | Name | Existing beats | NEW beats (raw proposals) | Est. |
|---|---|---|---|---|
| ARC-16 | Same word, different direction · bank | B105, B106, B107 | — | 3 beats ≈ 20 s |
| ARC-17 | Callback · 2017 paper + previous-video link card | — | B107a, B107b | 2 ≈ 12 s |
| ARC-18 | Attention mechanics (start direction → adjusted by its past; learned how much) | B108 (line changed) | B108a, B108b | 3 ≈ 20 s |
| ARC-19 | Attention depth · more passes (one pass can be wrong, deeper passes settle) | — | B108c, B108d | 2 ≈ 12 s |
| ARC-20 | Prediction (adjusted directions combine → probability over next word) | B109 (drop "step back out of the computer", OPEN 4) | B109a, B109b | 3 ≈ 20 s |
| ARC-21 | Birth of transformers ("transformers" once, then "language models") | — | B109c, B109d | 2 ≈ 12 s |
| ARC-22 | Next episode · Section One teaser + end card | — | B109e, B109f | 2 ≈ 12 s |

Ending ARC-16…22: 5 existing + 12 NEW beats ≈ 108 s (now ≈ 37 s). Plus B086f NEW in ARC-12 (v0's closing line "we understand language a bit"). 13 new beats ≈ 78 s → script ≈ 15:28 vs 14:10 now vs locked ≈ 13:18 (OPEN 7).

## Old → new map
- ARC-1…15 → unchanged
- old ARC-16 Stay inside → Attention: the bank beats B105–B107 become new ARC-16, and the attention-space line B108 becomes ARC-18
- new ARC-17 (callback) and ARC-19 (depth) have no old step
- old ARC-17 Prediction (B109) becomes new ARC-20
- new ARC-21 and ARC-22 have no old step
- v0 sub-steps: 16a → 16, 16b → 17, 16c → 18 + 19, 17 → 20, 18 → 21, 19 → 22

## Re-tags (beat files, PROPOSED raw)
- B108: ARC-16 → ARC-18
- B109: ARC-17 → ARC-20
- B105–B107: stay ARC-16, with the name updated
- B094e–B102: unchanged

## Section One (what it is, sourced)
ChatGPT/Codex's outline plan, DONE-Workshop-Outline-Plan.md (Drive 11KleXbwbWCGCePiZxZcrEZ2XdccqD8tL; PR hadosh_academy_departments #374; found by CTX-ARC-END-1729, see SECTION_ONE_SOURCES.md):
- **Section 1 = "From internet autocomplete to ChatGPT"**: how continuing text became taking a turn in a conversation, and how system instructions and chat history shape the context window.
- Its brief follows the 2017 Transformer through the 2022 launch.
- Pinned spoken draft line: "Then we'll trace how models trained to autocomplete internet text learned to take turns with us in ChatGPT."

Second source, found by this job: `hadi-nayebi/hadosh_videos` main, `projects/from-llms-to-agents-workshop/script/section-01-run-of-show-v1.md` ("Section 01 Run of Show v1 — From Tokens to CLI Agents", August 2026, review draft).
- p01 "almost ten years since the 2017 paper"
- p03 paper → next-token prediction
- p04 "autocomplete for the internet" → assistant (pretraining vs instruction training, role markers)
- p05–p13: text calculator, tool loop, CLI agent
- This is the workshop-format ancestor of Section 1 and supports the same teaser: autocomplete → ChatGPT-style assistant.

Overlap (OPEN 10): both plans put attention and next-token prediction inside Section 1. With Hadi's 17:29 direction they land at the end of Section 0, so Section 1 starts from "a model that continues text".

## Dashboard check
`dashboard/arc.py parse_table` on the v2 file returns 22 steps with these ranges:
- 16: B105–B107
- 17: B107a–b
- 18: B108–B108b
- 19: B108c–d
- 20: B109–B109b
- 21: B109c–d
- 22: B109e–f

The mapping table and the v0 sub-table are not parsed as steps (their first cell is not a bare number, or they have 4 columns). The parser does not break; Dashboard code was not edited. Not checked: whether Dashboard's tree/grid layout handles 22 bands, and decisions.py/grid_draw.py, which may still assume 17 steps.

## OPEN (added to the ARC file, for Hadi one at a time)
4. Stay inside vs river bank (B107, B109)
7. Runtime ≈ 15:28 vs 13:18
8. Where "token space" is named: B086e now vs the burst at B094a
9. Callback placement, and whether to use one callback or two
10. Section One overlap

## Commits (muse/sz-jobs)
- c23c07e: claim + verbatim
- c4569a3: ARC v2 table + map + OPEN
- c2f4885: re-tags B105–B109
- e404a77: done + report; HQ message ctx-20261211-1739-arcv2 in the next commit
