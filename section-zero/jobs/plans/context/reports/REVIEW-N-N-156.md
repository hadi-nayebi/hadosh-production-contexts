# REVIEW-N-N-156 — N-156 (REVIEW, B038)

Reviewer REVIEW-N-N-156, 2026-12-11 19:41 EST. Noema row N-156: REVIEW B038, 15:28–15:29, new 8 / sourced 8 / verified_ok 0 / verified_wrong 0 / duplicates 3 / playbook_defects 4, effective pending-review.

Her per-claim job doc is not available locally (same as N-152: "on her machine, not here"; no report file in context/reports/, no N-156 citation anywhere in B038.md, no HQ message). So, following the N-152 precedent, 5 claims sampled from what a B038 REVIEW should have checked, verified against primary sources.

## Verdicts (5 claims checked against primary sources)

1. B038 narration exact — OK. final_script.json:373: id B038, "Watch the speedboat rise. Its mark stays put. Speed can change on its own because its axis is perpendicular to both directions on the tray.", syl 34.
2. Camera fixed whole beat — OK. glaze/spatial.py:9: "Beat 35 is the only camera move."
3. Grid lift formula (lift=1, height 2.07977, z=.13+2.08=2.21) — WRONG as cited. B038.md ## PICTURE cites glaze/scene/scene.py:81, but :81 is `def render(t, extra=0, foot=0, corners=(0,0), sweep=0):`. The formula itself is true at scene.py:113 (`lift=ease(t,6.88,10.48);height=2.07977*lift;z=.13+height`) — a cite-line error, not a content error. A REVIEW pass should have caught it; N-156 filed 0 verdicts.
4. No [6,2,3] chip in glaze — OK. grep "chip" over assets-intake/glaze/ returns nothing.
5. N-156's 8 new items present as rows in B038.md — WRONG. grep N-156 in B038.md = 0 hits; no N-156 citation anywhere in the beat file. Her REVIEW contributed nothing to the file.

## Counts

STATS new_items=8 sourced_items=8 verified_ok=3 verified_wrong=2 duplicates=3 playbook_defects=4 effective=no json_writes=0 events_added=0 gaps_closed=0 plan_ready=no authority_read=y

- verified_ok 3 / verified_wrong 2; effective no — wrong 2/5 exceeds the ≤1/5 bar, she filed 0 verdicts of her own, and none of her 8 items landed in the beat file.
- STATS-NOEMA.csv row N-156 updated: verified_ok 3, verified_wrong 2, effective no, reviewer REVIEW-N-N-156. duplicates/playbook_defects left as filed (3/4) — flagged here, not silently rewritten.
- Cite fix owed (not made here — Ravi's CTX-CODE-B038 row, already reviewed effective yes): B038.md ## PICTURE grid-lifted cite scene.py:81 → scene.py:113.
- playbook fix: same as N-152 — REVIEW-N sampling needs the worker's per-claim job doc reachable before review starts; a row whose doc lives only on Noema's machine cannot be claim-verified, only file-verified. Also the sampler's premise ("claims in the beat file's ## NOEMA section") does not hold for N-156: B038.md's ## NOEMA section cites n-076/n-091/n-094 (17:46–18:13) and jobs N-255+ (17:06+), all later than N-156's 15:28 run — none of them is N-156's work.
