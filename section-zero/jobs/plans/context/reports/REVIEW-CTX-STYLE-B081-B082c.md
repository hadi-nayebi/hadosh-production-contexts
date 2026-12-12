# REVIEW-CTX-STYLE-B081-B082c — row 1996, STYLE B081-B082c
Verdict: effective no — verified_ok 5, verified_wrong 0, new_items 11, sourced 11, duplicates 0 (report count), events_added 0, gaps_closed 0, playbook_defects 1, plan_ready no.
FIX-2155: new sourced facts exist (arrow thickness, step colours, camera/type/transitions in B081.md:60-70 + pointers B082/B082a/B082b/B082c), but none closed a named gap — the sheet opened 4 OPEN style gaps (B081.md:73-76) and closed 0; STYLE rule is close ≥2 gaps. style.arrow also duplicates hadi_direction[1] already in each beat file. Effective yes requires ≥1 new sourced fact closing a named gap: not met.
Claims checked vs sources:
1. ok — Hadi 00:53 clean arrow style, proper thickness, tangent curves: observe/CURVES_nested-spaces.md:3 verbatim.
2. ok — boat shaft 6 px + 1.6 px highlight, head 16×13 px at 720p: CURVES_nested-spaces.md:36-37 verbatim.
3. ok — gender amber #803a18, plural green #2e5a3a, past ink blue #2f4a6e: plan/PLN-P057-b082-visual-story.md:14-18 (rows :16-18).
4. ok — P057 contrast vs beige #bcaf9b / halo #ece2cc: PLN-P057-b082-visual-story.md:104 verbatim.
5. ok — void frames painted concept references, not assets: observe/ART_void-space.md:5 verbatim.
Maturity: B081.md style.arrow/style.arrow_thickness/style.colours/style.void_candidates raw→checked (REVIEW-CTX-STYLE-B081-B082c). No wrong cites to fix.
Redo: jobs/ctx/5464.md CTX-STYLE-B081-B082c-R pending, redo_of CTX-STYLE-B081-B082c, cause gaps_closed=0; objective close ≥2 of the 4 OPEN style gaps (void-background contrast, narration vs cut) without re-filing the 11 rows.
playbook fix: STYLE collection jobs must name the ≥2 gaps they will close in the objective before claiming; a sheet that only opens gaps is effective no (FIX-2155) — also fix jobcommit range expansion for suffix beats (B082/B082a/B082b missed, worker's playbook_defect).
