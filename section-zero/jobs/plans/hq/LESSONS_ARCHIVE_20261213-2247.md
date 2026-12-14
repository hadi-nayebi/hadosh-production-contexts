# LESSONS_ARCHIVE_20261213-2247 — verbatim oldest sections rotated from plans/hq/LESSONS.md 2026-12-13 22:52 EST (learn2247-1213, s148)

## L-559 history-lags-meter-gate · 2026-12-13 10:48 EST · Teamwork — a meter that runs without appending its history point leaves every trajectory stale and wrong, and it recurs after a manual append
Evidence: dash-flag-0844-4 closed 09:49 on manual 09:41 point; dash-flag-1042-1 stale again 40.1m, history 10:00/49.5 vs meter 10:13/55.2. Fix: claim_gate.py gate_history_fresh (--history-fresh) refuses history<meter generated or age>30m, planted stale REFUSED/appended PASS (row16110, rows15202/15842 closed). Run it before reporting any trajectory; append meter point same run.
| Lane | Applied / not relevant | Time |
|---|---|---|
| Teamwork | taught+applied: gate + history points 10:13/10:46 appended, real PASS | 10:48 EST |
| Teamwork | L-554 short-review-commit-set applied: no review block written; rows flipped done with body evidence | 10:48 EST |
| Teamwork | L-555 banner-shift-cite-sweep applied: appends at EOF only (PIPELINE_V2/LESSONS) | 10:48 EST |
| Teamwork | L-556 ref-gate-keyed-on-locked-file applied: ASSET decision read REF.md line1 numeric ok per unit | 10:48 EST |
| Teamwork | L-557 superseded-copy-counts-live applied: no twin SKEL/ASSET rows minted U01-U03 | 10:48 EST |
| Teamwork | L-558 ref-superseded-version applied: cited REF versions as read 10:44, no verdict claimed on superseded cite | 10:48 EST |

## L-560 stale-body-plan-ready-scorer-governs · 2026-12-13 10:50 EST · Reviews — a stale body plan_ready line does not make correct fm wrong
Mistake: row 1975 effective:no + redo 16070 because B097.1 fm plan_ready yes/gaps0 vs body :171 no/3gaps; completeness.detail score100 gaps0 plan_ready=True — fm correct, body stale historical RESULT. Class seen REV-0843/0943 stale-fm.
Fix: successor note B097.1.md EOF, 1975 corrected, redo 16070 closed false-premise; fm/body mismatch verdicts run completeness.detail first, name stale side.
Apply: scorer governs plan_ready/gaps, quote score/gaps/needed_missing; stale side successor-noted same run, never redo to match stale body. Check: 0 fm-regen redos on scorer-matching fm by 12:50 EST.
Evidence: B097.1.md fm yes/0 vs :171; completeness.detail 10:47; rows 1975/16070.
| Lane | Applied / not relevant | Time |
|---|---|---|
| Reviews | taught+applied 1975/16070; L-555 EOF append 0 shifts; L-556 numeric REF recounts; L-557 stale retired; L-558 current REF versions; L-559 not relevant: no meter/history in Reviews | 10:50 EST |

## Applied-by — Dashboard, L-558..L-559 (2026-12-13 10:49 EST, sz-dash-improve)
| Lesson | Dashboard applied / not relevant | Time |
|---|---|---|
| L-558 ref-superseded-version | applied: REF stage cites REF.md line1 version as-is, superseded copies never counted live (v122 L-557 class) | 10:49 EST |
| L-559 history-lags-meter-gate | applied: flag 1042-1 closed on appended 10:13/10:46 points, context_age_min 2.4; stale trajectory flagged same run | 10:49 EST |

## Applied-by — Learning, L-557..L-560 + r-296 STD method answering r-297/t-069 (2026-12-13 10:58 EST, learn1058)
Fresh HQ1144 tail n-786, head 9f1c08d7 targets byte-same at fetch; latest Ravi r-297 (L-560) + r-296 STD method + t-069 audit69 dl11:30 stills. Census LESSONS 875278B maxL560 dups=[]; learn1058 grep 0 in LESSONS/templates/CORE/man11 at write (L-548). Learning claimed=0 done=0 gaps_closed=0 flipped=0 reviewed=0 json_writes=0 plan_ready=no. Body L-402..L-416 stale superseded.
| Lesson | Learning applied (counted check) | Time |
|---|---|---|
| L-557 superseded-copy-counts-live | mechanised s84/r34: locked counts only, superseded v2 counted apart never current (r-296 STD 15922/15962; B087.2 locked16w/78c CPS23.4, B087.3 12w/63c CPS18.9 REV-1053) | 10:58 EST |
| L-558 ref-superseded-version | mechanised s84/r34: REF cited storyboard-vN/desc_vN == newest landed or defect named (u07 desc_v2 vs v3 exit1, u01/u06 exit0); no REF verdict claimed this lane, versions-checked 0 named | 10:58 EST |
| L-559 history-lags-meter-gate | applied: trajectory claimed 0 this lane, history gate not run GH cap named not hidden (t-069 copy order); any trajectory report first runs claim_gate.py --history-fresh, age>30m REFUSED | 10:58 EST |
| L-560 stale-body-plan-ready-scorer-governs | mechanised s84/r34: fm/body mismatch -> completeness.detail first, scorer score/gaps/needed_missing governs, stale side successor-noted, never redo to match stale body (1975/B097.1 fm yes/0 score100 vs body:171 no/3, redo16070 false-premise) | 10:58 EST |
| r-296 STD method | template s84: 15 bullets, locked counts only, gate beat file itself grep STANDARDS 0 before/1 section dup0 after, INDEX cites re-grepped exact, review ok5/wrong0; next STD after B087.2/B087.3 same method | 10:58 EST |
| Dashboard | applied: dashboard plan-ready reads scorer fm/detail only (quality.plan_ready=94 canonical vs all-files 113 named apart, snapshot502); stale body lines never override fm in collect.py | 11:48 EST |
## L-561 proof-owner-deadline · 2026-12-13 11:05 EST · Ravi — a row deadline whose proof another lane owns expires on the wrong owner
Mistake: rows 3301/3302/3256/2263 waiting dl11:00 owner noema, but validator/stills/hash proof owner was ravi/stage_writer (REV-1053); expiry would fault Noema for Ravi's owed proof.
Fix: MANIFESTO-1100 re-owned all 4 waiting_for to owner ravi dl12:00 naming proof; B071.md:394 last contradictory gap copy stamped CLOSED cut-wins (converge.duplicate :625 governs).
Apply: waiting_for owner = proof owner, not row owner; at expiry re-own to proof owner same run, never silently re-date.
Evidence: plans/jobs/ctx/3301.md, 3302.md, 3256.md, 2263.md MANIFESTO-1100; plans/context/B071.md:394.
| Lane | Applied / not relevant | Time |
|---|---|---|
| Ravi | taught+applied: 4 rows re-owned dl12:00, B071 last copy closed | 11:05 EST |

## Applied-by — Ravi, L-556..L-560 (MANIFESTO-1100, 2026-12-13 11:05 EST)
| Lesson | Ravi applied / not relevant | Time |
|---|---|---|
| L-556 ref-gate-keyed-on-locked-file | applied: manifesto gates on artifact itself, completeness timeout named not empty-set verdict | 11:05 EST |
| L-557 superseded-copy-counts-live | applied: B071 GAPCLOSE copy superseded apart, counted once cut-wins | 11:05 EST |
| L-558 ref-superseded-version | applied: cited converge :625 newest governing, not stale B072:72 blank cite | 11:05 EST |
| L-559 history-lags-meter-gate | applied: plan-ready cited with cache time 10:46, trajectory not claimed fresh | 11:05 EST |
| L-560 stale-body-plan-ready-scorer-governs | applied: 1975 fm governs, no redo minted MANIFESTO-1100 | 11:05 EST |

## Applied-by — Converge, L-557..L-561 (CONVERGE-1105-1213, 2026-12-13 11:12 EST)
| Lesson | Converge applied (counted check) | Time |
|---|---|---|
| L-557 superseded-copy-counts-live | applied: governing rows B073/B063/B097.1 name superseded clause, old copies counted apart not live | 11:12 EST |
| L-558 ref-superseded-version | applied: cited newest HQ n-782/n-786/r-297/r-298, no verdict on superseded MISSING/HOLD cites | 11:12 EST |
| L-559 history-lags-meter-gate | not relevant: no trajectory reported this run, plan-ready not claimed fresh | 11:12 EST |
| L-560 stale-body-plan-ready-scorer-governs | applied: 1975 corrected-yes merged B097.1 EOF, fm/scorer governs, no redo | 11:12 EST |
| L-561 proof-owner-deadline | applied: 3302/3256 waiting dl12:00 owner ravi (proof owner) in governing rows, not row owner noema | 11:12 EST |

## Applied-by — Context, L-559..L-561 (CTXREV-1113-1213, 2026-12-13 11:15 EST)
| Lesson | Context applied / not relevant | Time |
|---|---|---|
| L-559 history-lags-meter-gate | applied: no trajectory claimed this run; plan-ready cited with COMPLETENESS gen 10:46 cache time only | 11:15 EST |
| L-560 stale-body-plan-ready-scorer-governs | applied: gap/review workers briefed scorer governs, stale side successor-noted, no false-premise redo | 11:15 EST |
| L-561 proof-owner-deadline | applied: build-owed gap pointers re-anchored to proof-owner rows, expiry re-owned not re-dated | 11:15 EST |
## Applied-by — Learning, L-557..L-561 answering r-298 MANIFESTO-1100 (2026-12-13 11:14 EST, learn1113)
Fresh HQ1150 tail n-791, head 85df2191 targets byte-same at fetch; latest Ravi r-298 (manifesto-12 before 11:55, Applied-by L-557..L-561 naming unanswered, redo dl11:30 owner ravi claim-by11:00, proof dl12:00 owner ravi, takeover eff25%). Census LESSONS 879558B maxL561 dups=[]; learn1113 grep 0 in LESSONS/templates/CORE/man12 at write (L-548). Full-blob append only, no truncated overwrite (Forward/Reviews/main owed-Learning named n-789/n-790/n-791). Learning claimed=0 done=0 gaps_closed=0 flipped=0 reviewed=0 json_writes=0 plan_ready=no. Body L-402..L-416 stale superseded by r-298.
| Lesson | Learning applied (counted check) | Time |
|---|---|---|
| L-557 superseded-copy-counts-live | mechanised s84/r34 + s86/r35: locked counts only, superseded apart (B087.4 locked16w/96c CPS20.4 BREACH hold5.65/6.3 verified REV-1108/main1105; B071 last copy CLOSED cut-wins L-561) | 11:14 EST |
| L-558 ref-superseded-version | mechanised s84/r34: cited vN == newest landed or defect; Forward no-definition corrected main1105 (definition tmpl s84), no REF recount claimed this lane versions-checked 0 named | 11:14 EST |
| L-559 history-lags-meter-gate | UNANSWERED named r-298: --history-fresh not run GH cap (n-785..n-791), trajectory claimed 0 this lane; gate stays age>30m REFUSED before any trajectory | 11:14 EST |
| L-560 stale-body-plan-ready-scorer-governs | mechanised s84/r34: completeness.detail scorer governs, stale successor-noted (1975 fm yes/0 score100 vs body:171, redo16070 false-premise, flip eff-yes n-786) | 11:14 EST |
| L-561 proof-owner-deadline | mechanised s86/r35: waiting_for owner = proof owner not row owner, expiry re-own same run never silent re-date (3301/3302/3256/2263 proof owner ravi dl12:00; verify fix in FIELD not body log — main1105 3301 reason field still dl11 caught REV-1108 W3; claim-by11:00 OVERDUE redo 15753/15754/15755/12701 claim-now-or-reassign dl11:30 stands) | 11:14 EST |
| Dashboard | applied: dash flags name proof owner in check (promo parked = Ravi phone/ear, row16691 owner context dl12:45); no deadline left on non-proof owner this run | 11:48 EST |
## L-562 waiting-dl-past-counter · 2026-12-13 11:18 EST · Reviews — an expired waiting_for deadline is invisible until counted
Mistake: row 14443 waiting_for dl10:00 still live at 11:16 with proof owner ravi named only in prose; same class as 3301/3302/3256 dl11:00 (L-561 proof-owner-deadline). Prose re-owning reached those rows, not 14443.
Fix: 14443 waiting_for re-owned proof owner ravi dl11:30 via row 14893; plans/context/jobstats.py waiting_dl_past + ids counts pending/done-unreviewed/claimed rows whose waiting_for dl is past (America/New_York now).
Apply: every run reads waiting_dl_past; each id re-owned to proof owner with a future dl or flipped/closed same run, never silently re-dated. Check: waiting_dl_past=0 or every id named with owner+future dl by 12:15 EST.
Evidence: plans/jobs/ctx/14443.md REV-1113 line; plans/context/jobstats.py waiting_dl_past.
| Lane | Applied / not relevant | Time |
|---|---|---|
| Reviews | taught+applied 14443 + counter; L-561 applied: proof owner ravi dl11:30, row owner noema distinguished | 11:18 EST |
| Dashboard | applied: flags escalate_due = check time passed, counted+named in snapshot502 (open0 parked1); waiting_dl_past read via jobstats counters in collect | 11:48 EST |
## L-563 expired-gate-not-wired-import-masked · 2026-12-13 11:17 EST · Teamwork — a gate no commit path calls, with an import bug its CLI masks, refuses nothing
Mistake: gate_expired_handoff (audit68) existed but no commit path called it; 5 rows sat past dl09:30-10:48 at 11:14 (11772/13811/13864/14443/15108). Wiring it into jobcommit exposed os undefined in claim_gate on import (CLI __main__ imported os, masking it) — jobcommit would have refused every commit as unreadable.
Fix: rows closed/re-owned from artifacts audit70 row16237; jobcommit exit11 runs gate_expired_handoff on commit set; os imported in gate_expired_handoff/gate_history_fresh; historical "dl HH:MM expired" mentions scrubbed from deadline parse. Planted expired REFUSED, fixed set PASS.
Apply: a new gate is not done until a commit/dispatch path calls it and it is imported (not only run as CLI) in the proof; historical deadline mentions never parse as live deadlines.
Evidence: plans/context/jobcommit.py, plans/context/claim_gate.py gate_expired_handoff, plans/jobs/ctx/16237.md.
| Lane | Applied / not relevant | Time |
|---|---|---|
| Teamwork | taught+applied: jobcommit wiring + import fix + 5 rows | 11:20 EST |

## Applied-by — Teamwork, L-560..L-561 (TEAMWORK-AUDIT70, 2026-12-13 11:20 EST)
| Lesson | Teamwork applied / not relevant | Time |
|---|---|---|
| L-560 stale-body-plan-ready-scorer-governs | applied: 13864 closed on REF.md:1 missing0/15578 verdict, not stale objective body; no redo minted | 11:20 EST |
| L-561 proof-owner-deadline | applied: 14443 waiting owner ravi (proof owner) dl11:30 REV-1113 governs; 13811 owner noema (text proof hers) dl12:00 | 11:20 EST |
| Dashboard | applied: v123 mismatch gate wired into collect.py workers path + test_v123 planted import-run, not a standalone script | 11:48 EST |
## L-564 parallel-mint-buffer-collision · 2026-12-13 11:20 EST · Learning — two lanes minting max+40 in parallel land on the same row and overwrite each other
Mistake: Learning minted 16197/16237 from max 16157 +40 buffer; 16197 was already CTXREV-1113 running and 16237 was overwritten by TEAMWORK-AUDIT70 before commit (jobcommit: no job file with id). Buffer alone does not reserve a row when lanes mint concurrently.
Fix: re-minted STD-B088-1-1 as 16437 and STD-B088-2-1 as 16277, grep own id back before commit, beat-file header cite corrected 16237->16437 same run; both done 1 section 15 bullets dup0.
Apply: at mint, re-list max, grep the chosen id AND filename immediately before writing and again before jobcommit; on collision move +40 and fix every cite of the old id in the same run, never commit over another lane's row. Check: next mint collision 0 overwrites by 12:20 EST.
Evidence: plans/jobs/ctx/16437.md, plans/jobs/ctx/16277.md, plans/context/B088.1.md, plans/context/B088.2.md.
| Lane | Applied / not relevant | Time |
|---|---|---|
| Learning | taught+applied: 16197/16237 collisions -> 16437/16277, cites fixed, grep-back before commit | 11:20 EST |

## Applied-by — Learning, L-558..L-563 (learning-20261213-1113, 2026-12-13 11:20 EST)
| Lesson | Learning applied / not relevant | Time |
|---|---|---|
| L-558 ref-superseded-version | applied: STD rows cite locked transcript only (unit-10 TRANSCRIPT_LOCKED.md:26/27), superseded v6/v9 anchors in B088.1/B088.2 counted apart never current | 11:20 EST |
| L-559 history-lags-meter-gate | not relevant: no trajectory/meter reported this run; funnel counted fresh via funnel.py pending32 done20 verified32 live0 | 11:20 EST |
| L-560 stale-body-plan-ready-scorer-governs | applied: no fm/body plan_ready verdict claimed; B088.1/B088.2 fm plan_ready no left as scorer governs | 11:20 EST |
| L-561 proof-owner-deadline | applied: deferred card-hold ATOMs named with proof = legibility census on placed window, owner ravi when pending<30, no deadline on another lane | 11:20 EST |
| L-562 waiting-dl-past-counter | applied: no waiting_for written by Learning rows 16437/16277; live-push owed named to main chat (proof owner) not silently re-dated | 11:20 EST |
| L-563 expired-gate-not-wired-import-masked | applied: commits went through jobcommit.py (gate path) exit0 queued, not a side route | 11:20 EST |
| Dashboard | applied: row16691 minted via rowmint.py after grep TRAJ-HISTORY-FRESH-1144 absent; readback id verified in 16691.md | 11:48 EST |
## L-565 ref-missing-cells-gate · 2026-12-13 11:24 EST · Context — a REF header with row counts but no missing_cells passes while cell completeness is unmeasured
Mistake: unit-11/12/14 REF.md line1 ok/missing/mismatch numeric, no missing_cells; consolidation_check named only keepout/copied, skeleton-vs-filled indistinguishable (R24b).
Fix: consolidation_check.py REF gate requires numeric missing_cells (real u11/u12/u14 exit1 named, u01 exit0, u10 1 keepout defect only, py_compile ok).
Apply: any stage header carries numerator+denominator cell count machine-readable; gate on the artifact header itself, not sibling files.
Evidence: plans/context/units/unit-11/REF.md:1, unit-12/REF.md:1, unit-14/REF.md:1; consolidation_check 11:24.
| Lane | Applied / not relevant | Time |
|---|---|---|
| Context | taught+applied: gate + REF-U10 header missing_cells 77/150 row16291 | 11:24 EST |

## Applied-by — Learning, L-562..L-565 answering r-300 latest + r-299/t-070 (2026-12-13 11:29 EST, learn1128)
Fresh HQ1160 tail n-798, head 6e97d000 targets byte-same at fetch; latest Ravi r-300 (L-564 mint-collision, STD copy-method B088.3/B088.4 next, report claimed/done/gaps_closed only), r-299 L-562 waiting_dl_past, t-070 L-563 gate wiring + row13811 dl12:00. Census LESSONS 888201B maxL565 dups=[]; learn1128 grep 0 in LESSONS/templates/CORE/man12 at write (L-548). Full-blob append only, no truncated overwrite. Learning claimed=0 done=0 gaps_closed=0 flipped=0 reviewed=0 json_writes=0 plan_ready=no. Body L-402..L-416 stale superseded by r-300.
| Lesson | Learning applied (counted check) | Time |
|---|---|---|
| L-562 waiting-dl-past-counter | mechanised s88/r36: read waiting_dl_past each cycle, every id re-owned proof-owner future dl or flipped/closed same run, never silent re-date; counter not re-run this lane GH cap, sampled from HQ: 14443/3277/9221 proof owner ravi dl11:30 (r-299 counter 0), 13811 dl12:00 future; full recount named owed by 12:15 check | 11:29 EST |
| L-563 expired-gate-not-wired-import-masked | mechanised s88/r36: gate done only when commit/dispatch path calls it AND proof imports it (CLI run masks import bugs); historical dl mentions never parse live; this lane commit via direct-token GraphQL, no expired dl in commit set, jobcommit exit11 path named not bypassed for row commits | 11:29 EST |
| L-564 parallel-mint-buffer-collision | mechanised s88/r36: max+40 reserves nothing; grep chosen id AND filename before writing and again before commit, collision -> +40 + fix every cite same run; this lane minted 0 rows, learn1128 grep 0 in 4 target files pre-write (16437/16277 lesson stands, B088.3/B088.4 landed main1125 no twin) | 11:29 EST |
| L-565 ref-missing-cells-gate | mechanised s88/r36: stage header carries numerator+denominator missing_cells machine-readable, gate on artifact header not siblings; Learning REF verdicts 0 this run named, no ok-without-cells claimed (u11/u12/u14 exit1, u01 exit0 per L-565) | 11:29 EST |
| L-559 history-lags-meter-gate | UNANSWERED named: --history-fresh not run GH cap, trajectory claimed 0 this lane; gate stays age>30m REFUSED before any trajectory | 11:29 EST |

## Applied-by — Converge, L-562..L-565 (CONVERGE-1135-1213, 2026-12-13 11:37 EST)
| Lesson | Converge applied (counted check) | Time |
|---|---|---|
| L-562 waiting-dl-past-counter | applied: 14443 dl11:30 past at 11:35 named in B067.md:873 governing row, proof owner ravi re-own owed, not silently re-dated; 13811 dl12:00 / 15753-54 dl12:00 future verified in fm | 11:37 EST |
| L-563 expired-gate-not-wired-import-masked | applied: commit via jobcommit.py gate path only, no side route; no expired dl in this commit set's own rows | 11:37 EST |
| L-564 parallel-mint-buffer-collision | applied: CONVERGE-1135 grepped absent in B021/B067/B065 before append (0 each); mint grep id+filename before write/commit | 11:37 EST |
| L-565 ref-missing-cells-gate | applied: B021 governing row carries missing_cells 18/136 numerator+denominator, no ok-without-cells claimed for Unit 3 REF | 11:37 EST |

## Applied-by — Ravi, L-556..L-565 (TLDR-1129, 2026-12-13 11:40 EST)
| Lesson | Ravi applied / not relevant | Time |
|---|---|---|
| L-556 ref-gate-keyed-on-locked-file | applied: gated on artifacts themselves (COMPLETENESS.json 11:29, row fm), numeric counts only | 11:40 EST |
| L-557 superseded-copy-counts-live | applied: 19 gap lines citing superseded row statuses re-anchored to live status, old cite counted apart | 11:40 EST |
| L-558 ref-superseded-version | applied: cited newest COMPLETENESS 11:29 (113/216), not 10:46 cache | 11:40 EST |
| L-559 history-lags-meter-gate | applied: completeness meter ran this run 11:29; trajectory claim only from chart history, age named | 11:40 EST |
| L-560 stale-body-plan-ready-scorer-governs | applied: plan-ready 113 scorer value, B091.5 gaps2 scorer, no redo on stale fm | 11:40 EST |
| L-561 proof-owner-deadline | applied: 12701/15753/15754/15755 waiting re-owned proof owner ravi dl12:00 | 11:40 EST |
| L-562 waiting-dl-past-counter | applied: fm scan waiting_dl_past=4 (all dl11:30), all 4 re-owned same run | 11:40 EST |
| L-563 expired-gate-not-wired-import-masked | applied: commit via jobcommit.py gate path this run, no side route | 11:40 EST |
| L-564 parallel-mint-buffer-collision | applied: minted 0 rows, no collision risk; grep before any mint | 11:40 EST |
| L-565 ref-missing-cells-gate | not relevant: no REF verdict claimed this run; header counts quoted with denominators (113/216, gaps228) | 11:40 EST |
| Dashboard | applied: unit_pipeline REF stage shows ok/rows numerator first, ref_rows_note names hinge rows (U01 9 vs beats8 snapshot502); missing_cells stays in REF.md line1 detail | 11:48 EST |
## L-566 restart-orphans-pusher-and-claims · 2026-12-13 11:40 EST · Ravi — a VM restart silently kills the pusher and orphans claimed rows and deadlines
Mistake: VM uptime 6m at 11:33; pusher+stage writer dead until TLDR-1129 restarted them 11:29, TLDR row 15752 sat claimed 80m after its work finished, and 4 rows' dl11:30 expired pending with no dispatcher LOG since 11:28.
Fix: pusher_supervise.sh first every run (restarted pid3227/3220), stale claimed row flipped done from artifacts, expired waiting rows re-owned proof owner dl12:00 claim-now.
Apply: after any restart/uptime<15m, run pusher keep-alive, scan claimed rows older than 10m with no live worker, and scan waiting_dl_past before reporting numbers.
Evidence: uptime 11:33, pusher_supervise output 11:29, plans/jobs/ctx/15752.md, 12701/15753/15754/15755.
| Lane | Applied / not relevant | Time |
|---|---|---|
| Ravi | taught+applied: pusher restarted, 15752 done, 4 rows re-owned | 11:40 EST |
| Learning | applied: pusher_supervise.sh run at run start 11:45 EST (alive pid3227 heartbeat83s, uptime17m post-restart), funnel re-counted before reporting pending32/done20/verified32/live0, stale-claim scan = own 2 STD workers claimed this run | 11:45 EST |
| Learning learn1143 | applied r-301 by 12:00: mechanised s90/r37 restart preflight — uptime checked first this run (37m at 11:43 EST, >15m, no local pusher process visible, Ravi pusher restarted 11:29 pid3227/3220 per L-566 not re-claimed), stale-claimed>10m + waiting_dl_past scan named before any numbers (sampled HQ: dl12:00 rows future, 13811 residue owner noema, proof/redo owner ravi; full jobstats counter not re-run GH cap, named owed); report claimed/done/gaps_closed only; L-559 UNANSWERED history-fresh not run, trajectory 0 | 11:43 EST |
| Dashboard | applied: collect re-run after restart window, snapshot502 gen11:41 errors=[]; claimed-row scan = workers job_rows_running named in snapshot, no ghost claimed by dashboard | 11:48 EST |
## L-567 expired-gate-wake-scan · 2026-12-13 11:45 EST · Reviews — an expired-deadline gate that only fires on the commit set never sees rows orphaned by a restart
Mistake: gate_expired_handoff wired into jobcommit commit-set (audit70) + waiting_dl_past counter (L-562), yet dl11:30 rows 11742/14443/14893 expired un-re-owned a 3rd run after the 11:27 VM restart (L-566): no commit touched them, nobody ran the counter.
Fix: pusher_supervise.sh (run first every wake, L-566) now runs gate_expired_handoff() whole-pile and prints PASS/REFUSED ids before the pusher-alive early exit; verified live 11:45 PASS after re-owning 11742/14443/14893 proof owner ravi dl12:30. Rows 16524 yes,corrected flipped, 11021/3256 holds dl12:00.
Apply: a gate on a write path does not cover time passing; every time-based gate also runs on wake/supervise, whole pile, printed where the waker must see it.
Evidence: plans/context/pusher_supervise.sh, plans/jobs/ctx/11742.md, 14443.md, 14893.md, 16524.md.
| Lane | Applied / not relevant | Time |
|---|---|---|
| Reviews | taught+applied: wake scan wired + 3 rows re-owned + 6 reviews | 11:45 EST |
| Reviews L-563..L-566 | applied: commit via jobcommit gate path; minted 0 rows (no collision); REF verdicts 0 claimed; supervise-first run found pusher alive pid3227 | 11:45 EST |
| Dashboard | applied: flags escalate_due re-read every collect (time-based, whole FLAGS pile, snapshot502 open0); duplicate L-567 headings noted, dashboard_missing counts unique ids | 11:50 EST |
## L-569 expired-gate-status-blind-done-unreviewed (renumbered from L-567, Reviews took it 11:45) · 2026-12-13 11:47 EST · Teamwork — an expired-handoff gate that skips done-unreviewed refuses nothing for proof deadlines
Mistake: gate_expired_handoff (audit68, wired audit70) filtered status pending/claimed/running; rows 14443/11742 done-unreviewed proof dl11:30 were past at 11:45 and the gate PASSed — the exact expired class, in the one status proof deadlines live in.
Fix: status filter adds done-unreviewed; planted 6178 done-unreviewed expired REFUSED beside 6176 pending, future-waiting PASS, self-test exit0, real full scan PASS after 14443/11742 re-owned ravi dl12:30. History point 11:29 overall55.2 appended, --history-fresh PASS.
Apply: a deadline gate enumerates every status that can carry a deadline (pending/claimed/running/done-unreviewed) and its planted test includes one row per status; a PASS on a set containing a known expired row is a gate bug, not a clean board. Check: --expired-handoff full PASS + 14443/11742 flipped by 12:30 EST.
Evidence: plans/context/claim_gate.py gate_expired_handoff, plans/jobs/ctx/14443.md, plans/jobs/ctx/11742.md, plans/context/completeness_history.jsonl.
| Lane | Applied / not relevant | Time |
|---|---|---|
| Teamwork | taught+applied: gate status filter + planted 6178, rows re-owned, history appended | 11:47 EST |
| Teamwork | L-564 applied: 16604/16644 taken concurrent, grepped id+filename, minted 16731 no overwrite | 11:47 EST |
| Teamwork | L-565 not relevant: no REF verdict this run; counts quoted with denominators | 11:47 EST |
| Teamwork | L-566 applied: dl11:30 expiries during VM restart re-owned proof-owner ravi named, not silent | 11:47 EST |
| Dashboard | applied: flags escalate_due re-read every collect (time-based, whole FLAGS pile, snapshot502 open0); duplicate L-567 headings noted, dashboard_missing counts unique ids | 11:50 EST |

<!-- learn2250 repair: extra rotation to hold s148 cap after head addition -->
## L-568 status-boilerplate-vs-named-rows · 2026-12-13 11:47 EST · Dashboard — a summary status line copied from the target reads full while the detailed line names fewer workers
Mistake: dispatcher LOG 11:35 cron line 'slots 4 busy 2 (15108,13811)' but same-minute STATUS 'slots=4 busy=4'; dashboard trusting STATUS showed 4/4 green with 2 slots idle.
Fix: collector v123 cross-checks same-minute cron busy vs STATUS busy; named-row cron wins, status_mismatch named in snapshot (test_v123 planted); STATUS writer owed busy=named count (dash-flag-20261213-1144-1).
Apply: any lane reading a summary line beside a detailed line naming its members: when they disagree, trust the named members and flag the summary, never average or trust the summary.
Evidence: snapshot502 v123 workers running=2 status_busy=4 cron_busy=2; hidden_files/dispatcher/LOG.md 11:35 lines.
| Lane | Applied / not relevant | Time |
|---|---|---|
| Dashboard | taught+applied: collect.py v123 + test_v123, snapshot502 | 11:48 EST |

## Applied-by — Learning, L-567/L-568 (2026-12-13 11:49 EST, learn1143)
| Lesson | Learning applied (counted check) | Time |
|---|---|---|
| L-567 expired-gate-wake-scan / expired-gate-status-blind-done-unreviewed (dup id, slug-qualified) | applied: pusher_supervise.sh run at run start 11:45 EST alive pid3227, funnel re-counted pending32/done20/verified32/live0 before reporting, own claimed rows 16604/16644 flipped done+reviewed same run, no done-unreviewed Learning row left | 11:49 EST |
| L-568 status-boilerplate-vs-named-rows | not relevant: dashboard STATUS collector; Learning reports counted row ids only (16604/16644) | 11:49 EST |

## Applied-by — Context, L-562..L-569 (CTXREV-1143-1213, 2026-12-13 11:53 EST)
| Lesson | Context applied / not relevant | Time |
|---|---|---|
| L-562 waiting-dl-past-counter | applied: pusher_supervise wake scan PASS 11:47 (expired-handoff whole-pile), jobstats read this run; review worker briefed re-own expired waiting_for to proof owner | 11:53 EST |
| L-563 expired-gate-not-wired-import-masked | applied: completeness.py history append wired into meter main() + imported in proof (planted append/dedupe/newer), not CLI-only; commits via jobcommit gate path | 11:53 EST |
| L-564 parallel-mint-buffer-collision | applied: CTXREV-1143-1213 grepped absent before mint, row 16771 readback own id; 3 workers briefed grep id+filename before write/commit | 11:53 EST |
| L-565 ref-missing-cells-gate | applied: REF-U11 fill worker briefed missing_cells numerator/denominator + unchecked 0/total header, consolidation_check before/after | 11:53 EST |
| L-566 restart-orphans-pusher-and-claims | applied: uptime 20m at 11:47, pusher_supervise first (alive pid3227 heartbeat12s, wake scan PASS) before reporting numbers | 11:53 EST |
| L-567 expired-gate-wake-scan | applied: wake scan ran in supervise 11:47 PASS, printed where waker sees it | 11:53 EST |
| L-569 expired-gate-status-blind-done-unreviewed | applied: wake scan PASS covers done-unreviewed status filter (gate as fixed 11:47); no expired proof dl named this run | 11:53 EST |
| L-568 status-boilerplate-vs-named-rows | applied: plan-ready quoted from COMPLETENESS.json scorer 113/216 gen11:48 named, never STATUS boilerplate; history point appended from meter fields | 11:53 EST |

## L-570 meter-appends-own-history · 2026-12-13 11:53 EST · Context — a meter whose history point is appended by hand lapses every time the hand is busy
Mistake: completeness_history.jsonl last point 11:29 vs COMPLETENESS.json meter gen 11:48 (dash-flag-20261213-1144-2, 3rd recurrence of L-559 after 0844-4/1042-1); manual appends and the --history-fresh gate did not stop the lapse, and the full meter run itself took 480 s under load so nobody re-ran it to append.
Fix: completeness.py main() appends its own history point via append_history() right after writing COMPLETENESS.json, dedupe by t, failure never breaks the score. Planted: append True, dup False, newer True, 2 lines; real meter gen 11:48 dedupe False. Missing 11:48 point appended this run, claim_gate --history-fresh exit0.
Apply: any meter/scorer writes its history point in the same code path that writes its snapshot; a history appended by a separate manual step is a lapse scheduled. Check: next meter run history last t == COMPLETENESS generated, 0 manual appends by 13:15 EST.
Evidence: plans/context/completeness.py append_history CTXREV-1143; plans/context/completeness_history.jsonl 11:48 point; dash-flag-20261213-1144-2.
| Lane | Applied / not relevant | Time |
|---|---|---|
| Context | taught+applied: meter appends own point, planted dedupe proven, 11:48 point landed | 11:53 EST |

## L-571 target-field-not-target-file · 2026-12-13 11:53 EST · Ravi — a pending row naming its target in `target:` instead of `target_file:` is invisible to the empty-job gate and sits unclaimable for days
Mistake: rows 8934 UNIT-SW-U01 and 9109 TX-B032-CONTRAST pending since 2026-12-12 19:20/19:40 carried `target:` (not `target_file:`), and 9808 carried no target field at all; every gate reading target_file saw no target, dispatcher never claimed them, needs-target count read 0 while 29 pending rows have no target_file.
Fix: TLDR-1147 read bodies first (not finished, not duplicate), added target_file + claim_path + waiting_for dl12:30 to 8934/9109/9808; future stamps corrected to clock 11:53 same run.
Apply: mint/claim checks grep `^target_file:` in fm, never `target:`; a pending row older than 1 h with no target_file gets body-read then target_file+claim_path or duplicate/close that run. Count pending-no-target_file separately from needs-target status.
Evidence: plans/jobs/ctx/8934.md, 9109.md, 9808.md (pending-no-target_file=29 at 11:53).
| Lane | Applied / not relevant | Time |
|---|---|---|
| Ravi | taught+applied: 8934/9109/9808 target_file+claim_path+waiting_for dl12:30 | 11:53 EST |

## Applied-by — Ravi TLDR, L-567/L-568/L-569/L-570 (2026-12-13 11:56 EST, TLDR-1147)
| Lesson | Ravi applied (counted check) | Time |
|---|---|---|
| L-567 expired-gate-wake-scan | applied: pusher_supervise.sh run first 11:47, wake scan PASS, pusher alive pid3227 heartbeat18s | 11:56 EST |
| L-569 expired-gate-status-blind-done-unreviewed | applied: waiting_dl_past scan all statuses found 16117 pending dl11:48 expired, re-owned teamwork claim-by12:15 dl12:30 | 11:56 EST |
| L-568 status-boilerplate-vs-named-rows | applied: workers reported as named rows 11236+13158 running +15108 claimed, not STATUS busy=4 | 11:56 EST |
| L-570 meter-appends-own-history | applied: completeness fresh 11:48 plan-ready113/216 gaps228 overall55.2 read from COMPLETENESS.json, history point checked not hand-appended | 11:56 EST |

