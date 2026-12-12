# REVIEW-CTX-H-B006 — review of CTX-H-B006 (B006, H, row 0130) 2026-12-11 23:31 EST
Verdict: effective no — new 9, sourced 9, verified_ok 2, verified_wrong 3 (wrong cites as written; facts held), duplicates 0, events 0, gaps_closed 0, plan_ready no. H pass must close >=2 gaps; FIX-2155: no new sourced fact closed a named gap (it added 1 OPEN hadi gap), so redo CTX-H-B006-R row 5511 pending with cause.
1. OK — 0 Doc comments touch B006: cached doc_comments.json total 33, 0 matches for 'next move'/'answer appears'/b006.
2. WRONG cite — B001-B010 DONE fact true but MEMORY.md:19 is blank; true line MEMORY.md:18. Fixed in B006.md (lines 22,51,156).
3. OK — ARC-1 Opening own camera move, split OPEN: HADI_ARC_20261211-1635.md:24 exactly.
4. WRONG cite — SFX cite MEMORY.md:51 held at check time (now :50 after a MEMORY.md edit), pulses cite :62 was the never-copy-wrong rule; pulses rule was MEMORY.md:61 (now :60). Fixed in B006.md (lines 22,53) to current MEMORY.md:18,50,60.
5. WRONG cite — 0.21 s vs ~1.2 s BREACH true (PACING.md rules 1-2,5) but B006.md:43 is cut-verdict; std.pacing.key_idea_hold is B006.md:82. Fixed in B006.md (lines 72,156); verified bullets maturity raw->checked.
playbook fix: H workers must sed-verify every MEMORY.md/B<BEAT>.md line before citing (3/5 claims here were off-by-one/stale lines) and name the gaps they will close before writing rows.
✅ Fixed: wrong cites MEMORY.md:19->18, :51,62->50,60, B006.md:43->82 in B006.md -> all 5 claim bullets now cite the lines that hold the facts (sed/grep verified).
