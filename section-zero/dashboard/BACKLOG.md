# Section Zero dashboard — BACKLOG (newest first; [x] = shipped, with date)
- [x] 2026-12-12 11:41 v60 five problems: (1) live.last_push_min_ago null (empty 24h window) beside head 12-11 11:02 -> 1477m + pushes_note; (2) running_ids_latest/origins context 2 beside running_now 3 (by_pass rescan before swarms) -> latest list wins, counts pending absorbs delta; (3) origins hq_open=60 incl 51 acks beside 9 work -> hq_open=9, acks/lessons apart; (4) lessons total 43 beside 46 headings -> headings_total + total_note; (5) tree units 10 (U09/U10 empty) beside 21 beat units -> units_empty/beat_units_total/units_note. Snapshot 307, collect 8046778, L-246.
- [x] 2026-12-12 10:39 v57 five problems: (1) flags re_escalate_due=5 from original check-by though all 5 re-escalated 10:02 check 11:00 -> latest check in status history, due=0 next_check_by=11:00 snapshot 300; (2) Dashboard origin 0 HQ msgs/h (ISO stamps unparsed + sz-dash-refresh sender missed) -> 7; (3) ravi joblist 2187/4 all-owner lagging view beside owner counts 1864/1 unlabelled -> joblist_note+delta; (4) quality verified_ok 4244 beside job-file reviewed 999 (STATS 875 universe) -> verified_note/source_rows; (5) beats reviewed 73 excluded plan-ready 51 -> reviewed_or_ready=124 + tally_note. Page v27 building to render deep fields.
- [x] 2026-12-12 09:41 v56 five problems: (1) workers future-stamp wrap age1432 stale running=null beside fresh 6/6 -> mtime check, 6/6 future +6m snapshot 294; (2) ghost headline 0 beside lane/swarm ghost CTX-ASSET-B058 -> union ghost_jobs; (3) counts.running 3 beside swarm/lanes 4 -> running_latest+delta; (4) flags escalate_due=0 beside 4 escalated past check -> re_escalate_due=4 check_by; (5) lessons owed hidden in list + last_jobs minutes blank 16/16 -> dashboard_missing_count=7, minutes_missing=16+note. Ship f9f89b4 mirror b3cbf6a, snapshot 294, page v26 building. Flags: new 0941-1 future LOG, escalated 0843-1 staging 82m. L-226 taught, L-216..225 applied/not-relevant, stamp L-225.
- [x] 2026-12-12 08:43 v55 five problems: (1) counts.running=5 beside swarm statuses 1+2/ravi.running=3/by_owner 2909/583 vs owners 2911/581 (sibling panels on earlier scan) -> latest-scan owner detail propagated, running 5=1+4=ravi5=origins5 snapshot 287; (2) noema.stats STATS-NOEMA.csv 12-11 20:48 (712m) pending454/eff8% bare beside job-file pending72/rev25/eff14=56% -> stats_stale+age+jobfile truth; (3) plan_ready 46 bare vs dispatcher credited <=28 -> scorer+label+credited parsed (L-205); (4) flags tile escalated3 vs rows 5esc+1open (history startswith) -> last-state, 6/5; (5) lessons duplicate_count hidden + main QUEUE '12:46' hid yesterday -> duplicate_count=31, queue_stale_since 12-11 12:46 age1194m. Ship 9b5f456+7e7e21d mirror 178e7cd, snapshot 287 pushed, page edit building. Flags: new 0843-1 staging idle22m, closed 0121-3 pending119<120. L-215 taught, L-210..214 applied, stamp L-215.
- [x] 2026-12-12 07:41 v54 five problems: (1) workers parser drift 'slots 6 (6 busy'/'busy: =6/6' -> stale151m running=null beside fresh LOG 6/6, now 5/6 log07:39 page-verified; (2) swarm claimed->other, running sum 0 vs counts 4 -> claimed=running; (3) lanes running bar a=60.64>b=60 -> clamp 60; (4) by_pass raw family RECIPE-hadi done0 vs swarm RECIPE-HADI 58, CLK split -> fam() fold + CTX split, sums 4574 exact; (5) teamwork origin last_hour_jobs null -> HQ count 2. Plus collect.py --help guard (L-200). Snapshot 276 pushed, phone probe WORKERS 5/6 Δ-1, 0 overflow. Flags 0741-1 staging c0bcb3d mismatch, 0741-2 plan-ready 40 vs dispatcher 24. L-202 taught.
- [x] 2026-12-12 06:42 v53 body REVIEW verdicts counted (122 fm-less verdicts invisible; reviewed 763->885, effective 638->757, pending_review 188->161, 26 SKEL rows 3168-3330 judged but pending; first-match newest-first row 5257); snapshot 267 page Quality 757/885 Jobs 1677 Flags 6/5esc Workers no-data log96m, 390px 0 overflow; reviews SKEL-B076/B077 rows 3324/3330 yes queued depth 75-76; L-188 taught, L-186/L-187 applied
- [x] 2026-12-12 05:40 v50 five problems: (1) workers stale log 05:06 age34 shown running 6/6 beside agents 5 -> running/delta null, log_running kept; (2) jobs total 4424 vs by_pass_sum 4425 two scans -> counts/total follow by_pass scan, sums 4426=4426 snapshot 256; (3) quality stats_pending_review=0 beside pending 200 (STATS reviewed-only) -> null+note; (4) lessons latest last-in-file (L-167 after L-170) -> max id L-173; (5) staging mismatch recurred 7ba566b vs head d2f594d -> flag dash-flag-20261212-0540-1 HQ alarm. Ship 0028eb4 mirror dd0945e.

## 2026-12-12 04:42 batch (hourly improve, collector v47, rows 5425/6024; GH remaining 4720 at start)
- [x] "partial" bucket held done-unreviewed (195) -> done_unreviewed separate, partial=real partial only (0); counts/by_pass/swarms/by_owner/quality/ravi renamed (row 5425, L-158)
- [x] running_now/lanes from lagging view listed 1 of 3 running rows (SKEL-FIX 6123/6127 invisible) -> job-file running_rows, view kept deepest
- [x] CONDENSE/UNITS/VERIFY/XCHK label-owed (rows 6045/6103/6104/6108/6109) -> labelled with stage/from/to; label-owed=[]
- [x] swarm buckets folded other statuses into pending (+11) and waiting-hadi into waiting (+27) -> exact other/waiting_hadi/waiting_context; swarm sums = counts
- [x] flow VERIFY/CONDENSE dead dirs 20.5h/20.1h n=0 -> retired; VERIFY=job reviews last hour, CONDENSE=HQ reports today, source_stale=false (row 6024, flag 0341-2 closable)
- [x] Dashboard lane missing from origins + teamwork row missing detail/age/source -> dashboard origin (LOG+HQ) added, teamwork fields completed
- [x] lessons dashboard_missing 64 (stamp L-056) + batch Applied-by tables unparsed -> batch table answered 15 applied/49 not relevant, parser reads batch rows, stamp L-158
- [x] Page v24 shipped: render done_unreviewed (not partial), swarm other/waiting_hadi, flow live labels, dashboard origin, running list; verify 412x915 top + 2 levels
- [x] Workers log stale was collect.py parser drift, fixed 0726f23, flag 0416-1 closed 04:45; staging mismatch flag 0429-1 check 05:00; live/pending/future/dup/noema checks 05:00

## 2026-12-12 03:41 batch (hourly improve, collector v42 a801e77, snapshot 232; page v23 building; GH remaining 4847 at start, mirror 422 non-FF)
- [x] Versus Ravi = all-owner totals (done 1432/reviewed 699/pending 211 incl. Noema) -> v42 by_owner scan, Ravi done 1368/reviewed 697/pending 149, done_all_owners+owner_note deepest; 1368+64=1432 reconciles (L-139)
- [x] owners ravi-ctxrev/ravi-reviews counted unassigned -> ravi* prefix; owners ravi 2567->2601 unassigned 1235->1202, sum=total 4326
- [x] UNIT/VISION families label-owed (rows 6016/5999/6002, Hadi 03:00/03:17) -> labelled; snapshot 232 label-owed=[]
- [x] flow VERIFY/CONDENSE n=0 from dirs dead 19.5h/19.1h unlabelled -> source_age_h/source_stale; alarm dash-flag-20261212-0341-2 Context
- [x] workers delta -2 mixed 54m-old running with fresh SLOTS 8 -> delta_reliable=false; alarm dash-flag-20261212-0341-1 Dispatcher (log dead since 02:45)
- [x] Page v23 shipped 03:50: flow dead 20h/19h amber, workers log-54m sub-line no Δ, Versus owner_note deepest; builder probe 390px snapshot 232 0 overflow (412x915 preset unavailable)
- [ ] Mirror owed: a801e77 mirror FAILED 422 non-fast-forward (branch moved by another writer); next ship mirrors HEAD, never force
- [ ] lessons dashboard_missing 51 ids (mostly single-line task logs L-073+) — batch triage owed; applied L-135/L-138 this run, taught L-139

## 2026-12-12 02:44 batch (hourly improve, collector v39 c18663e, snapshot 217; page edit building; GH remaining 4808 at start, mirror deferred reader cap)
- [x] Noema origin 'ineffective' + done_60m=1 from stale local plans/ (DIAGNOSIS-0226) -> v39 verdict unverified stale-local, effective=null, effective_local_only kept; snapshot 217 origin unverified, inspect 390px Origins 5/6 green (row one tap deep)
- [x] ghost SKEL-FIX-B084 status blocked read ghost_running=1 -> v39 ghost only running/claimed + ghost_dropped_status; snapshot 217 ghost=0 (L-118)
- [x] CTX-CLK/CTX-CODE/CTX-TOOLS/SWEEP 'label owed' -> labelled + generic CTX- fallback; snapshot 217 label-owed=[]
- [x] other_statuses summed 29 beside counts.other 28 (done-skip listed, counted skipped) -> excluded; snapshot 217 other={blocked:1, waiting-hadi:27}
- [x] duplicate lesson ids hidden by dedupe -> lessons.duplicate_ids=[L-074,L-076,L-085,L-112,L-116]; by_pass +3 scan-timing silent -> by_pass_sum/delta/note (217 delta 0)
- [ ] Page: Flags tile green with 4 escalated, '? unverified' chip, red Noema sub-line beside green Origins, amber Jobs unexplained -> artifact_edit building 02:44; verify 412x915 top + Origins/Jobs/Quality open
- [ ] Mirror owed: c18663e local (reader cap cli 15/15); next ship mirrors HEAD once

## 2026-12-12 01:42 batch (hourly improve, collector v38 1157584, snapshot 195; GH core.remaining 34 <800 local-only, mirror owed)
- [x] stale last-good live ages froze at verify time (staging 32m shown 01:37 for 00:47 head = 50m) → v38 recomputes last_push_min_ago from head_time/date + stale_age_min; verified staging 52m at 01:39
- [x] workers vs SLOTS invisible (CORE R10); spawns running 11-15 incl. side chats read as dispatcher workers → v38 workers panel from dispatcher/LOG.md slots line + SLOTS file: 8/8 delta 0, agents_running_all labelled separately
- [x] HQ/MANIFESTO/TEAMWORK/TOOL families 'label owed' → labelled; verified 0 label-owed snapshot 195
- [x] flags ack=false invisible as a number; delivered_at blank when HQ msg has no at stamp → v38 unacked=4, escalate_due, age_min per flag, delivered_at fallback + note
- [x] origin ages hid in detail text (teamwork 23m 'active', 30m cadence) → v38 age_min on every origin row
- [ ] Mirror owed: v38 local commit 1157584 (GH 34 remaining); next ship after quota reset mirrors HEAD once
- [ ] Page v21 building: flags tile (open/unacked/escalate), workers 8/8, origin ages, stale age; verify 412x915 top + 2 levels

## 2026-12-12 00:36 batch (hourly improve, collector v33 + page v20 building; GH core.remaining 4796 at start, reader cap cli 15/15 binding for mirror)
### Collector (data) — v33 f8f17bb (verified snapshot 00:42:10 EST id 177, ok=true, errors=[]; counts sum=total=4036, swarm sum delta 0, plan_ready 7=completeness=tree)
- [x] 2026-12-12 00:36 ✅ sz-jobs commits "today" Noema 252 + Ravi 748 = 1000 page cap at 00:37: ghbudget/collect caches drop since= from key, unwindowed list back to 22:49 yesterday served as today. v33 date-filters locally, truncation flag, since bucketed 10 min in path+key. Verified 7/8 truncated=false. Taught L-041
- [x] 2026-12-12 00:36 ghost FIX-ORPHAN-GUARD-ADOPT-2350 read ghost-running though file flipped done 00:36 (jobstats cache, attempt-throttled). v33 cross-checks ghost list vs live front matter, drops+naming done ghosts. Verified ghost 1 -> 0 (L-039)
- [x] 2026-12-12 00:36 ALLOC/DOCS/GAPCLOSE "label owed". v33 labels all three (plan/condense/observe); 0 label-owed verified
- [x] 2026-12-12 00:36 quality latest_line "total: 2192" from STATS_LATEST.md dead since 15:37 (543 min) shown as headline. v33 nulls headline >30 min + latest_line_age_min/stale
- [x] 2026-12-12 00:36 midnight wraps: flow VERIFY 09:02 reset was future-today after 00:00 (n=0 by construction); learning-log regex hardcoded 2026-12-11 (Dec-12 rows invisible). v33 wraps reset a day, generic date (L-031)
- [x] 2026-12-12 00:36 lessons applied 29/40 hid the owed 11; Noema sz-jobs count missed author-only non-ledger heads. v33 dashboard_missing ids named anchored; author login/name counted (L-035/L-037/L-040)
- [x] 2026-12-12 00:36 staging mismatch amber could be 30-min cache lag. v33 one forced fresh head read before declaring mismatch; recheck 00:42 still 800e545 vs stage log 06ed8e6 00:33 = REAL, proposed to HQ
- [ ] Mirror owed: reader cap cli 15/15 deferred mirror of f8f17bb + docs; next ship after cap resets mirrors local HEAD once
- [ ] Staging batches to 06ed8e6 (00:33) not on GitHub muse/sz-next head 800e545 (00:03), rechecked live 00:42 — stage-writer/HQ to push or explain (proposed in HQ dash report)
### Page (Space) — v20 shipped 00:53
- [x] 2026-12-12 00:53 page v20 builder probe 390px snapshot 177 (9 tiles, 0 overflow, lessons owed, szjobs 8/7, dead headline hidden, staging rechecked): lessons owed ids deep, szjobs truncated/note deep, dead latest_line hidden, staging rechecked/unverified, ghost-cleaned line; verify 412x915 top + 2 tapped levels

## 2026-12-11 23:36 batch (hourly improve, collector v32 + page v19 building; GH core.remaining 4768 at start, reader cap cli 15/15 binding)
### Collector (data) — v32 (verified snapshot 23:44:32 EST id 164, ok=true, errors=[], runtime ~18 s; jobs sum=total, tree plan_ready 13 = beats = completeness)
- [x] 2026-12-11 23:36 ✅ collector CRASHED, no snapshot: regenerated CTX_JOBLIST view (deferred/waiting/machine-checked statuses) + a Noema done-skip row hit noema bucket without 'skipped' → KeyError, main died before writing. v32 maps every view status (unknown→other), guard on jobs panel. Verified collect ok=true
- [x] 2026-12-11 23:36 quality headline read STATS.csv unchanged since 22:44: reviewed 316/effective 235/pending_review 0 vs job files 415/313/218 and Ravi panel in same snapshot. v32 headline from one live scan, STATS kept stats_* + stats_age_min/stats_stale; ravi.pending_review = done-unreviewed
- [x] 2026-12-11 23:36 tree stale since 23:02, video.plan_ready 5 vs beats/completeness 13: root fetch by branch name missed cache (live caches ref=<sha>), reader-cap 304 staled whole tree though beat context is local. v32 reuses cached root units, rebuilds beats fresh, root_cached_since deep; tree-sync 304 → recovered, synced null
- [x] 2026-12-11 23:36 staging head b84ecff 22:58 presented as current while stage LOG batches 23:28/23:33/23:38 claim muse/sz-next. v32 head_mismatch + mismatch_note surfaced (found for HQ: batches not on GitHub head)
- [x] 2026-12-11 23:36 ATOM/OBSERVE/PLANREADY/CTXREV 'label owed'; origins Main QUEUE.md stale since 12:46 (P148/P150 held reasons obsolete) + HQ open merged lessons (24 = 7 + lessons); noema branch 304 read 0 commits + raw error; activity source named dead logs. v32 labels all, queue_stale_since, hq_open/hq_open_lessons split, branch null=unavailable, source names spawns headline, lessons count + other_statuses in snapshot
- [x] 2026-12-11 23:36 ship.py mirror KeyError 'tree' (23:10, again 23:44) and stamp-before-attempt throttled its own retry. v32 guards every response, defers cleanly on 304, stamps only on success (a92d49f, verified exit 0 defer)
- [ ] Mirror owed: reader cap cli 15/15 deferred mirror; next ship after cap resets mirrors local HEAD once (1536e47+a92d49f+docs)
- [ ] Staging batches 70dc97e/032d079/7bcd23f not on GitHub sz-next head b84ecff — HQ/stage-writer to explain or push (proposed in HQ dash report)
### Page (Space) — v19 building
- [x] 2026-12-11 23:53 page v19 verified builder probe 390px snapshot id 164 (9 tiles, 0 overflow, quality 422/319/218 pending, tree 13, staging mismatch amber, lessons row): quality pending real, tree plan-ready 13 + root-cached deep line, staging mismatch amber deep, QUEUE stale + HQ split, noema unavailable not 0, lessons row one tap deep, other_statuses deep; verify 412x915 top + 2 tapped levels

## 2026-12-11 22:36 batch (hourly improve, collector v30 + page v18 building; GH core.remaining 540 <800 at start, reset 22:48:30 EST → local-only, 1 GH call)
### Collector (data) — v30 (verified snapshot 22:38:23 EST id 149, ok=true, errors=[], runtime 16.6 s local-only; total=counts sum=owners sum=swarm sum=3731, delta 0)
- [x] 2026-12-11 22:36 ✅ owners summed 3731 vs jobs.total 3709 in one snapshot (sz-dash-refresh fix job 22:32): headline counts from jobstats_cache (22:24, throttle-held) while owners/swarms scanned live files. v30: ONE live scan (jobfile_review_scan meta) is truth for total/counts/owners/reviewed/effective/wrong/statuses; jobstats cache only for rail/ghost. Verified exact reconciliation above
- [x] 2026-12-11 22:36 swarm sum 3733 vs owners 3731 (+2): CTX view-only row (2, no job files) counted as state. v30 drops view/STATS-only families from rows+sum, names them in swarms.dropped_view_only (deep level)
- [x] 2026-12-11 22:36 ALT (48), SETUP (2), SKEL-FIX (70), VERIFY-SKEL (1) showed 'new family — label owed'. v30 labels all four with from/to/stage; 0 label-owed rows verified
- [x] 2026-12-11 22:36 activity.stale=true pilled fresh spawns.json headline numbers amber (stale meant the LOG windows). v30: stale=false when headline fresh, log_stale + headline_source carried; log staleness is deepest-level only
- [x] 2026-12-11 22:36 Ravi reviewed/effective read lagging STATS view (219/141) vs job files (314/233); origins Context last-hour 110 vs swarm sum 129 (head-1200 re-read missed front matter). v30: Ravi from scan; origins reuses the same scan — verified origins 123 = swarm lh sum 123
- [x] 2026-12-11 22:36 counts.running 0 read as idle while 8 agents ran (no claimed files); collector had no local-only mode, tree+noema panels took 21.8+36.9 s of a 76 s collect on GitHub. v30: jobs.running_agents + running_note; SZ_DASH_LOCAL=1 = zero GH calls (cache-or-last-good), collect 16.6 s verified
- [ ] Mirror ships owed: v30 collector + docs commits are LOCAL only (GH <800); next run with remaining ≥800 runs ship.py --mirror once (one commit, not per-fix) — do not re-ship each
- [ ] Ghost EXEC-B038-PARITY close-out lag; mirror branch pollution + sz-noema-ctx compare 404 — Hadi/main decisions (unchanged)
### Page (Space) — v18 building
- [x] 2026-12-11 22:45 page v18 verified by builder probe 390px 0 overflow (owners ✓ 1828/702/1201=3731, 8 agents running, no stale pill, Δ hidden, CTX view-only deepest, labelled families); requested: owners green-check when sum=total, agents-running row deep, no stale pill on fresh activity, delta footnote hidden at 0, dropped view-only line deepest, ALT/SETUP/SKEL-FIX/VERIFY-SKEL labelled rows; verify 412x915 top + 2 tapped levels


## 2026-12-11 21:36 batch (hourly improve, collector v28 + page v17 building)
### Collector (data) — v28 (verified snapshot 21:41:53 EST id 136, ok=true, errors=[], runtime 25.1 s; counts sum = total 3591; swarm last-hour sum 290 = origins context 290)
- [x] 2026-12-11 21:36 TX family 124 pending showed 'unlabelled' (transcript atoms, Hadi 21:10); ALT-ADD/SELECT/MERGE/SEQUENCE/DROP (A/B forks, Hadi 21:29) would land unlabelled too. v28 labels TX + all ALT-*; generic fallback now 'new family — label owed', never 'unlabelled'. Independent count: 125 TX job files (114 pending) vs swarm 124 — one landed mid-collect
- [x] 2026-12-11 21:36 activity windows contradicted agents panel ~100x (h3 2 jobs vs 371 finished) and stale flag flickered off when learning touched TIMINGS.md 21:41. v28: stale also when agents 3h finished > max(20, 5x log h3); headline m5/h3/h24 from spawns.json (19/371, median/wasted null=unknown), log windows kept in log_windows. Closes activity source-switch carry-over
- [x] 2026-12-11 21:36 origins Main read 'silent' since 18:42 while main chat dispatched all evening (HQ.json/QUEUE only see HQ traffic); Learning 'active' at 47 min. v28: main status 'hq silent' + status_note; learning active <30 min, 'quiet' 30-70
- [x] 2026-12-11 21:36 Noema effective 6 read as her score (528 rows / 454 pending-review). v28: effective_of_reviewed_pct 8 (6 of 74 reviewed) + stats.note; branch_commits_today 0 now carries branch_commits_note (her work lands on muse/sz-jobs, 79 commits). Closes Noema-note carry-over
- [x] 2026-12-11 21:36 swarm rows summed 3593 vs jobs 3591 with no visible delta; QUEUE phantom row total 0; speed_source still said 'STATS.csv frozen' though STATS changed 21:38. v28: sum_total + jobs_total_delta (+5 scan timing) exposed, zero-total rows dropped (66->65), speed_source says 'changed'
- [x] 2026-12-11 21:36 collector timed out >100 s this run (21:22/21:25 also 90-120 s): noema pull_hq.sh cap was 90 s alone. v28 caps pull at 20 s; collect 25-30 s verified x3
- [ ] Ghost EXEC-B038-PARITY: job done on sz-next 21:37 (b03b1e1) but job file still running/ghost at 21:41 — dispatcher close-out lag; exact fix = jobcommit close on EXECUTE done, or collector cross-check staging head msg for job id
- [ ] SPACE_VERSIONS.md head was v10 — v11-v16 never recorded (git log had them). Backfilled 21:44; page ship step must add the line same run
- [ ] Mirror branch pollution + sz-noema-ctx compare 404 — Hadi/main decisions (unchanged)
### Page (Space) — v17 building
- [x] 2026-12-11 21:57 page v17 verified by builder probe 390px 0 overflow (top 9 tiles, Live green 4m staging, TX labelled, Noema 6/74 8%); requested: activity nulls as dash, hq-silent/quiet calm colours, Noema 6-of-74 (8%), TX row + swarm delta footnote deep, Live tile edge from staging freshness (3 min) not live push age (638 min)


## 2026-12-11 20:36 batch (hourly improve, collector v25 + page v16 building)
### Collector (data) — v25 (verified in snapshot 20:40:38 EST id 123, 362,186 bytes, ok=true, errors=[], runtime 21.7 s)
- [x] 2026-12-11 20:36 jobs counts summed to 3069 of 3443 total — waiting-context (374, atomic rail Hadi 20:18) dropped by jobfiles()/main counts. v25 carries waiting_context; counts now sum exactly to total (368+29+1+1329+200+10+1132+374=3443)
- [x] 2026-12-11 20:36 21 new families 'unlabelled', stage observe: SKEL 86, LAYER-* 85x5, RECIPE-* 110, PLAN-ATOM-* 59, GAP 38, LAYERED/ADMIN/DISPATCH/LEARN/CTX (layered build Hadi 20:00/20:07). v25 labels all with real from/to/stage (SKEL/LAYER execute, PLAN-ATOM plan, GAP observe, LEARN condense — closes the LEARN carry-over) + generic LAYER-/RECIPE-/PLAN-ATOM-/EXEC-ATOM/VERIFY-ATOM fallback so the next variant never shows unlabelled
- [x] 2026-12-11 20:36 swarm pending inflated: view has no deferred/waiting buckets, so SKEL read 86 pending, LAYER-ASSETS 85 pending (really 84 waiting + 1 pending). v25 swarm counts from job-file front matter incl. deferred/waiting; REVIEW-N split out of REVIEW (330 = 160 + 171 Noema sample)
- [x] 2026-12-11 20:36 Live film read dead (head cc698c6, last push 578 min ago) while all video work moved to staging muse/sz-next (three-branch model, Hadi 20:24) — not on the board at all. v25 live.staging: sz-next 20f0e19, 19:37, 64 min ago; one cached GET, staging failure cannot stale the live panel
- [x] 2026-12-11 20:36 Quality reviewed 194 of 196 rows, pending 0 — 2 rows say effective=true and were dropped. v25 verdicts include true/false: reviewed 196, effective 127 (job files say 125 — drift lag_effective -2 now visible, source of truth for 'true' rows is the STATS writer)
- [x] 2026-12-11 20:36 origins Learning last_activity 20:38 on a 20:37 snapshot (future); Reviews minutes could go negative. v25 clamps both to now
- [x] 2026-12-11 20:36 owner split invisible: jobs.owners from front matter — ravi 1619 / noema 640 / unassigned 1201 (50/50 split is not in the files; 1201 empty owner lines). Collector runtime spikes (94.5 s at 20:37) had no per-panel breakdown: panel_times_s added (tree 5.8 s, live 4.4 s, noema 3.1 s, swarms 2.4 s at 20:40; spikes are jobstats/GH cache misses)
- [ ] Swarm totals sum 3462 vs jobs total 3443 (+19): job-file scan counts files created after the jobstats cache + view-only families. Exact fix: one scan timestamp shared by jobstats cache and swarm scan, or derive headline counts from the same scan
- [ ] Activity source switch (carried): windows still log-based + stale-flagged (h3 3 vs agents 258); exact fix = spawns.sql per-job durations
- [ ] Noema STATS-NOEMA 528 rows / 462 pending-review / effective 6 vs verified_ok 114 — rows are the sampled job list, verdicts only 66; page note owed so 6 does not read as Noema's score
- [ ] Mirror branch pollution (959 commits) + sz-noema-ctx orphan compare 404 — Hadi/main decisions (unchanged)
### Page (Space) — v16 building
- [x] 2026-12-11 20:49 page v16 verified by builder probe on snapshot id 123 (390 px, 0 overflow): Waiting 374 + Deferred 1132 sum to 3443, staging row sz-next 20f0e19 1h 4m, LAYER waiting counts, owners 1619/640/1201 amber. Not yet on Hadi's phone

## 2026-12-11 19:36 batch (hourly improve, collector v24 + page v15)
### Collector (data) — v24 (verified in snapshot 19:51:55 EST, 346,004 bytes, ok=true, errors=[])
- [x] 2026-12-11 19:36 Noema panel went github_stale on a 404 that will never clear: muse/sz-noema-ctx shares no history with the video branch ("No common ancestor"), so its compare 404s forever; noema() marked the whole GitHub block on ANY error, staling live/tree for 30 min too. v24: per-branch compare errors (ctx row carries its own error, other branches fresh), block marked only on 403/429, stale_since from _verified_at.noema (19:33:02, no longer creeps). Verified: panel fresh, branches b046-050/b051-055/earlier-b031-035 ahead_today 1, no gh_403_until file
- [x] 2026-12-11 19:36 swarm speed dead: every finished_last_hour 0, hours_left null, lanes bars [] — STATS.csv froze 18:05 while ~115 jobs/hr finished. v24 reads speed/medians/reviewed/effective from job files (review blocks + updated): last_hour 115 = origins ctx_h exactly; reviewed 162 = jobstats.py 162 same-moment (effective 124); lanes 27 bars from review start/end. Two parse traps fixed on the way: \s* crossed newlines so empty `effective:` (list form, rows 0051/2203) matched the next line's word (+9 phantom reviewed); review times are HH:MM now, HH:MM:SS before. Reconcile rule recorded: sum(last_hour) == ctx_h
- [x] 2026-12-11 19:36 new families unlabelled: ARC (3 done), PLAN / EXECUTE / QUEUE (view swept 19:41), CITE (CTX-CITE-* citation fixes) — all labelled in SWARMS; 'CTX' grab-bag family maps via the id segment. Only LEARN remains unlabelled (1 job, LEARN-1950, empty objective)
- [x] 2026-12-11 19:36 activity windows dead: TIMINGS.md last write 18:55, AGENT_LOG.md 14:56; h3 = 3 jobs vs agents 3h = 253 finished — same page contradicted itself 85×. v24: activity gets stale/stale_since/stale_reason when logs are >15 min old (flagged 18:55, cleared 19:50 when the learning loop wrote TIMINGS.md). The stale flag flickers with learning-loop writes — the logs never record dispatcher jobs, so the source switch is still owed (see carry-over)
- [x] 2026-12-11 19:36 Main origin last_activity borrowed from Reviews: latest HQ message of ANY sender (19:27 Reviews) stamped Main, while Main last wrote 18:42 (hq-20261211-1842-hub). v24: main_last from Main's own messages only ('HQ (main chat)', 'HQ (main)') → 18:42
- [x] 2026-12-11 19:36 snapshot 574 KB, .gh_get_cache.json 15 MB tracked in git (mirrored on every ship). v24: tree.groups dropped (page v13 removed the toggle; 574 → 346 KB); cache untracked (git rm --cached + .gitignore, file stays on disk for the 10-min cache, 19 MB / 57 entries at 19:51)
- [ ] LEARN family unlabelled (1 job LEARN-1950, empty objective, done 19:50) — needs a label from the Learning lane; exact fix: Learning registers its family (from/to/stage) when it creates the family, per the 15:46 backlog rule
- [ ] Activity source switch (exact fix): windows from spawns.json per-job durations — spawns.sql already has created_at/completed_at; add per-job duration rows or a median to the windows query; hourly chart stays log-based + stale-flagged. TIMINGS.md only logs learning-loop/TLDR rows, never dispatcher jobs, so the stale flag alone can't make h3 right
- [ ] Quality/view drift: view swept 19:41 (lag 12 rows / 38 done at 20:03) then stalled again — STATS 146 reviewed vs files 175 (lag 29), stats_changed 19:41. SWEEP runs intermittently; Context-loop issue, surfaced on the page, not dashboard-fixable
- [ ] Noema sz-noema-ctx branch has no common ancestor with the video branch (orphan root commit 4be13cd, authored Hadi Nayebi 19:27, "all 740 Noema job docs+patches shared") — compare 404s forever; dashboard contains it per-branch. Whether the branch should be rebased or dropped is a Noema/main decision
- [ ] Mirror branch pollution (959 commits) — needs Hadi/main decision (unchanged)
- [ ] .gh_get_cache.json 19 MB on disk, 57 entries — prune keeps 1h; watch size (the recursive sz-jobs tree entry is multi-MB)
- [ ] Hadi 19:58: stop calling context work "garbage" — TLDRs report context progress toward building; only real faults get named as problems. Hadi 20:00: build every beat at once in layers (SKEL-<BEAT> skeletons on muse/sz-skeleton) — dashboard coverage: skeleton progress per beat is not on the board yet; future: flow/stretch shows the SKEL layer
### Page (Space) — v15 (verified by builder: probe 390 px + three audits, 0 px overflow, no clipping)
- [x] Pipeline tile amber "stale HH:MM" pill from activity.stale/stale_since (hidden on live data — activity fresh; positive case verified sandbox-only)
- [x] Pipeline "Last hour" row reads origins context last_hour_jobs (115), never activity.h3.jobs
- [x] Pipeline detail amber "logs miss dispatcher jobs — see agents panel" line (3 vs 258 agents finished in 3h)
- [x] Swarm speeds render real (REVIEW ~61/h), lanes bars render (27), Noema ctx error per-branch in amber, tree 22 ARC steps, no tree.groups read, top level still 9 tiles. Caveat: final audit's content review skipped (critique budget exhausted); two earlier audits confirmed the items

## 2026-12-11 18:36 batch (hourly improve, collector v22 + page v14)
### Collector (data) — v22 (verified in snapshot 18:43:47 EST, 573640 bytes, ok=true, errors=[])
- [x] 2026-12-11 18:36 GitHub 403 (token quota 5,000/hr exhausted 18:33 — 8 agents committing directly, retried on "branch kept moving"; dispatcher stopped 18:35, Hadi 18:36: never hit the limit) blanked live/noema/tree — v22 falls back to the last good panel values (18:29:34), flagged stale/stale_since/stale_reason; fallback panels verified byte-identical to last good + flags. v22.1: a GitHub panel that succeeds fresh clears the block at once (18:50 Noema calls worked while live/tree still served stale until 19:13); verified 18:57: live/tree fresh, block file gone, snapshot id 99
- [x] 2026-12-11 18:36 Noema panel lost fresh Drive HQ data whenever GitHub failed — v22 partial panel: Drive fields stay fresh (last_from n-098 18:19, last_hour 24 re-pulled), only GitHub fields (mirror, branches, commits) go stale-flagged from last good
- [x] 2026-12-11 18:36 collector re-hit GitHub every 5 min while blocked — v22 writes gh_403_until (now + 30 min) on a 403 and serves last-good panels with zero GitHub calls while it holds
- [x] 2026-12-11 18:36 last_good.json + gh_403_until untracked, would pollute the mirror — added to .gitignore (runtime cache, like snapshot/spawns)
- [ ] Quality drift widening: STATS 92 reviewed / 74 effective vs job files 104 / 85 (lag 12 / 11), STATS.csv not swept since 18:05 — SWEEP dead, Context-loop issue; drift is surfaced on the page, not dashboard-fixable
- [ ] Snapshot still 573 KB — tree.groups 142 KB (43%) still shipped though page v13 removed the Groups toggle; cut only after verified live on Hadi's phone
- [ ] Mirror branch pollution (959 commits) — needs Hadi/main decision (unchanged)
### Page (Space) — v14 (verified live by builder probe at 390 px, build b1f2ebeb)
- [x] Ravi·Noema tile name wraps to two lines at 390 px — one-line fit (nowrap + width-scaled tile-name font, never wrap/truncate)
- [x] Video tree step 21 breaks mid-word ("BIRTH OF TRANSFORM/ERS") — break only between words ("BIRTH OF TRANSFORMERS" whole)
- [x] Quality detail chart labels crowded at the bottom ("047 033 046 …", "?" markers, "… source" partly cut) — staggered onto two rows, shortened beat labels, reserved label height; source row fully visible
- [x] Stale badge: tiles whose panel carries stale:true (Live film, Video tree, Noema) show an amber "stale HH:MM" tag so Hadi sees the numbers are last-good, not live — verified on all three pills in probe (sandbox-only snapshot with github_stale:true; live snapshot id 99 is fresh so pills hide until the next block)
- [ ] Parallel work this hour (not this run): pipe audit 7b9f038 origins last_activity clamped to now (future timestamp 18:40 on 18:39 snapshot); GHBUDGET-1849 8fa9270 caches every GitHub GET 10 min (.gh_get_cache.json, 6.3 MB, tracked) + no calls while pusher paused — complementary to v22, no conflicts; cache file size in the mirror is worth watching


## 2026-12-11 17:56 batch (hourly improve, collector v20 + page v13)
### Collector (data) — v20 (verified in snapshot 17:56:04 EST, 573214 bytes)
- [x] 2026-12-11 17:56 running_now still listed 3 finished jobs as RUNNING (CTX-C-B039-PASTE, REVIEW-CODE-B005-RW, RES-SCOUT-1712 — files say done since 17:17–17:41, view stale since 17:25) — v19 fixed the ghost COUNT but not the list. swarms() now drops rows whose file says done/done-unreviewed/skipped/duplicate (shared jobfile_status() helper; lanes() uses it too). running_now [] in v20 snapshot
- [x] 2026-12-11 17:56 Ravi jobs-done differed on one page: Jobs tile 162 (job files) vs Versus Ravi row 144 (lagging view) — ravi.done now from jobfiles; joblist_done kept as the view count so the lag stays visible
- [x] 2026-12-11 17:56 Ravi three "—" rows in Versus (hard-coded literals, confirmed by inspection 03f23caf) — real counters with documented sources: pending_review 0 (STATS.csv), branch_commits_today 32 (local git log on muse/sz-dashboard), reports_today 62 (HQ.json messages from Ravi today); each carries a *_note; page omits the row if null, never shows "—"
- [x] 2026-12-11 17:56 view drift had no named object (lag 36 rows / 18 done, view 31 min old, SWEEP dead since ~17:32) — jobs.drift {files_total, view_total, lag_rows, lag_done, view_changed, view_age_min}; quality drift too (STATS 87 reviewed / 69 effective vs job files 94 / 74, lag 7 / 5) as quality.drift
- [x] 2026-12-11 17:56 Noema min_ago could go -1 (message stamped after snapshot) — ago() clamped at 0 (17:23 audit cosmetic)
- [x] 2026-12-11 17:56 latent crash in v19 ghost block: `rn` undefined when jobstats fails (NameError kills the whole collect) — rn defined before use
- [x] 2026-12-11 18:03 Page v13 (verified live by independent inspection 98b41aee, v20 build 167e8448): 9 tiles (Pipeline groups Flow/Swarms/Last hour/Agents), Live tile shows time-since-push + amber, Ravi·Noema wraps (no truncation), Versus real Ravi counters, tree renders all 22 steps, Groups toggle removed, step names wrap, drift amber flags in Jobs/Quality. Builder probe passed; independent inspection confirmed except the two carry-overs below.
- [ ] Ravi·Noema tile name wraps to two lines at 390 px ("RAVI ·" / "NOEMA") — v13 asked wrap-or-shrink and the builder chose wrap; one-line fit needs a smaller/tighter name. At 412 px it may fit (22 px wider) — unverified, no 412×915 capture exists yet.
- [ ] Video tree step 21 breaks mid-word ("BIRTH OF TRANSFORM" / "ERS") — break only between words.
- [ ] Quality detail chart labels crowded at the bottom ("047 033 046 …", "?" markers, "… source" partly cut).
- [ ] Mirror branch history polluted (found verifying branch_commits_today): muse/sz-dashboard on GitHub has 959 commits since midnight (inherits main-repo job history — P001/P062/P063 doc commits; head a33f20bd is not in the local repo) vs local 32 commits. The GitHub API count is unusable for Ravi's work (local log used instead). Branch needs re-creation from local history — needs Hadi/main decision; never rewrite silently
- [ ] Snapshot size 573 KB — tree.groups (G1–G6, banned by Hadi 17:15) still shipped; cut after page v13 removes the Groups toggle and is verified live on Hadi's phone
- [ ] Page v13 (this run): 12→9 tiles (Flow/Swarms/Last hour/Agents under one Pipeline tile), Live tile shows time-since-push + amber when >60 min, Ravi·Noema name wraps, Versus uses the new Ravi counters, tree renders ALL steps from the snapshot (22 after ARC v2 — never hard-code 17), Groups toggle removed, step names wrap, SHARED chip not clipped
- [ ] Inspection 03f23caf caveat: all phone captures at 390×844, not 412×915 — the exact 412 px rendering (incl. whether Ravi·Noema still truncates) is still unobserved; Google Fonts blocked in the audit sandbox, so varied type is unverified as rendered

## 2026-12-11 16:36 batch (hourly improve, collector v13 + page v10)
### Collector (data) — v13 (4 fixes, all verified in pushed snapshot id 63, 16:43:35 EST)
- [x] 2026-12-11 16:36 skip-nobeat rows (B069/B070 CODE, "no B069/B070 in final_script") counted as pending — classifier in joblist() + swarms() now treats any 'skip-*' as skipped; skipped 125 -> 127, matches jobstats.py; pending no longer inflated
- [x] 2026-12-11 16:36 5 new 'unlabelled' swarm rows (TXT/CAM/MAT/TRN/AQ, pilot kinds from Hadi 16:05 context-space work, rows 2244+) — registered in SWARMS with real from/to labels; zero 'unlabelled' rows remain. INFRA (GIT-WORKFLOW job, job files only, no view row yet) labelled too so it never shows unlabelled when it lands
- [x] 2026-12-11 16:36 Reviews origin read "silent since 08:53" (465 min) while the new sz-reviews-git-memory loop was running — source switched to hidden_files/git-review/LOG.md (runs 16:20, 16:33 + 1 earlier); Reviews now active, 3 runs last hour. Old obs files kept as fallback only
- [x] 2026-12-11 16:36 Main origin last_activity was QUEUE.md mtime 12:46 — read as quiet for 4 h while 15–17 HQ acks landed in the last hour. Now the latest of QUEUE mtime and latest HQ message time (16:47 at verification)
- [ ] Tree groups still the pre-ARC 6 groups (G1–G6, 00:33 locked arc) — Hadi dictated the whole-section skeleton 16:35 (ARC-1…17, plans/context/HADI_ARC_20261211-1635.md, "drives the whole work system"); scorer groups live in completeness.py UNITS, a Context decision — dashboard cannot remap unilaterally. Carry over until Context maps ARC steps to groups. Note: Hadi 16:47 resolved the "what is 13" gap (thirteen-arrow rule, ARC v1.1, 4537316) — the mapping question remains
- [ ] Snapshot size 367 KB and growing (tree beat_list carries full narration text + long GitHub links per beat, ~209 KB). Pushes every 5 min; consider a slim snapshot for the 5-min push (drop 'text'? page use unknown — check before cutting)
- [ ] Claimed bucket: 2 claimed rows counted as pending (jobstats.py has claimed as its own status; jobfiles panel shows it separately). Decide: own Jobs tile, or keep in pending — page tiles must still sum to total either way
- [ ] Ghost semantics: collector ghost (no live agent mentions the job id) vs jobstats ghost (front-matter age) disagree — 16:37 snapshot ghost_running 5, jobstats ghost list 3. RES-SCOUT-1613 was a false positive: productive work (created RES rows) under other ids while its own file stayed silent. A ghost check that also looks at recent commits/rows by family would fix it; too deep for this hour
- [ ] Job-files drift still growing: files 2253/135 vs view 2246/125 (lag 7 rows, done lag 10); reviewed 79 in job files vs 77 STATS rows. View regenerates via SWEEP; footnote shows it, but the lag keeps growing while the ctx loop times out
### Page (Space) — v10 (live 16:47, builder audit passed)
- [x] 2026-12-11 16:47 Versus "no data" for Noema jobs-done/running (noema.joblist_rows null by design) — v10: those two rows dropped for Noema, noema.stats shown instead (16 rows / 7 reviewed / 4 effective / 9 pending-review); tile headline Noema number reads stats.rows. Ravi side unchanged. Builder audit + own inspection b9f46af4 (16:51, current v13 snapshot id 63): Noema column correct, header v13 · 16:43 EST, 0 px overflow, no UTC anywhere. Caveats: probe at 390 px (no true 412×915 capture yet); no earlier Ravi·Noema detail screenshot, so "Ravi unchanged" verified only by consistency with tiles + snapshot, not before/after
### Page (Space) — found by inspection b9f46af4 (16:51, v13 build) — next run's visible work
- [ ] Top level shows 12 tiles, not "a few" — violates the progressive-disclosure rule (v5 shipped 11). Group Flow / Swarms / Last 60 min / Agents under one tile; keep Ravi·Noema, Jobs, Quality, Live film, Video tree. Do not shrink tiles or reintroduce horizontal scrolling
- [ ] "Last 60 min" is 3 words — shorten to two ("Last hour"). Ravi·Noema tile shows only an hourglass, no number — give it a number (Noema waiting state still visible by edge colour). Jobs/Beats/Video tree tiles carry extra progress bars beyond one number + words
- [ ] Ravi's side shows three "—" rows (pending review, branch commits today, reports today) where Noema shows real numbers — collector emits no Ravi equivalents (null renders as dash). Fill with real values (pending-review 0 is verifiable from STATS.csv; branch-commits/reports need a defined Ravi source) or remove the rows
- [ ] Detail views truncate labels (older audits 15:49–16:20, no v13 second-level capture yet): group labels ellipsised ("G1 OPENING + ONE N…"), W2/H2 pass labels wrap to two lines, chips carry "n/a" suffixes ("Live sync 4 85 n/a"). Fix + re-capture at 412 px with a v13 second-level tap
### Job (mirror) — fixed this run (found by Reviews 16:47, not by this run's checks)
- [x] 2026-12-11 16:47 Mirror re-authored every branch commit as Hadi Nayebi — ship.py's GitHub API commit call let author/committer default to the token identity; verified on the branch (all 8 commits incl. this run's 6 fixes). Fixed: ship.py now sets author + committer explicitly to Ravi (Muse) <ravi@muse.local>; first correctly-authored mirror commit 8c9914a, confirmed on the branch. The 6+ already-mirrored Hadi-authored commits stay (never rewrite history). Rule recorded in D/AGENTS.md by Reviews; signal next run: no branch commit authored Hadi Nayebi except Hadi's own
- [ ] Job-type view: single vs composite, beat create/update/improve/review, asset, JSON (needs a job-type source; JOB-TYPES.md/COMPOSITE.md rows not yet in any job list)

## 2026-12-11 15:46 batch (hourly improve)
### Collector (data) — v10 (committed 1ec1a47) + v10 second batch (this run, 16:0x)
- [x] 2026-12-11 15:46 duplicate-done rows (9) counted as pending — new 'duplicate' bucket in joblist + swarms; matches jobstats.py taxonomy (duplicate 9)
- [x] 2026-12-11 15:46 Noema pending-review rows counted reviewed-not-effective — reviewed = verdict yes/no only; pending_review bucket (STATS-NOEMA 16 rows: 7 reviewed / 4 effective / 9 pending; STATS.csv has 0 pending, unchanged)
- [x] 2026-12-11 15:46 STD / STD-T swarms showed to:'unlabelled' (40 + 17 rows, all pending) — real labels from playbooks/STD.md (STD → beat file STANDARDS; STD-T → STANDARDS TARGETS)
- [x] 2026-12-11 15:46 spawns.sql LEFT JOIN running=1 on an empty 5m window — guard `s.spawn_id IS NOT NULL` (empty-window test: old 1, fixed 0)
- [x] 2026-12-11 15:52 STD time-format change broke origins — STD reviewers write start/end as 'YYYY-MM-DD HH:MM', context loop as 'HH:MM:SS'; origins showed last_activity '2026-' and any dated end counted as last-hour. New hhmmss() normalizer used in stats / swarms / lanes / origins; fam() maps STATS pass 'STD-B001' → 'STD' (was a bogus zero-total 'unlabelled' swarm row)
- [x] 2026-12-11 15:52 STD reviews landed in STATS.csv after all (STD-B001/B002 rows 15:45–15:46) — quality 74 reviewed / 56 effective now matches jobstats.py; the feared job-file-only gap closed by itself
- [x] 2026-12-11 15:57 job files vs view drift now VISIBLE — new jobs.jobfiles from jobstats.py --json (16:04: files total 2213 / done 120 vs view 2208 / 115; lag 5 rows and growing while the ctx loop times out)
- [x] 2026-12-11 16:02 RES (6 rows, resource scout 15:52) and TOOLS (1 row, git-workplace build, done 15:57) swarms labelled — no 'unlabelled' swarm rows remain
- [ ] New families appear faster than labels (STD, RES, TOOLS in one hour) — future: the loop that creates a family registers its from/to (in CTX.md or the job file) and the collector reads the registry instead of a hardcoded list
- [ ] Reviews origin source is stale — new loop sz-reviews-git-memory (Hadi 15:58) writes hidden_files/git-review/ (only gh_commits.py so far, no LOG.md yet); origins still reads plans/review/obs/ (last 08:53) so Reviews will read "silent" even while the new loop works. Switch source once its LOG.md exists
- [ ] Snapshot size watch: 45 KB (v10) → 363 KB (v11, tree panel 209 KB). Pushes every 5 min; if the tree keeps growing, push + render get slow — consider a slim snapshot for the 5-min push
### Page (Space) — v9 live (16:22, verified at 390 px; 412×915 preset unavailable)
- [x] 2026-12-11 16:22 Duplicate tile (new bucket) + Noema "9 pending" display + jobfiles drift footnote — shipped in v9; probe: six Jobs tiles sum to total, pending review 9 shown, footnote live (lag 6 at 16:20)
- [x] 2026-12-11 16:22 By-pass names + SECTION ZERO header no longer wrap; scorer rule under tree score — shipped in v9
- [ ] Versus shows "no data" for Noema jobs-done/running (noema.joblist_rows is null by design — no Noema rows in CTX_JOBLIST) — decide: drop those two rows for Noema, or source them from job files (jobstats owner counts)
- [ ] v5 kept the v4 items? (version label in header — confirmed shown: "v11 · 16:00 EST · 6m ago"; ghost dashed-grey style — code only, no live ghost to verify; dormant-swarm collapse, amber mismatch / amber unlabelled — confirmed present)
- [ ] Phone check at exactly 412×915 — probe presets are 390×844 / 1440×900 only; 390 is narrower/stricter, but no true 412 capture exists yet
- [ ] Job-type view: single vs composite, beat create/update/improve/review, asset, JSON (needs a job-type source; JOB-TYPES.md/COMPOSITE.md rows not yet in any job list)
- [ ] Context space (ctxgraph.py, Hadi 16:05) as a future source — B051–B109 cite only memory notes, 15 ChatGPT packages never cited; dashboard tree covers completeness, not citation sources
- [ ] Collector version numbering: collect.py VERSION is 11 while tree scorer work is called v12 — one numbering for the snapshot header, or the header shows both

## 2026-12-11 15:11 batch (Hadi: "5+ dashboard problems fixed every hour")
### Page (Space) — artifact edit running in parallel, 15:13
- [ ] Job-type view: single vs composite, beat create/update/improve/review, asset, JSON (needs a job-type source; JOB-TYPES.md/COMPOSITE.md rows not yet in any job list)
- [ ] Ghost style: dashed grey bar + "no agent" tag for ghost: true; grey GHOST tile from jobs.ghost_running
- [ ] Version label in header: collector_version + snapshot age ("v9 · 15:15 · 1m ago")
- [ ] Dormant swarm collapse: swarms with done/running/partial all 0 fold into one "N waiting" strip
- [ ] Amber strip for swarm.mismatch and for to == "unlabelled"
### Collector (data) — v9, 15:15
- [x] 2026-12-11 15:15 Runtime timed + logged: runtime_s in snapshot + collector_runs.log (21 s; most is Noema HQ pull + GitHub)
- [x] 2026-12-11 15:15 Noema zeros removed: jobs.noema_rows / noema.joblist_rows = null (CTX_JOBLIST has no Noema rows by design); quality.noema + noema.stats = STATS-NOEMA.csv (5 rows / 5 reviewed / 4 effective)
- [x] 2026-12-11 15:15 Ghost running rows: spawns.sql now also emits running agents' task text (run|id|created|prompt rows); each running_now / lane bar gets ghost true/false/null (null = no fresh agent list or row < 2 min old); jobs.ghost_running count
- [x] 2026-12-11 15:15 effective > done: kept both honest numbers, added swarm.mismatch {joblist_finished, stats_reviewed, stats_effective} when STATS reviewed rows > job-list done+partial (CLK 5 vs 4, HAND 1 vs 0). Matching STATS rows to job-list rows by id is unreliable (retries, renames, CLK-R/R-clock), so flag, don't merge.
- [x] 2026-12-11 15:15 CODE / DOC real labels from playbooks/CTX.md v15; unknown families now "unlabelled", never "?"

## Older open items
- [ ] Per-family unblocked vs blocked (HQ 13:38) — needs dependency data from the Context loop; do not invent
- [ ] Two failed exec results in the skipped-fix builder audit (12:4x) — never explicitly closed
- [ ] Phone check at exactly 412×915 (last two checks were 390 px)
- [ ] Future stretch groups are numeric 5-beat ranges; switch to real talking-point collections when they exist
- [ ] Refresh-job tail timeouts (14:12, 14:27): body proposal to drop extra GitHub spot-check pending Hadi's yes
- v11 (building, started 2026-12-11 17:06) — Video tree first level = 17 ARC steps from tree.arc (Hadi 17:02); groups behind a toggle; shared bands dashed + bracketed; open questions at deepest level.
- [ ] page v12 (next hourly 17:37): per ARC row two bars (context %, decisions %) from tree.arc steps dec_score; beat detail 10 decision chips from tree beats .dec; growth sparkline per ARC from snapshot history; no G1–G6 anywhere (Hadi 17:15). Data ready in collector v16.

## v23 (pipe audit 18:57, 2026-12-11) — per-panel verified_at for stale panels
- Bug: `stale_panel()` sets `stale_since = last_good.generated_at`, and the last-good save sets `lg['generated_at'] = snap['generated_at']` whenever ANY of live/noema/tree is fresh. So a stale panel's "stale since" creeps forward every collect (18:29 → 18:50 observed) even though its values were last verified 18:29.
- Fix: store `verified_at` per panel in last_good.json; update a panel's entry (value + verified_at) only when that panel is freshly fetched; `stale_since` = that panel's own `verified_at`. Never touch a stale panel's entry on fallback.
- Apply when the collector lane is quiet (commits 5544ea7/8fa9270/0972227 landed 18:50–18:57 from another lane); then collect, verify stale_since holds across two collects, push, ship.
