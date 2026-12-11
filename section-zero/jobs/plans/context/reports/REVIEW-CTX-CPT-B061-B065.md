# REVIEW-CTX-CPT-B061-B065 (row 2443) — reviewing CTX-CPT-B061-B065 (row 2372) — 18:56–18:59 EST, owner ravi, OBSERVE only, queue mode
Block written first into jobs/ctx/2372.md (worker status done); verification agreed, no amendment.
VERDICTS (5 ok / 0 wrong):
1. OK — B061: final_script.json:605 text matches exactly, "id": "B061" two lines above; HADI_WALKTHROUGH:21 (step 13, slot machine B058–B062) contains "we land on the one that organizes them based on purpose".
2. OK — B062: final_script.json:615 under "id": "B062" (quote omits trailing "Where does that direction come from?", which the bullet carries); HADI_ARC:31 ARC-8 row ends "→ a delta → the house".
3. OK — B063: final_script.json:625 under "id": "B063" exact; HADI_WALKTHROUGH:22 (step 14, B060–B066) contains "that's how we start to grow that direction".
4. OK — B064: final_script.json:635 under "id": "B064" exact; HADI_WALKTHROUGH:22 contains "it is in the direction of the house".
5. OK — B065: final_script.json:645 under "id": "B065" (quote is the tail of the line, faithful); B066 local map at :655 under "id": "B066"; HADI_ARC:49 = 2D→3D maps twice (boats, houses), end at 13.
NEIGHBOURS: B060 SETS UP B061 uses + B062 houseboat step → matches B061/B062 RELIES ON C056-060-5. B065 SETS UP B066 local map; B066 RELIES ON C061-065-5 → consistent. B071–B075 already reference C061-065 ids. RELIES ON C051-055-2 (B052 "shared starting point", :515) and C051-055-5 (B055 boatness = average, :545) confirmed against script.
OPEN gaps kept open (correctly logged, not resolved by review): slot machine has no narration line; "shared starting point" vs "common origin" wording; ARC-8/9 hinge at B065.
FLIPS: 13 CONCEPTS bullets (pass CTX-CPT-B061-B065) raw→checked in B061 (3), B062 (2), B063 (3), B064 (2), B065 (3).
STATS verified_ok=5 verified_wrong=0 new_items=13 sourced_items=13 duplicates=0 json_writes=0 effective=yes
playbook fix: claims should cite the quote's exact line AND say "(tail)" or "(head)" when the quoted text is partial, so reviewers don't have to diff against the full line.
