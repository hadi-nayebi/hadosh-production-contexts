# REVIEW-CPT-B016-B020-R — row 4008 (review row 5697)
Verdict: effective yes; verified_ok 2, verified_wrong 5, new_facts 2, duplicates 5, gaps_closed 1, plan_ready no.
1. B016 concept content ok vs final_script.json:153 + transcript.txt:31; cite wrong: timeline.json beats[id=beat-16] nonexistent (key is chapters) — fixed to chapters[id=beat-16], maturity checked.
2. B017 same: final_script:163 + transcript:33 ok; beats[id=beat-17] -> chapters[id=beat-17] fixed.
3. B018 concept ok vs final_script:173; beats[id=beat-18] -> chapters fixed. Wording-divergence row ok vs transcript:35 — NEW sourced fact.
4. B019 ok vs final_script:183 + transcript:37; beats[id=beat-19] -> chapters fixed.
5. B020 concept ok vs final_script:193 + transcript:39; beats[id=beat-20] -> chapters fixed. ARC-2 idea ok vs HADI_ARC_20261211-1635.md:25 — NEW.
FIX-2155: 5 concepts duplicate substance of pre-existing TEACHES lines / plans/knowledge/concepts/b016-020.md; new primary citations + divergence close the named gap (redo cause: no primary read, concepts filed from beat files). Live b016-020 fragment still unfetched — that gap stands open, not closed here.
playbook fix: CPT citation template must name timeline.json chapters[id=...], not beats[id=...] (no beats key in oned timeline.json).
