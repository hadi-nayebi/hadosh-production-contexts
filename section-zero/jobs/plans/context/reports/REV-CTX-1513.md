# REV-CTX-1513 producer report (row 20221, 2026-12-13 15:22 EST)
STATS new_items=5 sourced_items=5 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=3 json_writes=0 plan_ready=no
Reviewed 5 (claim_gate --review-pick PASS before stamping; proof-hold/CTXREV-authored/NOEMA_NEXT excluded): 12840 TX-U14-LOCK yes ok5/wrong0, 11181 UPDF-APPLY-U04-B046 yes ok5/wrong0, 11201 UPDF-APPLY-U04-B048 yes ok5/wrong0, 19840 SKEL-U03-CAPTION-KEYS yes ok5/wrong0, 20261 TLDR-1512-1213 yes ok4/wrong1. No effective=no, no redo rows.
CLAIMS:
1. 12840 pace.json 11/11 4.877-5.369, lines.json == unit-14 TRANSCRIPT_LOCKED 11/11, ASR 10/11 + B107.1 token-split, validator 2=2, enqueue 1797191638894 24 files — src: plans/context/reports/TX-U14-LOCK.md
2. 11181 early->end diff recomputed 1.78/255, validator 18/65=18/65, enqueue 1797192221308 — src: plans/context/reports/UPDF-APPLY-U04-B046.md
3. 11201 frame diffs recomputed 30.58-63.94 all >>2, validator 18/65=18/65, enqueue 1797192676425 — src: plans/context/reports/UPDF-APPLY-U04-B048.md
4. 19840 REF.md:1 missing_cells 0/102 caption keys 17/17, validator 1=1, enqueue 1797192863721 4 files — src: plans/context/units/unit-03/REF.md:1
5. 20261 claimable 12493/12510/12590 fm dl15:50/16:05/16:20, expired-handoff gate re-run PASS; waiting_for vs claim_path dl mismatch on 12073/12314/3277/3302 = wrong1 — src: plans/context/reports/TLDR-1512-1213.md
Collision: 18813 FIX-STAGEWRITER-PUTBACK + 19880 MANIFESTO-1500-1213 were stamped reviewing REV-CTX-1513 15:17 but REV-1513 wrote their review blocks (effective yes) before this worker; not double-reviewed, replaced by 19840+20261. Verified 18813 test re-run 4/4 and 19880 claims before collision found; verdicts stand as REV-1513's.
playbook fix: reviewing stamp must be honoured across lanes (REV-1513 reviewed 2 rows stamped by REV-CTX-1513); pickers re-check effective: immediately before writing block.
