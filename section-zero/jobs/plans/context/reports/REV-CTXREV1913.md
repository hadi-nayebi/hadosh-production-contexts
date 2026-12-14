# REV-CTXREV1913 (row 25436, 2026-12-13 19:28-19:29 EST)
STATS new_items=5 sourced_items=5 events_added=0 gaps_closed=1 duplicates=5 playbook_defects=2 json_writes=0 plan_ready=no
CLAIMS:
1. 1558 CTX-AUD-B013 effective yes: grep pass=11 in B013.md (8 AUDIO rows 157-164 + CLOSED 167 + OPEN 168 + PASSES 171); voice-13.wav 299084B sha256 adabe484 verified on disk; pace 25/4.58=5.46, 25/4.46=5.61; std_full/B013.md:8-10 density58.9/running173 BREACH/pace4.43-5.77; gaps_closed=1. Defect+1: producer report CTX-AUD-B013.md missing (reviewed from target diff).
2. 3007 RECIPE-STYLE-B001-B005 effective yes: 3 style rows appended b001-005.style.md + exact style cite in B001:241 B002:238 B003:248 B004:183 B005:226; MATERIAL_PROGRESSION.md:14 sticker B009-B020, :19 U01 props (:20 blank, cite correction correct); fresh_check_v9.md:57 lamp; duplicates=5 as producer counted, defects=1.
3. 5012 CTX-GAP-B046-space effective yes: DECIDED (space) B046.md:244; ARC :27 B034/36-B048 3D, :28 ARC-5 B049; B047.md:81 settled flower fixed camera; completeness --gaps B046 counted_gaps=0; gaps_closed=0 correctly (DECIDED, no CLOSED stamp).
4. 5466 GAP-1848-R effective yes: report exists STATS new0 sourced4 gaps0; B036-B039 fm plan_ready yes gaps_open0 (each :4-6) verified; row2440 done effective yes verified; stale STATE quotes noted by producer, not re-credited.
5. 5831 LANDING-OWED-0059 effective yes (settled-stale): jobstats --counts-only re-run 19:30 landing_owed=0 enqueued=0 owed_not_enqueued=0 ledger=304, matches report; honestly credited as drained since 06:40, not this run's output.
Pick gate: claim_gate --review-pick PASS 1558/3007/5012/5466/5831; REFUSED proof-hold 3277/3301/3302 (skipped, not re-picked). reviewing stamp REV-CTXREV1913 19:28 EST in each fm before verifying.
playbook fix: producer report missing (1558) still recurs; objective must name context/reports/<JOB>.md (all-family gate) — counted defect, reviewed from diff.
