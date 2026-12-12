# REVIEW-CTX-CPT-B091-B095-RW (row 2451) — reviewing CTX-CPT-B091-B095 (row 2378) — 19:02–19:07 EST, OBSERVE only
Block written FIRST into jobs/ctx/2378.md (provisional from report STATS), worker status done; amended after verification: gaps_closed 8→0, playbook_defects 0→1 (see below). json_writes 0.

Rows: 40 confirmed by count (16 concept + 16 teaches + 8 OPEN gap bullets in `## CONCEPTS` of 16 beat files). All carry src + pass.

## 5 verdicts
1. **Beat ids — OK.** final_script.json `"id"` lines: B089 :976 → B092 :986 (no B090/B091), then B092a :996, B092b :1006, B093 :1016, B094 :1026, B094a–j :1036–:1126 (every 10 lines), B095 :1136, B096 :1146. All 16 worker beats exist; quoted narration for B092 (:988), B094 (:1028), B094d (:1068), B094e (:1078), B094j (:1128) matches verbatim; B086d "That's a text calculator" at :938 ok.
2. **ARC tags — OK.** HADI_ARC_20261211-1635.md :35 ARC-12 Language space, :36 ARC-13 clusters/semi-origins, :37 ARC-14 boatness computed · reverse highway (b094e–j), :38 ARC-15 directions keep producing (B095–B10x). Beat concept bullets: B092–B094 ARC-12, B094a–d ARC-13, B094e–j ARC-14, B095 ARC-15 — consistent with each file's `arc` line (CTX-ARC-TAG-1716).
3. **Reused IDs exist — OK.** C061-065-4 (B064, houseboat ≈ boat + house), C051-055-5 (B055), C051-055-6 (B055, rare-word plant, already names B094e/B094j payoff), C076-080-5/-6 (B080/B081), C081-085-1/-3/-5/-9 (B081/B082a/B082c/B085); also C061-065-1/-3/-5, C071-075-2/-4 found. No dangling references.
4. **B094e–j ride vs locked boatness payoff — OK.** Script: boat+ness tokens add (:1078) → subtract boat, ness to house = houseness (:1088) → "what makes a boat a boat" (:1098) → roads join: things people make → inventions (:1108) → new + ness (:1118) → every ness arrow → "the quality of being" (:1128). Matches the locked order (MEMORY arc lock 00:48, P034) and concepts C091-095-10…15 tag it in that order. The worker's OPEN gap on B094j (ARC-14 "-ness perpendicular to boatness" vs script "where boatness pointed all along") is real and correctly left open.
5. **In-cut status — OK.** src fields: B092 :993 "cut"; B093 :1023 and B095 :1143 "est>cut"; B092a, B092b, B094, B094a–j "est" (not in cut). Matches the report.

## Defect found (fixed in the block)
STATS `gaps_closed=8` counts 8 gaps the worker OPENED (all bullets say "OPEN"), not closed. Block amended to gaps_closed "0"; playbook_defects "1".
playbook fix: CTX.md/WORKER_BRIEF STATS line — `gaps_closed` = gaps resolved this pass only; newly opened gaps go in a separate `gaps_opened=<n>` field, never in gaps_closed.

## Maturity
32 bullets raw→checked (16 concept + 16 teaches, tagged "REVIEW-CTX-CPT-B091-B095-RW 19:06"). 8 OPEN gap bullets left raw (open questions, not facts). 0 WRONG.
Still owed (from worker, confirmed): CTX-CPT-B086-B090 (B086–B089 no CONCEPTS ids); concept register knowledge/concepts/ not updated (CPT-MERGE).
