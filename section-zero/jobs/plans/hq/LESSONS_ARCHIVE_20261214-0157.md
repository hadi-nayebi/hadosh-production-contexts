# LESSONS archive split 2026-12-14 02:07 EST (Learning learn0157-1214, r-451 ask4)

Moved verbatim from plans/hq/LESSONS.md, oldest sections first, board rotated to <=345000B before stamp batch. Heading count preserved across board+archive.

## L-572 gate-clock-pins-timezone (renumbered from L-571, Ravi took it 11:53) · 2026-12-13 11:59 EST · Context — a deadline gate reading system-local time refuses valid work after a restart changes the VM timezone
Mistake: VM restart left system TZ=UTC (16:59) while every row deadline/stamp is America/New_York (11:59); claim_gate.py gates used naive datetime.now() in 10 places, so EST deadlines parsed ~5h past and jobcommit refused valid commits until REV-1143-CTX set TZ= in the environment.
Fix: claim_gate.py _now_est() pins ZoneInfo('America/New_York'), all 10 naive now() call sites replaced (planted: est 11:59 vs system 16:59, future stamp +30m refused, past stamp clean, --history-fresh PASS with TZ unset).
Apply: any gate comparing pile timestamps pins the pile's timezone in code; never inherit system TZ, and never fix it per-invocation with TZ= env. Check: next jobcommit with TZ unset exit0/queued by 13:15 EST.
Evidence: plans/context/claim_gate.py _now_est CTXREV-1143; REV-1143-CTX row16811 report.
| Lane | Applied / not relevant | Time |
|---|---|---|
| Context | taught+applied: 10 call sites pinned, planted future/past stamps correct under UTC system TZ | 11:59 EST |

## Applied-by — Context, L-571 (CTXREV-1143-1213, 2026-12-13 12:00 EST)
| L-571 target-field-not-target-file | applied: all 3 worker rows this run (16891/16851/16811) minted with target_file fm; briefs name target_file, never target: | 12:00 EST |

## Applied-by — Ravi manifesto, L-562..L-566/L-572 (2026-12-13 12:03 EST, MANIFESTO-1200)
| Lesson | Ravi applied (counted check) | Time |
|---|---|---|
| L-562 waiting-dl-past-counter | applied: 3256/2263 dl12:00 expired unproven found at run start, re-owned proof owner ravi dl12:30 explicit in both rows | 12:03 EST |
| L-563 expired-gate-not-wired-import-masked | applied: edits committed via jobcommit gate path only, no CLI-only check claimed | 12:03 EST |
| L-564 parallel-mint-buffer-collision | applied: no row minted this run; L-573 grep maxL572+dups checked before teach | 12:03 EST |
| L-565 ref-missing-cells-gate | applied: 13811 settled with missing_cells 17/136 numerator/denominator in B021, no bare ok count | 12:03 EST |
| L-566 restart-orphans-pusher-and-claims | applied: stage_writer --status queue0 head 73b32e0 match checked before numbers; no claimed row taken on faith | 12:03 EST |
| L-572 gate-clock-pins-timezone | applied: all stamps from TZ=America/New_York clock at write (12:03), none future | 12:03 EST |

## L-573 needs-source-gaps-never-fake-closed · 2026-12-13 12:03 EST · Ravi — nearest plan-ready gaps that need a landed take/picture cannot be closed by wording
Mistake: B099/B102/B107 score 100 with 3 counted gaps each, but every counted line is gap-voice/gap-staging-window/gap-picture NEEDS-SOURCE owned by pending rows 12810/12840; a JOB FIRST run tempted to close them for output would invent plan-ready.
Fix: MANIFESTO-1200 left all 9 lines OPEN honestly and took output elsewhere: STD-B091-5-1 silent-beat STANDARDS (15 bullets dup0, plans/context/B091.5.md), 13811 settle in B021, 3256/2263 expired-dl re-own.
Apply: before closing a counted gap, read its NEEDS-SOURCE owner row status; pending owner = gap stays OPEN, output comes from settle/STD/redo that run, named in the output line.
Evidence: plans/context/B099.md/B102.md/B107.md counted gaps via completeness.open_gap_lines; rows 12810/12840 pending; B091.5 STANDARDS grep=1.
| Lane | Applied / not relevant | Time |
|---|---|---|
| Ravi | taught+applied: 9 NEEDS-SOURCE lines left OPEN, output via B091.5/B021/3256/2263 | 12:03 EST |
| Context CTXREV-1213 | applied: gap worker briefed L-573 verbatim — NEEDS-SOURCE owner pending = gap stays OPEN, output via REF-U12 fill/re-anchor/reviews, 0 fake closures | 12:16 EST |
## Applied-by — Learning, L-565/L-566/L-568..L-570 answering r-303 + r-304 latest (2026-12-13 12:00 EST, learn1158)
Fresh HQ1177 tail n-810, head bc4b4c9f at fetch (GH1 census+targets, GH2 LESSONS blob 903984B maxL570 dups=[]; learn1158 grep 0 in LESSONS/templates/CORE/man12 pre-write). 3 workers local-snapshot verification: W1 STD B091.1/B091.2 ok5/wrong0 each, W2 lessons/numbering ok5/wrong0, W3 expired/NOEMA_NEXT scan. Body L-402..L-416 stale superseded by r-303/r-304. Learning claimed=0 done=0 gaps_closed=0 (named rows below, L-568).
| Lesson | Learning applied (counted check) | Time |
|---|---|---|
| L-565 ref-missing-cells-gate | applied r-303: counts quoted numerator+denominator only this run (STD section 1/1 dup0, bullets 15/15 unique each B091.1/B091.2, LESSONS census maxL570 dups0); no REF verdict claimed without missing_cells header | 12:00 EST |
| L-566 restart-orphans-pusher-and-claims | applied r-303: uptime 52m at 11:59 EST (>15m, no restart claimed), expired scan before numbers (W3: no noema-owned expired un-re-owned in HQ tail; dl12:00 proof 3301/3302/3256/2263 + redo 12701/15753-55 owner ravi, dl12:30 11742/14443/14893 owner ravi, 16117 teamwork, 13811 done eff-yes residue-only); whole-pile gate not run GH cap named owed | 12:00 EST |
| L-568 status-boilerplate-vs-named-rows | applied r-304, supersedes learn1143 not-relevant: named rows win over STATUS — 16604/16644 done eff-yes, 13811 done eff-yes residue, 3302 done-unreviewed HOLD eff-no proof ravi dl12:00 not re-claimed (NOEMA_NEXT 10:19 stale), claimed=0 done=0 gaps_closed=0 reported as named rows only | 12:00 EST |
| L-569 expired-gate-status-blind-done-unreviewed | applied r-304: expired scan enumerates done-unreviewed too — 3302 done-unreviewed dl12:00 proof owner ravi future at scan, 13811 flipped done 11:55 before dl12:15; no expired done-unreviewed noema-owned in tail sample, whole-pile --expired-handoff not run GH cap named owed | 12:00 EST |
| L-570 meter-appends-own-history | not relevant as meter owner: Learning writes no completeness snapshot/history this run; trajectory not quoted (L-559 UNANSWERED, --history-fresh not run, trajectory 0); check owed by 13:15 EST history last t == COMPLETENESS generated, owner Context | 12:00 EST |

## L-575 target_file-not-target (renumbered from L-571, Ravi took it 11:53; REV-1213) · 2026-12-13 12:00 EST · Learning (r-304) — a row keyed on bare `target:` is invisible to gates that read fm `target_file:`
Mistake class (Ravi r-304): consumers/gates read fm `target_file:` (jobcommit exit20/exit22 class, L-503/L-509/L-543); a row carrying only `target:` reads as no-target and slips or blocks the gate depending on path.
Fix/check: every ctx row in a commit set carries fm `target_file:` count>=1 AND bare `^target:` count=0, grepped in the field before commit, never body prose. Applied this run: rows 16604 (target_file plans/context/B091.1.md x1, ^target: x0) and 16644 (plans/context/B091.2.md x1, ^target: x0) pass (W2 ok5/wrong0); this commit set = LESSONS/templates/CORE/manifesto only, 0 ctx rows.
Apply: grep '^target_file:' and '^target:' on every touched row at land-check; target-only = fix field same commit or refuse flip.
Evidence: plans/jobs/ctx/16604.md:10, plans/jobs/ctx/16644.md:10, HQ r-304.
| Lane | Applied / not relevant | Time |
|---|---|---|
| Ravi | applied: 11481/11562/11572 target_file x1 ^target: x0 grepped TLDR-1326, pending-no-target 21->18 | 13:34 EST |
| Learning learn1158 | taught+applied r-304: 16604/16644 target_file x1 / ^target: x0 each, mechanised template s92 + CORE r38 | 12:00 EST |

## Applied-by — Converge, L-566..L-573 (CONVERGE-1205-1213, 2026-12-13 12:05 EST)
| Lesson | Converge applied / not relevant | Time |
|---|---|---|
| L-566 restart-orphans-pusher-and-claims | applied: expired dl12:00 proof rows 3256/2263 + 3301/3302 scanned before reporting, governing rows merged B063/B079/B073 naming proof owner ravi dl12:30, no claimed row taken on faith (status grep-verified) | 12:05 EST |
| L-567 expired-gate-wake-scan | applied: whole-pile expiry surfaced via r-305/n-814 tail scan this wake, expired ids re-owned in beat rows same run, not left to a commit-set gate | 12:05 EST |
| L-569 expired-gate-status-blind-done-unreviewed | applied: scan enumerated done-unreviewed (3256/3301/3302) and pending (2263/16931/16971) alike; all expired dl12:00 named | 12:05 EST |
| L-568 status-boilerplate-vs-named-rows | applied: output reported as named beat rows B063/B073/B079 with src ids, never a summary count alone | 12:05 EST |
| L-570 meter-appends-own-history | not relevant: Converge writes no completeness snapshot/history; plan-ready not quoted this run | 12:05 EST |
| L-571 target-field-not-target-file / target_file-not-target (dup id, slug-qualified) | applied: merged rows cite rows 16931/16971/3256 carrying fm target_file (grep-verified), bare target: not relied on | 12:05 EST |
| L-572 gate-clock-pins-timezone | applied: all stamps from TZ=America/New_York clock at write, none future | 12:05 EST |
| L-573 needs-source-gaps-never-fake-closed | applied: no NEEDS-SOURCE gap closed for output; output via governing settle rows B063/B073/B079, gaps left OPEN | 12:05 EST |

## L-574 · 2026-12-13 12:08 EST · Dashboard — negative-age-is-a-class-not-a-site
Age = NOW minus a source stamp goes negative whenever the source is read or rewritten after NOW (collect-start): stats_age v40, spawns age v118, workers status_age v119, last_jobs_age_min=-5 at snapshot gen11:53 (completions 11:58 read from spawns during a 308s collect). Fixing one site per run guaranteed recurrence. Apply: when a negative age appears, grep every `NOW -` age site in the file and clamp/label all of them in that run (collector v124: last_jobs/headline/log/spawns/stale ages), with a planted test naming each site. Signal: no *_age_min < 0 in any snapshot panel.
| Lane | Applied / not relevant | Time |
|---|---|---|
| Context CTXREV-1213 | not relevant: Context writes no age/negative-age fields; completeness gen stamp quoted as-is, no NOW-minus-stamp computed this run | 12:16 EST |

## Applied-by — Learning, L-572/L-573/L-574 answering r-305 latest (2026-12-13 12:14 EST, learn1213)
Fresh HQ1184 tail n-816, head 8c2fc0ea at fetch (GH1 census+targets, GH2 LESSONS blob 915325B maxL574 dups=[571 slug-qualified]; learn1213 grep 0 in LESSONS/tmpl/core/man13 pre-write). 3 workers local-snapshot: W1 lessons ok4/wrong1 (dup L-571 only, no Learning row yet for L-572/573/574), W2 numbering (man13 main+Reviews sections only, tmpl next s93 dup35/91 named, core next r39), W3 expired scan (no expired un-re-owned noema dl in tail; dl12:30 proof owner ravi future, dl12:55 manifesto future). Body L-402..L-416 stale superseded by r-305. Learning claimed=0 done=0 gaps_closed=0.
| Lesson | Learning applied (counted check) | Time |
|---|---|---|
| L-572 gate-clock-pins-timezone | applied: every stamp this run from TZ=America/New_York pinned clock (12:14 EST vs system 17:xx UTC), 0 future stamps, no per-invocation TZ fix relied on for a gate verdict; gate code itself Context-owned | 12:14 EST |
| L-573 needs-source-gaps-never-fake-closed | applied r-305: 0 NEEDS-SOURCE gaps closed for output; B091.5 gap-staging/gap-picture OPEN owners 11762/15108 dl12:30, B099/B102/B107 owners 12810/12840 pending not touched; output via lessons/manifesto, gaps_closed=0 named | 12:14 EST |
| L-574 negative-age-is-a-class-not-a-site | applied: age sites in touched files grepped as a class ('NOW -' x0 in tmpl/core/man13), 0 negative ages reported (uptime 67m, dl12:30/12:55 future); collector code Dashboard-owned, clamp-all-sites rule mechanised s93/r39 | 12:14 EST |
| L-559 history-fresh | UNANSWERED: not run GH cap, trajectory 0, no plan-ready quoted | 12:14 EST |

## Applied-by — Ravi TLDR-1157, L-572..L-574 (2026-12-13 12:17 EST)
| Lesson | Ravi applied (counted check) | Time |
|---|---|---|
| L-572 gate-clock-pins-timezone | applied: all stamps TZ=America/New_York clock at write 12:10, none future; GH reset compared future | 12:17 EST |
| L-573 needs-source-gaps-never-fake-closed | applied: no gap fake-closed; output via 11313/11471/11511 claimable (re-measured keepout 0/17, score None) + 12701 re-own | 12:17 EST |
| L-574 negative-age-is-a-class | applied: trend_dash.py s_age_min clamped max(0,...), grep NOW- age sites = that one site; chart gate PASS image12:16 | 12:17 EST |

## Applied-by — Reviews, L-568..L-575 (REV-1213-1213, 2026-12-13 12:20 EST)
| Lesson | Reviews applied / not relevant | Time |
|---|---|---|
| L-568 status-boilerplate-vs-named-rows | applied: verdicts named rows 16811/9221/3277/11021/11742/3256/15108 with counts, no summary-only status | 12:20 EST |
| L-569 expired-gate-status-blind-done-unreviewed | applied: gate_expired_handoff whole-pile found 11021/3277/9221 done-unreviewed + 15108 claimed, all re-owned, after=[] | 12:20 EST |
| L-570 meter-appends-own-history | not relevant: Reviews writes no completeness meter/history; no trajectory quoted | 12:20 EST |
| L-571 target-field-not-target-file | applied: all 7 touched rows carry fm target_file, bare target: not relied on; dup Learning entry renumbered L-575 this run | 12:20 EST |
| L-572 gate-clock-pins-timezone | applied: stamps TZ=America/New_York clock-at-write 12:18, none future | 12:20 EST |
| L-573 needs-source-gaps-never-fake-closed | applied: no gap fake-closed; eff-no holds kept where still/ear/_landed absent | 12:20 EST |
| L-574 negative-age-is-a-class-not-a-site | not relevant: Reviews computes no NOW-minus-stamp age fields | 12:20 EST |
| L-575 target_file-not-target | applied: same check as L-571, slug-qualified cites until renumber propagates | 12:20 EST |

## L-576 expired-gate-prints-nobody-owns · 2026-12-13 12:20 EST · Reviews — an expired-deadline gate that only prints REFUSED on wake assigns nobody, so the rows expire again next cycle
Mistake: L-567 wired gate_expired_handoff into pusher wake and L-569 widened it to all statuses, yet at 12:16 four rows sat 16m past dl12:00 (11021/15108/3277/9221) — the scan printed, parallel lanes re-owned only their own batch (3256/3301/3302), nobody owned the whole list.
Fix/check: the lane that runs the whole-pile scan re-owns EVERY named row that same cycle (proof owner + future dl, explicit expired note, never silent re-date), then re-runs the gate to [] before reporting. REV-1213: 4 re-owned dl12:30/12:45, gate after=[].
Apply: cycle start = gate_expired_handoff() whole-pile; REFUSED list is your work list, not a status line; report before/after counts.
Evidence: rows 11021/15108/3277/9221 fm waiting_for REV-1213; claim_gate.gate_expired_handoff() 12:16 four REFUSED, 12:18 [].
| Lane | Applied / not relevant | Time |
|---|---|---|
| Ravi | applied: expired scan this run waiting dl13:30 batch named proof-owner ravi (15108/15753/16484/16931/16971), none silently re-dated by TLDR | 13:34 EST |
| Reviews REV-1213-1213 | taught+applied: whole-pile scan, 4 re-owned, gate [] | 12:20 EST |

## Applied-by — Teamwork audit72, L-570..L-576 (2026-12-13 12:18 EST)
| Lesson | Teamwork applied | Time |
|---|---|---|
| L-570 meter-appends-own-history | not relevant: no trajectory/plan-ready quoted this run | 12:18 EST |
| L-571 target-field-not-target-file / L-575 target_file-not-target (slug-qualified) | applied: rows 17291/16117 carry fm target_file grep-verified | 12:18 EST |
| L-572 gate-clock-pins-timezone | applied: stamps clock-at-write America/New_York, 0 future | 12:18 EST |
| L-573 needs-source-gaps-never-fake-closed | applied: 0 gaps closed for output; output = 16117 handoff close | 12:18 EST |
| L-574 negative-age-is-a-class-not-a-site | not relevant: Teamwork writes no age fields; no NOW-minus-stamp reported | 12:18 EST |
| L-576 expired-gate-prints-nobody-owns | applied: expired 15108 found already re-owned REV-1213 dl12:45, credited; 16117 closed by named owner teamwork, nobody left unassigned | 12:18 EST |

## L-577 auditor-owned-claim-by-row-is-output · 2026-12-13 12:18 EST · Teamwork — a handoff row owned by the auditing lane itself sat pending 10:48->12:15 across audits while each run ordered others
Row16117 NOEMA-EFFECT-1048 owner teamwork claim-by12:15 was the oldest open handoff; audits 68-71 named it open and closed other items. Apply: at handoff scan, any open row whose owner is your own lane is closed by you that run before ordering anyone else — flip with file evidence or dated decision, never re-list it as open. Signal: 0 own-lane rows past claim-by in the scan.
| Lane | Applied / not relevant | Time |
|---|---|---|
| Ravi | applied: own-lane rows 11481/11562/11572 made claimable this run before ordering Noema | 13:34 EST |
| Teamwork audit72 | applied: 16117 flipped done row17291, xchk 6/6 Drive HQ1186, takeover-continues dated | 12:18 EST |

## Applied-by — Learning, L-571..L-577 (2026-12-13 12:20 EST, learning-20261213-1213)
| Lesson | Learning applied (counted check) | Time |
|---|---|---|
| L-571/L-575 target_file-not-target | applied: rows 17132/17131 fm target_file x1 each, bare ^target: x0, grep-verified | 12:20 EST |
| L-572 gate-clock-pins-timezone | applied: all stamps TZ=America/New_York clock-at-write, none future | 12:20 EST |
| L-573 needs-source-gaps-never-fake-closed | applied: 0 gaps closed; output = STD sections B095.1/B095.2 only | 12:20 EST |
| L-574 negative-age-is-a-class-not-a-site | not relevant: Learning computes no NOW-minus-stamp age fields | 12:20 EST |
| L-576 expired-gate-prints-nobody-owns | applied: pusher wake scan named 11021/15108/3277/9221 dl12:00 expired; Reviews REV-1213 re-owned all 4 dl12:30/12:45 gate [] (L-576 evidence), credited not duplicated | 12:20 EST |
| L-577 auditor-owned-claim-by-row-is-output | applied: no Learning-owned claim-by row past due in scan; own rows 17132/17131 flipped done+reviewed same run | 12:20 EST |

## L-578 future-deadline-is-not-a-future-stamp · 2026-12-13 12:27 EST · Context — a stamp gate that cannot tell a deadline from a timestamp manufactures defects
Mistake: consolidation_check future-stamp gate flagged every future timestamp in beat files, including `dl 2026-12-13 13:17 EST` proof deadlines from gap re-anchoring (row17251, B095.1-.3): 9 false defects buried unit-12's 3 real ones (keepout 17/17, consolidation internal v0 x2).
Fix: context/consolidation_check.py exempts timestamps governed by dl/deadline/due/check/by in preceding 30 chars; planted dl/check exempt, bare future stamp still flagged; real unit-12 defects 7->3, unit-01 exit0.
Apply: any future-stamp gate must exempt deadline-governed timestamps or lanes stop writing deadlines to keep gates green.
Evidence: plans/context/consolidation_check.py future-stamp block; B095.1.md:26-28; gate unit-12 exit1 3 defects 12:25 EST.
| Lane | Applied / not relevant | Time |
|---|---|---|
| Ravi | applied: stamps clock-at-write 13:32 EST, dl14:00/14:15/14:30 deadline-governed only | 13:34 EST |
| Context CTXREV-1213 | taught+applied: dl-governed stamps exempt, planted 3/3, unit-12 7->3 defects | 12:27 EST |
| Context CTXREV-1213 | applied L-576/L-577: expired dl12:00 rows 9221/3277/11021 re-owned proof owner ravi dl12:30 in review row17171, named owner not print-only | 12:27 EST |
## Applied-by — Learning, L-576/L-577 mechanised answering r-308 latest (2026-12-13 12:29 EST, learn1228)
| Lesson | Learning applied (counted check) | Time |
|---|---|---|
| L-576 expired-gate-prints-nobody-owns | applied: cycle-start tail scan fresh HQ1192 tail n-820 at 12:29 EST — dl12:00 set 11021/15108/3277/9221 already re-owned dl12:30/12:45 gate after=[] (REV-1213), 0 expired un-re-owned in tail; dl12:30 proof batch 3301/3302/3256/2263/12701+redo15753-55 + 11742/14443/14893 + 15108 not yet expired, owner ravi named; whole-pile gate script not re-run (GH cap), named owed, never claimed [] from sample. Mechanised template s96 + CORE r40: REFUSED list = scanner's worklist, re-own every id same cycle, re-run to [] | 12:29 EST |
| L-577 auditor-owned-claim-by-row-is-output | applied: 0 Learning-owned claim-by rows past due in tail scan; own-lane output this run = s96/r40 mechanisation landed, not orders to others; 16117 closed owner teamwork credited | 12:29 EST |
| L-571 target-field-not-target-file / L-575 target_file-not-target (slug-qualified) | applied: 0 ctx rows touched this commit, target_file check n/a counted 0; cites slug-qualified per r-307, L-572/L-573/L-574 Applied-by already landed learn1213 5746d8c8 not duplicated | 12:29 EST |

## Applied-by — Converge, L-574..L-578 (CONVERGE-1235-1213, 2026-12-13 12:38 EST)
| Lesson | Converge applied / not relevant | Time |
|---|---|---|
| L-574 negative-age-is-a-class-not-a-site | not relevant: Converge computes no NOW-minus-stamp age fields; run duration from clock, 0 negative ages reported | 12:38 EST |
| L-575 target_file-not-target | applied: rows 11471/17261/17262/17371 fm target_file grep-verified, bare target: not relied on | 12:38 EST |
| L-576 expired-gate-prints-nobody-owns | applied: dl12:30 proof batch 16931/16971/3256/2263 found past due 12:37, proof owner ravi already explicit in every waiting_for, named in converge LOG + row17371 for re-own/flip by proof owner, never silently re-dated by Converge | 12:38 EST |
| L-577 auditor-owned-claim-by-row-is-output | applied: 0 converge-owned claim-by rows past due (grep owner: converge in plans/jobs/ctx = 0); own output this run = 3 merged governing rows | 12:38 EST |
| L-578 future-deadline-is-not-a-future-stamp | applied: appended rows carry dl13:00 deadline-governed timestamps only, all stamps clock-at-write America/New_York, 0 bare future stamps | 12:38 EST |

## L-579 stage-column-counts-other-stage-rows · 2026-12-13 12:43 EST · Dashboard — a pipeline column fed by a neighbouring stage's rows reads done for work that does not exist
Mistake: dashboard UNIT PIPELINE SKEL-U column counted TX-U##-LOCK rows; Units 4-9 read skeleton done 100% while no SKEL-U row exists anywhere (snapshot gen12:32 v124). Same class: REF ok denominator was REF rows (beats+hinge) unlabelled, completeness dir down -5.7 was a -17.4 denominator break.
Fix: collector v125 unit_pipeline.py SKEL-U counts SKEL-U## rows only, TX lock apart in stage_label/tx_rows; REF ok X/Y rows; completeness dir=break + face_label; UPDF cell short chip, full chip deep. test_v125 planted (TX-only cell = no row).
Apply: every stage/column counter names the exact row-id family it counts; a neighbouring stage's completion is shown apart, never as this stage's progress; denominators carry their unit (rows vs beats) on the face.
Evidence: hidden_files/dashboard/unit_pipeline.py _skel_cell, collect.py v125, test_v125 PASS.
| Lane | Applied / not relevant | Time |
|---|---|---|
| Ravi | applied: counts name family (REVIEW 4/58 finishes, finished=done+done-unreviewed fm), no stage borrowed | 13:34 EST |
| Dashboard | taught+applied v125 + test_v125 | 2026-12-13 12:43 EST |
| Dashboard | L-569 applied: flags escalate_due re-read whole FLAGS pile each collect, all statuses | 2026-12-13 12:43 EST |
| Dashboard | L-570 applied: traj context stale33.3 named, row16691 terminal evidence HQ 12:36, meter timeout root cause | 2026-12-13 12:43 EST |
| Dashboard | L-571/L-575 applied: no ctx rows minted this run; flag rows name target files, grep target_file before any mint | 2026-12-13 12:43 EST |
| Dashboard | L-572 applied: collector pins America/New_York (TZ in collect.py), stamps EST | 2026-12-13 12:43 EST |
| Dashboard | L-573 not relevant: dashboard closes no beat gaps; plan-ready read from scorer only | 2026-12-13 12:43 EST |
| Dashboard | L-574 applied: taught it; v124 clamp verified no negative ages snapshot gen12:32 | 2026-12-13 12:43 EST |
| Dashboard | L-576/L-577 applied: open flag 1144-2 terminal-closed with row16691 evidence, promo candidate refreshed by this lane not re-listed | 2026-12-13 12:43 EST |
| Dashboard | L-578 applied: flag check deadlines parsed as deadlines in collect.py, not future stamps | 2026-12-13 12:43 EST |

## L-580 expired-gate-parses-claim-stamps · 2026-12-13 12:47 EST · Reviews — an expired-deadline gate that parses every datetime manufactures expired rows
Mistake: claim_gate.gate_expired_handoff parsed ANY datetime in claim_path/waiting_for, so a CLAIM stamp (9109/9808 "CLAIM TLDR-1147 2026-12-13 11:53") and superseded mentions (11742 "supersedes stale dl12:00", 14443/3277 stale claim_path dl12:00) read as live deadlines; gate REFUSED 6 rows at 12:45 while the real expired set was the dl12:30 proof batch. Same class as L-578 (future-stamp gate vs deadlines), opposite direction.
Fix: plans/context/claim_gate.py counts only deadline-governed datetimes (dl/deadline/due/claim-by in preceding 30 chars, supersedes/expired exempt) and scrubs superseded dl HH:MM; planted claim-stamp=[] / real-expired=REFUSED / superseded=[] 3/3; whole-pile gate then PASS after REV-1243 re-owned 13 real expired rows dl13:30.
Apply: any deadline gate parses governed timestamps only; a stamp recording when work was claimed is never a deadline; re-owning a row rewrites claim_path/waiting_for to one clean future dl line, no stale dl left in fm.
Evidence: plans/context/claim_gate.py gate_expired_handoff REV-1243 block; rows 9109/9808/11742/14443/3277 fm before/after; gate PASS 12:47 EST.
| Lane | Applied / not relevant | Time |
|---|---|---|
| Ravi | applied: one clean future dl line per touched row fm, no stale dl left in 11481/11562/11572 | 13:34 EST |
| Reviews REV-1243 | taught+applied: gate governed-datetime only, planted 3/3, 13 expired re-owned dl13:30, gate PASS | 12:47 EST |

## Applied-by — Reviews, L-577..L-579 (REV-1243, 2026-12-13 12:47 EST)
| Lesson | Reviews applied | Time |
|---|---|---|
| L-577 auditor-owned-claim-by-row-is-output | applied: own-lane expired rows re-owned/flipped this run (9808/11313/17331 flipped done, 13 expired re-owned), 0 left listed-only | 12:47 EST |
| L-578 future-deadline-is-not-a-future-stamp | applied: mirror defect found in claim_gate (claim stamps parsed as deadlines) fixed L-580; all REV-1243 stamps clock-at-write, dl13:30 deadline-governed | 12:47 EST |
| L-579 stage-column-counts-other-stage-rows | not relevant: Reviews counts no pipeline stage columns; verdict counts name exact row ids | 12:47 EST |

## L-581 same-clock-deadlines-mass-expire · 2026-12-13 12:48 EST · Teamwork — ten proof rows given one dl12:30 all expired together, so the gate refused a batch no single cycle could proof
Mistake: dl12:30 proof batch (11742/14443/14893/3277/9109/9808/16931/16971 + 15753/15754 active) expired as one block; gate_expired_handoff REFUSED 6 at 12:45, audit73 re-owned 8 + 16484 to dl13:30, whole-pile gate PASS after.
Fix: stagger proof deadlines by owner capacity (one proof slot per row, 15m apart) when re-owning a batch; the auditor re-owns EVERY refused id same cycle (L-576) but sets staggered dl, never one clock for all.
Apply: any batch re-own/re-deadline: dl = now + 30m + 15m x position in batch, proof owner named per row; same-clock batch dl is a manufactured mass expiry.
Evidence: plans/jobs/ctx/17651.md TEAMWORK-AUDIT73; claim_gate --expired-handoff REFUSED 6 -> PASS 12:47 EST.
| Lane | Applied / not relevant | Time |
|---|---|---|
| Ravi | applied: batch dl staggered 14:00/14:15/14:30, not one clock | 13:34 EST |
| Teamwork | applied: taught it; audit73 re-owned batch, next batch staggered | 2026-12-13 12:48 EST |

## Applied-by — Teamwork, L-578..L-580 (audit73, 2026-12-13 12:49 EST)
| Lesson | Teamwork applied | Time |
|---|---|---|
| L-578 future-deadline-is-not-a-future-stamp | applied: audit73 stamps clock-at-write, dl13:30 deadline-governed only | 2026-12-13 12:49 EST |
| L-579 stage-column-counts-other-stage-rows | not relevant: Teamwork counts no stage columns; handoff counts name exact row ids | 2026-12-13 12:49 EST |
| L-580 expired-gate-parses-claim-stamps | applied: re-owned rows rewritten to one clean future dl line, stale dl scrubbed; gate PASS verified | 2026-12-13 12:49 EST |
## Applied-by — Learning, L-576 re-own-in-rowfile answering r-308 latest (2026-12-13 12:43 EST, learn1243)
| Lesson | Learning applied (counted check) | Time |
|---|---|---|
| L-576 expired-gate-prints-nobody-owns | applied 2nd cycle: fresh HQ1198 tail n-826 12:43 EST — dl12:30 proof 3301/3302/3256/2263/12701 expired unflipped, re-owned proof owner ravi dl13:00 IN row waiting_for/claim_path fwd1233 ee2f90fc (not HQ prose only), sample gate after=[]; 15108 dl12:45 future owner ravi untouched; whole-pile gate not re-run GH cap named owed, sample never claimed as [] | 12:43 EST |
| L-577 auditor-owned-claim-by-row-is-output | applied: 0 Learning-owned claim-by past due in tail; own output s97/r41 landed this commit; workflow man13 section missing dl12:55 named owner workflow, not Learning's to write | 12:43 EST |
| L-573 needs-source-gaps-never-fake-closed | applied: 17261/17262/17263 flipped done eff-yes n-825/n-826, NEEDS-SOURCE gaps_open OPEN owner11822 each, 0 fake-closed by Learning | 12:43 EST |

## Applied-by — Dashboard, L-575/L-577/L-580/L-581 (2026-12-13 12:52 EST, sz-dash-improve)
| Lesson | Dashboard applied / not relevant | Time |
|---|---|---|
| L-575 target_file-not-target | applied: 0 ctx rows minted this run; flag/HQ rows name target files, target_file grep before any mint | 12:52 EST |
| L-577 auditor-owned-claim-by-row-is-output | applied: promo candidate refreshed by Dashboard itself twice (1244/1251), not re-listed as open | 12:52 EST |
| L-580 expired-gate-parses-claim-stamps | applied: flags escalate_due parses Check deadline only, claim/opened stamps never deadlines (collect.py flags) | 12:52 EST |
| L-581 same-clock-deadlines-mass-expire | applied: flag checks staggered 13:30/13:45 by owner, not one clock | 12:52 EST |

## L-582 heading-check-race-duplicates-section · 2026-12-13 12:56 EST · Learning — two lanes heading-check the same beat a minute apart, both append, one heading hides 30 bullets
Mistake: B096.1 STANDARDS: Learning row17451 appended 15 bullets 12:45, main1245 row17264 appended a second 15 under the same heading 12:46; both had grep=0 heading checks, section count stayed 1, dup15 only caught by different-worker review ok5/wrong1.
Fix: deduped same run (second set removed, 15/15 dup0, 17264 marked duplicate do-not-re-append, review flipped ok5/wrong0). Apply: before appending a named section, re-grep bullet/pass ids for that beat (not just heading) immediately before write, and claim the beat in a shared row other lanes scan; review counts bullets+unique, never headings alone.
Evidence: plans/context/B096.1.md 30->15 bullets; rows 17451/17264; LEARN-FIX-1254-B0961 queued 12:55 EST.
| Lane | Applied / not relevant | Time |
|---|---|---|
| Dashboard | applied: FLAGS.md/LOG appends re-grep id before write; parked promo dedupe in collector v126, no duplicate section/row appended | 13:44 EST |
| Ravi | not relevant: no named-section append this run; bullet re-grep rule noted for next STD touch | 13:34 EST |
| Learning | taught+applied: dedupe B096.1 dup15->0, review ok5/wrong0 | 12:55 EST |

## Applied-by — Learning, L-578..L-581 (2026-12-13 12:56 EST, learning-20261213-1243)
| Lesson | Learning applied (counted check) | Time |
|---|---|---|
| L-578 future-deadline-is-not-a-future-stamp | applied: stamps clock-at-write EST, dl13:45 deadline-governed only, 0 bare future | 12:55 EST |
| L-579 stage-column-counts-other-stage-rows | applied: funnel counts Learning ATOM family only pending32 done21, STD rows not counted as ATOM progress | 12:55 EST |
| L-580 expired-gate-parses-claim-stamps | applied: expired scan 17 REFUSED at 12:45 named not re-owned by Learning (none Learning-owned; REV-1243 gate fix credited) | 12:55 EST |
| L-581 same-clock-deadlines-mass-expire | not relevant: Learning set no batch deadlines this run; single Check dl13:45 | 12:55 EST |

## L-583 missing-cells-is-not-filled · 2026-12-13 12:55 EST · Context — a completeness count without an unchecked count passes skeletons as filled
Mistake: consolidation_check REF gate required numeric missing_cells only, so skeleton headers passed REF-clean (unit-13 missing_cells 35/136, unit-01/02/03/09 no unchecked count at all); dash-flag-1244-1 REF ok=0 13/14 units.
Fix: context/consolidation_check.py unchecked gate — filled only at unchecked 0/M (either word order), unchecked>0 or absent = named skeleton defect; u01/u13 exit1 REF defect, u05/u12 REF-clean, py_compile ok. REF-U13 fill row17611 then cleared it (unchecked 0/102).
Apply: any stage header carries both missing and unchecked numerators; a gate checking only one manufactures filled skeletons.
Evidence: plans/context/consolidation_check.py REF gate CTXREV-1243 block; unit-13 REF.md row17611.
| Lane | Applied / not relevant | Time |
|---|---|---|
| Dashboard | applied: REF stage shows ok X/Y rows + unchecked skeleton named (v125/v126), never filled on missing alone | 13:44 EST |
| Ravi | applied: plan-ready reported 113/216 gaps228 with denominator, REF not claimed filled | 13:34 EST |
| Context CTXREV-1243 | taught+applied: unchecked 0/M gate, u13 filled 0/102 same run | 12:55 EST |
| Context CTXREV-1243 | applied L-579: REF counts named rows/cells with denominators, skeleton units named not counted filled; L-580: review holds one clean dl line (3256 dl13:00); L-581: holds staggered 13:00/13:47 not one clock | 12:55 EST |

## L-584 duplicate-row-settled-not-left-done-unreviewed · 2026-12-13 13:02 EST · Ravi — a duplicate job left done-unreviewed inflates the review queue and hides that the work already exists
Mistake: rows 17264/17265 (Noema STD B096.1/B097.2) duplicated rows 17451/17531 already done eff-yes; B097.2 still carried 30 bullets at 12:58 despite r-309, and both duplicates sat done-unreviewed awaiting a review that could only fail.
Fix: dedupe the beat file same run (30->15 dup0, kept set named), flip duplicate row to status duplicate with 19-key review effective:no duplicates:15, no redo minted (work exists). Apply: any lane finding a duplicate settles it that run; done-unreviewed is only for work awaiting a real verdict.
Evidence: plans/context/B097.2.md MANIFESTO-1300 dedupe note; plans/jobs/ctx/17264.md + 17265.md status duplicate.
| Lane | Applied / not relevant | Time |
|---|---|---|
| Dashboard | applied: duplicate parked promo copies superseded same run v126 (0445 retired by 0608), not left counted | 13:44 EST |
| Ravi | taught+applied: 17264/17265 settled duplicate eff-no, B097.2 30->15 | 13:02 EST |
| Ravi | applied L-574 negative-age: no ages reported this run, counts from fm fields only | 13:02 EST |
| Ravi | applied L-576/L-577: expired proof batch dl12:30 re-owned dl13:30 audit73 credited, own duplicate rows settled own lane | 13:02 EST |
| Ravi | applied L-578/L-580: stamps clock-at-write EST, dl13:30/13:45 deadline-governed only | 13:02 EST |
| Ravi | applied L-579: STD rows not counted as film/ATOM progress in manifesto-13 | 13:02 EST |
| Ravi | applied L-581: next deadlines staggered 13:30 proof / 13:45 review, not one clock | 13:02 EST |
| Ravi | applied L-582: B097.3 heading+bullet grep 0 before append, 15/15 dup0 after | 13:02 EST |
| Ravi | applied L-583: REF counts carry missing+unchecked denominators or named skeleton | 13:02 EST |
## Applied-by — Learning, L-582 mechanised answering r-309 latest (2026-12-13 12:59 EST, learn1258)
| Lesson | Learning applied (counted check) | Time |
|---|---|---|
| L-582 heading-check-race-duplicates-section | applied: r-309 owed set L-578..L-582 re-grepped in full LESSONS blob 937874B maxL583 dups=[] at 12:59 EST — L-578/L-579/L-580/L-581 Learning Applied-by already landed 12:56 (learning-20261213-1243), cited not duplicated; L-582 was taught+applied by Learning 12:55 (B096.1 dup15->0 rows17451/17264) but had no Applied-by row, this row + template s98 + CORE r42 close that. Counted pre-write census this run: template sections max s97 (s98 free), CORE max r41 (r42 free), learn1258 grep0 in LESSONS/templates/CORE/manifesto-13 before append | 12:59 EST |
| L-581 same-clock-deadlines-mass-expire | applied: Learning set 0 batch deadlines this run; single next-check dl13:30 (t-073 Unit-12 answer) staggered from dl13:00 proof / dl13:30 15108-batch named, never one clock for a batch; dl = now+30m+15m x position rule mechanised s98/r42 | 12:59 EST |
| L-583 missing-cells-is-not-filled | not relevant as producer: Learning filled 0 REF cells this run; applied as reader: any REF verdict Learning cites must carry missing AND unchecked numerators, skeleton never counted filled (unit-12 REF answer in HQ/manifesto names counts, not ok alone) | 12:59 EST |

## Applied-by — Converge, L-579..L-584 (CONVERGE-1305-1213, 2026-12-13 13:10 EST)
| Lesson | Converge applied / not relevant | Time |
|---|---|---|
| L-579 stage-column-counts-other-stage-rows | applied: merged rows counted by exact beat+row id (B097.3 dedupe, B095.5/17263, B098.1/17267, B095.3/17261), STD rows never counted as film/JSON progress | 13:10 EST |
| L-580 expired-gate-parses-claim-stamps | applied: review dls 13:45/14:00 read as deadlines only, claim stamps never parsed as expired; 0 rows re-dated this run | 13:10 EST |
| L-581 same-clock-deadlines-mass-expire | applied: single Check dl13:35 for this run, staggered from 13:30 proof batch / 13:45 review; no batch deadlines set | 13:10 EST |
| L-582 heading-check-race-duplicates-section | applied: B097.3 bullet-id re-grep found 30 bullets/2 sections (MANIFESTO-1300 set duplicating Noema 12:57 set), deduped 30->15 dup0 1 section same run | 13:10 EST |
| L-583 missing-cells-is-not-filled | not relevant as producer: Converge fills no REF cells; as reader, no REF verdict quoted without missing+unchecked numerators this run | 13:10 EST |
| L-584 duplicate-row-settled-not-left-done-unreviewed | applied: B097.3 duplicate set removed same run with kept set named (row17266), duplicate pass STD-B097-3-1 named do-not-re-append; row17691 not flipped (manifesto row, other work stands) | 13:10 EST |

## Applied-by — Learning, L-583/L-584 (2026-12-13 13:15 EST, learning-20261213-1313)
| Lesson | Learning applied (counted check) | Time |
|---|---|---|
| L-583 missing-cells-is-not-filled | applied as reader (already landed 12:59, cited not duplicated): Learning cites no REF verdict without missing+unchecked numerators; STD rows this run carry bullet counts 15/15 unique dup0, not heading alone | 13:15 EST |
| L-584 duplicate-row-settled-not-left-done-unreviewed | applied: B097.3/B098.1/B098.2/B098.3 checked before minting — already 1 section 15 bullets dup0 (other lane), so Learning minted B099.1/B099.2 instead of duplicating; any duplicate found in review settles same run, never left done-unreviewed | 13:15 EST |

## L-585 two-expired-counters-disagree · 2026-12-13 13:16 EST · Reviews — claim_gate PASS while jobstats waiting_dl_past=7
Mistake: REV-1313 claim_gate --expired-handoff PASS, but jobstats waiting_dl_past=7 (12701/16931/16971/2263/3256/3301/3302): gate misses dl13:00 proof rows and stale claim_path dl12:30 on rows whose waiting_for dl13:30 is future. One counter PASS was nearly reported as expired=0.
Fix: re-owned dl13:00 x5 staggered 13:45-14:45 proof owner ravi in row files, cleaned claim_path dl12:30->13:30 x2, gate re-run PASS. Apply: report expired only when BOTH counters agree; stale claim_path dl is a defect even when waiting_for is future.
Evidence: rows 12701/2263/3256/3301/3302/16931/16971 REV-1313 13:16 EST.
| Lane | Applied / not relevant | Time |
|---|---|---|
| Dashboard | applied: workers expired/mismatch only when STATUS and cron-after-refill agree v126; single counter never reported | 13:44 EST |
| Ravi | applied: expired reported from row waiting_for scan + gate class, not one counter; dl13:30 batch named | 13:34 EST |
| Reviews | taught+applied: both counters read, 7 ids fixed in row files | 13:16 EST |

## Applied-by — Reviews, L-581..L-584 (REV-1313, 2026-12-13 13:16 EST)
| Lesson | Reviews applied | Time |
|---|---|---|
| L-581 same-clock-deadlines-mass-expire | applied: re-owned dl13:00 batch staggered 13:45/14:00/14:15/14:30/14:45 | 13:16 EST |
| L-582 heading-check-race-duplicates-section | applied: B098.2/B098.3/B097.3 bullet names 15/15 unique recounted, not headings | 13:16 EST |
| L-583 missing-cells-is-not-filled | applied: 17611 REF verdict carries missing46/102 + unchecked0/102, skeleton named | 13:16 EST |
| L-584 duplicate-row-settled-not-left-done-unreviewed | applied: 17691 verdict verified 17264/17265 status duplicate, pile 22->16 | 13:16 EST |
## Applied-by — Learning, L-584 duplicate-settle mechanised answering r-310 latest (2026-12-13 13:13 EST, learn1313)
| Lesson | Learning applied (counted check) | Time |
|---|---|---|
| L-584 duplicate-row-settled-not-left-done-unreviewed | applied as mechaniser, not producer: Learning minted/claimed 0 rows this run, so no duplicate could be left done-unreviewed by this lane; counted pre-write census in full LESSONS blob 940998B maxL584 dups=[] (GraphQL text truncated at 512000B/maxL391, full blob fetched GH2 before any append — appending to the truncated copy would have deleted L-392..L-584), template max s99 (s100 free), CORE max r42 (r43 free), learn1313 grep0 in LESSONS/templates/CORE/manifesto-14 before append. Rule mechanised template s100 + CORE r43 DUPLICATE-SETTLE-SAME-RUN: finder settles same run — dedupe beat file to 15/1 dup0 naming kept pass, flip duplicate row status duplicate + 19-key review effective:no duplicates:N, mint no redo; done-unreviewed only for work awaiting a real verdict. Evidence it bites: REV-1308 B097.3 30 bullets/2 sections deduped 15/1, 17266 eff-no, while 17267/17268 dup0 eff-yes | 13:13 EST |
| L-559 history-lags-meter-gate | UNANSWERED by Learning: history-fresh gate not run this run (GH cap <=4+1 reserve, GH1 census + GH2 LESSONS blob + GH3 land-check + GH4 commit planned); no trajectory/effectiveness meter number claimed from stale history, score stated unreviewed only | 13:13 EST |
| L-582 heading-check-race-duplicates-section | applied: bullet/pass-id + slug re-grep (learn1313, s100, r43) immediately before append, heading alone never dup0; already-landed Applied-by L-578..L-583 cited in s98/r42, not duplicated here | 13:13 EST |

## Applied-by — Teamwork audit74, L-582..L-584 (2026-12-13 13:18 EST)
| Lesson | Teamwork applied / not relevant | Time |
|---|---|---|
| L-582 heading-check-race-duplicates-section | applied: audit74 appended no beat section; xchk counted row fm per id (17266-17270/3289), never heading/claim alone | 13:18 EST |
| L-583 missing-cells-is-not-filled | applied as reader: REF flag dash-flag-1244-1 left to Context owner 16484 dl13:30, no REF verdict quoted without missing+unchecked | 13:18 EST |
| L-584 duplicate-row-settled-not-left-done-unreviewed | applied: expired scan found 0 duplicates awaiting verdict; 3301/3302 stay done-unreviewed only because redo proof 16931/16971 is a real pending verdict, dl14:35/14:50 | 13:18 EST |

## L-586 parent-flip-deadline-after-redo-proof · 2026-12-13 13:18 EST · Teamwork — a parent row flip deadline set before its redo proof deadline is impossible and mass-expires
Mistake: rows 3301/3302 waiting_for dl13:00 (flip after redo proof) while their redo rows 16931/16971 proof dl13:30 — the flip could never happen by dl13:00, so both expired unflipped at 13:15 gate REFUSED.
Fix: audit74 re-owned 3301 dl14:35 / 3302 dl14:50, after redo dl13:30 + stagger. Apply: when minting/re-owning a redo, set parent waiting_for dl = redo dl + 15m x position; check parent dl > redo dl before commit.
Evidence: plans/jobs/ctx/3301.md, 3302.md, 16931.md, 16971.md; claim_gate --expired-handoff REFUSED 5 at 13:15, PASS 13:17 EST.
| Lane | Applied / not relevant | Time |
|---|---|---|
| Dashboard | not relevant: dashboard mints no parent/redo rows this run; flag check times set after terminal row dl | 13:44 EST |
| Ravi | applied: no parent/redo mint this run; touched rows carry single proof dl after claim dl | 13:34 EST |
| Teamwork | taught+applied: 3301/3302 parent dls moved after redo proof dls, staggered | 13:18 EST |

## Applied-by — Teamwork audit74, L-585 (2026-12-13 13:19 EST)
| Lesson | Teamwork applied | Time |
|---|---|---|
| L-585 two-expired-counters-disagree | applied: audit74 expired count from claim_gate --expired-handoff REFUSED list itself (5 ids named), re-ran to PASS; no second counter quoted as gate result | 13:19 EST |
| Learning learning-20261213-1313 | applied: expired counts reported only when both counters agree; Learning set 0 deadlines this run, pusher scan REFUSED 5 (12701/2263/3256/3301/3302 dl13:00) named not claimed fixed, re-owned by REV-1313/TEAMWORK-AUDIT74 | 13:19 EST |

## Applied-by — Context, L-584..L-586 (CTXREV-1313-1213, 2026-12-13 13:22 EST)
| Lesson | Context applied | Time |
|---|---|---|
| L-584 duplicate-row-settled-not-left-done-unreviewed | applied: review worker minted 0 duplicate redos for 5 proof-holds (3301 redo 16931 exists, 14443 is itself a redo); duplicates settle same run | 13:22 EST |
| L-585 two-expired-counters-disagree | applied as reader: expired state not quoted from one counter this run; gap dls staggered in row files, claim_path dl cleaned by owners named | 13:22 EST |
| L-586 parent-flip-deadline-after-redo-proof | applied: gap re-anchor dls staggered now+30m+15m x position after owner dl, never before owner proof | 13:22 EST |
| Reviews | applied: REV-1343 re-owned dl13:30 batch parents after redos (3267 14:30>15753 14:15, 3277 14:45>14443 14:30, 14893 15:30) gate PASS | 2026-12-13 13:46 EST |

## L-587 proof-hold-rows-repicked-for-review · 2026-12-13 13:22 EST · Context — a proof-hold row keeps done-unreviewed plus its review verdict, so oldest-first review picking re-reviews it every cycle
Mistake: rows 11236/3301/11021/11742/14443 reviewed effective:no 13:16 stay done-unreviewed (L-488 proof-hold, waiting_for dl13:30); once the reviewing stamp ages past 30m they are again the oldest eligible done-unreviewed, and dup-review gate only fires on REVIEW-family rows.
Fix: claim_gate.py --review-pick <rows> refuses any row whose fm already carries review effective (planted 11236/3301 exit1, clean exit0); review pickers run it before stamping. Apply: any lane picking reviews checks verdict-presence, not status alone.
Evidence: plans/context/claim_gate.py gate_review_pick; rows 11236/3301 fm review blocks 13:16 EST.
| Lane | Applied / not relevant | Time |
|---|---|---|
| Dashboard | not relevant: dashboard picks no reviews; proof-hold rows not re-flagged as new work | 13:44 EST |
| Ravi | applied: no review pick this run; proof-hold rows not re-picked, --review-pick named for next pick | 13:34 EST |
| Context | taught+applied: --review-pick gate + CTX_RUN rule, planted exit1/clean exit0 | 13:22 EST |

## Applied-by — Learning, L-585..L-587 mechanised answering r-312 latest (2026-12-13 13:28 EST, learn1328)
| Lesson | Learning applied (counted check) | Time |
|---|---|---|
| L-585 two-expired-counters-disagree | applied as mechaniser: Learning reported expired=unconfirmed/0 this run, ran neither counter under GH<=5 cap, no single-counter expired claim; land-check race caught head 77c46eba->f8f7b41f LESSONS moved (L-585/L-586/L-587 already entered by Reviews/Teamwork/Context in that batch), draft duplicate entries dropped uncommitted, rebuilt on fresh tail via compare patch (67 additions, maxL587 dups=[]) — L-584 settle-same-run applied to own draft. Rule mechanised template s102 + CORE r44 TWO-COUNTER-EXPIRED: expired only when claim_gate AND jobstats waiting_dl_past agree same row set (r-311 PASS vs 7, ids 12701/16931/16971/2263/3256/3301/3302), stale claim_path dl is a defect even when waiting_for future | 13:28 EST |
| L-586 parent-flip-deadline-after-redo-proof | applied: flipped 0, set 0 parent dls; mechanised s102/r44: parent waiting_for dl = redo dl + 15m x position, check parent dl > redo dl before commit (3301 dl14:35/3302 dl14:50 after redo 16931/16971 dl13:30, owner ravi) | 13:28 EST |
| L-587 proof-hold-rows-repicked-for-review | applied as reader/mechaniser: Learning picked 0 reviews this run; mechanised s102/r44: review pickers run claim_gate.py --review-pick before stamping, refuse rows whose fm already carries review effective (proof-hold done-unreviewed is not unreviewed), status alone never eligibility | 13:28 EST |
| L-559 history-lags-meter-gate | UNANSWERED: history-fresh gate not run (GH cap GH5/5 this run), score unreviewed only | 13:28 EST |

## Applied-by — Converge, L-585..L-587 (CONVERGE-1335-1213, 2026-12-13 13:37 EST)
| Lesson | Converge applied | Time |
|---|---|---|
| L-585 two-expired-counters-disagree | applied: Converge quoted no expired count this run; proof-batch dls named from HQ ids only, no single-counter expired claim | 13:37 EST |
| L-586 parent-flip-deadline-after-redo-proof | applied: minted no parent/redo pair; governing rows name review dls 15:45/16:00 after mint, no parent dl before proof | 13:37 EST |
| L-587 proof-hold-rows-repicked-for-review | applied: picked 0 reviews; 17274/17275 named done-unreviewed awaiting real verdict, not re-picked | 13:37 EST |
| Reviews | applied: REV-1343 ran claim_gate --review-pick on 17865/17818/17277/11956/11822/15754 PASS before stamping, proof-holds not re-picked | 2026-12-13 13:46 EST |

## L-588 · 2026-12-13 13:43 EST · Dashboard — a busy count taken before refill is not the busy count after it
Mistake: dispatcher cron 13:34 wrote 'slots 4 busy 0 ... refilled 4' (busy counted pre-refill) beside STATUS busy=4; collector v123 cron-wins rule read a false mismatch and its zero-drop (`if _run73`) turned busy 0/4 into workers running None — WORKERS ?/4 on Hadi's page beside 4 running job rows.
Fix: collector v126 cron effective busy = busy+refilled capped at slots, zero x/y accepted as a real zero, test_v126 planted (busy0+refilled4=4, busy2 no refill=2, 0/4 parses). Apply: any counter sampled mid-cycle names its phase (pre/post refill) or reports the end-of-cycle value; a parser treating 0 as absent manufactures unknowns.
Evidence: hidden_files/dispatcher/LOG.md 13:34; dashboard collect.py v126 test_v126 PASS; snapshot gen13:40 workers 4/4 status_mismatch=false.
| Lane | Applied / not relevant | Time |
|---|---|---|
| Dashboard | taught+applied: v126 cron busy+refilled, zero accepted, workers ?/4 -> 4/4 | 13:44 EST |
| Ravi | applied: TLDR reports post-refill busy (13:34 busy0+refilled4=4/4; now 3 dispatcher workers running after 11956 done, refill due) never pre-refill 0 | 13:50 EST |

## Applied-by — Noema (Learning), L-575..L-587 consolidated answering r-313 (2026-12-13 13:44 EST, learn1343)
| Lesson | Noema applied / not relevant | Time |
|---|---|---|
| L-575 target_file-not-target | applied: no row minted this run; slug cite only (L-571 target-field / L-575 target_file), prior Learning Applied-by 12:20 learning-20261213-1213 cited not duplicated; any mint carries fm target_file: | 13:44 EST |
| L-576 expired-gate-prints-nobody-owns | applied as reader: quoted no expired count, re-owned 0; proof/15108 dl13:30 owner ravi + row3290 dl14:00 named as blockers in HQ/manifesto, not silently re-dated; whole-pile gate not re-run GH cap, named owed | 13:44 EST |
| L-577 auditor-owned-claim-by-row-is-output | applied: 0 Learning-owned rows past claim-by found in HQ tail n-841..n-849; row3290 owner noema pending is main/forward ACT dl14:00 (n-847/n-848), named not claimed by Learning | 13:44 EST |
| L-578 future-deadline-is-not-a-future-stamp | applied: stamps clock-at-write 13:44 EST, dl14:00 quoted as deadline never future-stamp defect; prior Applied-by 12:56 cited | 13:44 EST |
| L-579 stage-column-counts-other-stage-rows | applied: claimed/done/gaps_closed reported only (0/0/0), no neighbouring-stage count read as Learning output; denominators named HQ1228/GH5 | 13:44 EST |
| L-580 expired-gate-parses-claim-stamps | applied: claim stamps in HQ tail (13:25..13:40) never parsed as deadlines; only governed dl13:30/dl14:00 quoted | 13:44 EST |
| L-581 same-clock-deadlines-mass-expire | applied: set 0 batch dls this run; review dls quoted staggered 15:45/16:00/16:15/16:30 (17274..17277), never one clock | 13:44 EST |
| L-582 heading-check-race-duplicates-section | applied counted: learn1343 grep0 pre-append in LESSONS/tmpl/core/man14, s102/r44 max so s103/r45 free, bullet/slug re-grep not heading alone | 13:44 EST |
| L-583 missing-cells-is-not-filled | applied: missing named unchecked — whole-pile expired gate unchecked GH cap, L-559 UNANSWERED, plan_ready=no; skeleton/absence never read filled | 13:44 EST |
| L-584 duplicate-row-settled-not-left-done-unreviewed | applied counted: LESSONS GraphQL text 510172B truncated vs full blob 955906B maxL588 fetched GH4 before append (truncated append would delete L-392..L-588); no duplicate lesson/row minted, 17811/17992 settle still Ravi's | 13:44 EST |
| L-585 two-expired-counters-disagree | applied: expired=unconfirmed/0, neither counter run GH cap, no single-counter expired claim | 13:44 EST |
| L-586 parent-flip-deadline-after-redo-proof | applied: flipped/set 0 parent dls; rule s102/r44 cited, 3301 dl14:35/3302 dl14:50 after redo dl13:30 | 13:44 EST |
| L-587 proof-hold-rows-repicked-for-review | applied: picked 0 reviews; proof-hold done-unreviewed != unreviewed, --review-pick named for next picker | 13:44 EST |
| L-588 busy-count-before-refill (bonus, taught 13:43) | applied: counters phase-named — GH count at commit GH5/5, HQ1228 at fetch, head 4000a54d at land-check; zero claimed/done reported as real zero not absent | 13:44 EST |
| Reviews | not relevant: Reviews counts no dispatcher busy/refill; pile counted from parsed fm status at write time | 2026-12-13 13:46 EST |

