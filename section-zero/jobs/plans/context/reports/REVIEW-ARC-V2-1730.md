---
job: REVIEW-ARC-V2-1730-RW
reviews: CTX-ARC-V2-1730 (row 2306)
updated: "2026-12-11 18:21"
---
# Review of CTX-ARC-V2-1730: ARC v2 draft

Checked with wc -l, sed -n and grep. HADI_ARC_20261211-1635.md has 109 lines. DECISIONS.json (3616 lines) has no ARC-v2 entries, and the report claims none.

1. OK. ARC-16…22 are in the main ARC table at HADI_ARC L39–45, with names, Hadi 17:29 quotes, beat estimates and NEW suffix IDs B107a–B109f matching the report table.
2. OK. The old→new map at L70–76 matches the report (16a→16, 16b→17, 16c→18+19, 17→20, 18→21, 19→22).
3. OK. OPEN items 7–10 are at L103–106, OPEN 4 is at L100, and the 13 new beats / ≈15:28 vs 13:18 figures are at L78.
4. OK. Re-tags: B108.md L20 = ARC-18 and B109.md L21 = ARC-20, both with the CTX-ARC-V2-1730 pass. B105–B107 L20 = ARC-16 with the new name.
5. OK. Dashboard arc.py parse_table, re-run by the reviewer, returns 22 steps. Ranges: 16 B105–B107, 17 B107a–b, 18 B108–B108b, 19 B108c–d, 20 B109–B109b, 21 B109c–d, 22 B109e–f.

verified_ok 5 / verified_wrong 0. effective: yes. The worker's review block in 2306.md stands unchanged.
Minor drift that does not contradict any claim: the "Hadi's points" bullets at L58–59 still say "Attention (ARC-16)" and "Prediction (ARC-17)", using v1 numbering. The v0 sub-table at L87–94 also keeps the old 15–19 labels, but it is labelled as v0.

playbook fix: when an ARC renumber job runs, grep the whole ARC file for the old step IDs (e.g. "ARC-1[67]") and update or mark as historical every prose mention, not only the tables.
