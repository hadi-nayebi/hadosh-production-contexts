# UPDF-CTX-1517 — Unit 1 beat-file anchoring vs v6 storyboard

STATS new_items=15 sourced_items=15 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=1 json_writes=0 plan_ready=no

CLAIMS
1. All 14 panels anchored: 14 FIXED, 0 MATCH, 0 MISMATCH; table in anchor_v6.md — src: plans/context/units/unit-01/desc_v4.json panel 1
2. Beat files had narration but lacked exact screen-clock panel/move times, so one unit1_anchor row per panel was appended to B001–B009 — src: plans/context/units/unit-01/desc_v4.json panel 7
3. P7 fork branches appear 19.40/19.49 s screen and P8 CRT fork/dot 22.36/22.92 s screen, now anchored in B005/B006 — src: plans/context/units/unit-01/desc_v4.json panel 8
4. P14 ("Let's try the simplest thing.", 38.21–40.09 s) is beat B009, outside B001–B008; anchored in B009.md (playbook_defects=1: scope boundary) — src: plans/context/units/unit-01/desc_v4.json panel 14
5. Curiosity PROPOSED cursor-blink 'listening' for weakest panel P5 added to B003.md:160, ARC-1 — src: plans/context/units/unit-01/merge_v4.md
