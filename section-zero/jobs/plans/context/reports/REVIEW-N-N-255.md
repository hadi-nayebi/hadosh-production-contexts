# REVIEW-N-N-255 — N-255 (W, B038)

Reviewer REVIEW-N-N-255, 2026-12-11 20:05 EST. Noema row N-255: W B038, 17:06–17:08, new 3 / sourced 3 / gaps_closed 1 / authority_read y, effective pending-review.

## Plain fact first

B038.md's `## NOEMA` section has NO bullets citing N-255 — only the counts line (B038.md:268). No report file for N-255 exists in context/reports/, and no per-claim job doc is available locally ("her job docs are on her machine, not here" per B038.md). Following the REVIEW-N-N-156 precedent, 5 claims were sampled from what a B038 W pass should have checked and verified against the primary sources.

## Verdicts (5 claims checked against primary sources)

1. N-255's 3 new items present as rows in B038.md — WRONG. grep N-255 in B038.md = 1 hit (line 268, the counts line only); zero N-255-attributed rows. All W content in the beat file is Ravi's CTX-W-B037-038 (11:47, six hours earlier).
2. Camera fixed whole beat — OK. assets-intake/glaze/spatial.py:9: "Beat 35 is the only camera move."
3. Grid lift formula (lift=1, height 2.07977, z=.13+2.08=2.21) — OK. assets-intake/glaze/scene/scene.py:113: `lift=ease(t,6.88,10.48);height=2.07977*lift;z=.13+height` (cite is :113, not :81 as B038.md ## PICTURE says — the cite error N-156 already flagged; not N-255's, she filed no rows).
4. Speedboat extra rise +0.30 on "watch the speedboat rise" — OK. assets-intake/glaze/spatial.py:18: `s.render(clock,.30*E(q,.58,1.76),...)`.
5. gaps_closed=1 — WRONG as filed. No gap in B038.md is closed by N-255; gaps closed in the file are tagged CTX-L-B038 / CTX-C-B038 / CPT-B036-B039. The only line containing both "gaps" and "N-255" is the counts line itself.

## Counts

STATS new_items=3 sourced_items=3 verified_ok=3 verified_wrong=2 duplicates=0 playbook_defects=1 effective=no json_writes=0 events_added=0 gaps_closed=1 plan_ready=no authority_read=y

- verified_ok 3 / verified_wrong 2; effective no — wrong 2/5 exceeds the ≤1/5 bar, and none of her 3 claimed items landed in the beat file. The 3 OK verdicts verify the underlying W facts (already in the file from Ravi's CTX-W-B037-038), not her work.
- STATS-NOEMA.csv row N-255 updated: verified_ok 3, verified_wrong 2, effective no, reviewer REVIEW-N-N-255. new_items/sourced_items/gaps_closed left as filed (3/3/1) — flagged here, not silently rewritten.
- Pattern note: N-250/N-251/N-252/N-255 all filed identical counts (new 3 / sourced 3 / gaps_closed 1 / authority_read y) with no attributable rows — filed-from-summary, not from landed work.
- playbook fix: same as REVIEW-N-N-152/N-156 — REVIEW-N sampling needs the worker's per-claim job doc reachable before review starts; a row whose job doc lives only on Noema's machine cannot be claim-verified, only file-verified.
