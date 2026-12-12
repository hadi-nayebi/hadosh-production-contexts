# REVIEW-TLDR-1000 (REVIEW-1243, row 6099)

1. OK B062 gap stamped TLDR-1000 PLAN OpenSans-Semibold, B066 gap stamped keep ceramic cabin+manor (MATERIAL_PROGRESSION.md:67 ceramic, :73 U05 discussion; home_space.py:94-95)
2. OK B074 colour corrected patrol-blue #5EB7E6 BGR(230,183,94) purpose_return.py:25 group_colors + :203 cutter callout; scope/Step2/EVENTS lines carry correction
3. OK B062/B066/B074 all plan_ready True gaps_open 0 score 1.0 re-measured completeness.score_beat
4. WRONG font cite identities.py:9 is side_labels, font is :11 -> fixed both cites in B062.md:368 to identities.py:11
5. WRONG 'both gaps stamped' B074: only ASSET-1 (B074.md:622) stamped TLDR-1000; ASSET-2 copies :623/:624 stamped later by GAPCLOSE-B074-B081-B079a-1013/GAPCLOSE-B074-1020, so gaps_closed=3 not 4; no context/reports/TLDR-1000.md (defects+1)

playbook fix: count gaps_closed from own stamps in file, never from RESULT prose; producer writes report file.
STATS new_items=3 sourced_items=3 verified_ok=3 verified_wrong=2 duplicates=1 playbook_defects=1 effective=yes events_added=0 gaps_closed=3 plan_ready=yes json_writes=0
