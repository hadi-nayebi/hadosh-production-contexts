#!/usr/bin/env python3
"""Section Zero dashboard collector.
Every number is read from files / GitHub at run time. Nothing typed by hand.
Unreadable source -> that panel gets {"error": "..."} and the Space shows "no data".
Writes snapshot.json next to this script (and prints a one-line summary).
Same sources as ~/workspace/section-zero/polish/tldr/dash/ctx_dash.py.
"""
import csv, re, os, glob, json, subprocess, datetime, sys, statistics, traceback, io

VERSION = 171  # v171 (23:44): FOCUS age/stale face (last_set 14:30 read current at 23:34 beside Hadi 23:35 multi-day-plan ruling; age+stale>240m labelled, main rewrite owed) + origins main status active when main HQ msg <=60m (23:33 msg read 'hq silent' because status keyed on ack-kind only); F0 area parsed (## F0 heading missed by ### regex, areas read F1-F5 beside F0 multi-day-plan-first 23:40); test_v171 planted. v170 (22:40): ESC depth-2 alarm-of-alarm rows apart from esc face (L-876/L-877: 8 ESC-CLAIMED-PASTDL-ESC-ALARM-* pending counted in 17 unclaimed/14 overdue) + chip bare-future-time gate (U03 chip 23:15 undated = 12-13, read future today); test_v170 planted. v169 (21:44): Noema last-activity/waiting read git inbox_noema/inbox_ravi (n-1617 21:25) not dead Drive HQ (16:23, 312m, legacy since 16:26); origins label git inbox, test_v169 planted. v168 (20:44): workers face ghost split ESC-ack vs other (ghost23 = 22 ESC-ALARM ack rows claimed-no-agent + 1 UPDF slotcam read as 23 dead film workers); jobs.ghost_esc_count/ghost_other_count, test_v168 planted. v167 (19:44): staged runtime refreshes on staging-head change at any read age (19:37 read 11m old at old head 5cd0c38 beside staging 4f66fcb, age>15 gate kept stale SHORTER verdict); workers face shortened (ghost+STATUS first, detail deep); lessons stamp L-861. v166 (18:44): ghost count/detail reconciled — jobs.ghost_jobs (jobstats union) held fresh claim FILM-U02-B009-CAMERA-P1 beside ghost_detail 4 + fresh_count 4 (count5 != list4, v164 class at the detail site); ghost_jobs now = detail jobs + stale-claimed, dropped fresh named in ghost_note, test_v166 planted. v165 (17:44): operating_note template split (NORMAL label + ELEVATED operating from fin>rev/slope>0 was described as held SURGE step-up); tree units_note/units_empty no longer 'empty placeholders' when counts unavailable; ghost_detail age_min+stale split; branch_sync clean=false beside conflicts; lessons stamp L-847. v164 (16:44): ghost_running count==ghost_jobs list (was 4 beside 5 names, max() stale-claimed), workers face names ghost count, tree film units all 0 beats = beat counts unavailable (root compartments) not 15 empty placeholders beside live195, ESC/DESC/UPDF-DESC swarm labels (was label-owed). v163 (15:44): ESC dl re-date in waiting_for wins over stale fm deadline (53649/53729 dl16:15 in waiting_for beside fm15:30/15:45 face overdue, L-828 verify-only); oldest done-unreviewed is still backlog not 'settled since' (52045); parked row with current waiting_for prose is not prev-gate retarget debt (20555 main curated promotion counted AUDIO-BASE-100 debt); branch_sync conflicts named in verdict (ok=true conflicts1 read clean); drift face running excludes claimed (1 beside counts running6). v162 (14:44): staged-shorter red_why names skeleton-vs-compartment timing + B043/B046/B047 truncation from row52433 report (was bare 'promotion would shrink'); gates_retarget_note dropped stale AUDIO-BASE-100 example (gate done 13:18, top blocker HADI-PDF-STAMP); strategy face backlog->pending arrow was cross-universe (backlog11 vs pending-review10) now labelled apart + backlog_delta_vs_current null; unit-05 chip 'next unit 7' -> U6 story order. v161 (14:34): branch_sync future/age vs panel READ time not collect-start NOW (snapshot840 gen13:43 branch_sync at13:45 future=true age0 ok=true; 193.8s collect read a gitq stamp written during the collect, v74 >2m rule defeated) + test_v161 planted both cases. v160 (13:44): gate attribution current waiting_for beats waiting_for_prev (9 LAYER-BG parked 'held by HADI-PDF-STAMP' counted AUDIO-BASE-100 DONE retarget debt; pending 20555/20595 prev-only counted held though released T0) + adoption ack carryover (NORMAL ack13:20 ignored after STRATEGY13:31, face ELEVATED op) + ESC claimed row50755 still 'unclaimed' + oldest6816 done still oldest + dir d1h direction in face labels. v159 (12:52): REF-AUDIT header displaced REF counts to line2 (row50094 12:45 all 14 units) -> unit_pipeline parses line2 counts, SUPERSEDED/recount row in stage_label, pct null; was job-row pct beside superseded counts. v158 (12:44): adoption ack kind='ack' + 'ADOPT shift ELEVATED->NORMAL' parsed ELEVATED/none beside main NORMAL 12:32; strategy history duplicate 11:58 point; flags delivered 11:40 before FLAGS opened 11:44 age understated. v157 (11:44): staging_ahead label said no landed batch beside last_stage_batch11:32 (first-landed-beat vs batch) + stale staged read red_why promotion-shrink verdict + ESC face 0 overdue beside STRATEGY esc_overdue1 total + jobs view drift face (CTX_JOBLIST 02:46 view pending336/running10 beside files41/1) + origins noema 36 HQ msgs labelled jobs. v156 (10:44): ESC dl re-read from row fm (48252 re-dated 11:10 at 10:31 beside STRATEGY10:28 dl10:40 face) + plan-ready delta split noncanonical19 vs same-universe drop1 (history108/canonical88 read delta+20) + desc_v ahead chip (U07 desc_v5 09:30 beside PDF v4 chip, v5 work invisible) + workers face STATUS mismatch/agents (4/4 beside STATUS busy3, agents1) + noema_effect face_label unverified pull-down fail + UPDF no-score stage_label (U07/U09/U10/U14). v155 (09:44): adoption REJECT-first clause discarded ADOPT keep-ELEVATED 09:32 (face SURGE op) + duplicate fm keys L-771 (updated=freshest, dup rows counted; row3118 stale duplicate manufactured oldest14h/SURGE) + ESC overdue recomputed at collect (dl09:40 label froze 0 overdue from STRATEGY09:28) + oldest row named + projected13 label (backlog7+flow6, not slope-18.9). v154 (08:44): FOCUS requests parse trailing-status (R-CHART-CORRECT 100% counted open11; R-DYNAMIC-STRATEGY ### OPEN under DONE heading missed) + operating_mode reads HQ strategy-adoption (SURGE adopted 08:32 beside face ELEVATED op) + live head served from cache on reader-cap 304 labelled head_read_stale (c9f1fa3 08:12 shown current at 08:38, ref already 1922d0a). v153 (07:44): live_film_time re-derived from FRAG_DIR commits on every live head change (B001-B035 audio fix live 07:35 same duration 1211.3 read unchanged 96m since 06:02; seconds-change-only stamp missed it); staged_stale = head mismatch only (read 06:31 at current staging head 0d241fc labelled stale 67m); dir.pending/held face_labels (337/1160 trend universes beside jobs pending114/deferred1135). v152 (06:44): plan_ready dir face_label (history119 all-files beside film100 canonical unlabelled on face); shared_pack pack_gap vs approved units (pack4 beside approved5 at 06:31, unit-05.pdf landed 06:33); strategy esc_unclaimed+claimable carried (9 due<=30m invisible in band); tree units_with_beats/empty face_label (15 film units all 0 beats beside context14). v151 (05:40): stretch live_known computed from beats_live_known_ids capped60 -> Units6-14 read 0/false beside beats_live_known195; full ids_all apart + shown/note; stretch() ignored unit-NN.json frags + point beats excluded from nlive but counted in denominator -> live=false U3-U14 beside 19/19 frags; beats_not_build_done capped40/103 no count; red_why omitted staged 14.8s SHORTER than live. v150 (04:44): review face equation 34=19+16 false (series vs now apart); staging_ahead 0 beside staging head newer than live labelled; ghost_detail reasons; SKEL-U pct100 done0 labelled. v149 (03:44): gates count pending+parked held (AUDIO 28 parked shown vs 50 held=30 parked+20 pending main TLDR03:33; pending behind gate can be claimed/waste slots); strategy SURGE step-up below SURGE bands (backlog30/proj60/oldest0.5, prev ELEVATED) operating=ELEVATED face both; completeness oscillation two scorer universes alternating (55.0@03:28->49.3@03:29) labelled not denominator break; reviewers 0.0 face_label vs reviewed77/h; U05 chip fresh PASS held79. v148 (02:40): strategy operating_mode ELEVATED when NORMAL label but finished>reviewed+slope>0 (L-715; face NORMAL backlog34 beside HQ ELEVATED operating adoption 02:31, finished101>reviewed70); dir.finished_h/reviews_h face_labels (trend 72/30 beside STRATEGY 101/70 unlabelled universes); workers face_label running/slots vs job rows. v147 (01:52): noema ago() clamp >=0 (n-1151 01:56 future_stamp=true beside min_ago=-5 snapshot688; future flag kept, negative age never shown). v146 (01:47): blocking gate named at any live-unchanged age (AUDIO28 beside red=False/empty at 60m); shared approved_units PDFs only (5 incl MANIFEST/README beside 3 approved); REF stale>120m pct=null apart (14/14 stale 217-692m bars read current); dir.review face_label universe (61 vs pending45). v145 (00:39): intentional parked gates RETIRED92+FINAL-RUN4 apart from blocking (117/red25 beside AUDIO21); UPDF pct=PDF score not row done (U04 0 beside85, U12 100 beside66); strategy band carries current pending beside stale backlog101; claimed rows stale>90m = ghost (18859/21888 beside ghost0, L-701); lessons L-699..704 applied. v144 (00:32): reviews origin future_stamp only >2m ahead (LOG heading 00:28 beside gen00:27 read future; v68 workers rule, test_v144). v143 (23:59): strategy band stale >15m not >30 (23:38 SURGE backlog101 beside pending_review73 at 23:58 read current); learning last_activity = newest learning-lane row, knowledge time apart (22:45/age73 beside active 9/h). v142 (23:37): learning origin read quiet from stale LEARNING_LOG while lane finished 8 rows/h (lane: in jobrec, by_lane meta); context origin 127 was all-lane finishes labelled context; trajectories strategy band (mode/backlog/age, STRATEGY.json+HISTORY); film red_why names blocking gate (AUDIO-BASE-100, 117 parked, live unchanged 423m read green/empty). v141 v140 (22:05): F0 requests (Hadi 22:02 REQUESTS.md tracked to 100%) — focus.requests open/done ids; FOCUS tile face was F1-F5 only. v139 (21:44): unit chips stale vs disk (U02 v5 built21:37 chip v4 building; U11 v2 20:49 chip v1) — beats.chip_stale compares chip vN to newest storyboard-vN.pdf on disk + warning chip. v138 (20:36): staged_not_live 31 were ALL alias/noncanonical tokens (B075a/B094a-j/B069 folded) beside live 195/195 — universe count + tokens apart (v104 class, staged site); red_why dangling separator when only retarget debt + retarget row ids named in gates (all gates, not top-4 sum); FOCUS panel (FOCUS.md areas + shared-pack reviews) — dashboard had no focus/shared-pack number after Hadi 19:59/20:30 shift. v137 (19:44): stale-served noema panel froze min_ago at verify time (last_from 17:35 read 0m ago at 19:38, last_ask 1m) — stale_panel re-ages at/min_ago + stale_age_min on serve (test_v137). v136 (18:44): JSON-COMPARTMENTS gate done 18:22 live v99 but 387 rows still parked waiting_for it read as a blocking gate on FILM tile — gates now carry retarget_debt (parked behind a DONE gate) apart from blocking parked, red_why names it; U02 fresh25/25 U03 fresh26/31 U04 fresh13/18 chips (unit_events). v135 (17:44): live head moves on HQ commits -> frag cache wiped, reader-cap 304 on b021-025 left beats_live_known 190/195 frags18/19 beside unchanged 20:14.9; prev frag beats kept and reused when film_seconds unchanged (labelled live_frag_fallback); gates: waiting_for_prev prose 'LAYER-B076 picture nodes' counted as gate no-row — prev counts exact id only, waiting_for id+(:|(|quote) (test_v135). v134 (17:36): flag 1655-4 false-closed — last-segment 'closed copy kept' (B002 dedupe note) matched v87 bare 'closed' substring, open flag vanished open3->2 dropped=[]; last-segment close now needs closed+(time|by|(|: ) state form, adjective 'closed copy' excluded + 'supersedes 485fa1b' substring retired every -4 flag, supersede now full-id/HHMM word-bounded (test_v134). v133 (17:07): live panel ok=false GitHub 304 on commits?sha=muse/section-zero-polish&since=<10-min bucket> serving last good 16:44 — bucketed since key misses previous bucket cache, reader-cap 304 returned raw though stale body cached; _gh_cached now serves expired/previous-bucket cached body on any >=300. v132 (16:44): live_film_time reset to None on EVERY live head change (HQ commits move head) then root-path lookup re-derived 12-11 10:58, unchanged 3213m beside live 20:14.9 changed 15:12 — head change clears frag beats only, film time re-derived once from FRAG_DIR commits (src=fragpath), never root path; gates counted (JSON-COMPARTMENTS 379 parked + AUDIO-BASE-100 11 via waiting_for_prev invisible on FILM tile); REF.md age/stale labelled (U07-U14 REF 10:24-13:19 pre-audio-live read ok0 current). v131 (16:05): live last_push 120m beside head 15:12 (47m) gen15:59 — /commits?sha=muse/ list not in v129 pointer-TTL set (1800s cache, pushes_24h=1) and last_push ignored head commit t; commits-by-branch TTL240 + last_push=max(pushes+[head]). v130 (15:45): live frag b021-025.json 1.16MB > Contents API 1MB -> content empty, loop break hid all 15 later frags (beats_live_known 20/195, landed_not_live 77 invented beside live 20:14.9 whole film); blob-API fallback by sha + continue not break + recursive beat ids; runtime_gap -15.1s read '-1:44.9' sign fix; SKEL-U audio-live U01-U03 b-frags. v129 (15:15): mutable pointers (branches/refs/root+frag contents by branch name) cached 1800s -> live v97 20:14.9 12f52f4b at ~15:10 invisible, snapshot15:14 still 4:52.8 9228852 from 14:46 cache (v127 warm-key recurrence); those keys TTL 240s + ghbudget pointer cap-exempt, sha-pinned/other keep 1800; SKEL-U audio-live from live unit frags. v127 (14:21): live() contents ref={sha} is a cold cache key -> reader-cap 304 -> stale 4:38 d93aa84 served 20m after live moved 13:59 to 92288528 4:52.8, while ref=branch-name key was warm in cache; live root+frag reads now ref={VIDEO} (shared warm key with film_pipeline). v126 (13:44): cron busy is PRE-refill (13:34 busy0 refilled4 STATUS busy4 correct, v123 cron-wins read mismatch + zero dropped by `if _run73` -> workers running None ?/4 beside job_rows_running4) -> cron effective=busy+refilled, zero x/y accepted; parked promo auto-supersede older copy (0445+0608 both parked, open_total2 for one promotion, v122 word-only); promo_stale vs staging_head not staged_head (61a449d candidate read fresh while staging cf841c0). v125 (12:44): SKEL-U counted TX-U-LOCK rows (U4-U9 skeleton done, no SKEL-U row exists) -> SKEL-U rows only + TX apart in label; UPDF stage_label short chip (full pdf_chip deep, 70-char cell); REF ok X/Y rows; completeness dir=break not down -5.7 (denominator -17.4); workers dir face_label 15m avg. v124 (12:07): negative-age sweep — last_jobs_age_min=-5 (spawns read ~5m after NOW=collect-start, completions 11:58 beside gen11:53; v118/v119 class, 3rd+ sites) + headline/log/spawns/stale ages clamped >=0, test_v124 planted. v123 (11:44): workers STATUS vs same-minute cron busy mismatch (11:35 cron busy2 named rows, STATUS busy=4 boilerplate read 4/4 green) — cron busy wins, status_mismatch named; flags promo candidate staleness vs staging head (parked e2827bf 13:31 vs staged 73b32e0 14:24); test_v123 planted. v122 (10:44): flags superseded parked promo dedupe (3 parked copies of one promotion, open_total 5 vs true 2 open+1 parked), flags rows shipped open/parked only (91 rows/114KB closed history bloated first paint), ghost unknown <10m claimed (rows claimed 10:28 read ghost at 10:33); test_v122 planted. v121 (09:44): REF ok= parse + redo-row ids + REF done/total=ok/rows (U02/U03 ok0 read done-unreviewed pct null, U04-12 pct0 beside done1/1; test_v121). v120 (08:40): unit_pipeline dead rows (duplicate/superseded) excluded from stage denominator — Unit12 UPDF read 'part done 50%' from 1 done + 1 duplicate beside stale 'PDF not yet' chip (row12820 PDF v1 score66); traj lag_vs_film was all-files lag (0) beside history113 vs film94, now lag_vs_all_files + universe_delta; workers running row ids named. v119 (08:22): workers.status_age_min clamped >=0 — dispatcher STATUS 08:20 read beside generated_at 08:19 as status_age_min=-1 (v118 future-stamp class, second site). v118 (07:59): spawns age_min clamped >=0 — concurrent spawns.json rewrite during collect read age_min=-1 beside generated_at (same class as stats_age v40). v117 (07:44): flags parked = state parked only (open flag 0655-1 mentioning 'promo parked' double-counted parked 4 vs parked_ids 3, open_total 4 != 1+4); REF.md key=value line1 parsed in unit_pipeline (REF-U02 rows=13 mismatches=8 read pending 0%); Unit11 title lock suffix dropped. v116 (PIPELINE v2, HQ pipeline-v2-dashboard 07:22): unit_pipeline tile data — 14 units x REF/SKEL-U/UPDF/ASSET/APPLY from job rows + REF.md line1, parked PIPELINE_V2 apart, no-row != 0% (unit_pipeline.py, test_v116 planted+real). v115 (06:58 all 14 transcripts locked): unitmap extra-slot reads TRANSCRIPT_LOCKED (Unit14 proposed->locked) + hinge_parts reconcile 195 beats + B021s1/B036s1 parts = 197 transcript lines (main-chat table) — s1/s2 are parts not beats (BEAT_IDS). v114 unitmap B101.0a. v113 (DASH-FIX-0634, Hadi 06:34 screenshot): (1) panel budget/deadline env-tunable SZ_DASH_BUDGET (default 90/80 for the 150s refresh caller; the 8-min snapshot job runs 240 under timeout 420) — 9 panels served stale from 06:06 because 80s deadline fired under load 27; (2) build gap counts only beats in units whose visuals Hadi stamped (unit_events approved/visuals_stamped) — Units 7-9 locked transcripts, PDFs unstamped, B075.1/B079.1/B082.x/B086.1 shown as build-ready was false, now build_held_ids; (3) red_why names live film unchanged since its last root change (12-11 10:58, ~43h) beside the first-staged-batch wait, never 'waiting 31h' alone. v112: v112: Noema effective=false while takeover on (counts 16/16/14 beside takeover on + xchk stale101 read 'effective' on Hadi 06:34 screenshot; flip+fresh xchk owed) + film_pipeline essential & before tree (beats_total 186 stale vs beats 190) + denominator gate. v111: workers STATUS parse accepts dispatcher actual form '- HH:MM STATUS slots=N busy=M' (no at=) — log_at stuck 05:49 age40 snapshot437 while LOG fresh 06:32 busy4/4, flag 0148-1/0608-1 recurrence was parser, not writer. v110: panel budget 125->90s + deadline 110->80s + os._exit after snapshot (06:29 ok printed runtime145 but atexit flush + daemon tree thread held exit to 200s, caller kill 150) — post-panel cross-checks took ~52s (runtime174.6 vs panel sum122 at 06:06), so 125 cap still blew caller 150s kill twice 06:20/06:23; budget must leave post room. v109: panelcache load-prune newest key per path (jobrec 137k keys/83MB, collect killed 150s+300s) + Unit14 extra slot beats186. v108: panelcache prune unseen keys + periodic flush 120s (83MB jobrec re-dumped q10s, collect timeout150 x2 05:28/05:32 load24). v107: origins (0.2s) before lanes (39.8s at 04:20, deadline-served origins/flow/swarms from 04:07); Unit10 v12/Unit11 v3 locked chips. v105: v105: lanes+origins before flow (43.0s at 02:43 deadline-served lanes/origins/swarms stale); flow+swarms slowest last. v104: Unit9 v2 beats (B085.1/B086.1/B086.6) universe 139; film build_done_not_landed ids filtered to universe (count0 beside 5 alias tokens B023b/B082a..); plan_ready note names noncanonical ids not 'incl point'; pct_note computed not stale 1311/1315 example; trajectories before swarms (69s) so TRENDS not stale-served. v103: tree + film_pipeline moved before noema/swarms — served stale under the 110s deadline (tree 01:45 pre-unitmap letter ids, film beats_total 124 vs universe 136); stretch live_known reads unit beat_ids. v102: panelcache atexit flush (64MB jobrec) outlived timeout150 after ok printed 01:58, SIGTERM re-entered _flush re-dumping all — flush guard + dirty cleared up front + term handler exits during flush (test_v102 planted). v101: ONE beat universe = unitmap.py (UNITS.md + TRANSCRIPT_LOCKED + BEAT_IDS aliases), BEATS grouped by unit with state chips, stretch rows = units, tree groups = unitmap units, stats canonical = unit universe; was final_script.json letter ids 124 flat (Hadi 01:40 screenshot: 75a/94a-j shown, B035.1/B068.1 missing); self-test refuses alias/version ids (test_v100.py planted). v100: workers running=None (writer stall, log 01:18) notes claimed 'matches running job rows' + 'vs dispatcher claim None: 4 more' — None is unknown, notes name last log claim + scope split, never match/delta; staged_stale with staged_note=null now names heads; lessons heading_gap_ids get a note (definitions absent, applied rows exist — not owed); flags due_ids get due_note naming terminal row. v99: v97 deadline stale panel sets trajectories.stale=true (bool); v87 cross-panel (_tj.get('stale') or {}).get crashed ok=false 01:38 — guard isinstance dict, age None when bool. v98: xchk parser missed '- HH:MM teamwork auditNN | noema xchk: 6, agree 4/6' lines (leading dash) and 'xchk: 6 agree' no-comma form — showed 22:46 age161 stale at 01:27 though fresh 01:17 agree4/6 in dispatcher LOG; optional dash + optional comma. v97: panel deadline — collect timed out 150s x2 at 00:59/01:02 under load 17 + VM reboot, snapshot stayed 00:44; past 110s non-essential panels serve previous snapshot panel labelled stale instead of blowing caller timeout (row 8384 recurrence). v96: trajectories plan_ready history (all-files universe, 120) vs film canonical 99 note still claimed real churn after v95 universe proof — lag now vs quality.plan_ready_all_files, universes named, never churn from cross-universe subtraction; completeness denominator-break note; lessons heading-gap/future-heading ids named apart from owed. v95: quality plan_ready counted every B*.md incl point beats (123) beside canonical 124-beat tree/film 99, scan_delta note falsely claimed mid-collect churn (only 3 beat files changed in window) — stats now intersects final_script ids, all-files count kept apart; v94: xchk HH:MM stamp from yesterday read as future today (age -1357 stale=false at 00:09, xchk 22:46 prev day) — negative age beyond 5m rolls back a day; v93: workers_vs_rows split by swarm — side-lane claims (STD/CTXREV/REVIEW) are not dispatcher slots, delta -6 at 23:45 was scope mismatch not ghost workers (flag 2248-2); v92: FLAGS 'not closed ... stays open' is not closed (2248-2 false-closed snapshot398, v87 last-segment 'closed' substring ignored negation); v91: context_units=len(groups) not unit dirs incl retired tombstones (21 vs 17); ghost since = latest body claimed line when fm updated stale (6057 claimed 23:12 read since 08:50 ghost); sign-aware agents/credited notes; staged runtime age/head staleness; STATS changed-live beside age-future. v90: film_pipeline notes use beats_total, not hardcoded 124 (point beats B035.1 etc. made universe 129, UNIT-ANCHOR-2303); v89: exact runtime_gap_s (page recomputed 13:17-4:38=8:39 vs exact 518.4s=8:38), origins not-active named, workers-vs-running-rows mismatch, quality pct 1dp (1311/1315=99.7 not 100), beats credited gap; v88: mtime stamps via hmd() not hm() — yesterday 23:43 TIMINGS read as future stale_since today (v39 class, 8 sites); v87: FLAGS status may contain ' | ' (refresh appends) — split first 5 pipes only, parked promotion row was dropped, FLAGS tile false 0/0; cross-panel lag/scope notes
# v85: any-panel last-good fallback (trend_dash SyntaxError blanked TRENDS 20:38); stamp_behind=owed not id-lag; workers corroborated; noema verdict takeover/xchk; film no-build-row note
# v84: STATUS by file position (max() over history let 23:xx yesterday beat 20:12 today); trend_spawns from spawns.json trend rows
GOAL_HF = os.path.expanduser('~/workspace/goals/section-zero-polish-through-language-space/hidden_files')
# v22: GitHub 403 (rate limit, exhausted 18:33 by 8 agents committing directly)
# killed live/noema/tree outright and the refresh pushed a snapshot with three
# "no data" panels. A quota failure must never blank the page: GitHub panels
# fall back to the last good values, flagged stale, and while the block holds
# the collector makes no GitHub calls at all (Hadi 18:36: never hit the limit).
LAST_GOOD = os.path.dirname(os.path.abspath(__file__)) + '/last_good.json'
GH_BLOCK = os.path.dirname(os.path.abspath(__file__)) + '/gh_403_until'
GH_PANELS = ('live', 'tree')
recovered = []
def load_last_good():
    try: return json.load(open(LAST_GOOD))
    except Exception: return {}
def gh_blocked():
    try:
        t = datetime.datetime.strptime(open(GH_BLOCK).read().strip(), '%Y-%m-%d %H:%M').replace(tzinfo=TZ)
        return t > NOW
    except Exception: return False
def mark_gh_blocked():
    try: open(GH_BLOCK, 'w').write((NOW + datetime.timedelta(minutes=30)).strftime('%Y-%m-%d %H:%M'))
    except Exception: pass
def clear_gh_blocked():
    # v22.1: a successful GitHub call proves the quota is back — the block
    # must not keep live/tree stale for 30 min after recovery (18:50: Noema's
    # GitHub calls succeeded while live/tree were still serving stale).
    try: os.remove(GH_BLOCK)
    except Exception: pass

def _reage_stale(p):
    # v137: ages inside a stale-served panel froze at verify time
    # (noema last_from at=17:35 min_ago=0 served at 19:38). Recompute
    # every at/min_ago pair and stale_age_min against NOW on serve.
    try:
        ss=p.get('stale_since')
        if ss:
            d=datetime.datetime.strptime(str(ss)[:19],'%Y-%m-%d %H:%M:%S').replace(tzinfo=TZ)
            p['stale_age_min']=max(0,round((NOW-d).total_seconds()/60))
    except Exception: pass
    def walk(o):
        if isinstance(o,dict):
            at=o.get('at')
            if isinstance(at,str) and len(at)==5 and at[2]==':' and 'min_ago' in o:
                try:
                    h,m=[int(x) for x in at.split(':')]
                    d=NOW.replace(hour=h,minute=m,second=0,microsecond=0)
                    if d>NOW+datetime.timedelta(minutes=15): d-=datetime.timedelta(days=1)  # v146: future stamp <=15m (n-1146 01:50 at gen01:48) read min_ago1438 rolled back a day; yesterday stamp rolls, future stamp clamps 0
                    o['min_ago']=max(0,round((NOW-d).total_seconds()/60))
                except Exception: pass
            for v in o.values(): walk(v)
        elif isinstance(o,list):
            for v in o: walk(v)
    walk(p)
    return p
def stale_panel(name):
    lg = load_last_good()
    p = lg.get(name)
    if not isinstance(p, dict) or 'error' in p:
        # v97: last_good only holds GH panels; previous snapshot holds every
        # panel, so a deadline/exception fallback exists for all of them.
        try:
            _prev = json.load(open(os.path.join(OUTDIR, 'snapshot.json')))
            p = _prev.get(name)
            if isinstance(p, dict) and 'error' not in p:
                p = dict(p)
                # v121: trajectories.stale is a dict (workers/context ages);
                # overwriting with True lost context_age_min (note read None
                # beside fresh 09:41 history). Preserve dict, flag panel apart.
                if isinstance(p.get('stale'), dict):
                    p['panel_stale'] = True
                else:
                    p['stale'] = True
                p['stale_since'] = _prev.get('generated_at')
                p['stale_reason'] = 'previous snapshot panel — last good values'
                return _reage_stale(p)
        except Exception: pass
        return None
    p = dict(p)
    p['stale'] = True
    # v23: a panel's stale_since is when THAT panel was last verified fresh,
    # not the cache's last write (any fresh panel used to re-stamp all of them).
    p['stale_since'] = lg.get('_verified_at', {}).get(name) or lg.get('generated_at')
    p['stale_reason'] = 'GitHub quota block (403/304) — last good values'
    return _reage_stale(p)
HOME = os.path.expanduser('~')
POL = HOME + '/workspace/section-zero/polish'
P = POL + '/plans'; C = P + '/context'
CTX_UNITS_MD = C + '/UNITS.md'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
OUTDIR = os.path.dirname(os.path.abspath(__file__))
REPO = 'hadi-nayebi/hadosh-production-contexts'
VIDEO = 'muse/section-zero-polish'
ROOT_PATH = 'section-zero/muse-polish/system/scenes/section-zero-b001-035.final.json'
FRAG_DIR = 'section-zero/muse-polish/system/scenes/section-zero'
TZ = datetime.timezone(datetime.timedelta(hours=-5))
sys.path.insert(0, OUTDIR)
import panelcache as _PC  # v65 per-file parse cache (mtime-keyed, exact)
NOW = datetime.datetime.now(TZ)
import time as _time; T0 = _time.time()
# v113: caller-sized panel budget. Default 90/80 fits the refresh job's timeout 150;
# the 8-min snapshot job sets SZ_DASH_BUDGET=240 under timeout 420 so no panel is stale-served.
try: _BUDGET_S = float(os.environ.get('SZ_DASH_BUDGET', '90'))
except Exception: _BUDGET_S = 90.0
_DEADLINE_S = max(30.0, _BUDGET_S - 10.0)
def _run_deadline(fn, timeout):
    # v97: daemon thread (ThreadPoolExecutor workers are non-daemon; the
    # interpreter joins them at exit, re-creating the 150s kill).
    import threading as _th, queue as _q
    _res = _q.Queue()
    def _wrap():
        try: _res.put((True, fn()))
        except BaseException as _e: _res.put((False, _e))
    _th.Thread(target=_wrap, daemon=True).start()
    try:
        _ok, _v = _res.get(timeout=timeout)
    except _q.Empty:
        raise TimeoutError(f'deadline {timeout}s exceeded')
    if not _ok: raise _v
    return _v
sys.path.insert(0, HOME + '/workspace/custom-connectors/custom.github-pat/bin')
# GHBUDGET-1849 (Hadi 18:47: stop hitting GitHub limits): every GitHub GET this collector makes is
# served from a disk cache for 10 min, so the 5-min refresh + 15-min pipeline + ship share one fetch.
# Budget: <= ~25 calls per uncached run, <= 6 uncached runs/hr => <= 150 calls/hr. Paused pusher => no calls.
import gh as _GH
# FIX-2235: reader budget shared by all readers (collect.py 20 calls/h of 60); over cap -> cached body or 304.
sys.path.insert(0, HOME + '/workspace/section-zero/polish/plans/context')
try:
    import ghbudget as _GB; _GB.install('collect.py')
except Exception: pass
_GH_RAW = _GH.call
_GH_CACHE_F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '.gh_get_cache.json')
_GH_TTL = 1800   # FIX-2235: was 600; keys also drop since= so a moving window still hits
_GH_STALE_SERVED = {}
try: _GH_CACHE = json.load(open(_GH_CACHE_F))
except Exception: _GH_CACHE = {}
def _gh_cached(method, path, *a, **k):
    # v30: SZ_DASH_LOCAL=1 (core.remaining <800, Hadi GHBUDGET) = zero GitHub
    # calls: serve any cached GET however old, else synthetic 403 so panels
    # fall back to last-good instead of spending quota.
    if os.environ.get('SZ_DASH_LOCAL') == '1':
        import re as _re; path_k = _re.sub(r'([?&])since=[^&]*&?', r'\1', path).rstrip('?&')
        hit = _GH_CACHE.get(path_k) or _GH_CACHE.get(path)
        if hit: return hit['st'], hit['body']
        return 403, {'message': 'SZ_DASH_LOCAL: local-only run, no GitHub call made'}
    if method != 'GET': return _GH_RAW(method, path, *a, **k)
    # v33 (L-030/L-031): dropping since= from the key served yesterday's
    # midnight window after 00:00 (sz-jobs commits 'today' 252+748=1000,
    # the gh_all cap). Floor since to a 10-min bucket in BOTH path and key:
    # midnight windows stay exact/stable, 24h windows refetch every 10 min.
    import re as _re
    def _bucket(m):
        try:
            _d = datetime.datetime.strptime(m.group(2), '%Y-%m-%dT%H:%M:%SZ')
            _d = _d.replace(minute=_d.minute // 10 * 10, second=0)
            return m.group(1) + 'since=' + _d.strftime('%Y-%m-%dT%H:%M:%SZ')
        except Exception: return m.group(0)
    path = _re.sub(r'([?&])since=([^&]*)', _bucket, path)
    path_k = path
    hit = _GH_CACHE.get(path_k)
    _ttl = 60 if ('/branches/' in path_k or '/git/ref/' in path_k) else (240 if (('/contents/' in path_k and 'ref=muse/' in path_k) or '/commits?sha=muse/' in path_k) else _GH_TTL)  # v154 branch pointer 60s: 240+refresh cadence hid live 8a6857ee/1922d0a behind c9f1fa3  # v129/v131 mutable pointer, see VERSION
    if hit and _time.time() - hit['ts'] < _ttl: return hit['st'], hit['body']
    try:
        if json.load(open(HOME + '/workspace/goals/section-zero-polish-through-language-space/hidden_files/gitq/state.json')).get('paused_until', 0) > _time.time():
            if hit: return hit['st'], hit['body']
            return 403, {'message': 'GHBUDGET: pusher paused on quota, no call made'}
    except Exception: pass
    # v97 GH call deadline 20s: gh.py urlopen timeout is 120s, one hung GET
    # ate the whole 150s caller budget (00:59/01:02/01:10 timeouts, user ~14s).
    try:
        st, body = _run_deadline(lambda: _GH_RAW(method, path, *a, **k), 20)
    except Exception as _e:
        if hit: return hit['st'], hit['body']
        return 403, {'message': f'GH call deadline 20s exceeded ({type(_e).__name__}), no body cached'}
    if st >= 300:
        # v133: reader-cap synthetic 304 / quota 403 must serve the cached
        # body (expired hit, or previous since-bucket key) — raw 304 made
        # live panel ok=false though last-good values were on disk.
        if hit:
            _GH_STALE_SERVED[path_k] = round(_time.time() - hit['ts'])
            return hit['st'], hit['body']
        _base = _re.sub(r'([?&])since=[^&]*&?', r'\1', path_k).rstrip('?&')
        _cands = [(v.get('ts', 0), v) for kk, v in _GH_CACHE.items()
                  if _re.sub(r'([?&])since=[^&]*&?', r'\1', kk).rstrip('?&') == _base]
        if _cands:
            _v = max(_cands)[1]; return _v['st'], _v['body']
    if st == 200:
        _GH_CACHE[path_k] = {'ts': _time.time(), 'st': st, 'body': body}
        try:
            for kk in [kk for kk, v in _GH_CACHE.items() if _time.time() - v['ts'] > 3600]: del _GH_CACHE[kk]
            json.dump(_GH_CACHE, open(_GH_CACHE_F, 'w'))
        except Exception: pass
    return st, body
_GH.call = _gh_cached

def hm(dt): return dt.strftime('%H:%M')
def _future_stamp(dt, now): return bool(dt and dt > now + datetime.timedelta(minutes=2))  # v144: 1-min rounding is not a future stamp (v68)
def _esc_depth2(rid):  # v170 L-877: alarm-of-alarm is not new debt
    return str(rid or '').startswith('ESC-CLAIMED-PASTDL-ESC-ALARM-')
def _chip_bare_future(chips, now):  # v170: undated HH:MM ahead of now reads as future today
    out=[]
    for c in chips:
        for m in re.finditer(r'\b([01]\d|2[0-3]):([0-5]\d)\b', str(c)):
            if re.search(r'\d{2}-\d{2}\s*$', str(c)[:m.start()]): continue
            if (int(m.group(1))*60+int(m.group(2))) > (now.hour*60+now.minute+2): out.append(m.group(0))
    return out
def _branch_sync_timing(stamp_dt, read_now=None):  # v161: age/future vs when the panel READS the stamp, not collect-start NOW (snapshot840)
    if read_now is None: read_now = datetime.datetime.now(TZ)
    _delta_s = (read_now - stamp_dt).total_seconds()
    _age = int(_delta_s // 60)
    if -10 <= _age < 0: _age = 0
    return _age, _delta_s < -120
def _esc_effective_dl(row_text, strat_dl):
    """v163: a re-date named in waiting_for ('dl 2026-12-14 16:15 EST')
    wins over a stale fm deadline (53649 fm15:30, waiting_for dl16:15
    TLDR-1532; face read overdue). Returns (dl_hhmm, source) or (None,None).
    Only pending/claimed/running rows; redo rows share parent fm."""
    if not re.search(r'^status:\s*(pending|claimed|running)\b', row_text or '', re.M): return None, None
    fm = re.search(r'^deadline:\s*"?\d{4}-\d{2}-\d{2} (\d{2}:\d{2})', row_text, re.M)
    wf = re.search(r'^waiting_for:.*\bdl\s+\d{4}-\d{2}-\d{2} (\d{2}:\d{2})', row_text, re.M)
    if wf and (not fm or wf.group(1) > fm.group(1)): return wf.group(1), 'waiting_for re-date'
    if fm and fm.group(1) != strat_dl: return fm.group(1), 'row fm'
    return None, None
def _oldest_label(oldest_h, row, rid, status_now):
    """v163: done-unreviewed is still review backlog, never 'settled'."""
    if status_now in ('done','skipped','duplicate'):
        return f"oldest {oldest_h}h at STRATEGY t row {row} {rid} — now {status_now} (settled since, not current oldest)"
    if status_now == 'done-unreviewed':
        return f"oldest {oldest_h}h row {row} {rid} — still done-unreviewed (in backlog, not settled)"
    if row: return f"oldest {oldest_h}h row {row} {rid} (check duplicate fm keys, L-771)"
    return f"oldest {oldest_h}h"
def hmd(dt):  # v39: bare HH:MM for a yesterday mtime reads as future today (beats source 04:54 = 12-11, read 02:14 12-12)
    if dt > NOW: dt = NOW  # v51: a file pulled/written during the run (drive_fresh 05:44 vs generated 05:43) must not read as future
    return dt.strftime('%H:%M') if dt.date() == NOW.date() else dt.strftime('%m-%d %H:%M')
def mtime(p): return datetime.datetime.fromtimestamp(os.path.getmtime(p), TZ)
def src(path, extra=None):
    d = {'file': path.replace(HOME + '/workspace/section-zero/polish/', '').replace(HOME, '~'), 'read_at': hm(NOW)}
    try: d['file_changed'] = hmd(mtime(path))
    except Exception: pass
    if extra: d.update(extra)
    return d

def gh(method, path):
    import gh as G
    st, body = G.call(method, path)
    if st >= 300: raise RuntimeError(f'GitHub {st} on {path}')
    return body

def gh_all(path, pages=10):
    out = []
    for pg in range(1, pages + 1):
        b = gh('GET', f'{path}&per_page=100&page={pg}')
        out += b
        if len(b) < 100: break
    return out

errors = []
recovered = []
PANEL_TIMES = {}
def panel(name, fn):
    _pt = _time.time()
    try:
        return _panel(name, fn)
    finally:
        PANEL_TIMES[name] = round(_time.time() - _pt, 1)
def _panel(name, fn):
    # v22: while the GitHub block holds, serve the last good panel without
    # spending a call — the quota is shared with every agent's pushes.
    if name in GH_PANELS and gh_blocked():
        sp = stale_panel(name)
        if sp is not None:
            recovered.append(f'{name}: GitHub blocked until {open(GH_BLOCK).read().strip()} — last good {sp.get("stale_since")}')
            return sp
    # v97 panel deadline (row 8384): caller timeout is 150 s; a slow panel
    # late in the run must not kill the whole snapshot. Past 80 s serve the
    # previous panel labelled stale; essential early panels always run.
    if name not in ('jobs', 'stats', 'beats', 'live', 'film_pipeline', 'unit_pipeline') and _time.time() - T0 > _DEADLINE_S:
        sp = stale_panel(name)
        if sp is not None:
            sp['stale_reason'] = f'panel deadline {_DEADLINE_S:.0f}s exceeded at {round(_time.time()-T0)}s — previous panel, labelled stale'
            recovered.append(f'{name}: panel deadline — previous panel {sp.get("stale_since")}')
            return sp
    try:
        if name in ('jobs', 'stats', 'beats', 'live', 'film_pipeline', 'unit_pipeline'):
            out = fn()
        else:
            # v97 per-panel execution deadline: trajectories scan (5700 job
            # files in trend_dash.review_verdicts) started before 110s and
            # ran past the 150s caller kill 4x tonight. Run non-essential
            # panels in a thread capped at the remaining budget to 90s (v110:
            # ~52s post-panel work follows, caller kill is 150s);
            # on timeout serve the previous panel labelled stale.
            _budget = max(5.0, _BUDGET_S - (_time.time() - T0))
            try:
                out = _run_deadline(fn, _budget)
            except TimeoutError:
                sp = stale_panel(name)
                if sp is not None:
                    sp['stale_reason'] = f'panel execution deadline {round(_budget)}s exceeded — previous panel, labelled stale'
                    recovered.append(f'{name}: panel execution deadline — previous panel {sp.get("stale_since")}')
                    return sp
                raise
    except Exception as e:
        # v22: a GitHub 403 must not blank a panel — fall back to last good,
        # flagged stale, and keep the other panels (and ok) intact.
        # v30.1 (2026-12-11 23:07): ghbudget's synthetic 304 (reader cap /
        # quota floor, no call made) blanked tree the same way — same
        # last-good fallback, but no 30-min block (retry next refresh).
        if ('403' in str(e) or '304' in str(e)) and name in GH_PANELS + ('noema',):
            if '403' in str(e): mark_gh_blocked()
        # v85: ANY panel exception serves last-good labelled stale, never a
        # blank tile (20:38 trend_dash.py SyntaxError -> trajectories={error},
        # TRENDS panel gone though 20:33 series existed). Error still recorded.
        sp = stale_panel(name)
        if sp is not None:
            sp['stale_reason'] = f'{type(e).__name__}: {e} — last good values'
            errors.append(f'{name}: {type(e).__name__}: {e} (serving last good {sp.get("stale_since")})')
            recovered.append(f'{name}: {type(e).__name__}: {e} — last good {sp.get("stale_since")}')
            return sp
        errors.append(f'{name}: {type(e).__name__}: {e}')
        return {'error': f'{type(e).__name__}: {e}'}
    # v22.1: a GitHub panel that succeeds fresh proves the quota is back
    if name in GH_PANELS + ('noema',): clear_gh_blocked()
    return out

# v8: the Context loop appends to CTX_JOBLIST.md / STATS.csv every few minutes,
# so reading them separately per panel made panels disagree inside one snapshot
# (14:41: jobs said running 2, swarms running_now said 1). Read each hot file
# ONCE per run and share the text across panels.
_SNAP = {}
def read_text(path):
    if path not in _SNAP:
        with open(path, errors='replace') as fh:
            _SNAP[path] = fh.read()
    return _SNAP[path]
def read_lines(path):
    return read_text(path).splitlines()
def read_csv(path):
    return list(csv.DictReader(io.StringIO(read_text(path))))

# v20: job-file front matter (the only state) — one scan per run, shared by
# lanes/swarms/origins, so a stale generated view cannot resurrect finished
# jobs as RUNNING (17:44: view still listed 3 RUNNING rows done 17:17–17:25).
_JF_STATUS = None
def jobfile_status():
    global _JF_STATUS
    if _JF_STATUS is not None: return _JF_STATUS
    _JF_STATUS = {}
    try:
        for _r in _job_records():
            if _r.get('s_id') and _r.get('s_status'):
                _JF_STATUS[_r['s_id']] = _r['s_status']
    except Exception: _JF_STATUS = {}
    return _JF_STATUS

# ---------------- job list ----------------
def joblist():
    f = P + '/CTX_JOBLIST.md'
    st = {'done': 0, 'done_unreviewed': 0, 'partial': 0, 'running': 0, 'pending': 0, 'skipped': 0, 'duplicate': 0, 'deferred': 0, 'waiting_context': 0, 'machine_checked': 0, 'other': 0}
    by_pass = {}; done_beats = set(); running_beats = set(); noema = {'done': 0, 'done_unreviewed': 0, 'partial': 0, 'running': 0, 'pending': 0, 'duplicate': 0, 'skipped': 0, 'deferred': 0, 'waiting_context': 0, 'machine_checked': 0, 'other': 0}
    rows = []
    for l in read_lines(f):
        if not re.match(r'^\| \d{4}', l): continue
        c = [x.strip() for x in l.split('|')]
        beat, ps, s = c[2], c[3], c[4].lower()
        # v10: 'duplicate-done' is its own bucket (jobstats.py has it too, 9 rows).
        # The old rule counted them as pending — 9 rows that will never run.
        # v13: 'skip-nobeat' (B069/B070 CODE — no such beats in final_script) is a
        # skip too; the old rule counted it pending, so skipped read 125 vs 127
        # in jobstats.py and pending was inflated by 2.
        k = ('skipped' if s.startswith(('done-skip','skip-','skipped')) else 'done_unreviewed' if s.startswith('done-unreviewed')
             else 'done_unreviewed' if s.startswith('done-partial') else 'partial' if s.startswith('partial')
             else 'duplicate' if s.startswith('duplicate') else 'machine_checked' if s.startswith('machine-checked')
             else 'deferred' if s.startswith('deferred') else 'waiting_context' if s.startswith('waiting-context')
             else 'done' if s == 'done' or s.startswith('done ') else 'running' if s.startswith(('running','claimed'))
             else 'pending' if s == 'pending' or s.startswith('pending ') else 'other')  # v47 row 5425: done-unreviewed is not partial
        st[k] += 1
        bp = by_pass.setdefault(ps, {'done': 0, 'done_unreviewed': 0, 'partial': 0, 'running': 0, 'pending': 0, 'skipped': 0, 'duplicate': 0, 'deferred': 0, 'waiting_context': 0, 'machine_checked': 0, 'other': 0}); bp[k] += 1
        if 'noema' in l.lower(): noema[k] += 1
        if k == 'done': done_beats.add(beat)
        if k == 'running': running_beats.add(beat)
        rows.append((beat, ps, k))
    total = sum(st.values())
    passes = sorted(by_pass.items(), key=lambda kv: -sum(kv[1].values()))
    return {'counts': st, 'total': total, 'by_pass': [{'pass': k, **v} for k, v in passes],
            'noema_rows': None, 'noema_rows_note': 'no Noema rows in CTX_JOBLIST by design (v9); Noema stats = STATS-NOEMA.csv', '_done_beats': sorted(done_beats), '_running_beats': sorted(running_beats),
            'source': src(f)}

# ---------------- job files (one-file-per-job state) ----------------
def jobfiles():
    # v10: jobstats.py --json reads the job files, the state since HQ 1524.
    # CTX_JOBLIST.md is a generated view that lags while the ctx loop times out
    # (15:53: files 2205 vs view 2199, a 6-row lag). Show both so the drift is
    # visible instead of hidden; the page shows it as a deepest-level footnote.
    # v23: jobstats.py scans 2,420+ job files and now takes >60 s under load
    # (19:01 collect timed out here and fell back to the 56-min-old view).
    # FIX-1906: reuse a jobstats cache and cap the live run; on timeout fall
    # back to the last cache flagged stale, never block the refresh.
    # v26: reuse window 4->7 min (the 5-min refresh found a ~5-min-old cache
    # every run and burned up to 60 s on a live run under load: collect hit
    # 99/106/118 s of the 120 s budget on 2026-12-11 evening). Cache reused
    # past 4 min is flagged stale_since so the page shows its true age.
    # Live cap 60->40 s so a doomed run cannot eat the whole budget.
    # v27: attempt throttle. Once the cache ages past 7 min, every collect
    # retried the live run; under load jobstats misses the 40 s cap, the
    # cache never refreshes, and every run burns 40 s + rest (21:22 collect
    # timed out at 120 s, retry 93 s). A failed live attempt now suppresses
    # the next one for 10 min: reuse the cache flagged stale meanwhile.
    cache = OUTDIR + '/jobstats_cache.json'; stale_from = None
    attempt_f = OUTDIR + '/jobstats_attempt.json'
    try:
        age = NOW.timestamp() - os.path.getmtime(cache)
        try: last_try = json.load(open(attempt_f))['ts']
        except Exception: last_try = 0
        if age < 900 or (NOW.timestamp() - last_try) < 600:  # v65: headline counts come from the live scan now; jobstats only rail/ghost, reuse 15 min (stale-flagged >4) instead of burning the refresh budget
            d = json.load(open(cache)); r = None
            stale_from = hmd(mtime(cache)) if age > 240 else None
        else: raise FileNotFoundError
    except Exception:
        try:
            json.dump({'ts': NOW.timestamp()}, open(attempt_f, 'w'))
            r = subprocess.run([sys.executable, C + '/jobstats.py', '--json'], capture_output=True, text=True, timeout=25)  # v65 cap
            if r.returncode != 0: raise RuntimeError('jobstats.py rc=%d: %s' % (r.returncode, r.stderr[-200:]))
            d = json.loads(r.stdout); open(cache, 'w').write(r.stdout)
        except subprocess.TimeoutExpired:
            d = json.load(open(cache)); stale_from = hmd(mtime(cache))
    st = d.get('status', {})
    # v29: catch-all so counts ALWAYS sum to total. New statuses kept
    # vanishing (waiting-context v25, machine-checked + waiting-hadi
    # 22:22-22:24); anything unmapped lands in 'other', raw dict in
    # 'statuses' names it at the deepest level.
    _mapped = {'done', 'done-unreviewed', 'pending', 'skipped', 'done-skip', 'duplicate',
               'deferred', 'waiting-context', 'machine-checked', 'running', 'claimed'}  # v39: done-skip is skipped, not other
    _other = sum(v for k, v in st.items() if k not in _mapped and isinstance(v, (int, float)))
    return {'total': d.get('total'), 'done': st.get('done'), 'done_unreviewed': st.get('done-unreviewed'), 'partial': st.get('partial', 0),
            'pending': st.get('pending'), 'skipped': (st.get('skipped') or 0) + (st.get('done-skip') or 0), 'duplicate': st.get('duplicate'),
            'deferred': st.get('deferred', 0), 'waiting_context': st.get('waiting-context', d.get('waiting_context', 0)),
            'machine_checked': st.get('machine-checked', 0), 'other': _other,
            'statuses': st, 'rail': d.get('rail'),
            'claimed': st.get('claimed', 0), 'running': st.get('running', 0),
            'ghost_running': d.get('ghost_running') or [],
            'reviewed': d.get('reviewed'), 'effective': d.get('effective'), 'wrong': d.get('wrong'),
            'source': {'file': 'plans/context/jobstats.py --json (job files)', 'read_at': hm(NOW), 'stale_since': stale_from}}


_READY_MEMO = None
def _computed_ready():
    """Plan readiness COMPUTED by plans/context/completeness.py (GATE-1854) — never STATS.csv's plan_ready column.
    v65: was re-scoring 124 beat files in stats AND beats (~96s+78s); per-beat
    result cached by (beat file, completeness.py, CLOCK.md) mtimes, memoized per run."""
    global _READY_MEMO
    if _READY_MEMO is not None: return _READY_MEMO
    try:
        import sys as _s, glob as _g, re as _r
        _s.path.insert(0, os.path.expanduser('~/workspace/section-zero/polish/plans/context'))
        import completeness as _cp
        _extra = (C + '/completeness.py', C + '/CLOCK.md')
        def _one(f):
            d = _cp.detail(f)
            return {'beat': d['beat'], 'plan_ready': bool(d['plan_ready'])}
        _READY_MEMO = {d['beat'] for d in (_PC.cached('ready', _PC.file_key(f, _extra), lambda f=f: _one(f))
                        for f in _g.glob(_cp.CTX + 'B*.md')
                        if _r.match(r'B\d', os.path.basename(f)) and '-ALT-' not in f) if d['plan_ready']}
    except Exception:
        _READY_MEMO = set()
    return _READY_MEMO

# ---------------- STATS.csv ----------------
def num(x):
    x = (x or '').strip()
    return float(x) if re.match(r'^\d+(\.\d+)?$', x) else None

def hhmmss(x):
    # v10: STATS rows now come in two time formats — 'HH:MM:SS' (context loop)
    # and 'YYYY-MM-DD HH:MM' (STD reviewers). Normalize to 'HH:MM:SS' so
    # string comparisons (last hour, since 12:01) and HH:MM slices are right.
    # Without this, origins showed last_activity '2026-' and any dated end
    # counted as "last hour" regardless of its date.
    m = re.search(r'(\d{1,2}):(\d{2})(?::(\d{2}))?', (x or '').strip())
    if not m: return ''
    return '%02d:%02d:%02d' % (int(m.group(1)), int(m.group(2)), int(m.group(3) or 0))

def stats():
    f = C + '/STATS.csv'
    rows = read_csv(f)
    cols = list(rows[0].keys()) if rows else []
    # v10: reviewed = a verdict exists (effective yes/no). Rows with
    # effective='pending-review' have a reviewer named but no verdict yet —
    # the old reviewer-non-empty rule counted them reviewed-but-not-effective
    # (Noema: 4/16 read as 12 failed; really 4 yes / 3 no / 9 pending).
    _verdict = lambda r: (r.get('effective') or '').strip().lower()
    rev = [r for r in rows if _verdict(r) in ('yes', 'no', 'true', 'false')]  # v25: 2 rows say effective=true, were dropped from reviewed (194 of 196)
    pend_rev = [r for r in rows if _verdict(r) == 'pending-review']
    eff = sum(_verdict(r) in ('yes', 'true') for r in rev)
    ok = sum(int(num(r.get('verified_ok')) or 0) for r in rev)
    wr = sum(int(num(r.get('verified_wrong')) or 0) for r in rev)
    mins = [num(r.get('minutes')) for r in rows if num(r.get('minutes')) is not None]
    jw_after = [r['job'] for r in rows if (r.get('json_writes') or '').strip() == '1' and hhmmss(r.get('start')) >= '12:01:00']
    jw_all = [r['job'] for r in rows if (r.get('json_writes') or '').strip() == '1']
    pr_all = sorted(_computed_ready())
    # v95: _computed_ready scans every context/B*.md incl point beats
    # (B035.1, B094.1-.10 ...); headline denominator is the canonical
    # final_script universe (124), so intersect — 123 all-files beside
    # tree/film 99 read as 24 beats losing readiness mid-collect.
    try:
        import unitmap as _UM  # v100: canonical = unit universe (UNITS.md + locks), not final_script
        _canon = set(_UM.build()['beats'])
    except Exception:
        _canon = set(pr_all)
    pr = [b for b in pr_all if b in _canon]
    last = []
    for r in rows[-16:]:
        m = num(r.get('minutes'))
        last.append({'job': r.get('job'), 'beat': r.get('beat'), 'minutes': m,
                     'effective': (r.get('effective') or '').strip().lower() == 'yes',
                     'reviewed': r in rev, 'noema': 'noema' in json.dumps(r).lower()})
    nrows = [r for r in rows if 'noema' in json.dumps(r).lower()]
    # v7: Noema's accepted rows live in a SEPARATE file since HQ 13:07
    # (STATS-NOEMA.csv, N-100..N-104) — STATS.csv is context-loop only now.
    nf = C + '/STATS-NOEMA.csv'
    nfile = {'rows': 0, 'reviewed': 0, 'pending_review': 0, 'effective': 0, 'verified_ok': 0, 'verified_wrong': 0}
    if os.path.exists(nf):
        nfr = list(csv.DictReader(open(nf)))
        nverdict = lambda r: (r.get('effective') or '').strip().lower()
        nrev = [r for r in nfr if nverdict(r) in ('yes', 'no', 'true', 'false')]
        npend = [r for r in nfr if nverdict(r) == 'pending-review']
        nfile = {'rows': len(nfr), 'reviewed': len(nrev), 'pending_review': len(npend),
                 'effective': sum(nverdict(r) in ('yes', 'true') for r in nrev),
                 'verified_ok': sum(int(num(r.get('verified_ok')) or 0) for r in nrev),
                 'verified_wrong': sum(int(num(r.get('verified_wrong')) or 0) for r in nrev)}
    headline = None; headline_age = None
    fl = C + '/STATS_LATEST.md'
    try:
        # v33 SOURCE-ALIVE: STATS_LATEST.md unchanged since 15:37, its
        # 'total: 2192' read as a current headline at 00:37. >30 min = dead
        # source: headline null + age, never a stale sentence as current.
        headline_age = max(0, round((NOW - mtime(fl)).total_seconds() / 60))  # v124
        if headline_age <= 30:
            for l in open(fl):
                if l.strip() and not l.startswith('#') and not l.strip().startswith('```'): headline = l.strip()[:220]; break
    except Exception: pass
    return {'rows': len(rows), 'reviewed': len(rev), 'other_verdicts': len(rows) - len(rev) - len(pend_rev), 'pending_review': len(pend_rev), 'effective': eff, 'verified_ok': ok, 'verified_wrong': wr,
            'median_min': round(statistics.median(mins), 2) if mins else None,
            'avg_min': round(sum(mins) / len(mins), 2) if mins else None,
            'over5': sum(m > 5 for m in mins), 'over10': sum(m > 10 for m in mins),
            'plan_ready': len(pr), 'plan_ready_all_files': len(pr_all), 'plan_ready_noncanonical': len(pr_all)-len(pr), 'plan_ready_noncanonical_ids': sorted(set(pr_all)-set(pr))[:20], 'plan_ready_universe_note': f'plan_ready = unit-universe beats ({len(_canon)}, UNITS.md + locked transcripts, point beats included); all-files = {len(pr_all)}; noncanonical (alias/folded files, not beats) = {sorted(set(pr_all)-set(pr))[:20]}', 'json_writes_since_1201': len(jw_after), 'json_writes_jobs': jw_after,
            'json_writes_before_rule': len(jw_all) - len(jw_after),
            'last_jobs': last, 'last_jobs_minutes_missing': sum(1 for x in last if x['minutes'] is None), 'last_jobs_minutes_note': 'minutes blank in STATS.csv for these rows — no duration recorded, not 0', 'columns': cols,
            'noema': nfile,  # v9: from STATS-NOEMA.csv (STATS.csv is context-loop only)
            'noema_in_stats_csv': len(nrows),
            'noema_file': nfile,
            'latest_line': headline, 'latest_line_age_min': headline_age, 'latest_line_stale': bool(headline_age is not None and headline_age > 30), 'latest_line_note': ('STATS_LATEST.md stale — headline withheld, not current' if headline_age is not None and headline_age > 30 else None),
            '_rows': rows, '_rev': rev,
            'source': src(f, {'also': 'context/STATS_LATEST.md' + (' ' + hmd(mtime(fl)) if os.path.exists(fl) else ' (missing)')})}

# ---------------- beats ----------------
def beats(jl, sx):
    # v100 (Hadi 01:40): universe = unitmap (UNITS.md + locked transcripts + BEAT_IDS aliases), grouped by
    # unit in locked order. Was final_script.json (old ChatGPT letter ids, 124, flat) — 75a/94a-j shown,
    # B035.1/B049.1/B059.1/B068.1 missing.
    import unitmap as UM
    um = UM.build()
    _errs = UM.self_test(um)
    ids = um['beats']
    rows = sx.get('_rows', []) if isinstance(sx, dict) else []
    rev = sx.get('_rev', []) if isinstance(sx, dict) else []
    jdone = set(jl.get('_done_beats', [])) if isinstance(jl, dict) else set()
    jrun = set(jl.get('_running_beats', [])) if isinstance(jl, dict) else set()
    _c = lambda b: UM.canon(b or '')[0]
    wdone = {_c(r['beat']) for r in rows} | {_c(b) for b in jdone}
    revd = {_c(r['beat']) for r in rev}
    jrun = {_c(b) for b in jrun}
    ready = {_c(b) for b in _computed_ready()}
    st = {}; tally = [0] * 5
    for b in ids:
        s_ = 4 if b in ready else 3 if b in revd else 2 if b in wdone else 1 if os.path.exists(f'{C}/{b}.md') else 0
        tally[s_] += 1; st[b] = s_
    out = []; units_out = []; _stale = []; _desc_ahead = []; _bare_future = []
    for u in um['units']:
        ub = []
        for b in u['beats']:
            if b.get('hinge'):
                continue
            e = {'id': b['id'], 's': st[b['id']], 'run': b['id'] in jrun, 'unit': u['n']}
            if b.get('versions'): e['v'] = b['versions']
            if b.get('part'): e['part'] = b['part']
            out.append(e); ub.append(b['id'])
        _chips=list(u['chips'])
        # v141: letter versions (v6b) + same-version rebuilds (sha) escaped the v139 guard:
        # U05 v6b 22:36 and U04 v7 sha c6465cef->07c75993 read chip_stale=[] beside stale chips.
        _files=[]
        for _p in glob.glob(f"{C}/units/{u['file']}/*storyboard-v*.pdf"):
            _m=re.search(r'storyboard-v(\d+)([a-z]?)\.pdf$',os.path.basename(_p))
            if _m: _files.append(((int(_m.group(1)),_m.group(2)),os.path.getmtime(_p),_p))
        _chipm=re.findall(r'PDF v(\d+)([a-z]?)',' '.join(_chips))
        _chipv=max(((int(a),b) for a,b in _chipm),default=None)
        if _files and _chipv:
            _dv,_dm,_dp=max(_files)
            _sha=re.search(r'sha ([0-9a-f]{8})',' '.join(_chips))
            _disksha=None
            if _sha and _dv==_chipv:
                import hashlib; _disksha=hashlib.sha256(open(_dp,'rb').read()).hexdigest()[:8]
            if _dv>_chipv or (_disksha and _disksha!=_sha.group(1)):
                _stale.append({'unit':u['n'],'chip_v':f"v{_chipv[0]}{_chipv[1]}",'disk_v':f"v{_dv[0]}{_dv[1]}",'disk_sha':_disksha})
                _chips.append(f"chip stale: PDF v{_dv[0]}{_dv[1]} on disk")
        # v156: desc_v(N+1) on disk with no PDF yet = next version in
        # progress, invisible beside the PDF vN chip (U07 desc_v5 09:30).
        _descs=[int(m.group(1)) for _p in glob.glob(f"{C}/units/{u['file']}/desc_v*.json") for m in [re.search(r'desc_v(\d+)\.json$',os.path.basename(_p))] if m]
        if _descs and _chipv and max(_descs)>_chipv[0]:
            _desc_ahead.append({'unit':u['n'],'desc_v':max(_descs),'pdf_v':_chipv[0]})
            _chips.append(f"desc v{max(_descs)} in progress — no PDF v{max(_descs)} yet")
        _bf=_chip_bare_future(_chips,NOW)
        if _bf:
            _bare_future.append({'unit':u['n'],'times':_bf})
            _chips.append(f"chip time {'/'.join(_bf)} undated — date owed")
        units_out.append({'n': u['n'], 'label': u['label'], 'file': u['file'], 'title': u['title'], 'state': u['state'],
                          'chips': _chips, 'beats': ub, 'beat_source': u['beat_source'],
                          'plan_ready': sum(1 for x in ub if st[x] == 4), 'reviewed_or_ready': sum(1 for x in ub if st[x] >= 3)})
    _tally = dict(zip(['none', 'file_only', 'pass_done', 'reviewed', 'plan_ready'], tally))
    return {'beats': out, 'units': units_out, 'tally': _tally, 'reviewed_or_ready': _tally['reviewed'] + _tally['plan_ready'],
            'total': len(ids), 'units_total': um['units_total'], 'units_by_state': um['units_by_state'],
            'folded': um['folded'], 'alias_files': len(um['alias_files']), 'orphan_files': um['orphan_files'],
            'self_test': 'PASS' if not _errs else _errs[:6], 'chip_stale': _stale, 'desc_ahead': _desc_ahead, 'chip_bare_future': _bare_future,
            'tally_note': 'highest state only: reviewed excludes plan-ready; reviewed_or_ready = both',
            'hinge_parts': um.get('hinge_parts', []), 'transcript_lines_total': um.get('transcript_lines_total', len(ids)),
            'universe_note': f"{len(ids)} beats in {um['units_total']} units + {len(um.get('hinge_parts', []))} hinge parts ({', '.join(um.get('hinge_parts', [])) or 'none'}) = {um.get('transcript_lines_total', len(ids))} transcript lines (UNITS.md + locked transcripts; point ids = inserted beats; letters = versions; s1/s2 = parts not beats; {len(um['alias_files'])} old letter files are aliases, not beats; folded {', '.join(um['folded']) or 'none'})",
            'legend': ['none', 'file only', 'pass done', 'reviewed', 'plan-ready'],
            'source': src(CTX_UNITS_MD, {'also': 'units/unit-NN json + TRANSCRIPT_LOCKED.md, BEAT_IDS.md, context/B*.md, STATS.csv, CTX_JOBLIST.md'})}

# ---------------- live film ----------------
def live():
    b = gh('GET', f'/repos/{REPO}/branches/{VIDEO}')
    sha = b['commit']['sha']; cm = b['commit']['commit']
    t = datetime.datetime.fromisoformat(cm['committer']['date'].replace('Z', '+00:00')).astimezone(TZ)
    import gh as G, base64
    # v127: ref={sha} is a cold cache key every live move -> reader-cap 304
    # -> stale head served (4:38 d93aa84 20m after 92288528 4:52.8 landed);
    # ref={VIDEO} is the warm key film_pipeline already reads.
    st, cur = G.call('GET', f'/repos/{REPO}/contents/{ROOT_PATH}?ref={VIDEO}')
    if st != 200: raise RuntimeError(f'root json {st}')
    root = json.loads(base64.b64decode(cur['content']))
    dur = float(root['duration'])
    frags = gh('GET', f'/repos/{REPO}/contents/{FRAG_DIR}?ref={VIDEO}')  # v127 warm key, see root read
    frags = sorted(x['name'] for x in frags if x['name'].endswith('.json'))
    since = (NOW - datetime.timedelta(hours=24)).astimezone(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    cs = gh_all(f'/repos/{REPO}/commits?sha={VIDEO}&since={since}')
    pushes = [d for d in (datetime.datetime.fromisoformat(c['commit']['committer']['date'].replace('Z', '+00:00')).astimezone(TZ) for c in cs) if d >= NOW - datetime.timedelta(hours=24)]  # v33: since-stripping cache can return older commits
    # v25: three-branch model (Hadi 20:24) — live alone reads dead (last push
    # 11:02) while all video work lands on staging muse/sz-next. One cached
    # GET; a staging failure never stales the live panel.
    staging = None
    try:
        sb = gh('GET', f'/repos/{REPO}/branches/muse/sz-next')
        sc = sb['commit']['commit']
        st_ = datetime.datetime.fromisoformat(sc['committer']['date'].replace('Z', '+00:00')).astimezone(TZ)
        staging = {'branch': 'muse/sz-next', 'head': sb['commit']['sha'][:7], 'head_time': hm(st_),
                   'head_msg': sc['message'].split(chr(10))[0][:90],
                   'last_push_min_ago': round((NOW - st_).total_seconds() / 60)}
    except Exception as e:
        staging = {'branch': 'muse/sz-next', 'error': f'{type(e).__name__}: {e}'}
    # v32 SOURCE-ALIVE: stage LOG claimed batches on muse/sz-next to 23:38
    # while the GitHub head was still 22:58 b84ecff — surface the mismatch
    # instead of presenting the old head as current staging truth.
    try:
        _sl = os.path.normpath(os.path.join(OUTDIR, '..', 'stage', 'LOG.md'))
        _batches = re.findall(r'- (\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}) BATCH ([0-9a-f]+) on muse/sz-next', open(_sl).read())
        if _batches and isinstance(staging, dict) and staging.get('head'):
            _bt, _bh = _batches[-1]
            staging['stage_log_head'] = _bh; staging['stage_log_time'] = _bt[11:16]
            staging['head_mismatch'] = not _bh.startswith(staging['head']) and not staging['head'].startswith(_bh)
            if staging['head_mismatch']:
                # v33 (L-026): the GitHub head may be a 30-min cache hit while
                # staging moved (00:37: cached 800e545 00:03 vs stage log
                # 06ed8e6 00:33, which WAS the live head). One forced fresh
                # read before declaring a mismatch; reader-cap failure =
                # unverified, not a proven mismatch.
                try:
                    _k = f'/repos/{REPO}/branches/muse/sz-next'
                    _GH_CACHE.pop(_k, None)
                    # v64: the forced recheck read /branches and still got 95b2218 at 12:50
                    # while git/ref said 2b89d5e (landed 12:37:55). Recheck through the ref.
                    _rk = f'/repos/{REPO}/git/ref/heads/muse/sz-next'
                    _GH_CACHE.pop(_rk, None)
                    _rs = gh('GET', _rk)['object']['sha']
                    _sc = gh('GET', f'/repos/{REPO}/git/commits/{_rs}')
                    _sb = {'commit': {'sha': _rs, 'commit': _sc}}; _sc = _sb['commit']['commit']
                    _st = datetime.datetime.fromisoformat(_sc['committer']['date'].replace('Z', '+00:00')).astimezone(TZ)
                    staging.update({'head': _sb['commit']['sha'][:7], 'head_time': hm(_st),
                                    'head_msg': _sc['message'].split(chr(10))[0][:90],
                                    'last_push_min_ago': round((NOW - _st).total_seconds() / 60),
                                    'head_rechecked': hm(NOW)})
                    staging['head_mismatch'] = not _bh.startswith(staging['head']) and not staging['head'].startswith(_bh)
                except Exception as _e:
                    staging['head_mismatch'] = False
                    staging['mismatch_unverified'] = f'stage log {_bh} at {_bt[11:16]} vs cached GitHub head {staging["head"]} — fresh read failed ({_e}); not proven'
            # v66b (flag 0843-1, 13:10): stage_writer.py logs BATCH only after PATCH
            # refs/heads/muse/sz-next returned 200, so a newer log batch IS on GitHub;
            # the recheck at 13:08 got 2b89d5e from the ghbudget reader-cap cache while
            # git/ref was 4378c59 -> cd9739e. Newer proven batch wins, no extra call.
            if (staging.get('head_mismatch') or staging.get('mismatch_unverified')) and _bt[11:16] > (staging.get('head_time') or ''):
                _bdt = datetime.datetime.strptime(_bt, '%Y-%m-%d %H:%M:%S').replace(tzinfo=TZ)
                staging.update({'github_read_head': staging['head'], 'github_read_time': staging.get('head_time'),
                                'head': _bh, 'head_time': _bt[11:16], 'head_msg': f'stage LOG BATCH {_bh} (PATCH 200 proven)',
                                'last_push_min_ago': round((NOW - _bdt).total_seconds() / 60),
                                'head_mismatch': False, 'mismatch_unverified': None, 'head_source': 'stage/LOG.md BATCH (written only after ref PATCH 200); GitHub read was a reader-cap cache'})
            if staging['head_mismatch']:
                staging['mismatch_note'] = f"stage log batch {_bh} at {_bt[11:16]} not on GitHub head {staging['head']} ({staging.get('head_time')})"
    except Exception:
        pass
    _hs = _GH_STALE_SERVED.get(f'/repos/{REPO}/branches/{VIDEO}')
    return {'staging': staging, 'head_read_stale_s': _hs, 'head_note': (f'head {sha[:7]} served from cache {_hs}s old on reader-cap 304 — live may have moved, not current' if _hs else None), 'head': sha[:7], 'head_time': hm(t), 'head_date': t.strftime('%m-%d'), 'head_msg': cm['message'].split('\n')[0][:90],
            'film_seconds': round(dur, 1), 'film_len': (('%d:%04.1f' % (int(dur)//60, dur % 60)) if abs(dur-round(dur))>0.05 else '%d:%02d' % (int(dur)//60, int(dur)%60)),
            'fragments': frags, 'pushes_24h': len(pushes),
            'pushes_3h': sum(p > NOW - datetime.timedelta(hours=3) for p in pushes),
            'last_push_min_ago': round((NOW - max(pushes + [t])).total_seconds() / 60),  # v131: never older than head commit (120m beside head 47m); v60 age-from-head when no pushes
            'pushes_note': ('branch pushes incl. HQ commits, not film changes; film last changed is film_pipeline.live_film_changed' if pushes else 'no live push in 24h window; last_push_min_ago = head commit age'),
            'source': {'file': f'GitHub {VIDEO} head + {ROOT_PATH.split("/")[-1]} "duration"', 'read_at': hm(NOW)}}

# ---------------- activity (TIMINGS.md + AGENT_LOG.md) ----------------
TRE = r'(\d{1,2}:\d{2}(?::\d{2})?)'
def parse_logs():
    files = [POL + '/TIMINGS.md', POL + '/tldr/AGENT_LOG.md']
    iv = []; starts = {}
    def mk(date, t):
        h, m, *s = [int(x) for x in t.split(':')]
        if h > 23 or m > 59: raise ValueError('not a clock time')
        return datetime.datetime(date.year, date.month, date.day, h, m, s[0] if s else 0, tzinfo=TZ)
    keyre = re.compile(r'\b([A-Z][A-Z0-9]*(?:-[A-Za-z0-9]+)+|[0-9a-f]{8}|sub-[0-9a-f]{8}|ctx-[a-z0-9-]+)\b')
    for f in files:
        date = None
        for l in open(f, errors='replace'):
          try:
            if not l.strip(): continue
            md = re.search(r'(?:2026-)?12-(\d{2})\b', l)
            if md: date = datetime.date(2026, 12, int(md.group(1)))
            if date is None: continue
            loose = bool(re.match(r'^\|?\s*\d{2}:\d{2}:\d{2}\b', l.strip()))
            if not md and not (f.endswith('AGENT_LOG.md') and loose): continue
            # agent table: | id | desc | 2026-12-11 hh:mm:ss | 2026-12-11 hh:mm:ss |
            dts = re.findall(r'(2026-12-\d{2}) (\d{2}:\d{2}:\d{2})', l)
            km = keyre.search(l.replace(str(date), ''))
            key = km.group(1) if km else l.strip()[:30]
            if len(dts) >= 2:
                a = datetime.datetime.fromisoformat(f'{dts[0][0]} {dts[0][1]}').replace(tzinfo=TZ)
                b = datetime.datetime.fromisoformat(f'{dts[1][0]} {dts[1][1]}').replace(tzinfo=TZ)
                if b >= a: iv.append((key, a, b)); continue
            body = re.sub(r'(?:2026-)?12-\d{2}', '', l)
            rng = re.search(TRE + r'\s*(?:–|—|-|→|->|to)\s*' + TRE, body)
            if rng:
                a = mk(date, rng.group(1)); b = mk(date, rng.group(2))
                if b < a: b += datetime.timedelta(days=1)
                if (b - a).total_seconds() < 6 * 3600: iv.append((key, a, b))
                continue
            m2 = re.search(r'end\s+' + TRE + r'\s*\(start\s+' + TRE, body)
            if m2:
                b = mk(date, m2.group(1)); a = mk(date, m2.group(2)); iv.append((key, a, b)); continue
            ts = re.findall(TRE, body)
            if not ts: continue
            low = l.lower()
            if re.search(r'\b(end|finish|finished|done|killed|cancel)', low) and not re.search(r'\bstart', low):
                b = mk(date, ts[-1] if len(ts) == 1 else ts[0])
                a = starts.pop(key, None)
                if a and b >= a and (b - a).total_seconds() < 6 * 3600: iv.append((key, a, b))
            elif re.search(r'\b(start|started|spawn)', low):
                starts[key] = mk(date, ts[0])
          except ValueError:
            continue
    # dedupe: same key, starts within 90 s
    iv.sort(key=lambda x: (x[0], x[1])); ded = []
    for k, a, b in iv:
        if ded and ded[-1][0] == k and abs((a - ded[-1][1]).total_seconds()) < 90:
            if b > ded[-1][2]: ded[-1] = (k, ded[-1][1], b)
            continue
        ded.append((k, a, b))
    open_starts = {k: a for k, a in starts.items() if NOW - a < datetime.timedelta(minutes=30)}
    return ded, open_starts

def activity():
    iv, open_starts = parse_logs()
    def win(h):
        lo = NOW - datetime.timedelta(hours=h)
        ended = [(k, a, b) for k, a, b in iv if lo <= b <= NOW]
        durs = [(b - a).total_seconds() / 60 for k, a, b in ended]
        busy = sum(max(0, (min(b, NOW) - max(a, lo)).total_seconds()) for k, a, b in iv if b > lo and a < NOW)
        return {'jobs': len(ended),
                'median_min': round(statistics.median(durs), 1) if durs else None,
                'avg_min': round(sum(durs) / len(durs), 1) if durs else None,
                'over5': sum(d > 5 for d in durs), 'over10': sum(d > 10 for d in durs),
                'avg_agents': round(busy / (h * 3600), 2),
                'wasted_h': round(sum(max(0, d - 5) for d in durs) / 60, 1)}
    hours = []
    for i in range(23, -1, -1):
        lo = (NOW - datetime.timedelta(hours=i)).replace(minute=0, second=0, microsecond=0); hi = lo + datetime.timedelta(hours=1)
        ended = [(b - a).total_seconds() / 60 for k, a, b in iv if lo <= b < hi]
        hours.append({'h': lo.strftime('%H'), 'ok': sum(d <= 5 for d in ended), 'slow': sum(5 < d <= 10 for d in ended), 'over10': sum(d > 10 for d in ended)})
    # v31 (Hadi 23:10 screenshot "what is this?"): the hourly chart read the
    # activity logs, which stopped at ~15:00, so it showed throughput dying
    # while agent records show 236/254 finished at 21h/22h. Hours now come
    # from spawns.json 'hr|<epoch>' rows (agent.subagent_spawns completed_at).
    try:
        _hr = {}
        for r in json.load(open(OUTDIR + '/spawns.json')).get('rows', []):
            w = str(r.get('win') or '')
            if w.startswith('hr|'):
                _hr[datetime.datetime.fromtimestamp(int(w[3:]), TZ).strftime('%H')] = r
        if _hr:
            for hh in hours:
                r = _hr.get(hh['h']) or {}
                f, o5, o10 = r.get('finished') or 0, r.get('over5') or 0, r.get('over10') or 0
                hh.update({'ok': max(0, f - o5), 'slow': max(0, o5 - o10), 'over10': o10, 'src': 'agents'})
    except Exception:
        pass
    # v24: the logs stopped updating (TIMINGS.md last write 18:55, AGENT_LOG.md
    # 14:56 — the dispatcher does not log there), so the windows undercount
    # badly (h3 = 3 jobs vs agents 3h = 253 finished). Flag it stale instead of
    # presenting 3 as the truth; the live counts live in the agents panel.
    # Exact fix (BACKLOG): activity windows from spawns.json per-job durations.
    log_changed = max(mtime(POL + '/TIMINGS.md'), mtime(POL + '/tldr/AGENT_LOG.md'))
    log_age = max(0, round((NOW - log_changed).total_seconds() / 60))  # v124
    log_stale = log_age > 15
    # v28: a TIMINGS.md touch (learning loop) cleared stale while windows
    # still undercounted 100x (h3 2 vs agents 371). Stale also when agent
    # records finished far more in 3 h than the logs contain.
    try:
        _aw3 = next(r for r in json.load(open(OUTDIR + '/spawns.json')).get('rows', []) if r.get('win') == '3h')
        if (_aw3.get('finished') or 0) > max(20, 5 * win(3)['jobs']):
            log_stale = True
    except Exception:
        pass
    m5, h3, h24 = win(5 / 60), win(3), win(24)
    log_windows = None
    if log_stale:
        # v28: stale log windows contradicted agents panel 100x (h3 2 vs 356
        # finished). Headline windows now come from spawns.json agent records;
        # log windows kept one level deep for audit.
        try:
            aw = {r.get('win'): r for r in json.load(open(OUTDIR + '/spawns.json')).get('rows', [])}
            # v68: median/avg/wasted read null beside 155 finished (13:37) though
            # spawns job| rows carry created/completed. Durations = completed
            # spawns ending in window (job| capped at last 50 (v84: db 200-row cap, trend buckets ride along), n labelled).
            _jd = []
            for r in json.load(open(OUTDIR + '/spawns.json')).get('rows', []):
                w_ = str(r.get('win', ''))
                if w_.startswith('job|'):
                    _p = w_.split('|', 5)
                    if len(_p) > 4 and _p[4] == 'completed':
                        _jd.append((int(_p[3]), (int(_p[3]) - int(_p[2])) / 60))
            def awin(key, old, win_min):
                w = aw.get(key) or {}
                if w.get('finished') is None: return old
                _ds = [d for e, d in _jd if e > NOW.timestamp() - win_min * 60]
                return {'jobs': w.get('finished'),
                        'median_min': round(statistics.median(_ds), 1) if _ds else None,
                        'avg_min': round(sum(_ds) / len(_ds), 1) if _ds else None,
                        'durations_n': len(_ds),
                        'durations_note': f'median/avg/wasted from {len(_ds)} completed spawns ending in window (job| last-50 cap)' if _ds else 'no completed spawn durations in window',
                        'over5': w.get('over5'), 'over10': w.get('over10'),
                        'avg_agents': round((w.get('agent_min') or 0) / win_min, 2),
                        'wasted_h': round(sum(max(0, d - 5) for d in _ds) / 60, 1) if _ds else None,
                        'failed_killed': w.get('failed_killed'), 'running': w.get('running')}
            log_windows = {'m5': m5, 'h3': h3, 'h24': h24}
            m5, h3, h24 = awin('5m', m5, 5), awin('3h', h3, 180), awin('24h', h24, 1440)
        except Exception:
            pass
    _sq_age = max(0, round((NOW - _SPAWNS_Q).total_seconds() / 60)) if _SPAWNS_Q else None  # v72/v124
    return {'m5': m5, 'h3': h3, 'h24': h24, 'log_windows': log_windows, 'hours': hours,
            'spawns_age_min': _sq_age, 'spawns_queried_at': hm(_SPAWNS_Q) if _SPAWNS_Q else None,
            'm5_stale': bool(_sq_age is not None and _sq_age > 5),
            'm5_note': (f"m5 window ended at spawns query {hm(_SPAWNS_Q)} ({_sq_age} min ago), not at snapshot time" if _sq_age is not None and _sq_age > 5 else None),
            'started_not_ended_30m': len(open_starts),
            'note': 'jobs = agents finished in window (spawns.json) when logs stale; median/avg/wasted from completed spawn durations (n labelled)' if log_windows else 'jobs = log rows with a start and an end; finished in window',
            # v30: headline windows are fresh from spawns.json when log_windows
            # is set; stale=True made the page pill the fresh numbers amber.
            'stale': log_stale and not log_windows, 'log_stale': log_stale,
            'headline_source': 'spawns.json' if log_windows else 'logs',
            'stale_since': hmd(log_changed) if log_stale else None,
            'stale_reason': 'log windows undercount vs agent records — headline windows from spawns.json, log windows in log_windows' if log_stale else None,
            'source': {'file': 'agent records (spawns.json) headline + TIMINGS.md/AGENT_LOG.md log_windows' if log_windows else 'TIMINGS.md + tldr/AGENT_LOG.md', 'read_at': hm(NOW),
                       'file_changed': hmd(log_changed)}}
# ---------------- stretch board ----------------
def stretch(lv, bt, jl):
    # v100: rows = real units (unitmap via beats panel), not b001-005 number groups (old ChatGPT stretches,
    # Hadi 01:40: dashboard not grouped by the unit category). Live = a live fragment covers the unit's beats.
    live_frags = lv.get('fragments') if isinstance(lv, dict) and 'fragments' in lv else None
    bstate = {b['id']: b for b in bt.get('beats', [])} if isinstance(bt, dict) else {}
    fr = []; unit_frags = set()
    for fn in (live_frags or []):
        m = re.match(r'b(\d{3})-(\d{3})\.json', fn)
        if m: fr.append((int(m.group(1)), int(m.group(2))))
        m2 = re.match(r'unit-(\d+)\.json', fn)  # v151: unit-04..14 frags were invisible -> live=false U4-U14
        if m2: unit_frags.add(int(m2.group(1)))
    _n = lambda i: int(re.match(r'B(\d+)', i).group(1))
    verify_dir = P + '/verify'
    rows = []
    for u in (bt.get('units') or []) if isinstance(bt, dict) else []:
        gb = u['beats']
        ss = [bstate[i]['s'] for i in gb if i in bstate]
        run = any(bstate[i].get('run') for i in gb if i in bstate)
        obs = 'done' if ss and min(ss) >= 2 else 'partial' if (run or (ss and max(ss) >= 2)) else 'missing'
        tx = 'done' if u['state'] in ('approved', 'locked') else 'partial' if u['state'] == 'proposed' else 'missing'
        nlive = len(gb) if u.get('n') in unit_frags else sum(1 for i in gb if any(a <= _n(i) <= z for a, z in fr))  # v151 point beats count when base in frag range
        ex = 'done' if gb and nlive == len(gb) else 'partial' if nlive else 'missing'
        ver = 'done' if any(glob.glob(f'{verify_dir}/*{i.lower()}*') for i in gb[:1]) else 'missing'
        ok = 'done' if u['state'] == 'approved' else 'partial' if 'visuals stamped' in u.get('chips', []) else 'missing'
        rows.append({'group': u['label'], 'title': u['title'], 'state': u['state'], 'beats': len(gb), 'beat_ids': list(gb), 'live_beats': nlive,
                     'live': ex == 'done', 'stages': {'transcript': tx, 'observe': obs, 'execute': ex, 'verify': ver, 'hadi': ok}})
    return {'rows': rows, 'stages': ['Transcript', 'Observe', 'Live', 'Verify', 'Hadi OK'],
            'rules': 'rows = units (UNITS.md + locked transcripts) · Transcript = locked/approved (partial = proposed) · Observe = every beat has a context pass · Live = live fragments cover every beat (bNNN-NNN ranges + unit-NN.json frags; point beats count with their base beat) · Verify = plans/verify sheet · Hadi OK = unit approved (partial = visuals stamped)',
            'source': {'file': 'beats.units (unitmap) + live fragments + plans/verify + unit_events.json', 'read_at': hm(NOW)}}

# ---------------- Noema ----------------
def noema(jl, sx):
    NQ = POL + '/hq/noema'
    pull = subprocess.run(['bash', NQ + '/pull_hq.sh'], capture_output=True, text=True, timeout=20)  # v28: 90 s cap alone blew the 120 s refresh budget
    pulled_ok = pull.returncode == 0 and os.path.exists(NQ + '/drive_fresh.json') and mtime(NQ + '/drive_fresh.json') > NOW - datetime.timedelta(minutes=3)
    if not os.path.exists(NQ + '/drive_fresh.json'):
        # v51: pull_hq.sh rm's drive_fresh.json first, so a concurrent pull or a
        # failed fetch left collect.py crashing the whole noema panel
        # (05:43 run ok=false FileNotFoundError). Retry once, then fall back to
        # the local HQ.json copy with pulled_fresh=false instead of no panel.
        pull = subprocess.run(['bash', NQ + '/pull_hq.sh'], capture_output=True, text=True, timeout=20)
        pulled_ok = pull.returncode == 0 and os.path.exists(NQ + '/drive_fresh.json')
    _hqf = NQ + '/drive_fresh.json' if os.path.exists(NQ + '/drive_fresh.json') else NQ + '/HQ.json'
    try:
        hq = json.load(open(_hqf))
    except (FileNotFoundError, json.JSONDecodeError):
        # v127: concurrent pull_hq rm'd drive_fresh between exists and open
        # (14:21 ok=false, panel stale-served) — fall back, never crash panel.
        _hqf = NQ + '/HQ.json'; pulled_ok = False
        hq = json.load(open(_hqf))
    msgs = hq.get('messages', hq) if isinstance(hq, dict) else hq
    isn = lambda x: str(x.get('from', '')).lower().startswith('noema')
    nm = [x for x in msgs if isn(x)]; rm = [x for x in msgs if not isn(x)]
    today = NOW.strftime('%Y-%m-%d')
    nl = nm[-1] if nm else {}; rl = rm[-1] if rm else {}
    # v6: order by list position, not 'at' — Ravi replies (e.g. r-018) carry no
    # timestamp, and comparing '' against a timestamp wrongly cleared waiting.
    waiting = bool(msgs) and not isn(msgs[-1])
    last_hour_noema = sum(1 for x in nm if str(x.get('at', '')).startswith(today) and str(x.get('at', ''))[11:16] >= (NOW - datetime.timedelta(hours=1)).strftime('%H:%M'))
    # v22: the Drive HQ pull above succeeded — a GitHub 403 must not throw it
    # away with the whole panel. GitHub-derived fields fall back to the last
    # good Noema panel (stale-flagged); only they go stale, Drive stays fresh.
    gh_error = None; gh_stale = False; gh_stale_since = None; sj_truncated = None
    mirror = {}; mirror_ok = None; ncom = None; branches = []; jn = None; jr = None
    try:
        import gh as G
        for label, p in [('CTX.md', 'section-zero/jobs/plans/playbooks/CTX.md'),
                         ('CTX_JOBLIST.md', 'section-zero/jobs/plans/CTX_JOBLIST.md'),
                         ('DIRECTION.md', 'section-zero/jobs/plans/context/DIRECTION.md'),
                         ('B036.json', 'section-zero/jobs/plans/context/B036.json')]:
            try:
                st, _ = G.call('GET', f'/repos/{REPO}/contents/{p}?ref=muse/sz-jobs')
                mirror[label] = (st == 200)
            except Exception:
                mirror[label] = None
        mirror_ok = mirror.get('CTX.md') and mirror.get('CTX_JOBLIST.md') and mirror.get('DIRECTION.md')
        # commits: Noema branches ahead of video branch (today), sz-jobs commits mentioning noema
        since = NOW.replace(hour=0, minute=0, second=0).astimezone(datetime.timezone.utc)
        refs = gh('GET', f'/repos/{REPO}/git/matching-refs/heads/muse/sz-')
        nb = [r['ref'][11:] for r in refs if 'noema' in r['ref']]
        ncom = 0; branches = []
        for b in nb:
            # v24: one uncomparable branch must not kill the panel — muse/sz-noema-ctx
            # shares no history with the video branch, so its compare 404s forever
            # ("No common ancestor"). Record it per branch and keep the rest.
            try:
                cmp_ = gh('GET', f'/repos/{REPO}/compare/{VIDEO}...{b}')
            except Exception as ce:
                branches.append({'branch': b, 'ahead_today': None, 'ahead': None, 'error': str(ce)[:120]})
                continue
            cs = [c for c in cmp_.get('commits', []) if datetime.datetime.fromisoformat(c['commit']['committer']['date'].replace('Z', '+00:00')) >= since]
            ncom += len(cs); branches.append({'branch': b, 'ahead_today': len(cs), 'ahead': cmp_.get('ahead_by')})
        jobs = gh_all(f'/repos/{REPO}/commits?sha=muse/sz-jobs&since={since.strftime("%Y-%m-%dT%H:%M:%SZ")}')
        # v33 (L-035): Noema's non-ledger heads (a426f41, b971208) carry her
        # as author, not always 'noema' in the message — count author too.
        def _is_noema(c):
            return ('noema' in c['commit']['message'].lower()
                    or 'noema' in str((c.get('author') or {}).get('login', '')).lower()
                    or 'noema' in str(c['commit'].get('author', {}).get('name', '')).lower())
        # v33: ghbudget's cache key drops since=, so the returned list can
        # predate the window (00:41: 'today' list reached back to 22:49
        # yesterday, 1000 capped). Filter by commit date locally; never
        # trust the server window through a since-stripping cache.
        jobs = [c for c in jobs if datetime.datetime.fromisoformat(c['commit']['committer']['date'].replace('Z', '+00:00')) >= since]
        jn = sum(_is_noema(c) for c in jobs)
        jr = len(jobs) - jn
        # v33 (L-030): gh_all caps at 10 pages x 100 — a capped list is a
        # lower bound, never an exact 'today' count.
        sj_truncated = len(jobs) >= 1000  # after date filter; cap hit inside window
    except Exception as e:
        gh_error = f'{type(e).__name__}: {e}'
        # v24: only a quota error blocks GitHub for everyone — a 404 (or any
        # other per-call failure) must not write gh_403_until and stale live/tree
        # for 30 min. Fall back to last good for the GitHub fields only.
        if '403' in str(e) or '429' in str(e):
            mark_gh_blocked()
        lg = load_last_good().get('noema') or {}
        lg_at = load_last_good().get('generated_at')
        if isinstance(lg, dict) and 'error' not in lg:
            mirror = lg.get('mirror') or {}; mirror_ok = lg.get('mirror_ok')
            ncom = lg.get('branch_commits_today'); branches = lg.get('branches') or []
            sj = lg.get('szjobs_commits_today') or {}
            jn = sj.get('noema'); jr = sj.get('ravi')
            gh_stale = True
            # v24: stale_since is when THIS panel was last verified fresh, not
            # the last-good file's write time (which any fresh panel re-stamps).
            gh_stale_since = (load_last_good().get('_verified_at') or {}).get('noema') or lg_at
    def parse_at(at):
        # v67: Drive HQ also carries ISO-UTC stamps (codex-20261212-direction-01
        # '2026-12-12T18:12:26Z' = 13:12 EST); space-format-only parsing showed
        # at=18:12, min_ago=null, future_stamp=false — a future time unflagged.
        s = str(at or '').strip()
        if not s: return None
        try:
            if len(s) > 10 and s[10] == 'T':  # not 'T' in s: 'EST' contains T
                t = datetime.datetime.fromisoformat(s.replace('Z', '+00:00'))
                if t.tzinfo is None: t = t.replace(tzinfo=TZ)
                return t.astimezone(TZ)
            return datetime.datetime.strptime(s[:16], '%Y-%m-%d %H:%M').replace(tzinfo=TZ)
        except Exception: return None
    def ago(at):
        # v86: NOW is collect START; panels read over ~60s, so a stamp 1-2m
        # ahead (n-545 21:14 read in collect started 21:13:40) arrived during
        # the collect, not from the future. Same >2m grace workers got in v68.
        # Beyond grace: negative = real future stamp (v35).
        t = parse_at(at)
        if not t: return None
        d = round((NOW - t).total_seconds() / 60)
        return max(0, d)  # v147: future_stamp carries the fault; min_ago never negative
    def future(at):
        # v45: compare minute starts, never rounded ago()<0.
        # v86: >2m ahead only (collect-start clock, see ago()).
        t = parse_at(at)
        return bool(t and t > NOW + datetime.timedelta(minutes=2))
    def at_hm(at):
        t = parse_at(at)
        return t.strftime('%H:%M') if t else (str(at or '')[11:16] or None)
    _gn=_newest_inbox_msg(P+'/hq/inbox_noema','n-'); _gr=_newest_inbox_msg(P+'/hq/inbox_ravi','r-')
    _last={'id': nl.get('id'), 'at': at_hm(nl.get('at')) or '', 'min_ago': ago(nl.get('at')), 'future_stamp': future(nl.get('at')), 'subject': str(nl.get('subject') or '')[:60]}
    if _gn and (not nl.get('at') or _gn[1] > str(nl.get('at'))[:16]):
        _last={'id':_gn[0],'at':_gn[1][11:16],'min_ago':ago(_gn[1]),'future_stamp':future(_gn[1]),'subject':'git inbox_noema'}
    _waiting = bool(_gr and (not _gn or _gr[1]>_gn[1]))
    return {'pulled_fresh': pulled_ok,
            'reports_today': sum(str(x.get('at', '')).startswith(today) for x in nm),
            'asks_today': sum(str(x.get('at', '')).startswith(today) for x in rm),
            'last_from_noema': _last, 'git_inbox_noema': _gn, 'git_inbox_ravi': _gr, 'waiting_on_ravi': bool(_gn and (not _gr or _gn[1]>_gr[1])),
            'future_stamped_msgs': [x.get('id') for x in nm if future(x.get('at'))],
            'last_ask': {'id': rl.get('id'), 'at': at_hm(rl.get('at')), 'at_missing': not rl.get('at'), 'min_ago': ago(rl.get('at')), 'future_stamp': future(rl.get('at')), 'subject': str(rl.get('subject') or '')[:60]},
            'waiting_on_noema': _waiting, 'waiting_rule': 'git inbox: newest r-*.md in inbox_ravi vs newest n-*.md in inbox_noema (v169; Drive HQ legacy)',
            'last_hour_noema': last_hour_noema,
            'mirror': mirror, 'mirror_ok': mirror_ok,
            'github_stale': gh_stale, 'github_stale_since': gh_stale_since, 'github_error': gh_error,
            'mirror_note': 'sz-jobs mirrors plans/ under section-zero/jobs/; B036.json absent by rule (beat .json is a machine copy only)',
            'joblist_rows': None, 'joblist_rows_note': 'n/a by design — CTX_JOBLIST has no Noema rows; her counts are jobfile/stats below',  # v68: bare null read as missing data

            'stats': sx.get('noema_file') if isinstance(sx, dict) else None, 'stats_source': 'plans/context/STATS-NOEMA.csv',
            'branch_commits_today': ncom, 'branches': branches,
            'szjobs_commits_today': {'noema': jn, 'ravi': jr}, 'szjobs_truncated': sj_truncated,
            'szjobs_note': 'first 1000 commits only (page cap) — counts are lower bounds' if sj_truncated else 'author or message names Noema; window since midnight EST',
            'source': {'file': 'hq/noema/drive_fresh.json (Drive HQ, pulled now) + CTX_JOBLIST + STATS + GitHub muse/sz-noema-*, muse/sz-jobs', 'read_at': hm(NOW),
                       'file_changed': hmd(mtime(_hqf))}}

def spawns():
    f = OUTDIR + '/spawns.json'
    d = json.load(open(f))
    q = datetime.datetime.strptime(d['queried_at'], '%Y-%m-%d %H:%M:%S').replace(tzinfo=TZ)
    age = max(0, round((NOW - q).total_seconds() / 60))  # v118: concurrent spawns rewrite mid-collect -> q after NOW -> age -1
    if age > 20: raise RuntimeError(f'spawns.json is {age} min old (stale)')
    secs = {'5m': 300, '3h': 10800, '24h': 86400}
    out = {}
    for r in d['rows']:
        if str(r.get('win', '')) not in secs: continue  # v64: run/hr/job rows carry agent_min=null; one unknown win killed the whole agents panel (12:33 TypeError None*int)
        _am = r.get('agent_min') or 0
        out[r['win']] = {**r, 'agent_min': _am, 'avg_agents': round(_am * 60 / secs[r['win']], 2),
                         'agent_h': round(_am / 60, 1)}
    return {'windows': out, 'age_min': age,
            'source': {'file': 'Muse agent records (spawns.sql -> spawns.json)', 'read_at': hm(NOW), 'file_changed': hmd(q)}}

# swarm definitions = schema from plans/playbooks/CTX.md (labels only, no numbers)
SWARMS = [
 ('C','cut every 0.5 s','beat file: events','observe'),
 ('W','ChatGPT workspace','beat file: proposed','observe'),
 ('H','Hadi chats + Doc','beat file: Hadi','observe'),
 ('L','live film JSON','beat file: stable','observe'),
 ('G','git history','beat file','observe'),
 ('CLK','cut audio','clock','observe'),
 ('STYLE','cut + live','style sheet','observe'),
 ('SOURCE_MAP','ChatGPT folders','source map','observe'),
 ('S','C+W+H notes','beat file: story','condense'),
 ('N','neighbour beats','beat file: style','condense'),
 ('A','neighbours + Hadi','beat file: options','condense'),
 ('CPT','film + script','concept list','condense'),
 ('FIX','beat files','beat files (cleaned)','condense'),
 ('R','beat file claims','checked / wrong','verify'),
 ('REVIEW','job report','stats sheet','verify'),
 ('J','beat file','scene JSON','execute'),
 ('P','live film (rendered frames)','beat file: P events','observe'),
 ('AUD','cut audio + voice files','beat file: AUDIO table','observe'),
 ('ASSET','cut frames','beat file: ASSET inventory','observe'),
 ('HAND','neighbour beats','beat file: HANDOFF','observe'),
 ('W2','beat file (W pass 1)','beat file: verified','observe'),
 ('H2','beat file (H pass 1)','beat file: verified','observe'),
 ('S2','beat file (S pass 1)','beat file: verified','observe'),
 ('N2','beat file (N pass 1)','beat file: verified','observe'),
 ('A2','beat file (A pass 1)','beat file: verified','observe'),
 # v9: from playbooks/CTX.md "v15 FAMILIES CODE + DOC" (13:56)
 ('CODE','ChatGPT code (computer/*.py, glaze/, flower/, pair/, workshop/)','beat file: PICTURE (from code)','observe'),
 ('DOC',"Hadi's Doc (transcript + visual notes, comments)",'beat file: HADI quotes','observe'),
 # v10: Learning STD family (playbooks/STD.md, HQ lease_learn 15:26, rows 2141-2197)
 ('STD','knowledge docs (standards + bands)','beat file: STANDARDS','observe'),
 ('STD-T','knowledge docs (bands)','beat file: STANDARDS TARGETS','observe'),
 # v10: Resource scout family (sz-ctx-resource-scout, rows 2203-2208, 15:52)
 ('RES','VM + Drive + GitHub + chats (uncited sources)','plans/context/RESOURCES.md','observe'),
 # v10: Tools family (Hadi 15:44 git-workplace build, row 2209, done 15:57)
 ('TOOLS','Hadi instruction: git is the workplace','plans/context/jobcommit.py + jobgrowth.py','observe'),
 # v13: pilot context kinds (Hadi 16:05 context-space kinds, rows 2244+, B036-B040)
 # — without labels they fell through to the 'unlabelled' fallback (5 rows)
 ('TXT','cut frames + live film','beat file: on-screen text','observe'),
 ('CAM','cut camera moves + live camera','beat file: camera path','observe'),
 ('MAT','cut frames','beat file: material / colour','observe'),
 ('TRN','cut splices','beat file: transitions','observe'),
 ('AQ','narration questions','beat file: audience question','observe'),
 # v13: INFRA family (GIT-WORKFLOW job, Hadi 15:44 git-workplace rule; in job
 # files only so far, no view row yet — labelled now so it never shows unlabelled)
 ('INFRA','job files + git history','plans/context/GIT_WORKFLOW.md','execute'),
 # v24: ARC family (arc-step tagging jobs, rows 2306+ — showed 'unlabelled')
 ('ARC','Hadi arc skeleton (ARC-1…22)','beat file: ARC tag','observe'),
 # v24: PLAN / EXECUTE / QUEUE families (view swept 19:41, rows 2425+/2660/1821)
 ('PLAN','plan-ready beats + event tables','plans/plan/PLN-*.md','plan'),
 ('EXECUTE','approved plans (PLN-*.md)','parity branch / scene JSON','execute'),
 ('QUEUE','HQ queue + pending rows','triaged queue rows','plan'),
 # v24: CITE family (CTX-CITE-* citation fixes, e.g. B053/B058 wrong cites)
 ('CITE','review verdicts (wrong cites)','beat file: fixed cites','verify'),
 # v25: layered build families (Hadi 20:00 build every beat at once in layers;
 # 20:07 tiers T0 SKEL -> T1 ATOM -> T2 RECIPE) + atomic rail (20:18).
 # 21 families showed 'unlabelled' with stage observe at 20:37.
 ('SKEL','beat context + audio','skeleton beat unit on muse/sz-next (JSON+audio+caption on black)','execute'),
 ('LAYER-ASSETS','skeleton beats','assets layer on muse/sz-next','execute'),
 ('LAYER-CAMERA','skeleton beats','camera layer on muse/sz-next','execute'),
 ('LAYER-PACE','skeleton beats','pace layer on muse/sz-next','execute'),
 ('LAYER-PULSES','skeleton beats','pulses layer on muse/sz-next','execute'),
 ('LAYER-SPACE','skeleton beats','space layer on muse/sz-next','execute'),
 ('RECIPE-HADI',"Hadi direction + B036-B040 recipe",'beat file: plan-ready rows (Hadi)','observe'),
 ('RECIPE-AUDIO','B036-B040 recipe','beat file: plan-ready rows (audio)','observe'),
 ('RECIPE-STYLE','B036-B040 recipe','beat file: plan-ready rows (style)','observe'),
 ('RECIPE-CHATGPT','ChatGPT packages + recipe','beat file: plan-ready rows (ChatGPT)','observe'),
 ('PLAN-ATOM-CAMERA','beat context (camera rows)','one atomic camera change, planned','plan'),
 ('PLAN-ATOM-PULSE','beat context (pulse rows)','one atomic pulse change, planned','plan'),
 ('PLAN-ATOM-SPACE','beat context (space rows)','one atomic space change, planned','plan'),
 ('PLAN-ATOM-TEXT','beat context (text rows)','one atomic text change, planned','plan'),
 ('PLAN-ATOM-TIMING','beat context (timing rows)','one atomic timing change, planned','plan'),
 ('GAP','OPEN gap lines in beat files','DECIDED / NEEDS HADI line (unblocks waiting atoms)','observe'),
 ('LAYERED','Hadi 20:00 layered-build order','recipe + skeleton/layer job rows','plan'),
 ('ADMIN','Hadi branch-model order (20:24)','three-branch model + archive tags','execute'),
 ('DISPATCH','Hadi 20:07 continuous-build order','plans/jobs/QUEUE_TIERS.md','plan'),
 ('LEARN','hourly learning-loop run','knowledge docs + STD rows + HQ report','condense'),
 ('REVIEW-N','Noema job reports (sampled 1-in-3)','stats sheet (Noema sample)','verify'),
 ('CTX','context job files','beat file: context','observe'),
 # v28: TX transcript atoms (Hadi 21:10) showed 124 pending 'unlabelled';
 # ALT-* A/B fork jobs (Hadi 21:29) labelled before they land.
 ('TX','beat transcript line','one wording change or keep + Ravi TTS take','execute'),
 ('ALT-ADD','beat / unit version','new A/B alternative version','execute'),
 ('ALT-SELECT','A/B alternatives','chosen version (default/decided)','execute'),
 ('ALT-MERGE','A/B alternatives','merged version','execute'),
 ('ALT-SEQUENCE','A/B alternatives','both versions in sequence','execute'),
 ('ALT-DROP','A/B alternatives','alternative dropped','execute'),
 # v30: families that landed unlabelled 22:32 (ALT bare, SETUP, SKEL-FIX, VERIFY-SKEL)
 ('ALT','beat / unit version','A/B alternative version','execute'),
 ('SETUP','Hadi setup order','setup job done','execute'),
 ('SKEL-FIX','skeleton beat on muse/sz-next','skeleton fix landed','execute'),
 ('VERIFY-SKEL','skeleton beat','skeleton checked (ear/phone/ASR)','verify'),
 # v32: families landed unlabelled 23:32 (ATOM/OBSERVE/PLANREADY)
 ('ATOM','beat context (existing)','one atomic JSON/asset change on muse/sz-next','execute'),
 ('OBSERVE','cut / code / Hadi sources','beat file context rows','observe'),
 ('PLANREADY','beat context rows','plan-ready gate met / missing rows named','verify'),
 ('CTXREV','context job reports','review verdict in job file','verify'),
 # v33: families landed unlabelled 00:37 (ALLOC/DOCS/GAPCLOSE)
 ('ALLOC','pending job rows','owner split Ravi/Noema applied','plan'),
 ('DOCS','lane output','docs / hub / template files updated','condense'),
 ('GAPCLOSE','open gap lines in beat file','gap lines closed with evidence','observe'),
 # v38: families landed unlabelled 01:37 (HQ/MANIFESTO/TEAMWORK lane rows)
 ('HQ','HQ.json messages','lane job rows / acks','plan'),
 ('MANIFESTO','hourly manifesto run','SOUL/IDENTITY edits','condense'),
 ('TEAMWORK','teamwork audit','parity/audit fixes','verify'),
 ('TOOL','tooling fault','tool fixed + verified','execute'),
 # v39: families landed unlabelled 02:35 (CTX-CLK/CTX-CODE/CTX-TOOLS/SWEEP)
 ('CTX-CLK','cut audio','beat file: clock rows','observe'),
 ('CTX-CODE','ChatGPT code','beat file: PICTURE (from code)','observe'),
 ('CTX-TOOLS','tooling fault','context tool fixed + verified','execute'),
 ('SWEEP','objectively-wrong practice','practice removed everywhere (SWEEP-0135)','condense'),
 # v42: Hadi 03:00 vision + 03:17 unit narration families landed label-owed
 ('VISION','Hadi words (Doc/walkthrough/ARC)','plans/context/VISION.md + beat HADI rows','observe'),
 ('UNIT','cut frames + transcript, one unit','plans/context/UNITS/ unit narrative','execute'),
 # v47: families landed 04:01-04:17 label-owed (rows 6045/6103/6104/6108/6109)
 ('UNITS','cut frames + transcript, all units','plans/context/UNITS.md + unit compartments','execute'),
 ('VERIFY','beat plan/context claims','verdict PASS/FAIL in job file','verify'),
 ('CONDENSE','beat lessons','one checkable rule in playbook','condense'),
 ('XCHK','self-reviewed job artifacts','cross-check verdict in job file','verify'),
 ('ESC','deadline/escalation rows','claimed or re-dated before deadline','plan'),
 ('DESC','unit PDF panels','visual description JSON (desc_vN)','execute'),
 ('UPDF-DESC','unit PDF panels','visual description JSON for unit PDF','execute'),
]

# v9: running agents (spawns.sql emits 'run|<id>|<created>|<prompt>' rows) for ghost checks
_SPAWNS_Q = None
def running_agents():
    global _SPAWNS_Q
    try:
        d = json.load(open(OUTDIR + '/spawns.json'))
        q = datetime.datetime.strptime(d['queried_at'], '%Y-%m-%d %H:%M:%S').replace(tzinfo=TZ)
        _SPAWNS_Q = q
        if (NOW - q).total_seconds() > 20 * 60: return None
        return [str(r['win']).split('|', 3)[3] for r in d['rows'] if str(r.get('win', '')).startswith('run|')]
    except Exception:
        return None

def is_ghost(job, row, agents, since=None):
    # None = unknown (no fresh agent list, or row marked running < 2 min ago: dispatch may still be starting)
    # True = no running Muse agent's task text mentions the job id / row number
    if agents is None: return None
    try:
        h, m = [int(v) for v in str(since).split(':')[:2]]
        _since_dt = NOW.replace(hour=h, minute=m, second=0, microsecond=0)
        if (NOW - _since_dt).total_seconds() < 600: return None  # v122: claimed <10m ago = unknown, side-lane prompt may not name job id yet (10:28 rows read ghost 10:33)
        # v59: spawns.json is queried before the ~2 min collect; a row
        # claimed after that query cannot appear in the agent list, so
        # B094/B094a/B094b/B094c (claimed 10:43-10:47, spawns 10:43)
        # read ghost=4 at 10:48 while dispatcher LOG showed all busy.
        # Claimed at/after query-2min = unknown, never ghost.
        if _SPAWNS_Q is not None and _since_dt >= _SPAWNS_Q - datetime.timedelta(seconds=120): return None
    except Exception: pass
    keys = [k for k in (job, ('row ' + row) if row else None, ('| ' + row + ' |') if row else None) if k]
    return not any(k in p for p in agents for k in keys)

def fam(ps):
    # v7: one row per pass family. The old first-letter rule folded HAND into H,
    # AUD + ASSET into A, and W2/H2/S2/N2/A2 into their pass-1 families — so H
    # showed 373 rows for three families and Hadi's 13:38 "families at 0"
    # question (S/HAND/N/A/W2/H2/S2) could not be read off the dashboard.
    ps = (ps or '').strip().upper()
    if ps.startswith('R-CLOCK'): return 'CLK'
    if ps.startswith('CLK'): return 'CLK'
    if ps.startswith('STD-T'): return 'STD-T'  # v10: STATS pass 'STD-T-b041-045'
    if ps.startswith('STD'): return 'STD'  # v10: STATS pass 'STD-B001' (joblist pass is 'STD')
    if ps.startswith('FIX'): return 'FIX'
    if ps.startswith('CPT'): return 'CPT'
    if ps.startswith('REVIEW-N'): return 'REVIEW-N'  # v25: was folded into REVIEW (330 = 160 + 171 Noema sample)
    if ps.startswith('REVIEW'): return 'REVIEW'
    if ps.startswith('SOURCE_MAP'): return 'SOURCE_MAP'
    if ps.startswith('STYLE'): return 'STYLE'
    if ps in ('G1', 'G2'): return 'G'
    return ps


# v65: per-job-file parse records, cached by (path, mtime_ns, size). The scan,
# jobfile_status and main()'s by_pass loop each re-read all ~5,000 job files;
# now one cached record per file feeds all three, aggregations stay live.
_JF_RECORDS = None
def _dup_fm_keys(fm):
    """v155 L-771: duplicate top-level fm keys manufacture age/status
    (row3118 duplicate stale updated -> oldest 14.0h/SURGE)."""
    seen={}
    for _l in (fm or '').splitlines():
        _m=re.match(r'^([A-Za-z_][\w-]*):',_l)
        if _m: seen[_m.group(1)]=seen.get(_m.group(1),0)+1
    return sorted(k for k,v in seen.items() if v>1)
def _freshest_updated(fm):
    _ups=re.findall(r'^updated:\s*"?([\d-]{10}[ T]\d{2}:\d{2})', fm or '', re.M)
    return max(_ups) if _ups else None
def _parse_job_file(fp):
    rec = {'file': os.path.basename(fp), 'fm_ok': False}
    try:
        t = open(fp, encoding='utf-8', errors='replace').read()
    except Exception:
        return rec
    head = t[:6000]; head12 = t[:1200]
    _i = re.search(r'^id:\s*(\S+)', head12, re.M); _s = re.search(r'^status:\s*(\S+)', head12, re.M)
    rec['s_id'] = _i.group(1) if _i else None
    rec['s_status'] = _s.group(1) if _s else None
    _fam = re.search(r'^family:\s*(\S+)', head, re.M)
    _stt = re.search(r'^status:\s*(\S+)', head, re.M)
    _ow2 = re.search(r'^owner:[ \t]*(\S*)', head, re.M)
    _own2 = (_ow2.group(1).lower() if _ow2 else '')
    _hid = re.search(r'^id:\s*(\S+)', head, re.M)
    rec['head_id'] = _hid.group(1) if _hid else None
    rec['head_fam'] = _fam.group(1) if _fam else None
    rec['head_status'] = _stt.group(1) if _stt else None
    rec['head_owner_key'] = 'ravi' if _own2.startswith('ravi') else 'noema' if _own2 == 'noema' else 'unassigned'
    _hfm = head.split('---\n', 2)[1] if head.startswith('---\n') and len(head.split('---\n', 2)) > 2 else ''
    rec['head_upd_ok'] = bool(re.search(r'^updated:\s*"?[\d-]{10} \d{2}:\d{2}', _hfm, re.M))
    _rm = re.search(r'^review:\n((?:  .*(?:\n|$))+)', _hfm, re.M) if rec['head_upd_ok'] else None
    rec['head_fmv'] = None
    if _rm:
        _ef = re.search(r'^  effective:[ \t]*"?([A-Za-z]+)', _rm.group(1), re.M)
        if _ef and _ef.group(1).lower() in ('yes', 'no', 'true', 'false'):
            rec['head_fmv'] = _ef.group(1).lower()
    _bv2 = re.findall(r'^## REVIEW[^\n]*effective:[ \t]*(yes|no)\b', head, re.M | re.I)
    rec['head_bodyv'] = _bv2[0].lower() if _bv2 else None
    if not t.startswith('---'): return rec
    parts = t.split('---\n', 2)
    if len(parts) < 3: return rec
    fm = parts[1]
    rec['fm_ok'] = True
    st = re.search(r'^status:\s*(\S+)', fm, re.M)
    _fresh_up = _freshest_updated(fm)  # v155 L-771 freshest wins, never first/stale duplicate
    fa = re.search(r'^family:\s*(\S+)', fm, re.M)
    idm = re.search(r'^id:\s*(\S+)', fm, re.M)
    famv = (fa.group(1) if fa else '').strip() or (idm.group(1).split('-')[0] if idm else '?')
    f = fam(famv)
    if famv == 'CTX' and idm:
        f = fam(idm.group(1)[4:].split('-')[0])
    _bv = re.findall(r'^## REVIEW[^\n]*effective:[ \t]*(yes|no)\b', t, re.M | re.I)
    _ow = re.search(r'^owner:[ \t]*(\S*)', fm, re.M)
    _own = (_ow.group(1).lower() if _ow else '')
    _beat = re.search(r'^beat:[ \t]*"?([^"\n]*)', fm, re.M)
    _lane = re.search(r'^lane:[ \t]*"?([^"\n]*)', fm, re.M)
    rm = re.search(r'^review:\n((?:  .*(?:\n|$))+)', fm, re.M)
    _claims = re.findall(r'^claimed (\d{4}-\d{2}-\d{2} \d{2}:\d{2})\b', t, re.M)
    rec['claimed_at'] = max(_claims) if _claims else None  # v91: dispatcher refill appends claimed line, fm updated stays old -> ghost false
    rec.update({'status': (st.group(1) if st else '').strip(),
                'updated': _fresh_up, 'dup_fm_keys': _dup_fm_keys(fm),
                'famv': famv, 'f': f, 'id': idm.group(1) if idm else None,
                'bodyv': _bv[0].lower() if _bv else None,
                'owner_key': 'ravi' if _own.startswith('ravi') else 'noema' if _own == 'noema' else 'unassigned',
                'beat': _beat.group(1).strip() if _beat else None, 'lane': (_lane.group(1).strip().strip('"') if _lane else None),
                'has_review': bool(rm), 'fm_eff': None, 'minutes': None,
                'start': None, 'end': None})
    if rm:
        rb = rm.group(1)
        mm = re.search(r'^  minutes:[ \t]*"?([\d.]+)', rb, re.M)
        ef = re.search(r'^  effective:[ \t]*"?([A-Za-z]+)', rb, re.M)
        if ef and ef.group(1).lower() in ('yes', 'no', 'true', 'false'):
            rec['fm_eff'] = ef.group(1).lower()
            if mm:
                try: rec['minutes'] = float(mm.group(1))
                except Exception: pass
        stt = re.search(r'^  start:[ \t]*"?(\d{2}:\d{2}(?::\d{2})?)', rb, re.M)
        en = re.search(r'^  end:[ \t]*"?(\d{2}:\d{2}(?::\d{2})?)', rb, re.M)
        rec['start'] = stt.group(1) if stt else None
        rec['end'] = en.group(1) if en else None
    return rec

def _job_records():
    global _JF_RECORDS
    if _JF_RECORDS is not None: return _JF_RECORDS
    _JF_RECORDS = [_PC.cached('jobrec', _PC.file_key(fp, (__file__,)), lambda fp=fp: _parse_job_file(fp))  # v91: parser code in key, else new fields never appear for unchanged files
                   for fp in sorted(glob.glob(P + '/jobs/ctx/*.md'))]
    return _JF_RECORDS

_JF_SCAN = None
def jobfile_review_scan():
    # v24: per-family finish/review aggregates from job files (the only state).
    # STATS.csv froze 18:05 while the dispatcher finished ~115 jobs/hr, so swarm
    # speed (finished_last_hour), medians, reviewed/effective and lanes bars all
    # read 0 from STATS. Job files carry the same data: `updated` (finish-ish,
    # same signal origins() already uses for ctx_h) and the review block
    # (minutes/effective/start/end). Reconcile: sum(last_hour) + PLAN-family ==
    # origins ctx_h; reviewed/effective totals == jobstats.py (144/119 at 19:37).
    global _JF_SCAN
    if _JF_SCAN is not None: return _JF_SCAN
    lo = NOW - datetime.timedelta(hours=1)
    per = {}
    bars = []
    owners = {'ravi': 0, 'noema': 0, 'unassigned': 0}
    # v30: ONE live scan is the truth for total/counts/owners/reviewed.
    # Headline counts came from jobstats_cache (up to 7-10 min old) while
    # owners/swarms scanned live files: 22:32 owners summed 3731 vs total
    # 3709 in the same snapshot (✅ fix job from sz-dash-refresh).
    raw_status = {}; meta = {'total': 0, 'reviewed': 0, 'effective': 0, 'wrong': 0,
                             'last_hour': 0, 'by_lane_done_h': {}, 'by_lane_last': {}, 'reviewed_last_hour': 0, 'effective_last_hour': 0, 'last_updated': None, 'running_ids': [], 'running_rows': [],
                             # v42: Versus Ravi column read ALL-owner totals
                             # (done 1428 incl. Noema's, reviewed 699) beside
                             # Noema's subset — per-owner from the same scan.
                             'by_owner': {o: {'total': 0, 'done': 0, 'done_unreviewed': 0, 'partial': 0, 'running': 0,
                                              'reviewed': 0, 'effective': 0}
                                          for o in ('ravi', 'noema', 'unassigned')}}
    for rec in _job_records():  # v65 cached per-file records; aggregation live
        if not rec.get('fm_ok'): continue
        fp = rec['file']; f = rec['f']; status = rec['status']
        _bodyv = rec.get('bodyv')
        _seff = 'done' if status == 'done-unreviewed' and _bodyv else status
        d = per.setdefault(f, {'last_hour': 0, 'mins': [], 'rev': 0, 'eff': 0,
                               'counts': {'done': 0, 'done_unreviewed': 0, 'partial': 0, 'running': 0, 'pending': 0,
                                          'skipped': 0, 'duplicate': 0, 'deferred': 0, 'waiting_context': 0,
                                          'waiting_hadi': 0, 'machine_checked': 0, 'other': 0}})
        # v53: a body '## REVIEW ... effective: yes/no' verdict is a review
        # even when front matter has no review: block (122 rows at 06:38,
        # incl. 26 SKEL rows still status done-unreviewed after Dashboard
        # reviews 3168-3330 — reviewed read 763 and pending_review never
        # fell for work already judged in the file). Last verdict wins.
        # (bodyv from cached record; v53 newest-first, first REVIEW is latest)
        meta['total'] += 1; raw_status[status or '(none)'] = raw_status.get(status or '(none)', 0) + 1
        if status in ('running', 'claimed'): meta['running_ids'].append(rec.get('id') or fp)
        # v25: swarm status counts from job files, not the generated view —
        # the view has no deferred/waiting-context buckets, so SKEL read
        # 86 pending and every LAYER-* 85 pending while most were deferred
        # or waiting on context. Counted before the `updated` gate so a
        # file with no stamp still counts.
        # v54: 'claimed' is not a counts key, so claimed rows fell to 'other'
        # (07:37 swarm running sum 0 beside counts.running 4 / running_now 4).
        _b = ('running' if _seff in ('running', 'claimed') else 'done_unreviewed' if _seff == 'done-unreviewed' else 'machine_checked' if _seff == 'machine-checked'
              else 'waiting_context' if _seff == 'waiting-context' else 'waiting_hadi' if _seff == 'waiting-hadi'
              else 'skipped' if _seff in ('skipped', 'done-skip') or _seff.startswith('skip-')
              else 'duplicate' if _seff.startswith('duplicate')
              else _seff if _seff in d['counts'] else 'other')  # v47: other statuses were folded into pending/waiting
        d['counts'][_b] += 1
        _okey = rec['owner_key']
        owners[_okey] += 1  # v42: ravi-ctxrev/ravi-reviews are Ravi, not unassigned
        _bo = meta['by_owner'][_okey]; _bo['total'] += 1
        if _seff == 'done': _bo['done'] += 1
        elif _seff == 'done-unreviewed': _bo['done_unreviewed'] += 1
        elif status in ('partial', 'done-partial'): _bo['partial'] += 1
        elif status in ('running', 'claimed'): _bo['running'] += 1
        if status in ('running', 'claimed'):
            _cand = [x for x in (rec.get('updated'), rec.get('claimed_at')) if x]
            _since_full = max(_cand) if _cand else None
            _since = re.search(r'(\d{2}:\d{2})', _since_full) if _since_full else None
            meta['running_rows'].append({'row': os.path.splitext(fp)[0],
                                         'beat': rec.get('beat'),
                                         'swarm': f, 'since': (_since.group(1) if _since else None),
                                         'since_full': _since_full, 'fm_updated': rec.get('updated'),
                                         'claimed_at': rec.get('claimed_at'),
                                         'job': rec.get('id') or fp})
        if not rec.get('updated'): continue
        try: upd = datetime.datetime.strptime(rec['updated'].replace('T', ' '), '%Y-%m-%d %H:%M').replace(tzinfo=TZ)
        except Exception: continue
        if upd > NOW: upd = NOW
        if meta['last_updated'] is None or upd > meta['last_updated']: meta['last_updated'] = upd
        if status in ('done', 'done-unreviewed') and upd >= lo:
            d['last_hour'] += 1; meta['last_hour'] += 1
            _ln=(rec.get('lane') or '').strip().lower()
            if _ln:
                meta['by_lane_done_h'][_ln]=meta['by_lane_done_h'].get(_ln,0)+1
                if _ln not in meta['by_lane_last'] or upd>meta['by_lane_last'][_ln]: meta['by_lane_last'][_ln]=upd
        _fmv = rec.get('fm_eff')
        if _fmv is None and _bodyv:  # v53: body verdict, no fm verdict
            d['rev'] += 1; meta['reviewed'] += 1; _bo['reviewed'] += 1
            if upd >= lo: meta['reviewed_last_hour'] += 1
            if _bodyv == 'yes':
                d['eff'] += 1; meta['effective'] += 1; _bo['effective'] += 1
                if upd >= lo: meta['effective_last_hour'] += 1
            else: meta['wrong'] += 1
        if rec.get('has_review'):
            if _fmv:
                d['rev'] += 1; meta['reviewed'] += 1; _bo['reviewed'] += 1
                if upd >= lo: meta['reviewed_last_hour'] += 1
                if _fmv in ('yes', 'true'):
                    d['eff'] += 1; meta['effective'] += 1; _bo['effective'] += 1
                    if upd >= lo: meta['effective_last_hour'] += 1
                else: meta['wrong'] += 1
                if rec.get('minutes') is not None:
                    d['mins'].append(rec['minutes'])
            # lanes bar: only when the file was touched in the last hour too, so
            # a days-old review block never renders as today.
            if upd >= lo:
                def _tt(s_):
                    p = [int(x) for x in s_.split(':')]
                    return NOW.replace(hour=p[0], minute=p[1], second=p[2] if len(p) > 2 else 0, microsecond=0)
                if rec.get('start') and rec.get('end'):
                    try:
                        a_ = _tt(rec['start']); b_ = _tt(rec['end'])
                        if b_ >= lo and b_ <= NOW and b_ >= a_:
                            bars.append({'job': (rec.get('id') or fp), 'swarm': f,
                                         'a': round(max(0, (a_ - lo).total_seconds()) / 60, 2), 'b': round((b_ - lo).total_seconds() / 60, 2),
                                         'state': 'effective' if _fmv == 'yes' else 'done'})
                    except Exception: pass
    meta['statuses'] = raw_status
    _JF_SCAN = (per, bars, owners, meta)
    return _JF_SCAN

def swarms():
    f = P + '/CTX_JOBLIST.md'; sf = C + '/STATS.csv'
    agg = {}
    run_now = []
    for l in read_lines(f):
        if not re.match(r'^\| \d{4}', l): continue
        c = [x.strip() for x in l.split('|')]
        k0 = fam(c[3]); s_ = c[4].lower()
        # v13: same skip-nobeat fix as joblist() — 'skip-*' is skipped, not pending
        k = 'skipped' if s_.startswith('done-skip') or s_.startswith('skip-') else 'done_unreviewed' if s_.startswith('done-unreviewed') else 'partial' if s_.startswith('done-partial') else 'duplicate' if s_.startswith('duplicate-done') else 'done' if s_.startswith('done') else 'running' if s_.startswith('running') else 'pending'
        a = agg.setdefault(k0, {'done': 0, 'done_unreviewed': 0, 'partial': 0, 'running': 0, 'pending': 0, 'skipped': 0, 'duplicate': 0, 'deferred': 0, 'waiting_context': 0, 'waiting_hadi': 0, 'machine_checked': 0, 'other': 0}); a[k] += 1
        if k == 'running':
            m = re.search(r'(\d{1,2}:\d{2})', c[4]); jid = re.search(r'([A-Z][A-Z0-9]*(?:-[A-Za-z0-9]+)+)', c[4])
            # v20: same cross-check as lanes v17 — the view keeps finished jobs
            # as RUNNING for hours while the ctx loop times out; a job whose
            # front matter says done/done-unreviewed/skipped/duplicate is not running.
            if jid and jobfile_status().get(jid.group(1)) in ('done', 'done-unreviewed', 'skipped', 'duplicate'):
                continue
            run_now.append({'row': c[1], 'beat': c[2], 'swarm': k0, 'since': m.group(1) if m else None, 'job': jid.group(1) if jid else None,
                            'ghost': is_ghost(jid.group(1) if jid else None, c[1], AGENTS, m.group(1) if m else None)})
    rows = read_csv(sf)
    one_h = (NOW - datetime.timedelta(hours=1)).strftime('%H:%M:%S')
    per = {}
    for r in rows:
        k0 = fam(r.get('pass'))
        d = per.setdefault(k0, {'n': 0, 'last_hour': 0, 'mins': [], 'eff': 0, 'rev': 0})
        d['n'] += 1
        if hhmmss(r.get('end')) >= one_h: d['last_hour'] += 1
        m = num(r.get('minutes'))
        if m is not None: d['mins'].append(m)
        if (r.get('effective') or '').strip().lower() in ('yes', 'no'):  # v10: verdict = reviewed
            d['rev'] += 1; d['eff'] += (r.get('effective') or '').strip().lower() == 'yes'
    # v24: speed + medians + reviewed/effective come from job files, not STATS.csv
    # (frozen 18:05 — every swarm read finished_last_hour 0 while ~115 jobs/hr
    # finished). STATS `per` below is kept only for the mismatch cross-check.
    jf_per, _jf_bars, _owners, _jf_meta = jobfile_review_scan()
    out = []; dropped_view_only = []
    known = {x[0] for x in SWARMS}
    # v24: include job-file families in the fallback set — a family with job-file
    # activity but no view/STATS row (e.g. LEARN) gets an 'unlabelled' row instead
    # of silently dropping its counts; the sum then reconciles with origins ctx_h.
    def _generic(k):
        # v25: new LAYER-/RECIPE-/PLAN-ATOM- variants label themselves from
        # the family name instead of showing 'unlabelled' for a week.
        for pre, stage, tgt in (('LAYER-', 'execute', 'layer on muse/sz-next'),
                                ('RECIPE-', 'observe', 'beat file: plan-ready rows'),
                                ('PLAN-ATOM-', 'plan', 'one atomic change, planned'),
                                ('EXEC-ATOM', 'execute', 'one atomic change on muse/sz-next'),
                                ('VERIFY-ATOM', 'verify', 'atomic change checked'),
                                ('CTX-', 'observe', 'beat file: context rows')):
            if k.startswith(pre): return (k, k.lower().replace('-', ' ') + ' jobs', tgt, stage)
        return (k, k.lower().replace('-', ' ') + ' jobs', 'new family — label owed in SWARMS', 'observe')
    for k0, srcl, tgt, stage in SWARMS + [_generic(k) for k in sorted(set(agg) | set(per) | set(jf_per)) if k not in known]:
        a = agg.get(k0, {'done': 0, 'done_unreviewed': 0, 'partial': 0, 'running': 0, 'pending': 0, 'skipped': 0, 'duplicate': 0, 'deferred': 0, 'waiting_context': 0, 'waiting_hadi': 0, 'machine_checked': 0, 'other': 0}); d = per.get(k0)
        j = jf_per.get(k0)
        if j and j.get('counts'):
            a = {**a, **j['counts']}  # v25: job-file buckets incl. deferred/waiting
        elif sum(a.values()):
            # v30: view/STATS-only family (no job files = not state since
            # 15:19) inflated sum_total +2 over owners/total at 22:32.
            # Drop from rows/sum, name it deep instead of counting ghosts.
            dropped_view_only.append({'swarm': k0, 'view_total': sum(a.values())}); continue
        tot = sum(a.values())
        if not tot: continue  # v28: QUEUE phantom row total 0
        lh = j['last_hour'] if j else 0
        out.append({'swarm': k0, 'from': srcl, 'to': tgt, 'stage': stage, **a, 'total': tot,
                    'finished_last_hour': lh,
                    'median_min': round(statistics.median(j['mins']), 1) if j and j['mins'] else (round(statistics.median(d['mins']), 1) if d and d['mins'] else None),
                    'effective': j['eff'] if j else (d['eff'] if d else 0), 'reviewed': j['rev'] if j else (d['rev'] if d else 0),
                    'hours_left_at_rate': (round(a['pending'] / lh, 1) if lh else None),
                    'mismatch': ({'joblist_finished': a['done'] + a['done_unreviewed'] + a['partial'], 'stats_reviewed': d['rev'], 'stats_effective': d['eff'],
                                  'why': 'STATS.csv has more reviewed rows than CTX_JOBLIST has done/partial rows for this family'}
                                 if d and d['rev'] > a['done'] + a['done_unreviewed'] + a['partial'] else None),
                    'warning': ('superseded by the 12:00 rule — context never writes scene JSON' if k0 == 'J' and a.get('skipped') else None)})
    # v47: running_now from job files (the state), not the lagging view —
    # 04:37 counts.running=3 while view running_now listed 1 (SKEL-FIX rows
    # 6123/6127 missing). View list kept deepest as running_now_view.
    _run_files = [{**r, 'ghost': is_ghost(r.get('job'), r.get('row'), AGENTS, r.get('since'))}
                  for r in _jf_meta.get('running_rows', [])]
    return {'swarms': out, 'sum_total': sum(r['total'] for r in out), 'running_now': _run_files,
            'running_now_view': run_now, 'running_now_source': 'plans/jobs/ctx/*.md front matter status running/claimed',
            'owners': _owners,
            'scan': {k: _jf_meta[k] for k in ('total', 'reviewed', 'effective', 'wrong', 'last_hour', 'reviewed_last_hour', 'effective_last_hour', 'statuses', 'by_owner')},
            'dropped_view_only': dropped_view_only,
            'speed_source': 'job files front matter (updated + review blocks); STATS.csv changed ' + hmd(mtime(sf)) + ' — last_hour sums to origins ctx_h',
            'source': src(f, {'also': 'STATS.csv ' + hmd(mtime(sf)) + ' (mismatch check only) · swarm names from playbooks/CTX.md'})}

def flow(bt, lv):
    tally = bt.get('tally', {}) if isinstance(bt, dict) else {}
    plans = glob.glob(P + '/plan/PLN-*.md')
    verify = glob.glob(P + '/verify/*')
    cnd = glob.glob(P + '/condensed/*.md')
    # v47 row 6024: plans/verify + plans/condensed died 2026-12-11 morning
    # (20h) and read VERIFY/CONDENSE n=0 while ~110 jobs/h finish. Retire
    # them as board sources: VERIFY = job-file review verdicts last hour,
    # CONDENSE = HQ report messages today. Dead-dir counts stay deepest.
    _meta = jobfile_review_scan()[3]
    _lu = _meta.get('last_updated')
    _v_age = round((NOW - min(_lu, NOW)).total_seconds() / 3600, 2) if _lu else None
    _hqf = P + '/hq/HQ.json'; _reports = 0; _hq_today = 0; _c_age = None
    try:
        _today = NOW.strftime('%Y-%m-%d')
        for _m in json.load(open(_hqf)).get('messages', []):
            if str(_m.get('at', '')).startswith(_today):
                _hq_today += 1
                if _m.get('kind') == 'report': _reports += 1
        _c_age = round((NOW - min(mtime(_hqf), NOW)).total_seconds() / 3600, 2)
    except Exception:
        pass
    def _age_h(files):
        if not files: return None
        return round((NOW.timestamp() - max(os.path.getmtime(x) for x in files)) / 3600, 1)
    return {'stages': [
        {'stage': 'OBSERVE', 'what': 'beat files with a pass', 'n': tally.get('pass_done', 0) + tally.get('reviewed', 0) + tally.get('plan_ready', 0), 'of': sum(tally.values()) if tally else None},
        {'stage': 'PLAN', 'what': 'plan-ready beats', 'n': tally.get('plan_ready', 0), 'of': sum(tally.values()) if tally else None, 'docs': len(plans)},
        {'stage': 'EXECUTE', 'what': 'live fragments (staged film in film_pipeline)', 'n': len(lv.get('fragments', [])) if isinstance(lv, dict) and 'fragments' in lv else None, 'live_len': lv.get('film_len') if isinstance(lv, dict) else None},
        {'stage': 'VERIFY', 'what': 'job reviews last hour', 'n': _meta.get('reviewed_last_hour', 0),
         'all': _meta.get('reviewed', 0), 'effective_last_hour': _meta.get('effective_last_hour', 0),
         'source_age_h': _v_age, 'source_stale': bool(_v_age is not None and _v_age > 0.5),
         'source_file': 'plans/jobs/ctx/*.md review blocks', 'retired_docs': len(verify),
         'retired_source_age_h': _age_h(verify)},
        {'stage': 'CONDENSE', 'what': 'HQ reports today', 'n': _reports, 'all': _hq_today,
         'source_age_h': _c_age, 'source_stale': bool(_c_age is not None and _c_age > 0.5),
         'source_file': 'plans/hq/HQ.json kind=report', 'retired_docs': len(cnd),
         'retired_source_age_h': _age_h(cnd)}],
        'source': {'file': 'beat grid + plans/plan + job-file review blocks + HQ.json reports + live (plans/verify + plans/condensed retired v47)', 'read_at': hm(NOW)}}

def lanes():
    sf = C + '/STATS.csv'; f = P + '/CTX_JOBLIST.md'
    lo = NOW - datetime.timedelta(hours=1)
    def t(x):
        x = hhmmss(x)
        try:
            h, m, *ss = [int(v) for v in x.strip().split(':')]
            return NOW.replace(hour=h, minute=m, second=ss[0] if ss else 0, microsecond=0)
        except Exception: return None
    # v24: bars come from job-file review blocks ending in the last hour —
    # STATS.csv froze 18:05, so the STATS loop below returned [] for an hour
    # while ~115 jobs finished. Running rows still come from the view.
    bars = list(jobfile_review_scan()[1])
    # v47: running bars from job files too — view listed 1 of 3 running rows
    # at 04:37, so two SKEL-FIX workers were invisible in lanes.
    for r in jobfile_review_scan()[3].get('running_rows', []):
        a = t(r.get('since') or '')
        if a:
            bars.append({'job': r.get('job'), 'swarm': r.get('swarm'),
                         'a': round(min(60, max(0, (a - lo).total_seconds() / 60)), 2), 'b': 60,  # v54: minute-ahead claim stamp read a=60.64>b=60
                         'state': 'running', 'ghost': is_ghost(r.get('job'), r.get('row'), AGENTS, r.get('since')),
                         'age_min': round(max(0, (NOW - a).total_seconds() / 60), 1)})
    jf_status = jobfile_status()
    for l in []:
        if re.match(r'^\| \d{4}', l) and 'RUNNING' in l.upper():
            c = [x.strip() for x in l.split('|')]
            m = re.search(r'(\d{1,2}:\d{2})', c[4]); a = t(m.group(1)) if m else None
            if a:
                jid0 = re.search(r'([A-Z][A-Z0-9]*(?:-[A-Za-z0-9]+)+)', c[4])
                # v17: generated view goes stale — a job whose front matter says done/done-unreviewed
                # is not running; drop it (pipe audit 17:24: 3 ghost bars for jobs finished 17:08-17:09)
                if jid0 and jf_status.get(jid0.group(1)) in ('done', 'done-unreviewed'):
                    continue
                jid = re.search(r'([A-Z][A-Z0-9]*(?:-[A-Za-z0-9]+)+)', c[4])
                bars.append({'job': jid.group(1) if jid else c[2], 'swarm': fam(c[3]), 'a': round(max(0, (a - lo).total_seconds() / 60), 2), 'b': 60, 'state': 'running', 'ghost': is_ghost(jid.group(1) if jid else None, c[1], AGENTS, m.group(1)),
                             'age_min': round((NOW - a).total_seconds() / 60, 1)})
    # v68: batch reviews stamp identical start/end on many rows (13:37: four
    # bars a=9.12 b=14.12, three a=35.12) — 15 identical-looking bars hid that
    # these are review batches, not 15 separate runs. Collapse same a/b/state
    # into one bar with count + job list deepest.
    _bars_total = len(bars); _collapsed = {}
    for _b in bars:
        if _b.get('state') == 'running':
            _collapsed[('run', _b.get('job'))] = _b; continue
        _k = (_b.get('a'), _b.get('b'), _b.get('state'))
        if _k in _collapsed:
            _c = _collapsed[_k]; _c['count'] = _c.get('count', 1) + 1
            _c.setdefault('jobs', [_c['job']]).append(_b.get('job'))
            _c['job'] = f"{_c['count']} reviewed in one batch"
        else:
            _collapsed[_k] = dict(_b)
    bars = sorted(_collapsed.values(), key=lambda x: (x.get('a') or 0, x.get('b') or 0))
    return {'window_min': 60, 'start': hm(lo), 'end': hm(NOW), 'bars': bars, 'cap_min': 5,
            'bars_total': _bars_total, 'bars_shown': len(bars),
            'bars_note': 'bar = review window from job-file review block; identical batch stamps collapsed with count (jobs deepest); running bars are claim windows',
            'source': {'file': 'plans/jobs/ctx/*.md review blocks (finish times)', 'read_at': hm(NOW),
                       'also': 'job-file running rows · STATS.csv frozen ' + hmd(mtime(sf))}}


def _lane_origin(lane_done_h, knowledge_min):
    """v142: a lane doing review rows is active even if its knowledge log is stale."""
    if lane_done_h: return 'active'
    if knowledge_min is not None and knowledge_min < 30: return 'active'
    if knowledge_min is not None and knowledge_min < 70: return 'quiet'
    return 'silent'

def _staged_is_stale(age_min, staged_head, staging_head):
    # v153: read age alone is not staleness when the read head IS staging head
    if not staged_head or not staging_head: return bool(age_min is not None and age_min>30)
    return not (str(staging_head).startswith(str(staged_head)) or str(staged_head).startswith(str(staging_head)))
def _staged_refresh_needed(age_min, staged_head, staging_head):
    # v167: a moved staging head invalidates the read immediately; age only
    # gates re-reading the SAME head (was age>15 AND head moved, so a fresh
    # batch sat labelled stale for up to 15 min)
    if staging_head and staged_head != staging_head: return True
    return bool(age_min is not None and age_min>15 and staged_head != staging_head)
def _newest_inbox_msg(dirpath, prefix):
    # v169: lead channel is git inbox_ravi/inbox_noema (email paused, Drive HQ
    # legacy 16:26); first line "# n-1617 from noema to ravi at YYYY-MM-DD HH:MM EST"
    best=None
    for f in glob.glob(os.path.join(dirpath, prefix+"*.md")):
        try: head=open(f,errors="ignore").readline()
        except Exception: continue
        m=re.search(r"#\s*([nr]-\d+).*?at\s+(\d{4}-\d{2}-\d{2} \d{2}:\d{2})",head)
        if not m: continue
        cand=(m.group(2),m.group(1))
        if best is None or cand>best: best=cand
    return (best[1],best[0]) if best else None
def _ghost_split(ghost_jobs):
    # v168: ESC-ALARM ack rows are claimed-by-addressee bookkeeping, not film
    # workers; ghost23 (22 ESC + 1 UPDF) read as 23 dead workers on the face
    esc=[g for g in (ghost_jobs or []) if str(g).startswith('ESC-')]
    return len(esc), len(ghost_jobs or [])-len(esc)
def _workers_face(running, slots, ghost, status_mismatch, status_busy, cron_busy, ghost_esc=0):
    # v167: face = slots + the two faults; rows/agents detail stays deep
    s=f"{running}/{slots} slots"
    if ghost: s+=f" · ghost {ghost}" + (f" ({ghost_esc} ESC-ack" + (f" + {ghost-ghost_esc} other)" if ghost>ghost_esc else ")") if ghost_esc else "")
    if status_mismatch: s+=f" · STATUS {status_busy}≠cron {cron_busy}"
    return s
def _live_film_time_newer(old_iso, cand_iso):
    # v153: fragpath latest commit wins only when newer than cached film time
    try:
        return datetime.datetime.fromisoformat(cand_iso) > datetime.datetime.fromisoformat(old_iso) if old_iso else True
    except Exception: return bool(cand_iso)
def _head_msg_is_film(msg):
    # v153: live-branch head naming a film change (audio fix/promotion/beat)
    # is a film change even at identical duration; HQ/bookkeeping heads are not
    m=str(msg or '')
    if re.match(r'\s*(hq\b|lesson\b|report\b|docs?:|chore\b)', m, re.I): return False
    return bool(re.search(r'audio|promot|live:|\blive\b|film|validator|pulse|B\d{3}', m, re.I))
def _tree_units_label(units, context_units):
    # v164: root compartments carry no per-unit beat lists -> all-zero counts
    # are unavailable, never 'empty placeholders' beside 195 live beats.
    units=units or []; with_beats=sum(1 for u in units if u.get('beats'))
    if units and with_beats==0:
        return (f"film units {len(units)} (per-unit beat counts unavailable in root compartments — not empty) · context units {context_units} — two layers, never one count", True)
    return (f"film units {len(units)} ({with_beats} with beats, {len(units)-with_beats} empty placeholders) · context units {context_units} — two layers, never one count", False)
def _ghost_count(ghost_jobs):
    return len(sorted(set(ghost_jobs or [])))
def _operating_mode(strat, hist_modes=None):
    """v148/v149: flow/bands beat the label; main's operating mode is the face."""
    mode=strat.get('review_mode'); fin,rev,slope=strat.get('finished_1h'),strat.get('reviewed_1h'),strat.get('slope_per_h')
    if mode=='NORMAL' and all(isinstance(x,(int,float)) for x in (fin,rev,slope)) and fin>rev and slope>0:
        return 'ELEVATED'  # L-715
    if mode=='SURGE':
        # SURGE bands (STRATEGY.md): backlog>90 or projected>120 or oldest>4h.
        # Below all three, SURGE is only the held-3-runs step-up; prev mode operates.
        b,pr,oh=strat.get('backlog'),strat.get('projected_1h'),strat.get('oldest_h')
        if all(isinstance(x,(int,float)) for x in (b,pr,oh)) and b<=90 and pr<=120 and oh<=4:
            prev=[m.get('mode') for m in (hist_modes or []) if m.get('mode') and m.get('mode')!=mode]
            if prev: return prev[-1]
    return mode
def _requests_parse(open_text, done_text):
    """v154: status segment beats section heading. A trailing '· 100%' in OPEN
    is done-unmoved (R-CHART-CORRECT); '### R-X · OPEN' under DONE is open
    (R-DYNAMIC-STRATEGY). Mid-line 'approved 100%' is not a status."""
    open_ids, done_ids, unmoved = [], [], []
    for line in (open_text or '').splitlines():
        m = re.match(r'- (R-[A-Z0-9-]+)', line)
        if not m: continue
        if re.search(r'·\s*100%\s*(\(|$|—|DONE)', line):
            done_ids.append(m.group(1)); unmoved.append(m.group(1))
        else:
            open_ids.append(m.group(1))
    for line in (done_text or '').splitlines():
        m = re.match(r'- (R-[A-Z0-9-]+)', line)
        if m: done_ids.append(m.group(1)); continue
        m = re.match(r'### (R-[A-Z0-9-]+).*·\s*OPEN\b', line)
        if m and m.group(1) not in open_ids: open_ids.append(m.group(1))
    return {'open': open_ids, 'done': done_ids, 'done_unmoved': unmoved,
            'note': 'trailing ·100% in OPEN counts done (done_unmoved: move in REQUESTS.md); ### OPEN under DONE counts open'}
def _adopted_mode(msgs, strat_t, strat_mode=None):
    """v154: main's HQ strategy-adoption at/after STRATEGY t beats inference."""
    best = None
    for m in (msgs or []):
        if not isinstance(m, dict) or m.get('kind') not in ('strategy-adoption','ack'): continue  # v158 main acks adoption as kind ack
        at = str(m.get('at') or '')[:16]
        if strat_t and at < str(strat_t)[:16]:
            # v160: STRATEGY regenerates every ~8m; main's ack for the same
            # mode 11m earlier (13:20 NORMAL vs STRATEGY13:31) still governs.
            try:
                _age=(datetime.datetime.strptime(str(strat_t)[:16],'%Y-%m-%d %H:%M')-datetime.datetime.strptime(at,'%Y-%m-%d %H:%M')).total_seconds()/60
            except Exception: continue
            if _age>60: continue
        body = str(m.get('body') or '')
        # v155: REJECT-first adoption (09:32 'REJECT stale keep-SURGE; ADOPT
        # keep-ELEVATED') — split('REJECT')[0] discarded the ADOPT clause.
        mm = None
        for _clause in re.split(r'[;\n]', body):
            if re.search(r'\bREJECT\b', _clause) and not re.search(r'\bADOPT\b', _clause): continue
            mm = re.search(r'ADOPT[^;]*?\b(?:SURGE|ELEVATED|NORMAL)\s*(?:->|→)\s*(SURGE|ELEVATED|NORMAL)\b', _clause) or re.search(r'ADOPT[^;]*?\b(SURGE|ELEVATED|NORMAL)\b', _clause)  # v158 shift target wins, not source
            if mm: break
        if mm:
            if strat_t and at < str(strat_t)[:16] and strat_mode and mm.group(1)!=strat_mode: continue
            best = (at, mm.group(1), m.get('id'))
    return best
def _gate_held_status(status):
    """v149: a row held behind a gate counts parked OR pending (quoted too)."""
    return str(status or '').strip().strip('"').strip("'") in ('parked','pending')

def _operating_note(strat, op, adopted):
    # v165: NORMAL+ELEVATED (flow) is not a held SURGE step-up
    if adopted: return f"main adopted {op} in HQ {adopted[2]} {adopted[0]}"
    mode=strat.get('review_mode')
    if op==mode: return None
    if mode=='NORMAL' and op=='ELEVATED':
        return f"STRATEGY label NORMAL (backlog {strat.get('backlog')}, projected {strat.get('projected_1h')}, oldest {strat.get('oldest_h')}h) but operating ELEVATED: finished {strat.get('finished_1h')}/h > reviewed {strat.get('reviewed_1h')}/h, slope {strat.get('slope_per_h')}/h (L-715)"
    return f"{mode} label is a held-3-runs step-up below SURGE bands (backlog {strat.get('backlog')}/90, projected {strat.get('projected_1h')}/120, oldest {strat.get('oldest_h')}h/4) — main operates {op}"
def _branch_clean(bs):
    return bool(bs and bs.get('ok') and not bs.get('conflicts'))
def _strategy_band(strat, hist, now):
    """v142: review-mode band data; stale strategy source labelled, never current."""
    if not isinstance(strat, dict): return {'mode': None, 'stale': True, 'note': 'no STRATEGY.json — mode unknown'}
    age=None
    try:
        _t=datetime.datetime.strptime(str(strat.get('t',''))[:16],'%Y-%m-%d %H:%M').replace(tzinfo=TZ)
        age=max(0,round((now-_t).total_seconds()/60))
    except Exception: pass
    modes=[{'t':h.get('t'),'mode':h.get('review_mode'),'backlog':h.get('backlog')} for h in (hist or []) if isinstance(h,dict)]
    modes=[m for i,m in enumerate(modes) if i==len(modes)-1 or modes[i+1].get('t')!=m.get('t')][-24:]  # v158 duplicate 11:58 history point
    _op=_operating_mode(strat, modes)
    _adopted=None
    try:
        _hq=json.load(open(P+'/hq/HQ.json')); _msgs=_hq if isinstance(_hq,list) else _hq.get('messages',[])
        _adopted=_adopted_mode(_msgs, strat.get('t'), strat.get('review_mode'))
        if _adopted: _op=_adopted[1]
    except Exception: pass
    _oldest=(strat.get('oldest10') or [{}])[0] if isinstance(strat.get('oldest10'),list) else {}
    _oldest_status=None
    if _oldest.get('row'):
        _oldest_status,_=_row_status_claimed(f"{P}/jobs/ctx/{str(_oldest.get('row')).split('-')[0]}.md")
    _flow=(strat.get('finished_1h') or 0)-(strat.get('reviewed_1h') or 0)
    return {'mode':strat.get('review_mode'),'operating_mode':_op,'projected_1h':strat.get('projected_1h'),
            'projected_face_label':f"projected {strat.get('projected_1h')} = backlog {strat.get('backlog')} + max(slope {strat.get('slope_per_h')}, flow fin-rev {_flow:+}, 0) — flow-aware, not backlog+slope",
            'oldest_row':_oldest.get('row'),'oldest_id':_oldest.get('id'),
            'oldest_status_now':_oldest_status,'oldest_face_label':_oldest_label(strat.get('oldest_h'),_oldest.get('row'),_oldest.get('id'),_oldest_status),
            'operating_note':_operating_note(strat,_op,_adopted),'adopted':(_adopted[2] if _adopted else None),'backlog':strat.get('backlog'),'oldest_h':strat.get('oldest_h'),
            'finished_1h':strat.get('finished_1h'),'reviewed_1h':strat.get('reviewed_1h'),'slope_per_h':strat.get('slope_per_h'),
            'at':strat.get('t'),'age_min':age,'stale':bool(age is None or age>15),'history':modes,
            'source':'plans/hq/STRATEGY.json + hidden_files/strategy/HISTORY.jsonl',
            'note':(f"strategy source {age}m old — mode/backlog not current" if age is not None and age>15 else 'strategy mode band')}

def _gate_ids_from_fm(fm, status):
    """v160: current waiting_for governs; waiting_for_prev is history.
    'held by HADI-PDF-STAMP (...)' must attribute HADI-PDF-STAMP, not prev
    AUDIO-BASE-100. Pending prev-only = released, not held. Parked prev-only
    = retarget debt (still parked behind a done gate)."""
    cur=set()
    for m in re.finditer(r'^waiting_for:\s*"?(.+?)"?\s*$', fm or '', re.M):
        v=m.group(1).strip()
        g=re.match(r'(?:held by\s+)?([A-Z][A-Z0-9-]{3,})(?=\s*[":(]|$)', v)  # first gate only; later prose names dropped/done gates
        if g and '-' in g.group(1): cur.add(g.group(1))
    if cur: return cur
    if re.search(r'^waiting_for:\s*\S', fm or '', re.M): return set()  # v163 current prose hold (20555 main promotion) — prev gate is history, not retarget debt
    if str(status or '').strip().strip('"')=='parked':
        return {m.group(1) for m in re.finditer(r'^waiting_for_prev:\s*"?([A-Z][A-Z0-9-]{3,})"?\s*$', fm or '', re.M)}
    return set()
def _row_status_claimed(path):
    try: txt=open(path,errors='ignore').read(4000)
    except Exception: return None,None
    fm=txt.split('---')[1] if txt.count('---')>=2 else txt
    st=re.search(r'^status:\s*"?([\w-]+)',fm,re.M); cl=re.search(r'^claimed_by:\s*"?([\w-]+)',fm,re.M)
    return (st.group(1) if st else None),(cl.group(1) if cl else None)
def _gate_red_why(gates, unchanged_min):
    """v142: blocking gate + unchanged live film must read on FILM face, not green/empty."""
    blocking=[g for g in (gates or []) if g.get('blocking') and not str(g.get('gate','')).startswith('RETIRED') and g.get('gate')!='FINAL-RUN']
    if not blocking: return ''
    top=max(blocking,key=lambda g:g.get('blocking') or 0)
    _u=f"live unchanged {unchanged_min//60}h{unchanged_min%60:02d}m · " if unchanged_min else ''
    _n=sum(g.get('blocking') or 0 for g in blocking); return f"{_u}{_n} row{'s' if _n!=1 else ''} held behind gates (top {top.get('gate')} {top.get('blocking')})"

def _focus_age(last_set, now):
    """v171: FOCUS.md last_set age; stale >240m (a Hadi shift rewrites it same turn)."""
    try:
        t=datetime.datetime.strptime(str(last_set)[:16],'%Y-%m-%d %H:%M').replace(tzinfo=now.tzinfo)
        age=max(0,round((now-t).total_seconds()/60))
        return age, age>240
    except Exception:
        return None, True
def _main_status(acks_h, last_age_min):
    """v171: main active if ack in last hour OR own HQ msg <=60m; ack-only key read 'hq silent' 1m after a main strategy-adoption msg."""
    return 'active' if (acks_h or (last_age_min is not None and last_age_min<=60)) else 'hq silent'
# ---------------- origins (per-origin lanes: main / context / learning / reviews / Noema) ----------------
class _ScanDone(Exception): pass
def origins(jl, sx, nq):
    lo = NOW - datetime.timedelta(hours=1)
    rows = []
    # main / HQ: QUEUE.md dispatched P jobs + HQ.json messages
    qf = P + '/QUEUE.md'; hqf = P + '/hq/HQ.json'
    prow = []; pheld = 0
    try:
        for l in open(qf):
            m = re.match(r'\| (P\d+) \| ([^|]+) \| ([^|]+) \| ([^|]+) \|', l)
            if m:
                prow.append({'p': m.group(1), 'job': m.group(2).strip(), 'status': m.group(4).strip()})
                if 'HELD' in m.group(4): pheld += 1
    except Exception: pass
    hq_open = 0; hq_open_lessons = 0; hq_open_acks = 0; hq_acks_h = 0; hq_last = None; hq_main_last = None
    try:
        h = json.load(open(hqf))
        for m in h.get('messages', []):
            if m.get('status') == 'open':
                if m.get('kind') == 'lesson': hq_open_lessons += 1
                elif m.get('kind') == 'ack': hq_open_acks += 1  # v60: 51 open acks inflated hq_open=60 (real work 9)
                else: hq_open += 1
            try:
                t = datetime.datetime.strptime(str(m.get('at', ''))[:16], '%Y-%m-%d %H:%M').replace(tzinfo=TZ)
                if hq_last is None or t > hq_last: hq_last = t
                # v24: main's own last activity is its own messages only — the
                # 19:27 Reviews message was stamping Main as active while Main
                # last wrote 18:42 (hq-20261211-1842-hub).
                if str(m.get('from', '')) in ('HQ (main chat)', 'HQ (main)'):
                    if hq_main_last is None or t > hq_main_last: hq_main_last = t
            except Exception: pass
            if m.get('kind') == 'ack':
                try:
                    t = datetime.datetime.strptime(str(m.get('at', ''))[:16], '%Y-%m-%d %H:%M').replace(tzinfo=TZ)
                    if t >= lo: hq_acks_h += 1
                except Exception: pass
    except Exception: pass
    # v13: last_activity was QUEUE.md mtime (12:46) — the row read as if Main
    # had been quiet for 4 h while 17 HQ acks landed in the last hour. Use the
    # latest of QUEUE mtime and the latest HQ message time.
    main_last = None
    try:
        if os.path.exists(qf): main_last = mtime(qf)
    except Exception: pass
    if hq_main_last is not None and (main_last is None or hq_main_last > main_last): main_last = hq_main_last
    # v49: HQ writers stamp minutes ahead (main 05:21 on a 05:16 snapshot);
    # clamp the shown time like context/learning, flag the future stamp.
    main_future = bool(main_last and main_last > NOW)
    if main_future: main_last = NOW
    rows.append({'origin': 'main', 'label': 'Main chat = HQ', 'last_activity': hm(main_last) if main_last else None, 'future_stamp': main_future,
                 'last_hour_jobs': hq_acks_h, 'status': _main_status(hq_acks_h, round((NOW-main_last).total_seconds()/60) if main_last else None), 'status_note': 'HQ.json/QUEUE only — main chat work elsewhere is not counted here',
                 # v32: QUEUE.md unchanged since 12:46 — its P148/P150 'held,
                 # not plan-ready' reasons are stale (13 plan-ready now);
                 # label the list stale instead of presenting it as current.
                 # v64: bare 12:46 read as future today; it was 12-11, show date+age.
                 'detail': f"{len(prow)} P jobs (QUEUE.md stale since {hmd(mtime(qf)) if os.path.exists(qf) else '?'}, {round((NOW-mtime(qf)).total_seconds()/3600,1) if os.path.exists(qf) else '?'}h old — list may be old): " + '; '.join(f"{p['p']} {'held' if 'HELD' in p['status'] else 'done' if p['status'].lower().startswith('done') else 'pending' if 'pending' in p['status'].lower() else 'dispatched'}" for p in prow) + f"; {hq_open} HQ messages open (+{hq_open_lessons} lessons)",
                 'p_jobs': prow, 'queue_stale_since': hmd(mtime(qf)) if os.path.exists(qf) else None, 'queue_age_min': round((NOW - mtime(qf)).total_seconds() / 60) if os.path.exists(qf) else None,  # v55: '12:46' hid it was yesterday
                 'hq_open': hq_open, 'hq_open_lessons': hq_open_lessons, 'hq_open_acks': hq_open_acks, 'hq_open_note': 'hq_open = open work messages only; lessons and acks counted apart',
                 'source': src(qf, {'also': 'plans/hq/HQ.json'})})
    # context: job files front matter (the only state) — v19: STATS.csv +
    # CTX_JOBLIST are generated views that stop sweeping when the ctx loop
    # times out (17:38: view still showed 3 RUNNING rows finished 17:17–17:25,
    # origins last_activity stuck at 16:48). Job files are the truth.
    ctx_h = 0; ctx_last = None; ctx_run = []; _by_lane = {}; _by_lane_last = {}
    try:
        # v30: same live scan as swarms/headline (head-1200 re-read missed
        # front matter past 1200 chars: origins 110 vs swarm sum 129).
        _m = jobfile_review_scan()[3]
        ctx_h = _m['last_hour']; ctx_run = list(_m['running_ids']); _by_lane=_m.get('by_lane_done_h') or {}; _by_lane_last=_m.get('by_lane_last') or {}
        _lu = _m['last_updated']
        if _lu is not None: ctx_last = min(_lu, NOW).strftime('%H:%M')
        raise _ScanDone
    except _ScanDone:
        pass
    except Exception:
        pass
    try:
        if ctx_last is not None: raise _ScanDone
        lo_dt = NOW - datetime.timedelta(hours=1)
        last_dt = None
        for fp in glob.glob(P + '/jobs/ctx/*.md'):
            try:
                head = open(fp, encoding='utf-8', errors='replace').read(1200)
                fm = head.split('---\n', 2)[1] if head.startswith('---') else ''
                st_m = re.search(r'^status:\s*(\S+)', fm, re.M)
                up_m = re.search(r'^updated:\s*"?([\d-]{10} \d{2}:\d{2})', fm, re.M)
                id_m = re.search(r'^id:\s*(\S+)', fm, re.M)
                if not up_m: continue
                up = datetime.datetime.strptime(up_m.group(1), '%Y-%m-%d %H:%M').replace(tzinfo=TZ)
                if last_dt is None or up > last_dt: last_dt = up
                st = (st_m.group(1) if st_m else '').strip()
                if st in ('done', 'done-unreviewed') and up >= lo_dt: ctx_h += 1
                if st == 'running':
                    ctx_run.append(f"{id_m.group(1) if id_m else os.path.basename(fp)} since {up.strftime('%H:%M')}")
            except Exception: pass
        if last_dt is not None:
            # v22: job-file `updated` stamps run ~1 min ahead of the wall clock
            # (18:39 snapshot showed last_activity 18:40) — never show the future.
            if last_dt > NOW: last_dt = NOW
            ctx_last = last_dt.strftime('%H:%M')
    except Exception: pass
    jr = len(ctx_run)
    _ctx_lane=_by_lane.get('context')
    rows.append({'origin': 'context', 'label': 'Context side chat', 'last_activity': ctx_last,
                 'last_hour_jobs': _ctx_lane if _ctx_lane is not None else ctx_h, 'all_lane_last_hour': ctx_h, 'by_lane_done_h': _by_lane, 'status': 'active' if ctx_h else 'silent',
                 'detail': f"{_ctx_lane if _ctx_lane is not None else '?'} context-lane rows + {ctx_h} all-lane rows finished last hour; {jr} running now" + (f" ({'; '.join(ctx_run)})" if ctx_run else ''),
                 'source': src(P + '/jobs/ctx/*.md', {'also': 'job files front matter (jobstats.py)'})})
    # learning: LEARNING_LOG.md last data row, or newest knowledge doc (log lags the doc)
    lf = P + '/knowledge/LEARNING_LOG.md'; learn_last = None; learn_docs = sorted(glob.glob(P + '/knowledge/*.md'), key=os.path.getmtime)
    learn_last_dt = None
    try:
        for l in read_lines(lf):
            m = re.match(r'\| (\d{4}-\d{2}-\d{2} \d{2}:\d{2})', l)  # v33: was hardcoded 2026-12-11 — Dec-12 log rows invisible after midnight
            if m:
                learn_last = m.group(1)[11:16]
                learn_last_dt = datetime.datetime.strptime(m.group(1), '%Y-%m-%d %H:%M').replace(tzinfo=TZ)
    except Exception: pass
    doc_last = mtime(learn_docs[-1]) if learn_docs else None
    if doc_last and doc_last > NOW: doc_last = NOW  # v25: never show the future (20:38 on a 20:37 snapshot)
    if learn_last_dt and learn_last_dt > NOW:
        # learning loop sometimes stamps its row a few minutes ahead; trust the file clock instead
        learn_last_dt = None; learn_last = None
    if doc_last and (learn_last_dt is None or doc_last > learn_last_dt):
        learn_last = hm(doc_last); learn_last_dt = doc_last
    lmin = max(0, round((NOW - learn_last_dt).total_seconds() / 60)) if learn_last_dt else None
    learn_h = sum(1 for d in learn_docs if mtime(d) >= lo) if learn_docs else 0
    _learn_lane=_by_lane.get('learning',0)
    _lane_last_dt=_by_lane_last.get('learning')
    _act_dt=max([x for x in (learn_last_dt,_lane_last_dt) if x],default=None)
    rows.append({'origin': 'learning', 'label': 'Learning side chat', 'last_activity': hm(_act_dt) if _act_dt else learn_last, 'knowledge_last_activity': learn_last,
                 'last_hour_jobs': _learn_lane, 'knowledge_last_hour': learn_h, 'status': _lane_origin(_learn_lane, lmin),
                 'detail': f"{_learn_lane} learning-lane rows finished last hour; last knowledge output {learn_last or 'none'} ({lmin} min ago); {len(learn_docs)} knowledge docs; newest {os.path.basename(learn_docs[-1]) if learn_docs else 'none'}",
                 'source': src(lf, {'also': 'plans/jobs/ctx/*.md lane: learning'})})
    # reviews: v13 — the new loop sz-reviews-git-memory (Hadi 15:58) writes
    # hidden_files/git-review/LOG.md (runs 16:20, 16:33); the old obs files in
    # plans/review/obs/ stopped at 08:53, so the origin read "silent" for 7 h
    # while the new loop was working. Read the LOG first, obs only as fallback.
    glog = os.path.normpath(os.path.join(OUTDIR, '..', 'git-review', 'LOG.md'))
    rev_times = []
    try:
        for l in read_lines(glog):
            m = re.match(r'## (\d{4}-\d{2}-\d{2} \d{2}:\d{2})', l)
            if m: rev_times.append(datetime.datetime.strptime(m.group(1), '%Y-%m-%d %H:%M').replace(tzinfo=TZ))
    except Exception: pass
    if rev_times:
        rev_last_dt = max(rev_times)
        # v49: rev_last was hm() of the unclamped dt (05:22 on a 05:16
        # snapshot, age_min then wrapped to 1434 beside '0 min ago').
        rev_future = _future_stamp(rev_last_dt, NOW)
        if rev_last_dt > NOW: rev_last_dt = NOW  # clamp display; future_stamp only >2m (v144)
        rev_last = hm(rev_last_dt)
        rev_min = max(0, round((NOW - rev_last_dt).total_seconds() / 60))
        rev_h = sum(1 for t in rev_times if t >= lo)
        rows.append({'origin': 'reviews', 'label': 'Reviews side chat', 'last_activity': rev_last, 'future_stamp': rev_future,
                     'last_hour_jobs': rev_h, 'status': 'active' if rev_min < 30 else 'quiet' if rev_min < 70 else 'silent',  # v43: 15-min loop; <70 active hid >60 silence (FIND d), align learning
                     'detail': f"last run {rev_last} ({rev_min} min ago); {rev_h} runs last hour; sz-reviews-git-memory loop",
                     'source': src(glog, {'also': 'plans/review/obs/ (stale since 08:53)'})})
    else:
        obs = sorted(glob.glob(P + '/review/obs/OBS_*.md'), key=os.path.getmtime)
        rev_last = hmd(mtime(obs[-1])) if obs else None
        rev_min = round((NOW - mtime(obs[-1])).total_seconds() / 60) if obs else None
        rows.append({'origin': 'reviews', 'label': 'Reviews side chat', 'last_activity': rev_last,
                     'last_hour_jobs': 0, 'status': 'silent' if (rev_min is None or rev_min > 60) else 'quiet' if rev_min >= 30 else 'active',  # v43
                     'detail': f"last pass {rev_last or 'none'} ({rev_min} min ago); no observation file in the last hour",
                     'source': src(obs[-1]) if obs else {'file': 'plans/review/obs/ (none)', 'read_at': hm(NOW)}})
    # noema: from the noema panel
    nrep = (nq or {}).get('reports_today') if isinstance(nq, dict) else None
    nwait = (nq or {}).get('waiting_on_noema') if isinstance(nq, dict) else None
    nlast = ((nq or {}).get('last_from_noema') or {}).get('at') if isinstance(nq, dict) else None
    nask = ((nq or {}).get('last_ask') or {}).get('id') if isinstance(nq, dict) else None
    rows.append({'origin': 'noema', 'label': 'Noema (git inbox)', 'last_activity': nlast,
                 'last_hour_jobs': (nq or {}).get('last_hour_noema') if isinstance(nq, dict) else None, 'last_hour_note': 'HQ messages from Noema in last hour, not jobs done (done60 is in noema_effect)',  # v157 36 read as jobs beside done60 3
                 'status': 'waiting' if nwait else 'active',
                 'clock_fault': bool(((nq or {}).get('last_from_noema') or {}).get('future_stamp')) if isinstance(nq, dict) else False,
                 'detail': f"{nrep} reports today; waiting on Noema's reply to {nask}" if nwait else f"{nrep} reports today; mirror on sz-jobs OK" if (nq or {}).get('mirror_ok') else f"{nrep} reports today",
                 'source': {'file': 'plans/hq/inbox_noema + inbox_ravi (git lead channel) + GitHub muse/sz-jobs', 'read_at': hm(NOW)}})
    return {'rows': rows, 'source': {'file': 'QUEUE.md + HQ.json + STATS.csv + LEARNING_LOG.md + review/obs + Noema HQ', 'read_at': hm(NOW)}}

# ---------------- v11: video tree (Hadi 15:51) — units > collections > beats, completeness, links, sync ----------------
# ---------------- film pipeline (v69, DASH-FILMPIPE-1410) ----------------
# Hadi 14:03 asked what the dashboard's privilege is for. The team's real bottleneck was never on the
# top screen: live film 4:38 unchanged since 2026-12-11 11:02 while 5,000+ jobs finished and plan-ready
# rose to 72. This panel follows a beat from plan-ready -> build row done -> landed on staging -> live,
# and seconds live vs staged. All numbers from files (beat scorer, job files, stage ledgers) or the
# GitHub root JSON / fragments (cached by head sha: one read per head change, not per run).
FILM_CACHE = os.path.join(OUTDIR, 'film_cache.json')
BUILD_RE = re.compile(r'^(SKEL|SKEL-FIX|ATOM|EXEC-ATOM|EXEC|LAYER|ALT-ADD|ALT-MERGE|ALT-SEQUENCE)\b', re.I)
def _beats_of(txt):
    out = set()
    for a, b in re.findall(r'B(\d{3})[a-z]?\s*[-\u2013]\s*B?(\d{3})', txt or ''):
        if 0 < int(b) - int(a) < 15:
            out |= {'B%03d' % i for i in range(int(a), int(b) + 1)}
    out |= set(re.findall(r'B\d{3}[a-z]?', txt or ''))
    return out
def _staged_shorter_label(gap_s, stale, report_text=""):
    # v162: bare "promotion would shrink" hid WHY (row52433 14:37 beat table:
    # staged = pre-compartment skeleton src-windows, live = unit compartments;
    # staged windows truncate B043/B046/B047 takes). Only claim that reason
    # while the measured gap still matches the report (~7.3s) and the report
    # still says truncation; otherwise fall back to the generic verdict.
    if stale:
        return "STALE read, re-read before any promotion verdict"
    if report_text and "truncat" in report_text and gap_s is not None and abs(abs(gap_s) - 7.278355) < 1.0:
        return ("staged uses pre-compartment skeleton timing, live uses unit compartments; "
                "wholesale promotion would shrink the film and truncate B043/B046/B047 takes "
                "(row52433 beat table) - curated migration only")
    return "promotion would shrink the film"

def film_pipeline(bt, lv):
    import gh as G, base64
    fc = {}
    try: fc = json.load(open(FILM_CACHE))
    except Exception: fc = {}
    beats_ = (bt or {}).get('beats') or [] if isinstance(bt, dict) else []
    ready = sorted(b['id'] for b in beats_ if b.get('s') == 4)
    total = len(beats_)
    # build rows from job files (front matter only)
    build_done, build_any = {}, {}
    for fp in glob.glob(P + '/jobs/ctx/*.md'):
        try: h = open(fp, encoding='utf-8', errors='replace').read(1500)
        except Exception: continue
        mi = re.search(r'^id:\s*(\S+)', h, re.M); ms = re.search(r'^status:\s*(\S+)', h, re.M)
        mf = re.search(r'^family:\s*(\S+)', h, re.M); mb = re.search(r'^beat:\s*(.*)$', h, re.M)
        jid = mi.group(1) if mi else ''
        if not (BUILD_RE.match(jid) or (mf and BUILD_RE.match(mf.group(1)))): continue
        bs = _beats_of((mb.group(1) if mb else '') + ' ' + jid)
        st = (ms.group(1) if ms else '').lower()
        for b in bs:
            build_any.setdefault(b, []).append(jid)
            if st.startswith('done') or st in ('landed', 'landed-staging'):
                build_done.setdefault(b, []).append(jid)
    # landed on staging: stage ledgers (written only after the ref PATCH 200)
    landed, last_batch = {}, None
    for lf in sorted(glob.glob(P + '/jobs/ledger/stage-*.json')):
        try: ents = json.load(open(lf))
        except Exception: continue
        m = re.search(r'stage-(\d{8})-(\d{6})', lf)
        bt_ = datetime.datetime.strptime(m.group(1) + m.group(2), '%Y%m%d%H%M%S').replace(tzinfo=TZ) if m else None
        for e in ents if isinstance(ents, list) else []:
            for b in _beats_of(str(e.get('job_id')) + ' ' + str(e.get('what', ''))[:80]):
                landed.setdefault(b, bt_)
            if bt_: last_batch = bt_
    # live beats: beat ids in the live fragments, cached per live head sha
    live_head = (lv or {}).get('head') if isinstance(lv, dict) else None
    # Fragments are read one at a time and kept per head (reader cap returns synthetic 304: stop, finish on
    # later runs); the list counts only when every live fragment is read. One call per fragment per live head.
    if fc.get('live_head') != live_head:
        # v132/v135: head moves on HQ commits too; wiping frag beats then
        # reader-cap 304 left known 190/195 beside unchanged film. Keep prev
        # beats; reused only when film_seconds unchanged (fallback labelled).
        fc.update({'live_head': live_head, 'live_frag_beats_prev': fc.get('live_frag_beats') or {},
                   'live_frag_prev_seconds': fc.get('live_film_seconds'), 'live_frag_beats': {}})
    fb = fc.setdefault('live_frag_beats', {})
    frags_ = [f for f in ((lv or {}).get('fragments') or []) if not f.startswith('alt-')] if isinstance(lv, dict) else []
    frag_err = {}
    if live_head and not gh_blocked():
        for fn_ in frags_:
            if fn_ in fb: continue
            st_, cur = G.call('GET', f'/repos/{REPO}/contents/{FRAG_DIR}/{fn_}?ref={VIDEO}')
            if st_ == 200 and isinstance(cur, dict) and not cur.get('content') and cur.get('sha'):
                # v130: Contents API returns no content >1MB (b021-025.json
                # 1156302B); blob API by sha reads it. Break hid 15 frags.
                st_, cur = G.call('GET', f"/repos/{REPO}/git/blobs/{cur['sha']}")
            if st_ != 200 or not isinstance(cur, dict) or not cur.get('content'):
                _prev = (fc.get('live_frag_beats_prev') or {}).get(fn_)
                if _prev and fc.get('live_frag_prev_seconds') is not None and fc.get('live_frag_prev_seconds') == (lv or {}).get('film_seconds'):
                    fb[fn_] = _prev; frag_err[fn_] = f'{st_} prev-fallback'; continue
                _rm = re.fullmatch(r'b(\d{3})-(\d{3})\.json', fn_)
                if _rm:  # prev already wiped by an earlier head move: frag name = beat range, ids from universe, labelled
                    fb[fn_] = sorted(b['id'] for b in beats_ if int(_rm.group(1)) <= int(b['id'][1:4]) <= int(_rm.group(2)))
                    frag_err[fn_] = f'{st_} range-derived'; continue
                frag_err[fn_] = st_; continue  # v130: one bad frag never blocks the rest
            def _ids(o):
                out = []
                if isinstance(o, dict):
                    if isinstance(o.get('id'), str) and re.fullmatch(r'B\d{3}(\.\d+)?', o['id']): out.append(o['id'])
                    for v in o.values(): out += _ids(v)
                elif isinstance(o, list):
                    for v in o: out += _ids(v)
                return out
            fb[fn_] = sorted(set(_ids(json.loads(base64.b64decode(cur['content'])))))
        if fc.get('live_film_time_src') != 'fragpath' or fc.get('live_film_head_checked') != live_head:
            # v132/v153: film changes land in fragments, not the root path;
            # re-derive on EVERY live head change — a same-duration audio fix
            # (07:35, 1211.3s) is a film change the seconds stamp cannot see.
            st_, cs_ = G.call('GET', f'/repos/{REPO}/commits?sha={VIDEO}&path=section-zero/muse-polish&per_page=1')  # v153 whole video tree: audio assets live outside FRAG_DIR
            if st_ == 200 and isinstance(cs_, list) and cs_:
                _cand = datetime.datetime.fromisoformat(cs_[0]['commit']['committer']['date'].replace('Z', '+00:00')).astimezone(TZ).isoformat()
                if _live_film_time_newer(fc.get('live_film_time'), _cand):
                    fc['live_film_time'] = _cand
                fc['live_film_time_src'] = 'fragpath'; fc['live_film_head_checked'] = live_head
    if _head_msg_is_film((lv or {}).get('head_msg')):
        try:
            _hdt2 = datetime.datetime.strptime(f"{NOW.year}-{(lv or {}).get('head_date')} {(lv or {}).get('head_time')}", '%Y-%m-%d %H:%M').replace(tzinfo=TZ)
            if _live_film_time_newer(fc.get('live_film_time'), _hdt2.isoformat()):
                fc['live_film_time'] = _hdt2.isoformat(); fc['live_film_time_src'] = 'headmsg'
        except Exception: pass
    live_beats = sorted({i for f in frags_ for i in fb.get(f, [])}) if frags_ and all(f in fb for f in frags_) else None
    live_frags_read = sum(f in fb for f in frags_)
    # staged runtime: root JSON duration at muse/sz-next; re-read on head change (v167)
    stg = (lv or {}).get('staging') or {}
    staged = fc.get('staged_seconds'); staged_at = fc.get('staged_read_at')
    try: age = (NOW - datetime.datetime.fromisoformat(staged_at)).total_seconds() / 60 if staged_at else 999
    except Exception: age = 999
    if _staged_refresh_needed(age, fc.get('staged_head'), stg.get('head')) and not gh_blocked():
        st_, cur = G.call('GET', f'/repos/{REPO}/contents/{ROOT_PATH}?ref=muse/sz-next')
        if st_ == 200:
            staged = round(float(json.loads(base64.b64decode(cur['content']))['duration']), 1)
            fc.update({'staged_seconds': staged, 'staged_head': stg.get('head'), 'staged_read_at': NOW.isoformat()})
            staged_at = fc['staged_read_at']; age = 0  # v91: recompute, else refreshed read kept old age (57m beside 23:41)
    try: json.dump(fc, open(FILM_CACHE, 'w'))
    except Exception: pass
    live_s = (lv or {}).get('film_seconds')
    # v128: live_film_time keyed only to last ROOT-path commit read 12-11 10:58
    # (unchanged 3093m) after v95 went live 13:59 at 292.8s — the push changed
    # fragments/assets, not the root path. A film_seconds change IS a film
    # change: stamp it with the live head time.
    if live_s is not None and fc.get('live_film_seconds') != live_s:
        _ht = (lv or {}).get('head_time'); _hd = (lv or {}).get('head_date')
        try:
            _hdt = datetime.datetime.strptime(f"{NOW.year}-{_hd} {_ht}", '%Y-%m-%d %H:%M').replace(tzinfo=TZ) if _ht and _hd else NOW
        except Exception: _hdt = NOW
        fc['live_film_time'] = _hdt.isoformat()
        fc['live_film_seconds'] = live_s
        try: json.dump(fc, open(FILM_CACHE, 'w'))
        except Exception: pass
    lset = set(live_beats or [])
    ready_no_build = [b for b in ready if b not in build_any]
    ready_built = [b for b in ready if b in build_done]
    staged_beats = sorted(landed)
    _uni = {b['id'] for b in beats_}
    staged_not_live = [b for b in staged_beats if b in _uni and b not in lset] if live_beats is not None else None  # v138: alias/folded tokens apart, never beats
    staged_not_live_tokens = [b for b in staged_beats if b not in _uni and b not in lset] if live_beats is not None else []
    # how long staging has been ahead: oldest landed stage batch newer than the last commit that changed the
    # live ROOT JSON (the film), not the live branch head (HQ commits move that head without changing the film).
    lh = None
    try: lh = datetime.datetime.fromisoformat(fc['live_film_time']) if fc.get('live_film_time') else None
    except Exception: lh = None
    ahead = [t for t in landed.values() if t and lh and t > lh]
    ahead_min = round((NOW - min(ahead)).total_seconds() / 60) if ahead else (None if lh is None else 0)
    def mmss(x):
        if x is None: return None
        if x < 0: return '-' + mmss(-x)  # v130: staged-live -15.1 read '-1:44.9'
        return ('%d:%04.1f' % (int(x)//60, x % 60)) if abs(x-round(x))>0.05 else '%d:%02d' % (int(x)//60, int(x)%60)  # v128: 292.8 read 4:52, truncating Hadi's 4:52.8 live film
    _ah = ahead_min or 0
    _known_live_pre = sorted({i for f in frags_ for i in fb.get(f, [])})
    _real_gap = [b for b in ready if b not in build_done and b not in set(_known_live_pre)]  # v80: B006 plan-ready+live-known, no build row, read as the blocker; real gap B097a
    # v113: a beat is build-ready only when Hadi stamped its unit's visuals (UNIT.md pipeline:
    # the approved unit PDF releases the build). Locked transcript + unstamped PDF = held.
    _stamped = set()
    try:
        _ue = json.load(open(os.path.join(OUTDIR, 'unit_events.json')))
        for _u in ((bt or {}).get('units') or []):
            _e = _ue.get(_u.get('file')) or {}
            if _e.get('approved') or _e.get('visuals_stamped') or 'visuals APPROVED' in str(_e.get('pdf', '')):
                _stamped.add(_u.get('n'))
    except Exception: pass
    _uof = {b['id']: b.get('unit') for b in beats_}
    _held = [b for b in _real_gap if _uof.get(b) not in _stamped]
    _real_gap = [b for b in _real_gap if _uof.get(b) in _stamped]
    _lf_min = round((NOW - lh).total_seconds() / 60) if lh else None
    red = bool((staged is not None and live_s is not None and staged - live_s > 1 and _ah > 60) or _real_gap)
    _known_live = sorted({i for f in frags_ for i in fb.get(f, [])})  # v72: partial frag read still names known live beats
    _all_ids = sorted(b['id'] for b in beats_)
    # v132: the film bottleneck is gated rows, invisible on the tile:
    # JSON-COMPARTMENTS 379 parked + AUDIO-BASE-100 11 (waiting_for_prev).
    _gates = {}
    try:
        for _p in glob.glob(os.path.join(P, 'jobs', 'ctx', '*.md')):
            _t = open(_p, errors='ignore').read(2500)
            _fm = _t.split('---')[1] if _t.count('---') >= 2 else ''
            _st = re.search(r'^status:\s*(\S+)', _fm, re.M)
            if not _st or not _gate_held_status(_st.group(1)): continue  # v149 pending held too
            # v135: waiting_for_prev prose ('LAYER-B076 picture nodes...')
            # is not a gate; prev = exact id line, waiting_for = id+(:|(|")
            # a row can sit behind TWO gates (LAYER-BG: waiting_for JSON +
            # waiting_for_prev AUDIO-BASE-100); count both, distinct per row
            _ws = _gate_ids_from_fm(_fm, _st.group(1))  # v160 current gate beats prev
            for _g1 in _ws: _gates.setdefault(_g1, []).append((os.path.basename(_p)[:-3], str(_st.group(1)).strip().strip('"')))
    except Exception: pass
    _gate_rows = []
    for _g, _pairs in sorted(_gates.items(), key=lambda x: -len(x[1])):
        _rows = [r for r,_s in _pairs]; _n = len(_rows)
        _n_parked = sum(1 for _r,_s in _pairs if _s=='parked'); _n_pending = _n-_n_parked
        _gp = os.path.join(P, 'jobs', 'ctx', _g + '.md')
        _gst = 'no gate row'
        if os.path.exists(_gp):
            _m = re.search(r'^status:\s*(\S+)', open(_gp, errors='ignore').read(1500), re.M)
            _gst = _m.group(1) if _m else 'unknown'
        _done = _gst.startswith('done')
        _intentional = _g.startswith('RETIRED') or _g == 'FINAL-RUN'  # v145: retired beats + clone-voice final run are parked by decision, not blocking today's film
        _gate_rows.append({'gate': _g, 'parked': _n_parked, 'pending_held': _n_pending, 'held': _n, 'gate_status': _gst,
                           'retarget_debt': _n if _done else 0,
                           'blocking': 0 if (_done or _intentional) else _n,
                           'intentional_parked': _n if _intentional else 0,
                           'rows': sorted(_rows)[:8], 'rows_shown': min(8, _n), 'rows_total': _n, 'pending_rows': sorted(r for r,s in _pairs if s=='pending')[:8], 'label': f'{_g} {_gst} · {_n} held ({_n_parked} parked+{_n_pending} pending)' + (' = retarget debt, gate already done: ' + ','.join(sorted(_rows)[:4]) if _done and _n else ' (intentional, not blocking)' if _intentional else '')})
    return {'beats_total': total, 'plan_ready': len(ready), 'plan_ready_with_build_done': len(ready_built),
            'plan_ready_no_build_done_ids': [b for b in ready if b not in build_done][:40],
            'beats_not_build_done_ids': [b for b in _all_ids if b not in build_done][:40], 'beats_not_build_done_count': len([b for b in _all_ids if b not in build_done]), 'beats_not_build_done_ids_shown': min(40, len([b for b in _all_ids if b not in build_done])), 'beats_not_build_done_note': 'ids capped at 40; beats_not_build_done_count is the full count',
            'build_done_not_landed_ids': [b for b in _all_ids if b in build_done and b not in landed][:60],
            'build_done_not_landed_tokens': [b for b in sorted(build_done) if b not in landed and b not in set(_all_ids)][:60],
            'landed_not_build_done_ids': [b for b in staged_beats if b in _uni and b not in build_done][:60], 'landed_not_build_done_tokens': [b for b in staged_beats if b not in _uni and b not in build_done][:60],
            'beats_live_known': len(_known_live), 'beats_live_known_ids': _known_live[:60], 'beats_live_known_ids_all': list(_known_live), 'beats_live_known_ids_shown': min(60, len(_known_live)), 'beats_live_known_note': 'ids capped at 60 for display; beats_live_known is the full count and ids_all is the full set - never compute from the capped list (v151)',
            'live_frag_missing': [f for f in frags_ if f not in fb], 'live_frag_errors': frag_err, 'live_frag_fallback': sorted(f for f,v in frag_err.items() if 'fallback' in str(v) or 'range-derived' in str(v)),
            'staged_not_live_max': len([b for b in staged_beats if b in _uni and b not in set(_known_live)]),
            'landed_not_live_known': len([b for b in _all_ids if b in landed and b not in set(_known_live)]),
            'landed_not_live_known_ids': [b for b in _all_ids if b in landed and b not in set(_known_live)][:60],
            'build_done_not_landed_count': len([b for b in _all_ids if b in build_done and b not in landed]),
            'build_done_not_landed_ids_note': f'ids = universe beats only (count == list length, of {total}); sub-beat/alias tokens apart in build_done_not_landed_tokens',
            'landed_not_live_known_ids_shown': min(60, len([b for b in _all_ids if b in landed and b not in set(_known_live)])),
            'landed_not_live_known_ids_note': 'ids list capped at 60; landed_not_live_known is the full count',
            'staging_ahead_note': 'minutes since the first staged batch landed after the live film last changed (not staging head age)',
            'plan_ready_no_build_done_count': len([b for b in ready if b not in build_done]),
            'plan_ready_no_build_not_live_ids': [b for b in ready if b not in build_done and b not in set(_known_live)][:40],  # v79: B001/B002 plan-ready+live-known read as missing build
            'plan_ready_no_build_note': 'no_build_done includes beats already live-known (opening beats need no build row); plan_ready_no_build_not_live_ids is the real build gap',
            'chain_note': 'plan_ready -> beats_build_done -> beats_landed_staging -> beats_live_known (partial frag read; beats_live null until all frags read)',
            'plan_ready_no_build_row': len(ready_no_build), 'plan_ready_no_build_ids': ready_no_build[:40],
            'plan_ready_no_build_row_note': 'no build ROW at all; ids already live-known need none — build_gap_count (plan-ready, no build done, not live) is the real gap',  # v85: 3 (B006/B008/B009 live) read as build gap beside build_gap 0
            'plan_ready_no_build_row_not_live_ids': [b for b in ready_no_build if b not in set(_known_live)], 'build_gap_ids': _real_gap[:40], 'build_gap_count': len(_real_gap),
            'beats_build_done': len([b for b in _all_ids if b in build_done]), 'beats_landed_staging': len([b for b in _all_ids if b in landed]),
            'build_done_tokens_raw': len(build_done), 'landed_tokens_raw': len(staged_beats),
            'counts_note': f'beats_build_done/landed count only the {total} beat ids; *_tokens_raw include sub-beat tokens (B023b etc.) from job ids',
            'beats_live': len(live_beats) if live_beats is not None else None,
            'staged_not_live': len(staged_not_live) if staged_not_live is not None else None,
            'staged_not_live_ids': (staged_not_live or [])[:60], 'staged_not_live_tokens': staged_not_live_tokens[:60], 'staged_not_live_note': f'staged_not_live = universe beats only (of {total}); {len(staged_not_live_tokens)} alias/folded tokens apart in staged_not_live_tokens, never beats not live',
            'live_seconds': live_s, 'live_len': mmss(live_s), 'staged_seconds': staged, 'staged_len': mmss(staged),
            'staged_read_at': (staged_at or '')[11:16] or None,
            'staged_age_min': (round(age) if staged_at else None),
            'staged_head': fc.get('staged_head'), 'staging_head': stg.get('head'),
            'staged_stale': bool(staged_at and _staged_is_stale(age, fc.get('staged_head'), stg.get('head'))),
            'staged_note': (f"staged runtime read {(staged_at or '')[11:16]} ({round(age)}m ago) at head {fc.get('staged_head')}; staging head {stg.get('head')} — label stale, do not present as current" if staged_at and _staged_is_stale(age, fc.get('staged_head'), stg.get('head')) else (f"staged runtime read {(staged_at or '')[11:16]} ({round(age)}m ago) at current staging head {stg.get('head')} — current; age is read age only" if staged_at and age > 30 else None)),
            'staging_ahead_min': ahead_min, 'staging_ahead_label': (f"first landed batch after live change waiting {ahead_min}m" if ahead_min else (f"no NEW beat first-landed after live change {lh.strftime('%H:%M') if lh else '?'}; stage batches still landing (last {hm(last_batch)}) — ahead_min counts first-landed beats, not batches" if last_batch and lh and last_batch>lh else f"no landed stage batch after live film change {lh.strftime('%H:%M') if lh else '?'}; staging head {stg.get('head')} {stg.get('head_time')} moved without a landed batch in ledger")), 'last_stage_batch': hm(last_batch) if last_batch else None,
            'red': bool(red or sum(g['retarget_debt'] for g in _gate_rows) or _gate_red_why(_gate_rows, _lf_min)), 'live_film_changed': (datetime.datetime.fromisoformat(fc['live_film_time']).strftime('%m-%d %H:%M') if fc.get('live_film_time') else None), 'live_frags_read': f'{live_frags_read}/{len(frags_)}',
            'runtime_gap': mmss(staged - live_s) if (staged and live_s) else None,  # v83: 1236 min wait read as runtime gap beside 13:17->4:38 (8:39)
            'build_held_ids': _held[:40], 'build_held_count': len(_held), 'stamped_units': sorted(x for x in _stamped if x is not None),
            'build_held_note': 'plan-ready, not built, not live, but the unit PDF visuals are not stamped by Hadi yet — held by the unit pipeline, not a build gap',
            'live_film_unchanged_min': _lf_min, 'gates': _gate_rows, 'gates_retarget_debt': sum(g['retarget_debt'] for g in _gate_rows), 'gates_blocking_parked': sum(g['blocking'] for g in _gate_rows), 'gates_intentional_parked': sum(g.get('intentional_parked',0) for g in _gate_rows), 'gates_retarget_note': 'blocking = parked behind an undone gate that blocks today (top gate named in red_why); RETIRED-BEAT + FINAL-RUN parked by decision apart in gates_intentional_parked; DONE gate = retarget debt', 'gates_note': 'held (parked+pending) rows by waiting_for/waiting_for_prev gate id (plans/jobs/ctx fm); gate_status from the gate row file, no gate row = L-614 fault',
            'red_why': ' · '.join([x for x in [
                _gate_red_why(_gate_rows, _lf_min),
                (f"{sum(g['retarget_debt'] for g in _gate_rows)} row(s) parked behind a DONE gate (retarget debt: {','.join(r for g in _gate_rows if g['retarget_debt'] for r in g.get('rows', [])[:4])})" if sum(g['retarget_debt'] for g in _gate_rows) else ''),
                (('live film unchanged %dh%02dm (since %s) · first staged batch waiting %dh%02dm for promotion · live %s behind staged' % (_lf_min // 60, _lf_min % 60, lh.strftime('%m-%d %H:%M'), _ah // 60, _ah % 60, mmss(staged - live_s))) if (staged and live_s and staged - live_s > 1 and _ah > 60 and _lf_min is not None) else ''),
                (f"staged {mmss(staged)} (read {(staged_at or '')[11:16]} at head {fc.get('staged_head')}) is {abs(staged - live_s):.1f}s SHORTER than live {mmss(live_s)} - {_staged_shorter_label(staged-live_s, _staged_is_stale(age, fc.get('staged_head'), stg.get('head')), (open(os.path.expanduser('~/workspace/section-zero/polish/plans/jobs/ctx/52433.md'),errors='ignore').read() if os.path.exists(os.path.expanduser('~/workspace/section-zero/polish/plans/jobs/ctx/52433.md')) else ''))}" if (staged and live_s and live_s - staged > 1) else ''),
                ('build gap: ' + ','.join(_real_gap[:6]) + ' plan-ready, no build done, not live' if _real_gap else '')] if x]),
            'note': 'plan-ready = Context scorer (beat files); build row = SKEL/ATOM/EXEC/LAYER/ALT job file, done = status done*; landed = jobs/ledger/stage-*.json (written after ref PATCH 200); live = beat ids in live fragments at live head; staged = root JSON duration on muse/sz-next',
            'source': {'file': 'beat scorer + plans/jobs/ctx/*.md + plans/jobs/ledger/stage-*.json + GitHub live fragments / sz-next root JSON (cached by head)', 'read_at': hm(NOW)}}

def video_tree():
    import base64, tree as TR
    # v32: root fetch by branch name missed the 10-min cache (live() caches
    # ref=<sha>) and reader-cap 304 staled the WHOLE tree at 23:02, so tree
    # plan_ready read 5 while local beat files said 13. Beat context is
    # local and fresh — only root units need GitHub; reuse any cached root.
    root = None; root_stale = None
    try:
        rj = gh('GET', f'/repos/{REPO}/contents/{ROOT_PATH}?ref={VIDEO}')
        root = json.loads(base64.b64decode(rj['content'])) if rj.get('content') else None
    except Exception:
        for _k, _v in _GH_CACHE.items():
            if ROOT_PATH in _k and isinstance(_v.get('body'), dict) and _v['body'].get('content'):
                root = json.loads(base64.b64decode(_v['body']['content']))
                root_stale = datetime.datetime.fromtimestamp(_v['ts'], TZ).strftime('%H:%M')
                break
        if root is None: raise
    _fs0 = json.load(open(P + '/.sz_jobs_base/jobs/P062-full-video/final_script.json'))
    _fs0 = _fs0['beats'] if isinstance(_fs0, dict) else _fs0
    # v100: tree universe = unitmap (point ids, locked order); final_script only lends start/text (alias-resolved)
    import unitmap as _UM
    _bymap = {}
    for _b in _fs0:
        _bymap[_UM.canon(str(_b.get('id') or ''))[0]] = _b
    fs = [{'id': b, 'start': (_bymap.get(b) or {}).get('start'), 'text': (_bymap.get(b) or {}).get('text') or ''} for b in _UM.build()['beats']]
    rt = None
    try:
        ref = gh('GET', f'/repos/{REPO}/git/ref/heads/muse/sz-jobs')
        cm = gh('GET', f"/repos/{REPO}/git/commits/{ref['object']['sha']}")
        tr = gh('GET', f"/repos/{REPO}/git/trees/{cm['tree']['sha']}?recursive=1")
        if not tr.get('truncated'):
            rt = {e['path']: e['sha'] for e in tr['tree'] if e['type'] == 'blob' and e['path'].startswith(TR.PRE)}
    except Exception as e:
        recovered.append(f'tree sync unavailable ({e}) — synced flags null, beat scores local/fresh')
    # v24: drop the G1–G6 groups (142 KB, 25% of the snapshot) — page v13 removed
    # the Groups toggle and the tree renders from arc steps + units only.
    r = TR.build(C, root, fs, rt, hm(NOW))
    # v75: v24 popped groups (142KB with unit_list) — that hid the 21 context
    # units Hadi asked for 14:53 (row 7115); keep slim groups, drop unit_list.
    r['groups'] = [{k: g.get(k) for k in ('id','name','units','state','chips','first','last','beats','score','plan_ready','synced','rows')} for g in r.get('groups', [])]
    r['groups_note'] = f"groups = context units U1..Un ({len(r['groups'])} since UNIT-ANCHOR-2303) (unitmap: UNITS.md + locked transcripts, absorbed units dropped); units = {len(r.get('units', []))} live-root film units — two layers"
    # v60: tree units are live-root JSON units (10, U09/U10 hold 0 beats)
    # beside plans/context/UNITS.md 21 beat units — same word, two truths.
    _empty = [u.get('id') for u in r.get('units', []) if not u.get('beats')]
    r['units_empty'] = _empty
    # v91: unit dirs include retired tombstones unit-18..21; groups is the live map (17)
    r['context_units'] = len(r['groups']); r['beat_units_total'] = r['context_units']
    try: r['unit_dirs_total'] = len([d for d in os.listdir(C + '/units') if d.startswith('unit-')])
    except Exception: r['unit_dirs_total'] = None
    r['film_units'] = len(r.get('units', []))
    r['units_with_beats']=sum(1 for u in r.get('units',[]) if u.get('beats')); r['units_empty_count']=len(_empty)
    r['units_face_label'],r['units_counts_unavailable']=_tree_units_label(r.get('units',[]),r['context_units'])
    if r['units_counts_unavailable']:
        r['units_empty']=[]; r['units_empty_count']=0
        r['units_note'] = f"film units {len(r.get('units', []))} (live root JSON; per-unit beat counts unavailable in root compartments — not empty placeholders) · context units {r['context_units']} (plans/context/UNITS.md via completeness groups; {r['unit_dirs_total']} unit dirs incl. retired tombstones) — two layers, never one count (CTXREV-1143)"
    else:
        r['units_note'] = f"film units {len(r.get('units', []))} (live root JSON; {', '.join(_empty) or 'none'} = empty placeholders, 0 beats) · context units {r['context_units']} (plans/context/UNITS.md via completeness groups; {r['unit_dirs_total']} unit dirs incl. retired tombstones) — two layers, never one count (CTXREV-1143)"
    if root_stale: r['root_cached_since'] = root_stale
    return r

AGENTS = None
def noema_effect():
    """v34 (Hadi 01:11 'are you doing your job?'): Noema was shown 'active' from
    her HQ report count (16/h) while the job files show 0 rows she finished.
    Measure her from files only (CORE R6): rows owner noema done in 60 min,
    reviewed >=70%; takeover switch from dispatcher/NOEMA_TAKEOVER."""
    import glob as _g
    lo = NOW - datetime.timedelta(hours=1)
    r = {'owned': 0, 'pending': 0, 'waiting_context': 0, 'claimed_running': 0, 'done_total': 0,
         'done_60m': 0, 'reviewed_60m': 0, 'effective_60m': 0, 'taken_by_ravi': 0, 'taken_done': 0}
    for f in _g.glob(P + '/jobs/ctx/*.md'):
        try: t = open(f, errors='ignore').read(2500)
        except Exception: continue
        if not t.startswith('---'): continue
        fm = t.split('---', 2)[1]
        g = lambda k: ((re.search(r'^' + k + r':\s*(.*)$', fm, re.M) or [None, ''])[1] or '').strip().strip('"')
        o, st, tf = g('owner').lower(), g('status'), g('taken_from')
        if tf.startswith('noema'):
            r['taken_by_ravi'] += 1
            if st.startswith('done') or st.startswith('reviewed-'): r['taken_done'] += 1
        if o != 'noema': continue
        r['owned'] += 1
        if st == 'pending': r['pending'] += 1
        elif st == 'waiting-context': r['waiting_context'] += 1
        elif st in ('claimed', 'running'): r['claimed_running'] += 1
        elif st.startswith('done') or st.startswith('reviewed-'):  # v83: reviewed-effective rows (8053/8056) were outside the done universe, so reviewed_60m stayed 3 after two verdicts
            r['done_total'] += 1
            try:
                u = datetime.datetime.strptime(g('updated')[:16], '%Y-%m-%d %H:%M').replace(tzinfo=TZ)
                if u >= lo:
                    r['done_60m'] += 1
                    # v40: Noema's different-worker reviews are body lines
                    # ('review: PASS effective ...', 'verdict: PASS effective'),
                    # not front-matter review.effective — reading fm only gave
                    # reviewed_60m=0 beside 15 PASS rows. Last verdict wins
                    # (a FAIL of a prior claim is superseded by the later PASS).
                    ev = (re.search(r'^\s+effective:\s*(\S+)', fm, re.M) or [None, ''])[1].lower().strip('\\"\'')  # v83: fm effective: \"yes\" escaped-quote form never matched yes/no
                    if ev in ('yes', 'no', 'true', 'false'):
                        r['reviewed_60m'] += 1
                        if ev in ('yes', 'true'): r['effective_60m'] += 1
                    else:
                        try: body = open(f, errors='ignore').read()
                        except Exception: body = ''
                        vs = re.findall(r'(?im)^(?:review\b[^\n]*?\b(PASS|FAIL)\b|\s+verdict:\s*(PASS|FAIL)\b|## REVIEW[^\n]*effective:\s*(yes|no)\b)', body)
                        flat = [a or b or c for a, b, c in vs]
                        if flat:
                            r['reviewed_60m'] += 1
                            if flat[-1].lower() in ('pass', 'yes'): r['effective_60m'] += 1
            except Exception: pass
    rate = r['effective_60m'] / r['reviewed_60m'] if r['reviewed_60m'] else 0
    r['effective'] = r['done_60m'] >= 10 and r['reviewed_60m'] >= 5 and rate >= 0.7
    r['rule'] = '>=10 rows done in 60 min and >=5 reviewed at >=70% (Hadi 00:43)'
    try: r['takeover'] = open(GOAL_HF + '/dispatcher/NOEMA_TAKEOVER').read().strip()[:20]
    except Exception: r['takeover'] = None
    r['source'] = 'plans/jobs/ctx/*.md front matter (owner/status/updated/review.effective) + dispatcher/NOEMA_TAKEOVER; HQ report counts are claims, not work'
    # v39 (DIAGNOSIS-0226, flag dash-flag-20261212-0233-1): local plans/ was
    # 2,136 files behind muse/sz-jobs and the pusher overwrote Noema's newer
    # branch work, so a local done_60m verdict reads as her score when it is
    # only the stale copy's. Until pull-down/merge-before-push lands and a
    # branch-truth count exists, the verdict is unverified, never ineffective.
    # v64 (Hadi 12:25, flag dash-20261212-0113 re-escalated 11 h on an unmeasured
    # number): the pusher pulls muse/sz-jobs down every ~3-min cycle
    # (branchsync, gitq/LOG.md 'sync snap N pulled N ... conflicts N'). The local
    # job files ARE branch-fresh when the newest pusher line is <=10 min old and its
    # pull did not fail. Then the verdict is real; otherwise unverified with the reason.
    r['stale_local'] = True
    r['branch_sync'] = None
    try:
        _gl = [l for l in open(GOAL_HF + '/gitq/LOG.md', errors='ignore').read().splitlines() if '| sync snap ' in l]
        if _gl:
            _l = _gl[-1]
            _t = datetime.datetime.strptime(_l[:19], '%Y-%m-%d %H:%M:%S').replace(tzinfo=TZ)
            _m = re.search(r'sync snap (?:fail (\S+)|(\S+)) pulled (\d+) created (\d+) merged (\d+) localwins (\d+) conflicts (\d+)', _l)  # v87: 'sync snap fail IncompleteRead pulled 5...' broke the old regex -> pulled/conflicts null, verdict said 'not seen in 10 min' for a 1m-old failed pull
            # v64: gitq line stamped 12:34 read at generated 12:33 gave age=-1
            # and ok=False, so a fresh pull-down read unverified (L-226 clamp).
            # v74/v161: flag only >2 min ahead of the panel READ time (v74 used
            # collect-start NOW; a 193.8s collect then flagged stamps written
            # during itself - snapshot840 at13:45 future=true beside ok=true).
            _age, _future = _branch_sync_timing(_t)
            _ok = bool(_m) and not _m.group(1) and bool(_m.group(2)) and _m.group(2).isdigit() and 0 <= _age <= 10
            r['branch_sync'] = {'at': _l[11:16], 'age_min': _age, 'future_stamp': _future, 'ok': _ok,
                                'pulled': int(_m.group(3)) if _m else None, 'conflicts': int(_m.group(7)) if _m else None, 'fail_reason': (_m.group(1) if _m else None),
                                'source': 'goal hidden_files/gitq/LOG.md (pusher pull-down of muse/sz-jobs each cycle)'}
            r['stale_local'] = not _ok
    except Exception as _e:
        r['branch_sync'] = {'error': f'{type(_e).__name__}: {_e}'}
    r['effective_local_only'] = r['effective']
    # v64: her reviewed/effective are her own workers' verdicts; Ravi's 1-in-5
    # cross-check (dispatcher LOG 'noema xchk: N, agree A/N') decides whether those count.
    r['xchk'] = None
    try:
        _x = re.findall(r'^-? ?(\d\d:\d\d)[^\n]*?noema xchk: (\d+),? agree (\d+)/(\d+)', open(GOAL_HF + '/dispatcher/LOG.md', errors='ignore').read(), re.M)  # v98
        if _x:
            _a, _n = int(_x[-1][2]), int(_x[-1][3])
            _xa = round((NOW - NOW.replace(hour=int(_x[-1][0][:2]), minute=int(_x[-1][0][3:5]), second=0, microsecond=0)).total_seconds() / 60)
            if _xa < -5: _xa += 1440  # v94: HH:MM-only stamp is yesterday's, not future
            r['xchk'] = {'at': _x[-1][0], 'agree': _a, 'n': _n, 'age_min': _xa, 'stale': _xa > 45, 'source': 'goal hidden_files/dispatcher/LOG.md'}
            if _n >= 5 and _a / _n < 0.7 and r['effective'] and _xa <= 45:  # v83: stale xchk 1/6 at 15:39 (239m) vetoed a passing 26/9/7 at 19:41
                r['effective'] = False
                r['xchk']['note'] = f'self-review verdicts not confirmed: Ravi cross-check agrees {_a}/{_n} (<70%), so her yes verdicts do not count'
    except Exception: pass
    # v112: takeover on = Ravi workers still cover her rows, so she is not
    # effective whatever the counts say (Hadi 06:34 screenshot). Counts kept
    # in effective_local_only; flip + fresh xchk are what is owed.
    r['counts_pass'] = bool(r['effective'])
    if r.get('takeover') == 'on' and r['effective']:
        r['effective'] = False
        r['takeover_note'] = 'counts pass but takeover still on — not effective until dispatcher flips it and a fresh Ravi xchk confirms'
    if r['stale_local']:
        _bs = r.get('branch_sync') or {}
        r['verdict'] = (f"unverified — pusher pull-down FAILED at {_bs.get('at')} ({_bs.get('fail_reason')}, gitq/LOG.md), local files may be behind the branch" if _bs.get('fail_reason') else 'unverified — pusher pull-down of muse/sz-jobs not seen in the last 10 min (gitq/LOG.md), local files may be behind the branch')
        r['effective'] = None
    else:
        r['branch_sync']['clean']=_branch_clean(r.get('branch_sync')); r['branch_sync']['label']=('clean pull-down' if r['branch_sync']['clean'] else f"pull-down ok with {r['branch_sync'].get('conflicts')} conflicts — not clean")
        r['verdict'] = ('effective' if r['effective'] else 'not effective') + f" — branch-fresh job files (pull-down {r['branch_sync']['at']}, {r['branch_sync']['age_min']} min ago): done_60m {r['done_60m']}, reviewed_60m {r['reviewed_60m']}, effective_60m {r['effective_60m']}" + (f"; {r['xchk']['note']}" if r.get('xchk') and r['xchk'].get('note') else '') + f"; takeover {r.get('takeover')}" + (f"; pull-down conflicts {r['branch_sync'].get('conflicts')} (ok beside conflicts — local wins may hide branch rows)" if (r.get('branch_sync') or {}).get('conflicts') else '') + (f"; Ravi xchk {r['xchk']['agree']}/{r['xchk']['n']} at {r['xchk']['at']} ({r['xchk']['age_min']}m ago, stale — not a veto, fresh xchk owed)" if r.get('xchk') and r['xchk'].get('stale') else '')  # v85: 'effective' alone hid takeover on + xchk 1/6 stale 295m
    return r

def trajectories():
    """v77 (Hadi 2026-12-12 15:29 + 16:00/16:03): 24 h trajectory layer. Series come from
    tldr/dash/trend_dash.py export_series() — the SAME function the main-chat TLDR chart
    uses, so the Space never shows different numbers. Values only; no interpolation."""
    import importlib, time as _t
    _d = os.path.expanduser('~/workspace/goals/section-zero-polish-through-language-space/tldr/dash')
    if _d not in sys.path: sys.path.insert(0, _d)
    # v84 (flag 1944-2 recurrence): trend_spawns.json was refreshed only by
    # hand in TLDR runs, so trajectories workers went stale within the hour
    # (48.3m at 20:28, 4th flag of the class). spawns.sql now carries the
    # same 15-min buckets as trend| rows and this lane queries it every
    # 15 min — write trend_spawns.json here, one writer, no manual step.
    try:
        _sp = json.load(open(OUTDIR + '/spawns.json'))
        _tr = []
        for _r in _sp.get('rows', []):
            _w = str(_r.get('win', ''))
            if _w.startswith('trend|'):
                _p = _w.split('|')
                _tr.append([int(_p[1]), float(_p[2]), float(_p[3]), float(_p[4]), int(float(_p[5]))])
        if len(_tr) >= 90:
            _qa = datetime.datetime.strptime(_sp['queried_at'], '%Y-%m-%d %H:%M:%S').replace(tzinfo=TZ)
            _out = os.path.expanduser('~/workspace/goals/section-zero-polish-through-language-space/hidden_files/tldr/trend_spawns.json')
            json.dump({'queried_at_epoch': int(_qa.timestamp()), 'bucket_s': 900,
                       'cols': ['t', 'build', 'review', 'other', 'fin'], 'rows': sorted(_tr)}, open(_out, 'w'))
    except Exception:
        pass  # stale label in snapshot stays the alarm
    import trend_dash as TD
    importlib.reload(TD)  # NOW/GRID are module-level: reload so they are fresh each collect
    S = TD.export_series()
    def r1(v): return None if v is None else round(v, 1)
    def last_dir(ts, vs, back=3600):
        if not ts or not vs: return None
        cur = vs[-1]; prev = TD.at(ts, vs, ts[-1] - back)
        if cur is None or prev is None: return {'now': cur, 'd1h': None, 'dir': 'n/a'}
        d = r1(cur - prev)  # direction from the rounded delta (0.0 never reads 'up')
        return {'now': r1(cur), 'd1h': d, 'dir': 'up' if d > 0 else ('down' if d < 0 else 'flat')}
    g = S['grid']; w = S['workers']; c = S['context']
    out = {
        'axis': {'t0': S['t0'], 'now': S['now'], 'step_s': S['step'], 'tz': 'America/New_York',
                 't0_hm': datetime.datetime.fromtimestamp(S['t0'], TZ).strftime('%a %H:%M'),
                 'now_hm': datetime.datetime.fromtimestamp(S['now'], TZ).strftime('%a %H:%M')},
        'grid': [int(x) for x in g],
        'workers': {'t': [int(x) for x in w['t']], 'ravi': [r1(x) for x in w['ravi']], 'reviewers': [r1(x) for x in w['reviewers']],
                    'read_min_ago': w['read_min_ago']},
        'slots': {'t': [int(x) for x in S['slots']['t']], 'v': S['slots']['v']},
        'noema_planned': {'t': [int(x) for x in S['noema_planned']['t']], 'v': S['noema_planned']['v'], 'label': S['noema_planned']['label']},
        'rows': S['rows'], 'batches': [{'t': int(b['t']), 'n': b['n'], 'label': b['label']} for b in S['batches']],
        'log_first': int(S['log_first']),
        'log_first_hm': datetime.datetime.fromtimestamp(S['log_first'], TZ).strftime('%m-%d %H:%M'),
        'per_hour': S['per_hour'],
        'context': {'t': [int(x) for x in c['t']], 'completeness': c['completeness'], 'plan_ready': c['plan_ready']},
        'notes': {**S['notes'], 'rows_defs': 'pending = pending+needs-target; held = waiting-*/blocked/deferred; review = done-unreviewed+machine-checked+landed-staging (so review can exceed quality.pending_review = done-unreviewed only); done = done+done-skip (trend_dash GROUP map)'},
        'source': 'tldr/dash/trend_dash.py export_series() (same series as the main-chat TLDR chart): hidden_files/tldr/trend_spawns.json, hidden_files/gitq/commits.jsonl, plans/jobs/ledger, plans/jobs/ctx front matter, dispatcher/scale_log.md + SLOTS, hq/noema/drive_fresh.json, plans/context/completeness_history.jsonl',
    }
    out['dir'] = {
        'workers': last_dir(w['t'], w['ravi']), 'reviewers': last_dir(w['t'], w['reviewers']),
        'slots': last_dir(S['slots']['t'], S['slots']['v']),
        'pending': last_dir(g, S['rows']['pending']), 'held': last_dir(g, S['rows']['held']), 'review': last_dir(g, S['rows']['review']),
        'finished_h': last_dir(g, S['per_hour']['finished']), 'reviews_h': last_dir(g, S['per_hour']['reviews']),
        'plan_ready': last_dir(c['t'], c['plan_ready']), 'completeness': last_dir(c['t'], c['completeness']),
    }
    sa = w['read_min_ago']
    for _k in ('workers','reviewers'):  # v79: dir 'now' read current beside 86m-old spawn data
        if isinstance(out['dir'].get(_k), dict):
            out['dir'][_k]['stale'] = bool(sa is None or sa > 30); out['dir'][_k]['age_min'] = sa
    out['axis']['note'] = 'axis now = trend_dash read time; snapshot generated_at = collect start, so axis can read a minute ahead'
    out['notes']['workers_stale'] = (f'worker spawn data {sa}m old — last point is not now' if sa is not None and sa > 30 else None)
    out['notes']['dir_now'] = 'dir.workers/reviewers now = 15-min average busy (agent DB), not dispatcher running/slots; dir.pending/held/review use rows_defs universes, not jobs.counts/quality.pending_review'  # v80: 6.5 beside workers 4/4, review 50 beside pending_review 34
    try:
        _strat=json.load(open(P + '/hq/STRATEGY.json'))
        _hist=[json.loads(l) for l in open(os.path.expanduser('~/workspace/goals/section-zero-polish-through-language-space/hidden_files/strategy/HISTORY.jsonl')) if l.strip()]
    except Exception:
        _strat=None; _hist=[]
    out['strategy']=_strategy_band(_strat,_hist,NOW)
    if isinstance(_strat,dict) and isinstance(out['strategy'],dict):  # v152 ESC due-soon invisible in band
        _esc=_strat.get('esc_unclaimed') or []
        out['strategy']['esc_unclaimed']=_esc; out['strategy']['esc_unclaimed_count']=len(_esc)
        out['strategy']['claimable']=_strat.get('claimable'); out['strategy']['actions']=_strat.get('actions')
        # v155: STRATEGY mins froze at its t (09:28: dl09:40 = +12m, label
        # '0 overdue' still shown after 09:40); recompute vs collect NOW.
        def _esc_mins_now(e):
            try:
                _dl=datetime.datetime.strptime(str(e.get('dl'))[:5],'%H:%M').replace(year=NOW.year,month=NOW.month,day=NOW.day,tzinfo=TZ)
                return round((_dl-NOW).total_seconds()/60)
            except Exception:
                return e.get('mins')
        for e in _esc:
            if isinstance(e,dict):
                # v156: STRATEGY dl froze at its t; a re-date in the row
                # fm (48252 dl11:10 at 10:31) must win over STRATEGY10:28.
                try:
                    _rf=open(f"{P}/jobs/ctx/{str(e.get('row')).split('-')[0]}.md").read(4000)
                    # redo rows (34787-R) share the parent file, whose fm
                    # deadline/status are the parent's (09:10/done) — only
                    # a pending row's fm deadline overrides STRATEGY.
                    _dl163,_src163=_esc_effective_dl(_rf,e.get('dl'))  # v163 waiting_for re-date wins
                    if _dl163 and _dl163!=e.get('dl'):
                        e['dl_strategy']=e.get('dl'); e['dl']=_dl163; e['dl_source']=_src163
                except Exception:
                    pass
                _st2,_cl2=_row_status_claimed(f"{P}/jobs/ctx/{str(e.get('row')).split('-')[0]}.md")
                if _st2: e['status_now']=_st2
                if _cl2: e['claimed_by_now']=_cl2
                e['mins_now']=_esc_mins_now(e)
        _claimed=[e for e in _esc if isinstance(e,dict) and (e.get('status_now') in ('claimed','running','done','done-unreviewed') or e.get('claimed_by_now'))]
        if _claimed:
            out['strategy']['esc_claimed_since']=[{'row':e.get('row'),'status_now':e.get('status_now'),'claimed_by_now':e.get('claimed_by_now')} for e in _claimed]
            _esc=[e for e in _esc if e not in _claimed]; out['strategy']['esc_unclaimed']=_esc; out['strategy']['esc_unclaimed_count']=len(_esc)
        _depth2=[e for e in _esc if isinstance(e,dict) and _esc_depth2(e.get('id'))]
        if _depth2:
            out['strategy']['esc_depth2_count']=len(_depth2); out['strategy']['esc_depth2_rows']=[e.get('row') for e in _depth2]
            out['strategy']['esc_depth2_note']='ESC-CLAIMED-PASTDL-ESC-ALARM-* alarm-of-alarm rows apart (L-877): parent ESC-ALARM row is the debt, depth-2 never counts as unclaimed/overdue'
            _esc=[e for e in _esc if e not in _depth2]; out['strategy']['esc_unclaimed']=_esc; out['strategy']['esc_unclaimed_count']=len(_esc)
        _over=sum(1 for e in _esc if isinstance(e.get('mins_now'),(int,float)) and e['mins_now']<0)
        out['strategy']['esc_overdue_now']=_over; out['strategy']['esc_overdue_strategy']=_strat.get('esc_overdue')  # v157 face 0 unclaimed-overdue beside STRATEGY esc_overdue1 total
        _soon=sum(1 for e in _esc if isinstance(e.get('mins_now'),(int,float)) and 0<=e['mins_now']<=30)
        out['strategy']['esc_face_label']=(f"{len(_esc)} ESC deadline rows unclaimed ({_over} overdue, {_soon} due <=30m, {len(_esc)-_over-_soon} later; deadline rows, not review backlog): "+", ".join(f"{e.get('row')}({e.get('lane')} dl{e.get('dl')})" for e in _esc[:4])+(f" +{len(_esc)-4} more" if len(_esc)>4 else "")+(f" · STRATEGY esc_overdue {_strat.get('esc_overdue')} total at STRATEGY time, its universe — recomputed unclaimed overdue above governs" if isinstance(_strat.get('esc_overdue'),int) and _strat.get('esc_overdue')!=_over else "") +(f" · +{len(_depth2)} depth-2 alarm-of-alarm apart (L-877)" if _depth2 else "") if _esc else "0 ESC deadline rows unclaimed due <=30m")
    out['stale'] = {'workers': (sa is None or sa > 30), 'workers_age_min': sa,
                    'context': (not c['t']) or (S['now'] - c['t'][-1]) > 1800,
                    'context_age_min': None if not c['t'] else round((S['now'] - c['t'][-1]) / 60, 1)}
    return out


def main():
    global AGENTS
    AGENTS = running_agents()
    jl = panel('jobs', joblist)
    jf = panel('jobfiles', jobfiles)
    sx = panel('stats', stats)
    bt = panel('beats', lambda: beats(jl, sx))
    lv = panel('live', live)
    up_ = panel('unit_pipeline', lambda: __import__('unit_pipeline').build(P, bt, (lv or {}).get('fragments') if isinstance(lv, dict) else None))  # v116; v129 live frags -> SKEL-U audio live
    ac = panel('activity', activity)
    sb = panel('stretch', lambda: stretch(lv, bt, jl))
    # v103: tree + film_pipeline carry the beat universe (unitmap) — they ran
    # last and were served stale (tree since 01:45 = pre-unitmap letter ids,
    # film beats_total 124) because noema 40s + swarms 49s ate the 110s
    # deadline under load. Universe panels run before the slow lanes panels.
    fp_ = panel('film_pipeline', lambda: film_pipeline(bt, lv))  # v112: before tree (22s) — film denominator went stale 186 vs beats 190
    tj = panel('trajectories', trajectories)  # v112: before tree too — TRENDS stale-served 06:06 panel at 06:29
    vt = panel('tree', video_tree)
    nq = panel('noema', lambda: noema(jl, sx))
    sp = panel('agents', spawns)
    og = panel('origins', lambda: origins(jl, sx, nq))  # v107: cheap panel before lanes (39.8s) — deadline starved it
    ln = panel('lanes', lanes)
    fl = panel('flow', lambda: flow(bt, lv))  # v105: 43s, slowest with swarms — last
    sw = panel('swarms', swarms)  # slowest panels last: deadline serves them stale, not TRENDS/ORIGINS
    # v30: headline truth = the one live scan (see jobfile_review_scan).
    # jobstats cache stays only for rail/ghost fields it alone computes.
    if isinstance(jf, dict) and 'error' not in jf and isinstance(sw, dict) and sw.get('scan'):
        _sc = sw['scan']; _st = _sc['statuses']
        jf.update({'total': _sc['total'], 'done': _st.get('done', 0), 'done_unreviewed': _st.get('done-unreviewed', 0), 'partial': _st.get('partial', 0) + _st.get('done-partial', 0),
                   'pending': _st.get('pending', 0), 'skipped': _st.get('skipped', 0) + _st.get('done-skip', 0),  # v39
                   'duplicate': _st.get('duplicate', 0), 'deferred': _st.get('deferred', 0),
                   'waiting_context': _st.get('waiting-context', 0),
                   'machine_checked': _st.get('machine-checked', 0),
                   'running': _st.get('running', 0), 'claimed': _st.get('claimed', 0),
                   'reviewed': _sc['reviewed'], 'effective': _sc['effective'], 'wrong': _sc['wrong'],
                   'statuses': _st, 'scan_last_hour': _sc['last_hour']})
        _mapped = {'done','done-unreviewed','pending','skipped','done-skip','duplicate','deferred','waiting-context','machine-checked','running','claimed'}
        jf['other'] = sum(v for k, v in _st.items() if k not in _mapped)
        jf['source'] = {'file': 'plans/jobs/ctx/*.md front matter (one live scan: total/counts/owners/swarms)', 'read_at': hm(NOW), 'stale_since': None}
    # Ravi side for the side-by-side — v20: headline counts from job files (the
    # only state), not the lagging view (17:44: view done 144 vs files 158 —
    # the page showed two different "jobs done" numbers); the three '—' rows
    # get real counters with documented sources, or None (page omits the row).
    ravi = None
    if isinstance(jl, dict) and 'counts' in jl and isinstance(sx, dict) and 'rows' in sx:
        ni = sx.get('noema_in_stats_csv', 0)
        jf_ok = isinstance(jf, dict) and 'error' not in jf
        try:
            # v20: LOCAL git log, not the GitHub API — the muse/sz-dashboard
            # branch on GitHub inherits ~900 main-repo job commits as ancestry
            # (head a33f20bd is not even in the local repo), so the API count
            # (959) is not Ravi's dashboard work; local log today is (32).
            out = subprocess.run(['git', '-C', OUTDIR, 'log', '--since', NOW.strftime('%Y-%m-%d 00:00'),
                                  '--format=%H'], capture_output=True, text=True, timeout=30)
            branch_commits = len([l for l in out.stdout.splitlines() if l.strip()]) if out.returncode == 0 else None
        except Exception as e:
            errors.append(f'ravi branch commits: {e}'); branch_commits = None
        try:
            hq = json.load(open(P + '/hq/HQ.json'))
            today = NOW.strftime('%Y-%m-%d')
            reports = sum(1 for m in hq.get('messages', []) if str(m.get('at', '')).startswith(today)
                          and str(m.get('from', '')) in ('HQ (main chat)', 'HQ (main)', 'Section Zero · Dashboard (b524f088)'))
        except Exception as e:
            errors.append(f'ravi reports: {e}'); reports = None
        _bo = ((sw.get('scan') or {}).get('by_owner') or {}).get('ravi') if isinstance(sw, dict) else None
        ravi = {'done': _bo['done'] if _bo else (jf['done'] if jf_ok else jl['counts']['done']),
                'done_all_owners': jf['done'] if jf_ok else jl['counts']['done'],
                'owner_note': 'done/reviewed/effective/pending_review = owner ravi* job files only (v42; was all-owner totals beside Noema subset)',
                'joblist_done': jl['counts']['done'], 'joblist_running': jl['counts']['running'],
                'running': _bo['running'] if _bo else ((jf.get('running', 0) + jf.get('claimed', 0)) if jf_ok else jl['counts']['running']),
                'stats_rows': sx['rows'] - ni,
                # v30: STATS view lagged files 219/141 vs 314/233 reviewed/effective
                'reviewed': _bo['reviewed'] if _bo else (jf['reviewed'] if jf_ok else sx['reviewed']),
                'effective': _bo['effective'] if _bo else (jf['effective'] if jf_ok else sx['effective']),
                'pending_review': _bo['done_unreviewed'] if _bo else (jf.get('done_unreviewed') if jf_ok else sx.get('pending_review')),  # v47 row 5425
                'branch_commits_today': branch_commits,
                'branch_commits_note': 'Local git log on muse/sz-dashboard today (GitHub branch inherits main-repo history; API count unusable)',
                # v57: joblist_done/running are the CTX_JOBLIST view (all
                # owners, lagging) beside owner-ravi file counts — 2187/4
                # beside done 1864/running 1 read as Ravi contradicting
                # himself. Label the view + its lag.
                'joblist_note': 'joblist_* = CTX_JOBLIST.md view, all owners, lagging job files (see jobs.drift); done/running = owner ravi* job files',
                'joblist_running_delta': jl['counts']['running'] - (_bo['running'] if _bo else jl['counts']['running']),
                'reports_today': reports,
                'reports_today_note': 'HQ.json messages from Ravi (main + dashboard chats) today',
                'szjobs_commits_today': (nq.get('szjobs_commits_today') or {}).get('ravi') if isinstance(nq, dict) else None}
    if isinstance(jl, dict) and 'counts' in jl and isinstance(jf, dict) and 'error' not in jf:
        jl['jobfiles'] = jf
        # v15 (Hadi 17:08 'is it ceremony or fake?'): headline counts = job files (the only state since 15:19),
        # the generated view is kept as view_counts so its lag stays visible
        jl['view_counts'] = dict(jl['counts']); jl['view_total'] = jl.get('total')
        jl['counts'] = {'done': jf['done'], 'done_unreviewed': jf['done_unreviewed'], 'partial': jf['partial'], 'running': jf.get('running', 0) + jf.get('claimed', 0),
                        'pending': jf['pending'], 'skipped': jf['skipped'], 'duplicate': jf['duplicate'],
                        'deferred': jf.get('deferred', 0),
                        # v25: waiting-context (atomic rail, Hadi 20:18) was
                        # dropped — counts summed to 3069 of 3443 total.
                        'waiting_context': jf.get('waiting_context', 0),
                        # v29: machine-checked (VERIFY-SKEL machine-only
                        # passes, Hadi 21:52 fake-pass rule) was dropped —
                        # counts summed 3665 of 3681 (✅ check 22:22).
                        # 'other' catch-all: any future status (waiting-hadi
                        # appeared 22:24) still sums to total.
                        'machine_checked': jf.get('machine_checked', 0),
                        'other': jf.get('other', 0)}
        jl['total'] = jf['total']; jl['counts_source'] = 'job files front matter (one live scan); done_unreviewed separate from partial (row 5425)'
        # v39: by_pass was still the CTX_JOBLIST view (4251) beside headline
        # counts/total from job files (4270) — pass rows summed to neither.
        # Recompute by_pass from the same job files (family+status), bucketed
        # exactly like counts above, so by_pass sums to total.
        _bp = {}; _bowners = {'ravi': 0, 'noema': 0, 'unassigned': 0}; _braw = {}; _brev = [0, 0, 0]  # reviewed/effective/wrong, v52
        _bod = {k: {'total': 0, 'done': 0, 'done_unreviewed': 0, 'partial': 0, 'running': 0, 'reviewed': 0, 'effective': 0} for k in _bowners}  # v55 owner detail, latest scan
        _brun_ids = []; _bfuture = []; _bdupfm = []  # v76 / v155 L-771 dup fm future-stamped updated (row 3367 15:50 read 15:43) was invisible in snapshot
        for _rec in _job_records():  # v65 same cached records as the counts scan — one scan, no delta
            if not _rec.get('head_status'): continue
            _okey = _rec['head_owner_key']
            _bowners[_okey] += 1; _bod[_okey]['total'] += 1
            _s = _rec['head_status'].lower(); _braw[_s] = _braw.get(_s, 0) + 1
            _fmv2 = _rec.get('head_fmv')
            if _fmv2:
                _brev[0] += 1; _brev[1 if _fmv2 in ('yes', 'true') else 2] += 1
                _bod[_okey]['reviewed'] += 1; _bod[_okey]['effective'] += 1 if _fmv2 in ('yes', 'true') else 0
            _bodyv2 = _rec.get('head_bodyv')
            if _fmv2 is None and _bodyv2 and _rec.get('head_upd_ok'):
                _brev[0] += 1; _brev[1 if _bodyv2 == 'yes' else 2] += 1
                _bod[_okey]['reviewed'] += 1; _bod[_okey]['effective'] += 1 if _bodyv2 == 'yes' else 0
            if _s == 'done-unreviewed' and _bodyv2: _s = 'done'  # v53: judged in body, not pending
            _k = ('skipped' if _s.startswith(('done-skip', 'skip-', 'skipped')) else 'done_unreviewed' if _s.startswith('done-unreviewed') else 'partial' if _s.startswith(('done-partial', 'partial'))
                  else 'duplicate' if _s.startswith('duplicate') else 'machine_checked' if _s.startswith('machine-checked')
                  else 'deferred' if _s.startswith('deferred') else 'waiting_context' if _s == 'waiting-context'
                  else 'done' if _s.startswith('done') else 'running' if _s in ('running', 'claimed')
                  else 'pending' if _s == 'pending' else 'other')  # v44: pending-redo is counts.other (exact status), startswith put it in pending
            # v54: by_pass used the raw family string while swarms fold via
            # fam() — RECIPE-hadi done 0 beside swarm RECIPE-HADI done 58,
            # LAYER-space vs LAYER-SPACE, CLK-ALL/CLK-2 split from CLK.
            _famv = _rec.get('head_fam') or 'unlabelled'
            _pass = fam(_famv)
            if _famv == 'CTX' and _rec.get('head_id'):
                _pass = fam(_rec['head_id'][4:].split('-')[0])
            _row = _bp.setdefault(_pass,
                                  {'done': 0, 'done_unreviewed': 0, 'partial': 0, 'running': 0, 'pending': 0, 'skipped': 0, 'duplicate': 0, 'deferred': 0, 'waiting_context': 0, 'machine_checked': 0, 'other': 0})
            _row[_k] += 1
            if _k in _bod[_okey]: _bod[_okey][_k] += 1  # v55
            if _s in ('running', 'claimed'):
                _brun_ids.append(_rec.get('head_id') or _rec['file'][:-3])
            if _rec.get('dup_fm_keys'):
                _bdupfm.append({'row': _rec['file'][:-3], 'id': _rec.get('head_id'), 'keys': _rec['dup_fm_keys']})
            _up = _rec.get('updated')
            if _up:
                try:
                    _upd = datetime.datetime.strptime(_up.replace('T', ' '), '%Y-%m-%d %H:%M').replace(tzinfo=TZ)
                    if (_upd - NOW).total_seconds() > 120:  # >2m ahead, same threshold as v74
                        _bfuture.append({'row': _rec['file'][:-3], 'id': _rec.get('head_id'), 'updated': _up})
                except Exception:
                    pass
        if _bp:
            jl['by_pass'] = [{'pass': k, **v} for k, v in sorted(_bp.items(), key=lambda kv: -sum(kv[1].values()))]
            jl['future_updated'] = _bfuture  # v76
            jl['duplicate_fm_count'] = len(_bdupfm); jl['duplicate_fm_rows'] = _bdupfm[:20]
            jl['duplicate_fm_rows_shown'] = min(20, len(_bdupfm))
            jl['duplicate_fm_note'] = 'rows with duplicate top-level front-matter keys (L-771: stale duplicate updated manufactures age/SURGE); collector reads freshest updated; count is full, rows capped 20'
            _danger=[r for r in _bdupfm if set(r['keys']) & {'updated','status','id','owner','lane','effective'}]
            jl['duplicate_fm_dangerous_count']=len(_danger); jl['duplicate_fm_dangerous_rows']=_danger[:20]
            jl['duplicate_fm_face_label'] = (f"{len(_danger)} rows duplicate updated/status/owner fm keys ({len(_bdupfm)} any key, mostly batch)" if _bdupfm else "0 duplicate fm keys")
            jl['by_pass_source'] = 'job files front matter (family+status, rescan seconds after counts)'
            _bps = sum(sum(v.values()) for v in _bp.values())
            jl['by_pass_sum'] = _bps; jl['by_pass_delta'] = _bps - (jl['total'] or 0)  # v39: rows landing between the two scans, named not silent (+3 at 02:39)
            jl['by_pass_note'] = 'delta = job files created between counts scan and by_pass rescan' if jl['by_pass_delta'] else None
            # v44: total can match while a row flips status between the two
            # scans (03:58 snapshot 236: by_pass running 5/other 33 beside
            # counts running 4/other 34, by_pass_delta=0 silent). Name it.
            _bpst = {}
            for _v in _bp.values():
                for _k2, _n2 in _v.items(): _bpst[_k2] = _bpst.get(_k2, 0) + _n2
            jl['by_pass_status_delta'] = {_k2: _bpst.get(_k2, 0) - jl['counts'].get(_k2, 0)
                                          for _k2 in jl['counts'] if _bpst.get(_k2, 0) != jl['counts'].get(_k2, 0)}
            if jl['by_pass_status_delta']:
                jl['by_pass_note'] = (jl['by_pass_note'] + '; ' if jl['by_pass_note'] else '') + 'status delta = rows flipped between counts scan and by_pass rescan'
            # v50: two scans seconds apart disagreed on the page (05:37 total
            # 4424 vs by_pass_sum 4425, delta named but still two truths).
            # The by_pass scan is the later one: counts/total follow it, so
            # every jobs number on the page sums to the same total.
            jl['counts'] = {k: _bpst.get(k, 0) for k in jl['counts']}
            jl['total'] = _bps; jl['by_pass_delta'] = 0
            # v51: owners came from the earlier scan, so rows landing before
            # the by_pass rescan left owners summing 4434 beside total 4436
            # (05:46 snapshot). Owners follow the same latest scan.
            jl['by_pass_status_delta'] = {}  # v51: counts now follow this scan, the pre-overwrite delta read as a live mismatch
            jl['owners'] = _bowners; jl['_owners_latest'] = True
            if isinstance(sw, dict): sw['owners'] = _bowners
            jl['counts_source'] = 'job files front matter (by_pass scan, latest; counts/total/by_pass one scan)'
            # v52: jobfiles/quality/ravi still followed the earlier jf scan
            # (06:13 snapshot 262: counts total 4465/done 1621/pending-review
            # 187 beside jobfiles 4460/1616/191 and quality pending 191).
            # Every jobs number follows the same latest scan.
            if isinstance(jf, dict) and 'error' not in jf:
                jf.update({'total': _bps, 'done': _bpst.get('done', 0), 'done_unreviewed': _bpst.get('done_unreviewed', 0),
                           'partial': _bpst.get('partial', 0), 'pending': _bpst.get('pending', 0),
                           'skipped': _bpst.get('skipped', 0), 'duplicate': _bpst.get('duplicate', 0),
                           'deferred': _bpst.get('deferred', 0), 'waiting_context': _bpst.get('waiting_context', 0),
                           'machine_checked': _bpst.get('machine_checked', 0), 'other': _bpst.get('other', 0),
                           'running': _braw.get('running', 0), 'claimed': _braw.get('claimed', 0),
                           'statuses': _braw, 'reviewed': _brev[0], 'effective': _brev[1], 'wrong': _brev[2]})
                if isinstance(ravi, dict): ravi['done_all_owners'] = jf['done']
            # v55: swarms/ravi/origins followed the EARLIER scan while counts
            # followed this rescan (08:37 counts.running=5 beside swarm
            # statuses running1+claimed2, ravi.running=3, owners 2911/581
            # beside by_owner 2909/583). Every panel = latest scan.
            if isinstance(sw, dict) and isinstance(sw.get('scan'), dict):
                sw['scan'].update({'total': _bps, 'statuses': _braw, 'by_owner': _bod,
                                   'reviewed': _brev[0], 'effective': _brev[1], 'wrong': _brev[2]})
                sw['sum_total'] = _bps; sw['running_ids_latest'] = _brun_ids
            if isinstance(ravi, dict):
                ravi.update({'done': _bod['ravi']['done'], 'running': _bod['ravi']['running'],
                             'reviewed': _bod['ravi']['reviewed'], 'effective': _bod['ravi']['effective'],
                             'pending_review': _bod['ravi']['done_unreviewed']})
            if isinstance(og, dict):
                for _r in og.get('rows', []):
                    if _r.get('origin') == 'context':
                        _r['running_now_count'] = len(_brun_ids)
                        _r['detail'] = re.sub(r'\d+ running now', f"{len(_brun_ids)} running now", _r.get('detail', ''))
        # v20: name the view-vs-files drift explicitly so the page can flag it
        # (17:44: files 2317 vs view 2285, lag 32 rows / 14 done; the SWEEP that
        # regenerates the view died with run|793 at ~17:32 and has not rerun).
        try:
            _vc = hmd(mtime(P + '/CTX_JOBLIST.md'))
            _hh, _mm = [int(v) for v in _vc.split(':')]
            _vt = NOW.replace(hour=_hh, minute=_mm, second=0, microsecond=0)
            _age = round((NOW - _vt).total_seconds() / 60)
            if -5 <= _age < 0: _age = 0  # v40: view regenerated during collect (future by <5m) is age 0, not 1439 stale
            elif _age < 0: _age += 1440
        except Exception:
            _vc = None; _age = None
        jl['drift'] = {'files_total': jf['total'], 'view_total': jl['view_total'],
                       'lag_rows': (jf['total'] or 0) - (jl['view_total'] or 0),
                       'lag_done': (jf['done'] or 0) - (jl['view_counts'].get('done') or 0),
                       'view_changed': _vc, 'view_age_min': _age,
                       'view_stale': (_age is not None and _age > 15), 'face_label': f"CTX_JOBLIST view stale since {jl.get('source',{}).get('file_changed')} ({_age}m): view pending {jl['view_counts'].get('pending')}/running {jl['view_counts'].get('running')} beside job files pending {jf.get('pending')}/running+claimed {(jf.get('running') or 0)+(jf.get('claimed') or 0)} — files govern"}  # v157 view336/10 beside files41/1 unlabelled
    if isinstance(sx, dict) and isinstance(jf, dict) and 'error' not in jf and 'error' not in sx:
        # v20: STATS.csv is a generated view too — it stops sweeping with the ctx
        # loop (17:44: STATS 87 reviewed / 69 effective vs job files 92 / 72).
        sx['drift'] = {'stats_reviewed': sx.get('reviewed'), 'files_reviewed': jf.get('reviewed'),
                       'lag_reviewed': (jf.get('reviewed') or 0) - (sx.get('reviewed') or 0),
                       'stats_effective': sx.get('effective'), 'files_effective': jf.get('effective'),
                       'lag_effective': (jf.get('effective') or 0) - (sx.get('effective') or 0),
                       'stats_changed': (sx.get('source') or {}).get('file_changed'),
                       'drift_note': 'lag = STATS.csv reviewed-rows universe vs job-file reviewed; a fresh stats_changed with lag>0 is universe difference, not staleness — headline reviewed/effective are job files'}  # v80: lag 114 beside stats_age 1m read as stale
        # v32 SOURCE-ALIVE: STATS.csv unchanged since 22:44 (>30 min) while
        # job files moved — quality headline read reviewed 316/effective
        # 235/pending 0 against files 415/313/218 and Ravi panel in the
        # same snapshot. Headline = job files; STATS kept as stats_*.
        sx['stats_reviewed'] = sx.get('reviewed'); sx['stats_effective'] = sx.get('effective')
        sx['stats_pending_review'] = None  # v50: STATS.csv holds reviewed rows only, its pending 0 read beside files pending_review=200 as 'none waiting'
        sx['stats_pending_note'] = 'STATS.csv is reviewed-rows only; pending_review headline is job files'
        sx['stats_rows'] = sx.get('rows')
        sx['reviewed'] = jf.get('reviewed'); sx['effective'] = jf.get('effective')
        # v57: verified_ok/wrong still sum STATS.csv reviewed rows only,
        # beside job-file reviewed — 4244/378 beside reviewed 999 read as
        # per-job counts. Name the universe.
        sx['verified_note'] = f"verified_ok/wrong sum STATS.csv reviewed rows ({sx.get('stats_reviewed')}), not job-file reviewed ({jf.get('reviewed')})"
        sx['verified_source_rows'] = sx.get('stats_reviewed')
        sx['pending_review'] = jf.get('done_unreviewed')
        # rows/other_verdicts must follow the headline source too: leaving
        # STATS rows (418) under job-file reviewed (446) showed reviewed>rows.
        sx['rows'] = (jf.get('reviewed') or 0) + (jf.get('done_unreviewed') or 0)
        sx['other_verdicts'] = sx['rows'] - sx['reviewed'] - sx['pending_review']
        sx['reviewed_source'] = 'job files fm review: or body ## REVIEW verdict (v53, one live scan); STATS.csv view in stats_*'
        try:
            _sa = round((NOW - mtime(C + '/STATS.csv')).total_seconds() / 60)
        except Exception:
            _sa = None
        # v40: STATS.csv regenerated during the ~90s collect read stats_age_min=-1 unlabelled beside generated_at (03:13 snapshot, file 03:14)
        sx['stats_age_future'] = bool(_sa is not None and _sa < 0)
        try: sx['stats_changed_live'] = hmd(mtime(C + '/STATS.csv'))
        except Exception: sx['stats_changed_live'] = None
        sx['stats_age_note'] = ('STATS.csv regenerated during collect: age-future vs collect start; stats_changed is the earlier scan, stats_changed_live is current mtime' if sx['stats_age_future'] else None)
        sx['stats_age_min'] = max(0, _sa) if _sa is not None else None; sx['stats_stale'] = bool(_sa is not None and _sa > 15)
    if isinstance(jl, dict) and isinstance(sw, dict):
        # v19: ghost_running from jobstats (job files), not the STATS/view
        # running rows — the view keeps finished jobs as RUNNING for hours
        # while the ctx loop times out, so it counted 3 ghosts that were done.
        rn = (sw.get('running_now', []) if isinstance(sw, dict) else [])
        gl = (jf.get('ghost_running') if isinstance(jf, dict) else None)
        # v33 (L-039): ghost list comes from the jobstats cache (attempt-
        # throttled) — FIX-ORPHAN-GUARD-ADOPT-2350 read ghost at 00:37
        # though its file flipped done 00:36. Cross-check every ghost
        # against the live front-matter scan; done = not a ghost.
        _jfs = jobfile_status()
        _gl_live = [g for g in gl if _jfs.get(g) in ('running', 'claimed')] if isinstance(gl, list) else None  # v39: blocked/pending/etc is not ghost-running
        # v48: jobstats ghost = running + updated>5min, agent-blind; snapshot 248
        # listed ATOM-GAP-B021 ghost while its agent (spawn 2540, 04:24) was live
        # and running_now said ghost=false. A live agent naming the job = not ghost.
        _alive = [g for g in (_gl_live or []) if AGENTS and any(g in a for a in AGENTS)]
        if _alive: _gl_live = [g for g in _gl_live if g not in _alive]
        jl['ghost_dropped_alive'] = _alive if isinstance(gl, list) else None
        jl['ghost_dropped_done'] = [g for g in gl if g not in _gl_live and g not in _alive] if isinstance(gl, list) else None
        jl['ghost_dropped_status'] = {g: _jfs.get(g) for g in (jl['ghost_dropped_done'] or [])}
        # v56: lanes/swarm marked CTX-ASSET-B058 ghost=true while headline
        # ghost_running=0 (jobstats cache list empty). Union both truths.
        _ghost_union = sorted(set(_gl_live or []) | {r.get('job') for r in rn if r.get('ghost') and r.get('job')})
        jl['ghost_running'] = len(_ghost_union) if isinstance(_gl_live, list) else (None if AGENTS is None else len(_ghost_union))
        jl['ghost_jobs'] = _ghost_union
        # v56: counts/by_pass scan ran before swarms scan (running 3 vs 4);
        # carry latest explicitly so page never shows two running numbers.
        jl['running_latest'] = len(rn)
        jl['running_delta_vs_counts'] = len(rn) - ((jl.get('counts') or {}).get('running') or 0)
        # v60: by_pass rescan ran BEFORE swarms scan, so counts.running=2,
        # running_ids_latest=2 and origins context=2 beside running_now=3
        # (HAND row claimed 11:37, snapshot 11:37). Latest list wins everywhere;
        # counts pending absorbs the delta so counts still sum to total.
        _rn_ids = [r.get('job') for r in rn if r.get('job')]
        if isinstance(sw, dict): sw['running_ids_latest'] = _rn_ids
        _delta = jl['running_delta_vs_counts']
        if _delta and isinstance(jl.get('counts'), dict):
            jl['counts']['running'] = len(rn)
            jl['counts']['pending'] = max(0, (jl['counts'].get('pending') or 0) - _delta)
            jl['running_counts_note'] = f'counts.running follows latest swarm scan ({len(rn)}); pending adjusted by {-_delta} (rows claimed between scans)'
            for _bp_row in jl.get('by_pass') or []:
                if _bp_row.get('pass') in {r.get('swarm') for r in rn} and _bp_row.get('pending', 0) >= _delta > 0:
                    _bp_row['running'] += _delta; _bp_row['pending'] -= _delta; break
        if isinstance(og, dict):
            for _r in og.get('rows', []):
                if _r.get('origin') == 'context':
                    _r['running_now_count'] = len(rn)
                    _r['detail'] = re.sub(r'\d+ running now', f"{len(rn)} running now", _r.get('detail', ''))
        if isinstance(jf, dict) and isinstance(_gl_live, list):
            jf['ghost_running_raw'] = gl  # cache list, may hold requeued rows
            jf['ghost_running'] = _ghost_union  # same live truth as jobs.ghost_running (02:48: 5 pending rows read as ghosts)
        jl['running_agents_seen'] = None if AGENTS is None else len(AGENTS)
        if isinstance(sw, dict) and sw.get('owners') and not jl.get('_owners_latest'): jl['owners'] = sw['owners']  # v25/v51: latest-scan owners win
        # v30: counts.running=0 (no claimed/running job files) read as idle
        # while 8 agents ran; carry agent truth beside it, deep level.
        # running_agents = all live agent records, not the 5m window's
        # running count (that undercounted long-running agents: 9 vs 13)
        jl['running_agents'] = None if AGENTS is None else len(AGENTS)
        jl['running_note'] = 'counts.running = job files claimed/running; running_agents = live agent records'
    for d in (jl, sx):
        if isinstance(d, dict):
            for k in [k for k in d if k.startswith('_')]: d.pop(k)
    if isinstance(sw, dict) and isinstance(jl, dict) and jl.get('total') is not None:
        sw['jobs_total_delta'] = (sw.get('sum_total') or 0) - jl['total']  # v28: scan-timing delta, visible not hidden
    if isinstance(nq, dict) and isinstance(nq.get('stats'), dict):
        _ns = nq['stats']
        if _ns.get('reviewed'):
            _ns['effective_of_reviewed_pct'] = round(100 * (_ns.get('effective') or 0) / _ns['reviewed'])
        # v55 SOURCE-ALIVE: STATS-NOEMA.csv unchanged since 12-11 20:48
        # (~12h) read pending_review=454/effective 8% beside job-file Noema
        # pending ~70/reviewed 25/effective 14, unlabelled. Label stale and
        # carry the job-file truth beside it.
        try: _na = round((NOW - mtime(C + '/STATS-NOEMA.csv')).total_seconds() / 60)
        except Exception: _na = None
        _ns['stats_age_min'] = max(0, _na) if _na is not None else None
        _ns['stats_stale'] = bool(_na is not None and _na > 30)
        _ns['stats_changed'] = hmd(mtime(C + '/STATS-NOEMA.csv')) if os.path.exists(C + '/STATS-NOEMA.csv') else None
        _nb = ((sw.get('scan') or {}).get('by_owner') or {}).get('noema') if isinstance(sw, dict) else None
        if _nb: _ns['jobfile'] = {**_nb, 'pending_review': _nb['done_unreviewed'],
                                  'effective_of_reviewed_pct': round(100 * _nb['effective'] / _nb['reviewed']) if _nb['reviewed'] else None}
        _ns['note'] = (f"STALE source STATS-NOEMA.csv changed {_ns['stats_changed']} ({_ns['stats_age_min']} min ago) — sampled list, not current; jobfile = owner=noema job files" if _ns['stats_stale'] else 'rows = sampled job list; effective counts reviewed rows only — pending-review is not a score')
        # v32: branch compare 304 read as '0 commits today' + raw error text;
        # unavailable is null, never zero.
        if any(isinstance(b, dict) and b.get('error') for b in (nq.get('branches') or [])):
            for b in nq['branches']:
                if b.get('error'):
                    b['error_raw'] = b['error']; b['error'] = 'check unavailable (reader cap) — not zero'
            if not nq.get('branch_commits_today'): nq['branch_commits_today'] = None
        if not nq.get('branch_commits_today') and (nq.get('szjobs_commits_today') or {}).get('noema'):
            nq['branch_commits_note'] = 'own branches 0/error today; her work lands on muse/sz-jobs (see szjobs_commits_today)'
    # v32: shared-lessons board count (Hadi 23:23), one tap deep on page.
    lessons = {'total': None, 'dashboard_applied': None, 'latest': None}
    try:
        _lt = open(P + '/hq/LESSONS.md').read()
        # v41: lessons also land as single-line '- L-### (...)' (Noema lane);
        # heading-only parse hid L-099/L-113/L-120/L-121/L-125/L-133/L-134,
        # latest read L-132 while file ends L-134, dup L-114..L-132 hidden.
        _ids = re.findall(r'^(?:## |- )(L-\d+)', _lt, re.M)
        # v33 (L-037/L-040): anchored counts only, and name what is MISSING
        # (applied 29 of 40 read as progress; the owed 11 were invisible).
        _heads = list(re.finditer(r'^(?:## |- )(L-\d+)', _lt, re.M))
        # duplicate lesson headings exist in LESSONS.md (e.g. L-074/L-076
        # twice); count each lesson id once, applied if ANY segment has
        # a Dashboard row — duplicates must not inflate total/missing.
        _applied_ids = set()
        for _i, _h in enumerate(_heads):
            _seg = _lt[_h.start():_heads[_i + 1].start() if _i + 1 < len(_heads) else len(_lt)]
            if re.search(r'^\| Dashboard \|', _seg, re.M):
                _applied_ids.add(_h.group(1))
        # v47: batch tables ('## Applied-by — Dashboard, L-073..L-157' with
        # '| L-### | applied/not relevant |' rows) are how lanes answer many
        # lessons at once; segment-only parse read all of them missing.
        for _bm in re.finditer(r'^## Applied-by — Dashboard[^\n]*\n((?:\|[^\n]*\n?)+)', _lt, re.M):
            # v62: rows may carry a suffix ('| L-247 (Teamwork stale0) |');
            # requiring '| L-### |' read L-247 missing beside its row.
            for _lid in re.findall(r'^\| (L-\d+)[ |]', _bm.group(1), re.M):
                _applied_ids.add(_lid)
        # v62: '| Dashboard | L-249 applied: ...' rows inside a later
        # lesson's segment answer L-249, not the segment's own id;
        # segment-only parse read L-249/L-250 missing beside their rows.
        for _lid in re.findall(r'^\| Dashboard \| (L-\d+)\b', _lt, re.M):
            _applied_ids.add(_lid)
        _uniq_ids = list(dict.fromkeys(_ids))
        _head_at = {}
        for _hm in re.finditer(r'^(?:## |- )(L-\d+)\b[^\n]*?(\d{4}-\d{2}-\d{2}) (\d{2}:\d{2})', _lt, re.M):
            try: _head_at.setdefault(_hm.group(1), datetime.datetime.strptime(_hm.group(2)+' '+_hm.group(3), '%Y-%m-%d %H:%M').replace(tzinfo=TZ))
            except Exception: pass
        _missing = sorted((i for i in _uniq_ids if i not in _applied_ids), key=lambda i: int(i[2:]))
        _dup_ids = sorted({i for i in _ids if _ids.count(i) > 1})
        lessons = {'total': len(_uniq_ids), 'latest': max(_uniq_ids, key=lambda i: int(i[2:])) if _uniq_ids else None,  # v50: max id, not last-in-file (L-167 landed after L-170)
                   'duplicate_ids': _dup_ids,  # v39: dedupe must not hide id collisions (L-112 x2)
                   'dashboard_applied': len(_uniq_ids) - len(_missing),
                   'dashboard_missing': _missing, 'dashboard_missing_count': len(_missing), 'duplicate_count': len(_dup_ids),  # v55: 31 dup ids hid behind list
                   'missing_note': 'lessons with no Dashboard Applied-by row yet; >1h old = fault (CORE R4)',
                   'dashboard_missing_overdue_ids': [i for i in _missing if i in _head_at and (NOW-_head_at[i]).total_seconds()>3600],  # v79: owed count alone hid >1h fault age
                   'dashboard_missing_oldest_min': max([round((NOW-_head_at[i]).total_seconds()/60) for i in _missing if i in _head_at], default=None), 'headings_total': len(_ids), 'total_note': f"total = {len(_uniq_ids)} unique ids; {len(_ids)} headings in file (duplicate ids counted once)",  # v60: total 43 beside 46 headings read as missing lessons
                   'heading_gap_ids': [f'L-{i}' for i in range(min([int(x[2:]) for x in _uniq_ids], default=0), max([int(x[2:]) for x in _uniq_ids], default=0)+1) if f'L-{i}' not in set(_uniq_ids)],  # v96: ids referenced in HQ/applied-by with no heading in file (L-402..L-417 overwritten) read as dashboard-owed; gap is a source fault, not owed
                   'future_heading_ids': sorted([i for i,t in _head_at.items() if (t-NOW).total_seconds()>120], key=lambda i:int(i[2:])),  # v96: future-stamped headings (L-418 00:45 read 00:40) named, never aged negative
                   'stamp': (open(os.path.expanduser('~/workspace/goals/section-zero-polish-through-language-space/hidden_files/lessons/sz-dash-improve.stamp')).read().strip() if os.path.exists(os.path.expanduser('~/workspace/goals/section-zero-polish-through-language-space/hidden_files/lessons/sz-dash-improve.stamp')) else None),  # v80: stamp L-327 beside applied 136/136 read as 13 owed
                   'source': {'file': 'plans/hq/LESSONS.md', 'read_at': hm(NOW)}}
        _st = lessons.get('stamp') or ''
        lessons['stamp_lag_ids'] = (int(lessons['latest'][2:]) - int(_st[2:])) if _st.startswith('L-') and lessons.get('latest') else None
        lessons['stamp_behind'] = lessons['dashboard_missing_count']  # v85: was id-lag 13 beside missing=[] (0 owed) — headline must be owed count
        lessons['stamp_note'] = (f"stamp file {_st} lags latest {lessons['latest']} by {lessons['stamp_lag_ids']} ids but dashboard_missing=[] — 0 owed, stamp bookkeeping only" if lessons['stamp_lag_ids'] and not lessons['dashboard_missing'] else None)
    except Exception:
        pass
    if isinstance(jl, dict) and isinstance(jf, dict) and jf.get('statuses'):
        jl['other_statuses'] = {k: v for k, v in jf['statuses'].items()
                                if k not in ('done','done-unreviewed','pending','skipped','done-skip','duplicate','deferred','waiting-context','machine-checked','running','claimed')}  # v39: done-skip counts as skipped, listing it here summed other_statuses to 29 beside counts.other 28
    # v40: plan_ready scanned twice (quality/beats early, tree late); a beat
    # losing/gaining readiness mid-collect read 17 vs tree 16 silent (03:13).
    try:
        _tpr = ((vt or {}).get('video') or {}).get('plan_ready')
        if isinstance(sx, dict) and _tpr is not None and sx.get('plan_ready') is not None:
            sx['plan_ready_tree'] = _tpr
            sx['plan_ready_scan_delta'] = _tpr - sx['plan_ready']
            sx['plan_ready_note'] = 'delta = quality scan (canonical ids) vs later tree scan — scorer diff or readiness changed mid-collect; beat-file mtimes in window decide, never assume churn' if sx['plan_ready_scan_delta'] else None
            # v52: headline follows the later tree scan (06:13 quality 23
            # beside beats/flow/tree 25, delta named but still two truths).
            sx['plan_ready_quality_scan'] = sx['plan_ready']; sx['plan_ready'] = _tpr
            # v64: beats tally/flow kept the early scan (51) beside quality/tree
            # 54 in snapshot 12:33 — one scan wins everywhere, delta named.
            try:
                _tal = bt.get('tally') or {}
                if _tal and _tal.get('plan_ready') != _tpr:
                    _others = sum(v for k, v in _tal.items() if k not in ('reviewed', 'plan_ready'))
                    bt['tally_early_scan'] = dict(_tal)
                    _tal['plan_ready'] = _tpr
                    _tal['reviewed'] = max(0, (bt.get('reviewed_or_ready') or 0) - _tpr)
                    bt['reviewed_or_ready'] = _tal['reviewed'] + _tal['plan_ready']
                    bt['tally_note'] = (bt.get('tally_note') or '') + f" · tally synced to later tree scan plan_ready={_tpr} (early scan in tally_early_scan)"
                for _st in (fl.get('stages') or []):
                    if _st.get('stage') == 'PLAN': _st['n'] = _tpr
            except Exception: pass
            # v55 (L-205): bare plan_ready=47 (scorer) beside dispatcher
            # 'plan-ready \u226428' (review-credited) read as two truths.
            # Label both, parse credited from dispatcher LOG tail.
            sx['plan_ready_scorer'] = _tpr; sx['plan_ready_label'] = 'scorer count (beat-file gate)'
            try:
                _dl = open(GOAL_HF + '/dispatcher/LOG.md', errors='ignore').read()[-20000:]
                _cm = re.findall(r'plan-ready\s*(\u2264|<=)?\s*(\d+)', _dl)
                if _cm:
                    sx['plan_ready_credited'] = int(_cm[-1][1]); sx['plan_ready_credited_le'] = bool(_cm[-1][0])
                    sx['plan_ready_credited_note'] = 'dispatcher LOG review-credited count (\u2264 = upper bound); scorer counts gate only, credited also needs review'
            except Exception: pass
    except Exception:
        pass
    # v138 FOCUS panel: reports follow plans/hq/FOCUS.md (Hadi 19:59/20:30);
    # dashboard showed no focus area and no shared-pack number at all.
    focus = {}
    try:
        _ft = open(P + '/hq/FOCUS.md', errors='ignore').read()
        _ls = re.search(r'Last set:\s*([^\n(]+)', _ft)
        _fage,_fstale=_focus_age(_ls.group(1).strip() if _ls else None, NOW)
        focus = {'last_set': _ls.group(1).strip() if _ls else None, 'age_min': _fage, 'stale': _fstale,
                 'face_label': (f"FOCUS set {_ls.group(1).strip()[-9:] if _ls else '?'} · {_fage//60}h{_fage%60:02d}m ago" + (" — STALE, main rewrite owed" if _fstale else "")) if _fage is not None else 'FOCUS last_set unreadable — stale',
                 'areas': [{'id': a, 'title': b.strip()} for a, b in re.findall(r'^#{2,3} (F\d) — (.+)$', _ft, re.M)],
                 'source': 'plans/hq/FOCUS.md'}
        _rv = sorted(glob.glob(P + '/shared/REVIEWS/*.md'))
        _rd = open(P + '/shared/REVIEWS/README.md', errors='ignore').read() if os.path.exists(P + '/shared/REVIEWS/README.md') else ''
        _cl = open(P + '/shared/CHANGELOG.md', errors='ignore').read() if os.path.exists(P + '/shared/CHANGELOG.md') else ''
        focus['shared_pack'] = {'review_files': [os.path.basename(x) for x in _rv if not x.endswith('README.md')],
                                'index_rows': len(re.findall(r'^\| [^|]+\| [^|]+\| [A-Z_0-9]+\.md \|', _rd, re.M)),
                                'changelog_last_heading': (re.findall(r'^## (.+)$', _cl, re.M) or [None])[-1],
                                'source': 'plans/shared/REVIEWS/ + plans/shared/CHANGELOG.md',
                                'approved_units': sorted(os.path.basename(x) for x in glob.glob(P + '/shared/approved_units/*.pdf')), 'approved_units_count': len(glob.glob(P + '/shared/approved_units/*.pdf')), 'approved_units_note': 'PDFs only; MANIFEST.md/README.md in the folder are not approved units'}
        _appr=sum(1 for u in (bt.get('units') or []) if u.get('state')=='approved') if isinstance(bt,dict) else None
        focus['shared_pack']['approved_expected']=_appr
        focus['shared_pack']['pack_gap']=(_appr-focus['shared_pack']['approved_units_count']) if _appr is not None else None
        focus['shared_pack']['face_label']=f"shared pack {focus['shared_pack']['approved_units_count']}/{_appr} approved unit PDFs"+(f" — {focus['shared_pack']['pack_gap']} approved unit(s) missing from pack" if focus['shared_pack']['pack_gap'] else " — pack complete")
        _rq = open(P + '/hq/REQUESTS.md', errors='ignore').read() if os.path.exists(P + '/hq/REQUESTS.md') else ''
        _open = _rq.split('## OPEN')[-1].split('## DONE')[0] if '## OPEN' in _rq else ''
        _done = _rq.split('## DONE')[-1] if '## DONE' in _rq else ''
        focus['requests'] = dict(_requests_parse(_open, _done), source='plans/hq/REQUESTS.md')
    except Exception as e:
        focus = {'error': f'{type(e).__name__}: {e}'}
    snap = {'generated_at': NOW.strftime('%Y-%m-%d %H:%M:%S EST'), 'generated_hm': hm(NOW), 'collector_version': VERSION, 'lessons': lessons,
            'jobs': jl, 'quality': sx, 'beats': bt, 'live': lv, 'activity': ac, 'agents': sp, 'swarms': sw, 'flow': fl, 'lanes': ln, 'stretch': sb, 'noema': nq, 'ravi': ravi, 'origins': og, 'tree': vt, 'film_pipeline': fp_, 'unit_pipeline': up_, 'trajectories': tj, 'focus': focus,
            'errors': errors, 'recovered': recovered, 'runtime_s': round(_time.time() - T0, 1),
            'panel_times_s': PANEL_TIMES, 'cache': _PC.stats(),
            'cache_note': 'v65 per-file parse cache keyed by input mtime+size (jobrec/ready/beatscore); changed input = miss, never stale; aggregations live'}
    # v112 denominator gate: a stale-served film panel must never show a
    # different beat universe than BEATS (Hadi 06:34 screenshot 'beats of
    # 186' beside 190). Correct the denominator, label the stale ids.
    try:
        if isinstance(fp_, dict) and isinstance(bt, dict) and fp_.get('beats_total') not in (None, bt.get('total')):
            fp_['beats_total_stale'] = fp_['beats_total']; fp_['beats_total'] = bt['total']
            fp_['denominator_note'] = f"film panel stale (beats_total was {fp_['beats_total_stale']}); denominator corrected to beats.total {bt['total']} — id lists may lag"
            errors.append(f"film_pipeline denominator {fp_['beats_total_stale']} != beats.total {bt['total']} — corrected+labelled")
    except Exception as e:
        errors.append(f'v112 denominator gate: {type(e).__name__}: {e}')
    # v87 cross-panel definitions (21:37 five problems): neighbour panels
    # disagreed with no label — TRENDS plan-ready 122 vs FILM 124 (history
    # lag), activity 3h/24h identical avg (last-50 cap), STRETCHES live
    # B021-B040 vs live-known 20, LIVE fragments 8 vs frags read 4/8.
    try:
        _fp = snap.get('film_pipeline') or {}; _tj = snap.get('trajectories') or {}
        _pr = (_tj.get('dir') or {}).get('plan_ready')
        if isinstance(_pr, dict) and _fp.get('plan_ready') is not None and _pr.get('now') is not None:
            # v96: completeness_history plan_ready counts ALL beat files incl
            # point beats; film_pipeline.plan_ready is canonical 124 only.
            # Subtracting them (120 vs 99) invented 'real churn' after v95
            # proved the universe diff — compare history to all-files count.
            _allf = (snap.get('quality') or {}).get('plan_ready_all_files')
            _pr['film_now'] = _fp['plan_ready']; _pr['all_files_now'] = _allf
            _pr['lag_vs_all_files'] = (_allf - _pr['now']) if _allf is not None else None
            _noncan=(snap.get('quality') or {}).get('plan_ready_noncanonical')
            _pr['universe_delta'] = _noncan if isinstance(_noncan,int) else ((_allf-_fp['plan_ready']) if _allf is not None else _pr['now']-_fp['plan_ready'])
            _pr['history_minus_canonical'] = _pr['now'] - _fp['plan_ready']
            _pr['lag_vs_film'] = _pr['history_minus_canonical']
            _lag = _pr['lag_vs_all_files']
            _churn = (_pr['now']-_allf) if _allf is not None else 0
            _pr['face_label']=f"plan-ready history {_pr['now']} = all beat files incl point beats — not film canonical {_fp['plan_ready']}/{_fp.get('beats_total')} (noncanonical {_pr['universe_delta']:+}" + (f", same-universe drop {_churn} vs live all-files {_allf})" if _churn else ")")
            _tj.setdefault('notes', {})['plan_ready_lag'] = (f"history plan_ready {_pr['now']} = all beat files incl point beats (completeness_history, context_age_min={(_tj.get('stale') if isinstance(_tj.get('stale'), dict) else {}).get('context_age_min')}); live all-files = {_allf}, canonical film plan_ready = {_fp['plan_ready']} of {_fp.get('beats_total')} — different universes, never subtract canonical from history" + (f"; history lags live all-files by {_lag}" if (_lag or 0) > 0 else f"; live all-files is {-_lag} below history (same-universe drop — check scorer inputs)" if (_lag or 0) < 0 else "; history and live all-files agree"))
        _cd = (_tj.get('dir') or {}).get('completeness') if isinstance(_tj, dict) else None
        _cser = ((_tj.get('context') or {}).get('completeness') or []) if isinstance(_tj, dict) else []
        _steps = [round(_cser[i]-_cser[i-1],1) for i in range(1,len(_cser))]
        _osc = len(_steps)>=2 and _steps[-1]<=-3 and _steps[-2]>=3  # v149 two scorer universes alternating
        if isinstance(_cd, dict) and _osc:
            _cd['dir']='break'; _cd['oscillation_pts']=_steps[-1]
            _cd['face_label']=f"{_cd.get('now')}% · scorer universes alternating ({_steps[-2]:+} then {_steps[-1]:+}pts) — level unreliable, not a fall"
            _tj.setdefault('notes',{})['completeness_break']=f"completeness oscillated {_steps[-2]:+} then {_steps[-1]:+} pts in consecutive history points = two scorer universes alternating writes (03:28 55.0 canonical94 vs 03:29 49.3 all-files113), not lost work or a denominator break; level unreliable until one writer"
        elif isinstance(_cd, dict) and _steps and min(_steps) <= -5:
            _cd['denominator_break'] = min(_steps)
            _cd['dir'] = 'break'  # v125: face read down -5.7 = denominator change, not lost work
            _cd['face_label'] = f"{_cd.get('now')}% · denominator break {min(_steps)}pts, not a fall"
            _tj.setdefault('notes', {})['completeness_break'] = f"completeness step {min(_steps)} pts in one history point = denominator change (new point beats added), not lost work; d1h {_cd.get('d1h')} mixes the break — read level {_cd.get('now')}% beside the break, never as a fall" 
        _ac = snap.get('activity') or {}
        for _w in ('h3', 'h24'):
            _v = _ac.get(_w)
            if isinstance(_v, dict) and _v.get('durations_n'):
                _v['durations_scope'] = f"median/avg/wasted from last {_v['durations_n']} completed spawns ending in window (cap 50) — 3h and 24h can read identical; jobs/over5 counts are full-window"
        _known = set(_fp.get('beats_live_known_ids_all') or _fp.get('beats_live_known_ids') or [])  # v151 capped60 made U6-U14 live_known 0
        for _r in (snap.get('stretch') or {}).get('rows', []):
            # v101: stretch rows are units with their own beat list (point ids)
            _ids = [str(x.get('id') if isinstance(x, dict) else x) for x in (_r.get('beat_ids') or _r.get('beats_list') or [])]
            _m = None if _ids else re.match(r'B(\d+)-(\d+)', str(_r.get('group', '')))
            if _m:
                _ids = [f"B{i:03d}" for i in range(int(_m.group(1)), int(_m.group(2)) + 1)]
            if _ids:
                _r['live_known_count'] = sum(i in _known for i in _ids)
                _r['live_known'] = bool(_ids) and _r['live_known_count'] == len(_ids)
        if isinstance(snap.get('stretch'), dict):
            snap['stretch']['live_note'] = f"live = live fragments (bNNN-NNN + unit-NN.json) cover every beat in the unit; live_known = beat ids read in live frag files ({_fp.get('live_frags_read')} frags read, {_fp.get('beats_live_known')} beats) — B021-B040 groups can read live with live_known=false until frags are read"
        if isinstance(snap.get('live'), dict):
            snap['live']['fragments_note'] = f"fragments = live root JSON include list ({len(snap['live'].get('fragments') or [])}); frag files actually read {_fp.get('live_frags_read')}, missing {_fp.get('live_frag_missing')} — include list alone does not prove those beats are in the live film"
    except Exception as e:
        errors.append(f'v87 cross-panel: {type(e).__name__}: {e}')
    # v22: only fresh GitHub panels refresh the last-good cache — a stale
    # fallback must never overwrite the good values it fell back to.
    try:
        lg = load_last_good()
        fresh = {}
        for _nm, _p in (('live', lv), ('noema', nq), ('tree', vt), ('trajectories', tj)):  # v85 trajectories last-good
            if isinstance(_p, dict) and 'error' not in _p and not _p.get('stale') and not _p.get('github_stale'):
                fresh[_nm] = _p
        if fresh:
            lg.update(fresh)
            # v23: record per-panel verified time; stale_since reads this.
            _va = lg.setdefault('_verified_at', {})
            for _nm in fresh: _va[_nm] = snap['generated_at']
            lg['generated_at'] = snap['generated_at']
            json.dump(lg, open(LAST_GOOD, 'w'), indent=1)
    except Exception as e:
        errors.append(f'last_good save: {e}')
    # v34: Noema measured from files; origins row stops saying 'active' on claims.
    try:
        ne = noema_effect(); snap['noema_effect'] = ne
        for _r in (snap.get('origins') or {}).get('rows', []):
            if _r.get('origin') == 'noema':
                _r['status'] = 'effective' if ne['effective'] else 'unverified' if ne['effective'] is None else 'ineffective'  # v39 stale-local
                _r['status_note'] = (ne.get('verdict') or '') + f" | local files: {ne['done_60m']} done in 60 min, {ne['done_total']} done of {ne['owned']} owned; takeover {ne['takeover']}"
        if isinstance(snap.get('origins'), dict) and not any(r.get('origin') == 'teamwork' for r in snap['origins'].get('rows', [])):
            _ta = P + '/hq/TEAMWORK_AUDIT.md'
            _tl = mtime(_ta) if os.path.exists(_ta) else None
            _tage = max(0, round((NOW - _tl).total_seconds() / 60)) if _tl else None
            _thq = 0  # v54: was null (blank tile) beside numeric origins
            try:
                _lo2 = NOW - datetime.timedelta(hours=1)
                for _m2 in json.load(open(P + '/hq/HQ.json')).get('messages', []):
                    try: _mt2 = datetime.datetime.strptime(str(_m2.get('at', ''))[:16], '%Y-%m-%d %H:%M').replace(tzinfo=TZ)
                    except Exception: continue
                    if _mt2 >= _lo2 and 'Teamwork' in str(_m2.get('from', '')): _thq += 1
            except Exception: pass
            snap['origins']['rows'].append({'origin': 'teamwork', 'label': 'Teamwork audit', 'last_activity': hm(_tl) if _tl else None,
                'last_hour_jobs': _thq, 'age_min': _tage,
                'detail': f"last audit file change {hm(_tl) if _tl else 'none'} ({_tage} min ago); 30-min audit cadence",
                'source': {'file': 'plans/hq/TEAMWORK_AUDIT.md', 'read_at': hm(NOW)},
                'status': 'active' if _tl and _tl >= NOW - datetime.timedelta(minutes=45) else 'quiet', 'status_note': 'plans/hq/TEAMWORK_AUDIT.md mtime (30-min audit)'})
        # v47 coverage: Dashboard lane itself was missing from origins while
        # every other side chat showed — measure it from LOG.md + HQ dash msgs.
        if isinstance(snap.get('origins'), dict) and not any(r.get('origin') == 'dashboard' for r in snap['origins'].get('rows', [])):
            _dlog = OUTDIR + '/LOG.md'; _dl = mtime(_dlog) if os.path.exists(_dlog) else None
            _dage = max(0, round((NOW - _dl).total_seconds() / 60)) if _dl else None
            _dhq = 0
            try:
                _lo = NOW - datetime.timedelta(hours=1)
                for _m in json.load(open(P + '/hq/HQ.json')).get('messages', []):
                    # v57: HQ stamps are ISO '2026-12-12T09:53:00-05:00' or
                    # '2026-12-12 10:02 EST'; %Y-%m-%d %H:%M dropped the ISO
                    # ones and 'sz-dash-refresh (dashboard)' missed the
                    # capital-D test -> dashboard read 0 HQ msgs/h beside
                    # dash-esc-1020/dash-flag-1002 in the same hour.
                    try: _mt = datetime.datetime.strptime(str(_m.get('at', ''))[:16].replace('T', ' '), '%Y-%m-%d %H:%M').replace(tzinfo=TZ)
                    except Exception: continue
                    if _mt >= _lo and ('dashboard' in str(_m.get('from', '')).lower() or str(_m.get('id', '')).startswith('dash-')): _dhq += 1
            except Exception: pass
            snap['origins']['rows'].append({'origin': 'dashboard', 'label': 'Dashboard side chat',
                'last_activity': hm(_dl) if _dl else None, 'last_hour_jobs': _dhq, 'age_min': _dage,
                'detail': f"collector v{VERSION}; {_dhq} HQ messages last hour; LOG.md changed {_dage} min ago",
                'source': {'file': 'hidden_files/dashboard/LOG.md + plans/hq/HQ.json', 'read_at': hm(NOW)},
                'status': 'active' if _dage is not None and _dage < 30 else 'quiet' if _dage is not None and _dage < 70 else 'silent',
                'status_note': '5-min refresh + hourly improve; age from LOG.md mtime'})
    except Exception as e:
        errors.append(f'noema_effect: {type(e).__name__}: {e}')
    # v38: stale last-good ages froze at verify time (staging read 32m at
    # 01:37 for a 00:47 head = 50m). Recompute ages from head times on serve.
    try:
        if isinstance(snap.get('live'), dict) and snap['live'].get('stale'):
            def _age(hm_s, date_s=None):
                h, m = [int(x) for x in str(hm_s).split(':')[:2]]
                d = NOW.replace(hour=h, minute=m, second=0, microsecond=0)
                if date_s:
                    mo, dy = [int(x) for x in str(date_s).split('-')]
                    d = d.replace(month=mo, day=dy)
                    if d > NOW: d = d.replace(year=d.year - 1)
                elif d > NOW: d -= datetime.timedelta(days=1)
                return round((NOW - d).total_seconds() / 60)
            lv2 = snap['live']
            if lv2.get('head_time'): lv2['last_push_min_ago'] = _age(lv2['head_time'], lv2.get('head_date'))
            st2 = lv2.get('staging') or {}
            if st2.get('head_time'): st2['last_push_min_ago'] = _age(st2['head_time'])
            if lv2.get('stale_since'):
                _ss = datetime.datetime.strptime(lv2['stale_since'], '%Y-%m-%d %H:%M:%S EST').replace(tzinfo=TZ)
                lv2['stale_age_min'] = max(0, round((NOW - _ss).total_seconds() / 60))  # v124
    except Exception as e:
        errors.append(f'live stale age: {type(e).__name__}: {e}')
    # v38 CORE R10: workers running vs SLOTS from dispatcher LOG (8/8), not
    # spawns running (11 incl. side chats/crons — apples vs oranges).
    try:
        _dp = os.path.normpath(os.path.join(OUTDIR, '..', 'dispatcher'))
        _slots = int(open(_dp + '/SLOTS').read().strip())
        _dl = [l for l in open(_dp + '/LOG.md').read().splitlines() if 'slots ' in l]
        # v80 (row 7832, Teamwork audit 35): fixed key=value STATUS line is
        # the contract; when present it wins over every free-text form below
        # (no new regex for drift — parser_missed_fresh stays the alarm).
        _st = [l for l in open(_dp + '/LOG.md').read().splitlines() if 'STATUS slots=' in l]  # v111: '- HH:MM STATUS slots=4 busy=4' is the written form
        if _st:
            _sm = re.search(r'(?:(\d{2}:\d{2}) )?STATUS slots=(\d+) busy=(\d+)(?: at=(\d{2}:\d{2}))?', _st[-1])
            if _sm:  # normalise to (slots,busy,at)
                class _SM:
                    def __init__(s,g): s._g=g
                    def group(s,i): return s._g[i-1]
                _sm = _SM((_sm.group(2), _sm.group(3), _sm.group(4) or _sm.group(1)))
            # v81 (row 8331, Teamwork audit 36): a STATUS older than the newest
            # cycle line must not override it — 17:44 STATUS hid fresh 18:13
            # cycles (busy 4/4) and workers read stale/null at flag check 18:15.
            _ct = [re.match(r'-? ?(\d{2}:\d{2}) ', l) for l in _dl]
            _ct = [m.group(1) for m in _ct if m]
            # v84: max(_ct) over the whole LOG history — a 23:xx cycle from
            # yesterday beat today's 20:12 STATUS, so STATUS never won and
            # workers read log_at 18:32 age116 parser_missed_fresh=true at
            # 20:28 while STATUS slots=4 busy=4 at=20:12 sat in the file.
            # File position is the order: STATUS after the last cycle wins.
            _allw = open(_dp + '/LOG.md').read().splitlines()
            _st_pos = max((i for i, l in enumerate(_allw) if 'STATUS slots=' in l), default=-1)
            _cy_pos = max((i for i, l in enumerate(_allw) if 'slots ' in l and re.match(r'-? ?\d{2}:\d{2} ', l)), default=-1)
            # v123: same-minute cron line names its busy rows; STATUS is
            # boilerplate and can contradict it (11:35 cron busy 2, STATUS
            # busy=4). Cron busy wins; mismatch is named, never green 4/4.
            _cron_busy = None; _status_busy = int(_sm.group(2)) if _sm else None
            if _sm and _cy_pos >= 0:
                _cm = re.match(r'-? ?(\d{2}:\d{2}) .*?slots (\d+) busy (\d+)', _allw[_cy_pos])
                if _cm and _cm.group(1) == _sm.group(3):
                    # v126: cron busy is counted BEFORE refill (13:34 busy 0
                    # refilled 4, STATUS busy=4 correct) — effective busy
                    # after the cycle is busy+refilled, capped at slots.
                    _rf = re.search(r'refilled (\d+)', _allw[_cy_pos])
                    _cron_busy = min(int(_cm.group(2)), int(_cm.group(3)) + (int(_rf.group(1)) if _rf else 0))
            _status_mismatch = bool(_cron_busy is not None and _status_busy is not None and _cron_busy != _status_busy)
            if _sm and _st_pos > _cy_pos:
                _busy_use = _cron_busy if _status_mismatch else int(_sm.group(2))
                _dl = [f"{_sm.group(3)} slots {_sm.group(1)} · busy {_busy_use}/{_sm.group(1)}: STATUS"]
        # dispatcher lines vary: 'HH:MM ... slots 6/6', '- HH:MM slots 8 (was 6) · running 8/8'
        # v40: some dispatcher cycles log 'slots 6 · done: ...' with no
        # running x/y (02:32/02:33) — last-line-only read gave running=null.
        # Scan back to the newest line that actually carries running x/y.
        _last = ''
        _m = None
        for _cand in reversed(_dl):
            # v61: format drifted to 'HH:MM slots 6 · busy 1805 1813 HAND
            # takeover, reviews 1810 ..., 1808(new) ... · refill ...' — no
            # parens/x-y, so scan fell back to 11:42 and read stale 19m /
            # running null at 12:00 while LOG landed every minute at 6/6.
            # Count row ids in the busy segment (up to the next ' · ').
            # v70: format drifted again 13:50 to '- HH:MM dispatcher E:
            # slots 6, busy 3271/3259 build + 3223 review (...). Finished:'
            # (comma, not '·') — scan fell back to 13:45, log_age 28 stale,
            # running null at 14:13 while LOG landed every few minutes.
            # Accept either separator; stop the busy segment at '. Finished'
            # so finished-row ids never inflate the busy count.
            # v73: format drifted 15:00 to 'HH:MM dispatcher E · slots 4 ·
            # busy 3361(build) 3157(build) · finished:' and 'slots 6 (load..)
            # · busy 6/6: ...' — scan fell back to 14:51, log_age 23 stale,
            # running null at 15:13 while LOG landed every few min at 6/6.
            # Accept 'slots N [(...)] · busy [x/y: ]ids'; no cap at slots,
            # an over-SLOTS busy list (15:11: 5 ids, slots 4) is the delta.
            _bd73 = re.search(r'slots (\d+)(?: \([^)]*\))? · busy (?:(\d+)/(\d+): )?([^·]*)', _cand)
            if not _bd73:
                # v81: 'HH:MM slots 4 (load ..) busy 3278 B067-2 · ... | finished:'
                _bd81 = re.search(r'slots (\d+)(?: \([^)]*\))? busy ([^|]*)', _cand)
                if _bd81:
                    _ids81 = set(re.findall(r'\b\d{4}\b', _bd81.group(2)))
                    if _ids81:
                        class _M81:
                            def __init__(s, a, b): s._g = (a, b)
                            def group(s, i): return s._g[i - 1]
                        _m = _M81(str(len(_ids81)), _bd81.group(1))
            if _bd73:
                _ids73 = set(re.findall(r'\b\d{4}\b', _bd73.group(4).split('. Finished')[0]))
                _run73 = int(_bd73.group(2)) if _bd73.group(2) else len(_ids73)
                if _run73 or _bd73.group(2) is not None:  # v126: busy 0/4 is a real zero, not unknown
                    class _M73:
                        def __init__(s, a, b): s._g = (a, b)
                        def group(s, i): return s._g[i - 1]
                    _m = _M73(str(_run73), _bd73.group(1))
            _bd = re.search(r'slots (\d+)[·,] busy ([^·]*)', _cand) if not _m else None
            if _bd:
                _ids = set(re.findall(r'\b\d{4}\b', _bd.group(2).split('. Finished')[0]))
                if _ids:
                    class _M61:
                        def __init__(s, a, b): s._g = (a, b)
                        def group(s, i): return s._g[i - 1]
                    _m = _M61(str(min(len(_ids), int(_bd.group(1)))), _bd.group(1))
            # v58: format drifted to 'slots 6 (busy: 1690/1691/... reviews
            # 1684, 1685); ... REVIEW blocks = 0/6' — the v54 busy:= pattern
            # crossed the ';' and read that 0/6 as running=0/6 at 10:43
            # while 6 workers were busy. Count row ids in the busy segment.
            _bl = re.search(r'slots (\d+) \(busy: ([^)]*)\)', _cand)
            if _bl:
                _ids = set(re.findall(r'\b\d{4}\b', _bl.group(2)))
                if _ids:
                    class _M0:
                        def __init__(s, a, b): s._g = (a, b)
                        def group(s, i): return s._g[i - 1]
                    _m = _M0(str(min(len(_ids), int(_bl.group(1)))), _bl.group(1))
            if not _m:
                _m = re.search(r'running (\d+)/(\d+)', _cand) or re.search(r'slots (\d+)/(\d+)', _cand)
            if not _m:
                # v47: dispatcher format drifted to '- HH:MM slots 6 (busy 6: ...)'
                # — x/y-only parse read log_at 03:53 stale 49m at 04:42 while
                # LOG lines landed every minute; flag 0416 blamed Dispatcher.
                _busy = re.search(r'slots (\d+) \(busy (\d+)', _cand)
                if _busy:
                    class _M:  # group(1)=running, group(2)=log slots
                        def __init__(s, a, b): s._g = (a, b)
                        def group(s, i): return s._g[i - 1]
                    _m = _M(_busy.group(2), _busy.group(1))
                if not _m:
                    # v54: format drifted again — 'slots 6 (6 busy: ...)',
                    # 'busy: ... = 6/6', '(6/6 busy/running: ...)'. The x/y-only
                    # scan fell back to 05:06 and read stale 151m / running
                    # null at 07:37 while the LOG landed every minute at 6/6.
                    _b2 = (re.search(r'slots (\d+) \((\d+) busy', _cand)
                           or re.search(r'\((\d+)/(\d+) (?:busy|running)', _cand)
                           or re.search(r'busy:[^;|]*= (\d+)/(\d+)', _cand))
                    if _b2:
                        class _M2:
                            def __init__(s, a, b): s._g = (a, b)
                            def group(s, i): return s._g[i - 1]
                        # 'slots N (M busy' groups are (slots, running); the
                        # x/y forms are (running, slots).
                        _m = _M2(_b2.group(2), _b2.group(1)) if _b2.re.pattern.startswith('slots') else _M2(_b2.group(1), _b2.group(2))
            if _m:
                _last = _cand
                break
        _tm = re.search(r'(\d{2}:\d{2})', _last)
        _wage = None
        if _tm:
            _wh, _wm = [int(x) for x in _tm.group(1).split(':')]
            _wd = NOW.replace(hour=_wh, minute=_wm, second=0, microsecond=0)
            # v56: dispatcher pre-writes future cycles (09:45 line at 09:37,
            # LOG mtime 09:38) — wrapping to yesterday read log_age=1432
            # stale running=null. Recent mtime = stamp is today, in future.
            _wfuture = False
            if _wd > NOW + datetime.timedelta(minutes=2):
                try: _wfuture = (NOW - mtime(_dp + '/LOG.md')).total_seconds() < 3600
                except Exception: _wfuture = False
                if not _wfuture: _wd -= datetime.timedelta(days=1)
            _wage = max(0, round((NOW - _wd).total_seconds() / 60))  # v128: future stamp read log_age_min=-3 beside log_future_min=2.7 (v124 sweep missed this site); age>=0, future amount apart
        _wstale = bool(_wage is not None and _wage > 15)
        # v50: a stale log line read as current '6/6' beside agents_running_all=5
        # (05:37 snapshot, log_at 05:06 age 31m). Stale = no current running
        # number: running/delta null, the log's own value kept as log_running.
        _wfile_age = None
        try: _wfile_age = max(0, round((NOW - mtime(_dp + '/LOG.md')).total_seconds() / 60))
        except Exception: pass
        _wmissed = bool(_wfile_age is not None and _wage is not None and _wage - _wfile_age > 15)
        # v82 (row 8742, Teamwork audit 37): STATUS writer contract (BRIEF
        # line 46, row 8331) ignored 10 straight cycles 18:16-18:42 after
        # STATUS 18:13. Count cycles since last STATUS so the fault is a
        # number in the snapshot, not prose nobody re-reads.
        _stat_at = None; _stat_cycles = None
        try:
            _stm0 = re.search(r'(?:(\d{2}:\d{2}) )?STATUS slots=\d+ busy=\d+(?: at=(\d{2}:\d{2}))?', _st[-1]) if _st else None
            _stm = type('M',(),{'group':lambda s,i,_m=_stm0: (_m.group(2) or _m.group(1))})() if _stm0 else None
            if _stm:
                _stat_at = _stm.group(1)
                _all = open(_dp + '/LOG.md').read().splitlines()
                _last_st = max(i for i, l in enumerate(_all) if 'STATUS slots=' in l)
                _stat_cycles = sum(1 for l in _all[_last_st + 1:] if 'slots ' in l and re.match(r'-? ?\d{2}:\d{2} ', l))
        except Exception:
            pass
        snap['workers'] = {'log_file_age_min': _wfile_age, 'parser_missed_fresh': _wmissed,
                           'parser_note': ('dispatcher LOG file is fresh but newest parseable slots line is old — format drifted; fixed key=value status line owed by Dispatcher (row created, no new regex)' if _wmissed else None), 'running': None if _wstale else (int(_m.group(1)) if _m else None), 'slots': _slots, 'log_age_min': _wage, 'stale': _wstale,
                           'log_running': int(_m.group(1)) if _m else None,
                           'log_slots': int(_m.group(2)) if _m else None, 'log_at': _tm.group(1) if _tm else None,
                           'delta': None if _wstale else ((int(_m.group(1)) - _slots) if _m else None),
                           'agents_running_all': (snap.get('jobs') or {}).get('running_agents'),
                           'agents_delta_vs_running': ((snap.get('jobs') or {}).get('running_agents') - int(_m.group(1))) if _m and (snap.get('jobs') or {}).get('running_agents') is not None else None,  # v80: agents 3 beside running 4, note claimed superset
                           'agents_note': 'agents_running_all = live spawn records (incl. side chats); running/slots = dispatcher log claim — spawn query can lag the log, so agents can read BELOW running; neither alone is over-SLOTS',
                           'corroborated_running': ((snap.get('jobs') or {}).get('running_agents') if _m and (snap.get('jobs') or {}).get('running_agents') == int(_m.group(1)) else None),  # v85: ?/4 beside agents=4 + log 4/4 read as unknown though two sources agree
                           'running_note': (f"running unknown: dispatcher writer stalled, last STATUS/log {_tm.group(1) if _tm else '?'} ({_wage}m ago); live spawns {(snap.get('jobs') or {}).get('running_agents')} corroborate log claim {int(_m.group(1)) if _m else '?'}/{_slots}" if _wstale else None),
                           'slots_note': (f"SLOTS file {_slots} vs dispatcher log_slots {int(_m.group(2)) if _m else None} at {_tm.group(1) if _tm else None} — scale change not yet in dispatcher log; fill owed" if _m and int(_m.group(2)) != _slots else None),  # v79: SLOTS 4->6 beside log 4/4 read as idle/over with no explanation
                           # v42: delta mixed a 52m-old running count with a
                           # fresh SLOTS file (6/8 read as 2 idle now)
                           'delta_reliable': not bool(_wage is not None and (_wage > 15 or _wage < 0)), 'log_future_stamp': bool(_tm and _wd > NOW + datetime.timedelta(minutes=2)), 'log_future_min': round((_wd - NOW).total_seconds() / 60, 1) if _tm and _wd > NOW else 0,  # v68: 1-min rounding (log 13:38 read 13:37) flagged future + churned flags 0848/1105; >2m only
                           'log_newest_cycle_at': (_ct[-1] if '_ct' in dir() and _ct else None), 'status_age_min': (max(0, round((NOW - NOW.replace(hour=int(_stat_at[:2]), minute=int(_stat_at[3:]), second=0, microsecond=0)).total_seconds()/60)) if _stat_at else None),  # v83: log_at 18:32 beside LOG cycles to 19:14 read as dispatcher dead; newest cycle + STATUS age name the drift
                           'status_at': _stat_at, 'status_cycles_since': _stat_cycles, 'status_missing': bool(_stat_cycles is not None and _stat_cycles >= 2), 'status_busy': _status_busy if '_status_busy' in dir() else None, 'cron_busy': _cron_busy if '_cron_busy' in dir() else None, 'status_mismatch': bool(_status_mismatch) if '_status_mismatch' in dir() else False, 'status_mismatch_note': (f"STATUS busy={_status_busy} contradicts same-minute cron busy {_cron_busy} (named rows) — cron wins, STATUS boilerplate wrong" if '_status_mismatch' in dir() and _status_mismatch else None), 'source': 'dispatcher/LOG.md last slots line + dispatcher/SLOTS (agents_running_all = spawns, incl. side chats)'}
    except Exception as e:
        errors.append(f'workers: {type(e).__name__}: {e}')
    # v38: origin age explicit (teamwork 01:16 read plain 'active' though its
    # audit cadence is 30m; learning/reviews ages hid in detail text).
    try:
        for _r in (snap.get('origins') or {}).get('rows', []):
            _la = _r.get('last_activity')
            if _la and re.match(r'^\d{1,2}:\d{2}$', str(_la)):
                _h, _mi = [int(x) for x in str(_la).split(':')]
                _d = NOW.replace(hour=_h, minute=_mi, second=0, microsecond=0)
                if _d > NOW + datetime.timedelta(minutes=5) and _r.get('clock_fault'):
                    # future-stamped source (Noema n-248 at 07:21 read 02:21):
                    # rolling back a day invented age_min=1141 beside 113 msgs/h.
                    _r['age_min'] = None; _r['age_note'] = f"future stamp {_la} — age unknown, clock fault flagged"
                    continue
                # v49: skew window 5m was too small — writers stamp 6m ahead
                # (reviews 05:22 at 05:16) and age wrapped to 1434. Future
                # within 30m = skew, age 0; further ahead = yesterday/clock.
                if _d > NOW + datetime.timedelta(minutes=30): _d -= datetime.timedelta(days=1)
                _r['age_min'] = max(0, round((NOW - _d).total_seconds() / 60))
    except Exception as e:
        errors.append(f'origins age: {type(e).__name__}: {e}')
    # v36: routed flags register (D/FLAGS.md) so the page can show open/escalated flags (Hadi 01:15/01:17).
    try:
        fl = []
        _dropped = []
        for l in open(OUTDIR + '/FLAGS.md'):
            # v87: status history appends may contain ' | ' (refresh runs:
            # '... parked Ravi phone/ear | ; moved 21:33 ...'); splitting on
            # every pipe made 7 cells and the row vanished silently —
            # dash-flag-20261212-1944-3 (parked promotion) + 2044-1 dropped,
            # FLAGS tile read open 0 / parked 0 / closed 57 at 21:37.
            cs = [x.strip() for x in l.strip().strip('|').split('|', 5)]
            if len(cs) == 6 and cs[0].startswith('dash-'):
                fl.append(dict(zip(['id', 'owner', 'opened', 'what', 'check', 'status'], cs)))
            elif cs and cs[0].startswith('dash-'):
                _dropped.append(cs[0])
        # v37: prove HQ delivery per flag from HQ.json (message with that id) and any ack/reply naming it.
        try:
            _hq = json.load(open(P + '/hq/HQ.json')).get('messages', [])
            _ids = {str(m.get('id')): m for m in _hq}
            for f in fl:
                m = _ids.get(f['id'])
                f['hq_id'] = f['id'] if m else None
                f['delivered'] = bool(m)
                f['delivered_at'] = str(m.get('at', ''))[11:16] if m else None
                # v63: own follow-ups are not acks. 'Dashboard' was case-sensitive, so
                # 'sz-dash-refresh (dashboard)' escalations showed as green owner acks
                # on every escalated flag (Hadi screenshot 12:16). Exclude any
                # dashboard/sz-dash sender, and an ack needs a time stamp.
                def _own(x):
                    fr = str(x.get('from', '')).lower()
                    return 'dashboard' in fr or 'sz-dash' in fr
                # owner-lane only (Hadi 12:25 MEMORY 'Only an owner-lane message counts as an ack'):
                # sender must share a lane word with the flag owner (e.g. Dispatcher, Teamwork, Context, main chat)
                _otok = [t for t in re.split(r'[^a-z]+', str(f.get('owner', '')).lower()) if len(t) > 2 and t not in ('the', 'and')]
                def _lane(x):
                    fr = str(x.get('from', '')).lower()
                    return any(t in fr for t in _otok)
                acks = [x for x in _hq if x is not m and not _own(x) and _lane(x) and str(x.get('at', ''))[11:16] and f['id'] in json.dumps(x, ensure_ascii=False)]
                _nonowner = [x for x in _hq if x is not m and not _own(x) and not _lane(x) and str(x.get('at', ''))[11:16] and f['id'] in json.dumps(x, ensure_ascii=False)]
                f['reply_not_owner'] = (str(_nonowner[-1].get('from')) + ' ' + str(_nonowner[-1].get('at', ''))[11:16]) if _nonowner else None
                _status_acked = bool(m and str(m.get('status', '')).lower() in ('acked', 'ack', 'acknowledged'))
                f['ack'] = bool(acks)  # v63: owner ack message with a time only
                f['ack_status_only'] = bool(_status_acked and not acks)  # HQ status says acked, no dated owner message: grey, never green
                f['ack_by'] = (acks[-1].get('from') if acks else None)
                f['ack_at'] = (str(acks[-1].get('at', ''))[11:16] if acks else None)
                f['self_followups'] = sum(1 for x in _hq if x is not m and _own(x) and f['id'] in json.dumps(x, ensure_ascii=False))
        except Exception as _e:
            errors.append(f'flags hq: {type(_e).__name__}: {_e}')
        for f in fl:  # v38: unacked age + escalate-due; missing HQ 'at' named, not blank
            try:
                _h, _mi = [int(x) for x in str(f['opened']).split(':')[:2]]
                _d = NOW.replace(hour=_h, minute=_mi, second=0, microsecond=0)
                if _d > NOW + datetime.timedelta(minutes=5): _d -= datetime.timedelta(days=1)
                f['age_min'] = max(0, round((NOW - _d).total_seconds() / 60))
            except Exception:
                f['age_min'] = None
            f['escalate_due'] = bool(f['status'].startswith('open') and not f.get('ack') and (f['age_min'] or 0) >= 30)
            if f.get('delivered') and not f.get('delivered_at'):
                f['delivered_at'] = f['opened']; f['delivered_at_note'] = 'HQ message has no at stamp; opened time shown'
            if f.get('delivered_at') and str(f['delivered_at']) < str(f['opened']):  # v158 HQ sent 11:40, FLAGS opened 11:44
                f['delivered_before_opened'] = True
                f['opened_label'] = f"opened {f['opened']} in FLAGS, HQ delivered {f['delivered_at']} — age from delivery"
                try:
                    _h,_mi=[int(x) for x in str(f['delivered_at']).split(':')[:2]]
                    _d=NOW.replace(hour=_h,minute=_mi,second=0,microsecond=0)
                    if _d > NOW + datetime.timedelta(minutes=5): _d -= datetime.timedelta(days=1)
                    f['age_min'] = max(0, round((NOW-_d).total_seconds()/60))
                except Exception: pass
        # v41: status may carry a note ('open (HQ id stamped 0744 UTC)') — exact
        # 'open' match dropped dash-flag-20261212-0744-1 from open/unacked (5/1 vs 6/2).
        # v46: status is an append-only history ('escalated ...; closed 04:15 ...'),
        # so the LAST state wins: 0331-1 closed 04:15 read open+escalated (8/5/7
        # vs true 7/4/8 at snapshot 241). Closed anywhere after ';' closes the row.
        def _closed(f):  # v71: 'open; terminal closed 14:05' (1358-1) read open=1
            s = f['status'].lower()
            return s.startswith('closed') or '; closed' in s or '; terminal closed' in s
        for f in fl:
            f['closed'] = _closed(f)
            # v55: last state wins for open/escalated too — history rows
            # 'open; escalated 08:30' counted open-not-escalated (tile
            # open6/escalated3 vs rows 5 escalated + 1 open at 08:40).
            _states = re.findall(r'(?:^|;)\s*(?:terminal\s+)?(closed|escalated|open|parked)\b', f['status'].lower())  # v71 terminal closed  # v64: parked = handed to a dated ready-to-check item, never re-escalated
            f['state'] = _states[-1] if _states else ('closed' if f['closed'] else 'open')
            # v87: 'terminal fix-myself 17:16: ... — CLOSED (...)' (1452-1)
            # has no '; closed' marker, so it read open 4h after closing.
            _last = f['status'].lower().split(';')[-1]
            # v92: negation wins — 'not closed on a flapping number, stays
            # open' (2248-2, 23:36) false-closed in snapshot 398.
            if re.search(r'(?<![a-z])closed(?=\s*(?:\(|:|\d|by\b|—|-|$))', _last) and 'not closed' not in _last and 'never closed' not in _last and 'stays open' not in _last:  # v134 adjective 'closed copy' is not a state
                f['state'] = 'closed'; f['closed'] = True
            if f['closed']:
                f['escalate_due'] = False
        for f in fl:  # v56: escalate_due only counted open rows; 4 escalated flags past check read due=0
            # v57: re-escalations move the check ('... check 11:00' in status
            # history); original check_by read 5 overdue at 10:37 though all
            # five were re-escalated 10:02 with check 11:00.
            _cb = re.findall(r'by (\d{1,2}:\d{2})', f['check'])
            _hist = re.findall(r'check (\d{1,2}:\d{2})', f['status'])
            f['check_by'] = _hist[-1] if _hist else (_cb[-1] if _cb else None)
            f['next_check_by'] = f['check_by'] if f['state'] in ('open', 'escalated') else None
            f['re_escalate_due'] = bool(f['state'] == 'escalated' and f['check_by'] and f['check_by'] <= NOW.strftime('%H:%M'))
            # v63: show how long the fault has stayed wrong and who must act,
            # not an escalation counter (Hadi 12:22: 'stop it rather than wait 600 min').
            f['next_check_overdue'] = bool(f['next_check_by'] and f['next_check_by'] < NOW.strftime('%H:%M'))
            # v64: escalate_due was unacked>=30m, so 1141-1/2 read due=2 beside
            # next_check 13:00 in the future. Due means the check time passed.
            f['escalate_due'] = bool(f['state'] in ('open', 'escalated') and f['next_check_overdue'])
            f['wrong_for_min'] = f.get('age_min') if f['state'] in ('open', 'escalated') else None
            f['must_act'] = f.get('owner') if f['state'] in ('open', 'escalated') else None
            f['escalations_n'] = len(re.findall(r'escalated \d{1,2}:\d{2}', f['status']))
            f['stuck'] = bool(f['state'] in ('open', 'escalated') and f['escalations_n'] >= 2)
            f['stuck_note'] = (f"wrong {f['wrong_for_min']}m, {f['escalations_n']} escalations moved nothing — {f['must_act']} must act, or the flag closes as wrong" if f['stuck'] else None)
        # v122: a later flag saying 'supersedes 0345' retires the earlier
        # parked copy — 3 parked promo rows were ONE promotion (open_total 5).
        for f in fl:
            # v134: 'supersedes 485fa1b' contains 'supersedes 4' — substring retired
            # every flag ending -4 (1655-4 open vanished). Supersede needs the full
            # flag id or its HHMM opened token, word-bounded.
            _hhmm = str(f.get('opened', '')).replace(':', '')
            _sup = re.compile(r'supersedes\s+(?:' + re.escape(f['id']) + r'|' + re.escape(_hhmm) + r')\b')
            if f['state'] in ('open', 'escalated', 'parked') and any(g is not f and _sup.search((g['what'] + ' ' + g['status']).lower()) for g in fl):
                f['state'] = 'superseded'; f['escalate_due'] = False; f['wrong_for_min'] = None; f['must_act'] = None
        # v126: one promotion, one parked row — a newer parked promo copy
        # retires older ones even without the word supersedes (0445+0608
        # both parked read open_total 2 for a single promotion).
        _parked_promo = [f for f in fl if f['state'] == 'parked' and 'promo' in f['id']]
        for f in _parked_promo[:-1]:
            f['state'] = 'superseded'; f['escalate_due'] = False; f['wrong_for_min'] = None; f['must_act'] = None
        _shown = [f for f in fl if f['state'] in ('open', 'escalated', 'parked')]
        snap['flags'] = {'rows': _shown, 'rows_total': len(fl), 'rows_shown': len(_shown), 'rows_note': 'rows = open/escalated/parked only; closed+superseded counted apart, history in FLAGS.md (v122: 91 rows/114KB closed history bloated first paint)', 'superseded': sum(f['state'] == 'superseded' for f in fl), 'superseded_ids': [f['id'] for f in fl if f['state'] == 'superseded'], 're_escalate_due': sum(bool(f.get('re_escalate_due')) for f in fl), 'open': sum(f['state'] in ('open', 'escalated') for f in fl), 'escalated': sum(f['state'] == 'escalated' for f in fl),
                         'unacked': sum(f['state'] == 'open' and not f.get('ack') for f in fl),
                         'escalate_due': sum(bool(f.get('escalate_due')) for f in fl), 'due_ids': [f['id'] for f in fl if f.get('escalate_due')],  # v83: escalate_due=1 unnamed, terminal action had no target on the tile
                         'stuck': sum(bool(f.get('stuck')) for f in fl), 'parked': sum(f['state']=='parked' for f in fl),  # v117 substring-parked double-count fixed 'open_note': 'open = state open/escalated only; parked (Ravi phone/ear promotion) counted apart — open_total = open + parked',  # v79: note claimed open included parked while count excluded it (1 open + 1 parked read as 1)
                         'open_total': sum(f['state'] in ('open','escalated','parked') for f in fl), 'open_ids': [f['id'] for f in fl if f['state'] in ('open','escalated')], 'parked_ids': [f['id'] for f in fl if f['state']=='parked'], 'acked_by_owner': sum(bool(f.get('ack')) and f['state'] in ('open', 'escalated') for f in fl),
                         'due_note': 'escalate_due = open flag past its Check time (terminal action owed now); stuck = >=2 escalations moved nothing — due can be 1 while stuck is 0', 'ack_note': 'ack = dated HQ message from the owner naming the flag; dashboard follow-ups never count (v63)',
                         'closed': sum(f['closed'] for f in fl),
                         # v123: parked promotion candidate naming an old staging
                         # head/length is stale the moment staging moves (parked
                         # e2827bf 13:31 vs staged 73b32e0 14:24) — name it, so
                         # Ravi's phone/ear check never promotes a ghost cut.
                         'promo_stale': bool([f for f in fl if f['state'] == 'parked' and 'promo' in f['id']] and (snap.get('film_pipeline') or {}).get('staged_head') and ((snap.get('film_pipeline') or {}).get('staging_head') or (snap.get('film_pipeline') or {}).get('staged_head')) not in ' '.join(f['what'] + f['status'] for f in fl if f['state'] == 'parked')),
                         'promo_stale_note': (f"parked promotion candidate does not name current staging head {(snap.get('film_pipeline') or {}).get('staging_head')} (staged_len {(snap.get('film_pipeline') or {}).get('staged_len')} read at {(snap.get('film_pipeline') or {}).get('staged_head')}) — refresh candidate in HQ before Ravi phone/ear check" if [f for f in fl if f['state'] == 'parked' and 'promo' in f['id']] and (snap.get('film_pipeline') or {}).get('staged_head') and ((snap.get('film_pipeline') or {}).get('staging_head') or (snap.get('film_pipeline') or {}).get('staged_head')) not in ' '.join(f['what'] + f['status'] for f in fl if f['state'] == 'parked') else None),
                         'dropped_rows': _dropped, 'dropped_note': 'flag rows in FLAGS.md the parser could not read (must be []); a dropped parked/open row reads as false green', 'source': 'dashboard/FLAGS.md (each flag also an HQ.json message to its owner)'}
    except Exception as e:
        errors.append(f'flags: {type(e).__name__}: {e}')
    # v63: minutes-per-job chart fed from agent spawn records (created/completed),
    # STATS.csv minutes are blank for all recent rows (chart was dashes only,
    # x-labels were beat ids so they repeated: 060 060, 094 094).
    try:
        # v67 JOB-ONLY UNIVERSE (Hadi screenshot 13:20 act-002): bars 'agent 3164'
        # (46.2 min), 'agent 3173' (25.4) were a chat-owned repair coordinator and an
        # artifact builder, not job workers. A spawn counts only when its prompt names
        # a job id (FAMILY-...-n with a digit) or a job row number; everything else is
        # excluded and counted in last_jobs_excluded. Only status=completed is charted.
        _jr = []; _excl = {'no_job_id': 0, 'not_completed': 0}
        _idre = re.compile(r'\b([A-Z][A-Z0-9]*(?:-[A-Za-z0-9>]+)+)\b')
        for r in json.load(open(OUTDIR + '/spawns.json')).get('rows', []):
            w = str(r.get('win', ''))
            if not w.startswith('job|'): continue
            _p = w.split('|', 5)
            _a, _b = int(_p[2]), int(_p[3]); _st = _p[4]; _pr = _p[5] if len(_p) > 5 else ''
            if re.match(r'\s*(Edit|Create) (an existing |a new )?(Muse web )?artifact', _pr): _excl['no_job_id'] += 1; continue
            # job id = token right after a row number (prompt 400 chars), else a job id in
            # the first 160 chars; lesson/rule ids (L-203, R18) never count as job ids.
            _ok = lambda t: re.search(r'\d', t) and not re.match(r'(L|R)-?\d+$', t)
            _rows = re.findall(r'\b[Rr]ows?:? (\d{3,5})(?:\s+and\s+(\d{3,5}))?', _pr)
            _rm = re.search(r'\b[Rr]ows?:? \d{3,5}', _pr)
            _ids = [t for t in _idre.findall(_pr[_rm.end():_rm.end() + 60]) if _ok(t)] if _rm else []
            _ids = _ids or [t for t in _idre.findall(_pr[:160]) if _ok(t)]
            _rev = bool(re.search(r'REVIEW|[Rr]eview', _pr[:60]))
            if _ids: _lab = ('REV ' if _rev and not _ids[0].startswith('REVIEW') else '') + _ids[0]
            elif _rows: _lab = ('REV row ' if _rev else 'row ') + '+'.join(x for x in _rows[0] if x)
            else: _excl['no_job_id'] += 1; continue
            if _st != 'completed': _excl['not_completed'] += 1; continue
            _jr.append({'job': _lab, 'spawn': _p[1], 'minutes': round((_b - _a) / 60, 1), 'end_ts': _b,
                        'end': datetime.datetime.fromtimestamp(_b, TZ).strftime('%H:%M'), 'over5': (_b - _a) > 300})
        _jr.sort(key=lambda x: (x['end_ts'], x['spawn']))
        _win = [x for x in _jr if x['end_ts'] > NOW.timestamp() - 10800]
        _uni = _win if len(_win) >= 16 else _jr[-max(16, len(_win)):]
        _um = [x['minutes'] for x in _uni]
        _seen = {}
        for x in _jr:
            _seen[x['job']] = _seen.get(x['job'], 0) + 1
        _cnt = {}
        for x in _jr:
            if _seen[x['job']] > 1:
                _cnt[x['job']] = _cnt.get(x['job'], 0) + 1; x['job'] = f"{x['job']} #{_cnt[x['job']]}"
        if _jr and isinstance(snap.get('quality'), dict):
            q = snap['quality']
            _lja = max(0, round((NOW.timestamp() - _jr[-1]['end_ts']) / 60)) if _jr else None  # v68/v124 spawns read after NOW
            for x in _jr: x.pop('end_ts', None)
            q['last_jobs'] = _jr[-16:]
            # v68: chart ended 13:21 on a 13:37 snapshot with no age shown —
            # read as current. Age + stale label beside it.
            q['last_jobs_age_min'] = _lja
            q['last_jobs_stale'] = bool(_lja is not None and _lja > 15)
            q['last_jobs_age_note'] = (f'newest job-only completion {_lja} min ago' + (' — STALE, no job worker completed since' if q['last_jobs_stale'] else '')) if _lja is not None else None
            q['last_jobs_minutes_missing'] = 0
            q['last_jobs_excluded'] = _excl
            # tiles OVER 5 / OVER 10 / MED/AVG move to the same job-only spawn universe;
            # the old STATS.csv all-time figures stay one level deeper as *_stats.
            for k in ('over5', 'over10', 'median_min', 'avg_min'):
                q[k + '_stats'] = q.get(k)
            q['over5'] = sum(m > 5 for m in _um); q['over10'] = sum(m > 10 for m in _um)
            q['median_min'] = round(statistics.median(_um), 2) if _um else None
            q['avg_min'] = round(sum(_um) / len(_um), 2) if _um else None
            _wl = 'last 3 h' if _uni is _win else f'last {len(_uni)} (3 h had {len(_win)}, window widened)'
            q['over_universe_n'] = len(_uni)
            q['over_universe_note'] = (f'OVER 5 / OVER 10 / MED/AVG = job-only spawns, {_wl}, n={len(_uni)}: completed worker agents whose prompt names a job id or row; '
                                       f"excluded {_excl['no_job_id']} with no job id (coordinators, artifact builders, chat repair agents) and {_excl['not_completed']} not completed. "
                                       f"All-time STATS.csv: over5 {q.get('over5_stats')}, over10 {q.get('over10_stats')}.")
            q['last_jobs_source'] = 'agent.subagent_spawns completed, job-only (prompt names a job id/row), last 16, oldest left; ' + q['over_universe_note']
            q['last_jobs_minutes_note'] = 'minutes = agent wall time; label = job id from the worker prompt; no "agent N" bars (v67)'
    except Exception as e:
        errors.append(f'last_jobs spawns: {type(e).__name__}: {e}')
    try:
        q = snap.get('quality') or {}
        if isinstance(q.get('reviewed'), int) and isinstance(q.get('effective'), int):
            q['wrong_jobs'] = q['reviewed'] - q['effective']
            q['wrong_jobs_of'] = q['reviewed']
            q['wrong_jobs_label'] = 'jobs judged not effective / jobs reviewed (same job files as REVIEWED)'
            q['verified_items_note'] = f"deeper: {q.get('verified_wrong')} wrong of {(q.get('verified_ok') or 0) + (q.get('verified_wrong') or 0)} checked claims inside {q.get('verified_source_rows')} STATS.csv reviewed rows — a different universe (claims, not jobs)"
        if 'plan_ready_credited' in q:
            q['plan_ready_credited_label'] = ('≤' if q.get('plan_ready_credited_le') else '') + str(q.get('plan_ready_credited')) + ' credited'
        q['json_writes_label'] = 'jobs that wrote scene JSON since 12:01 rule'
    except Exception as e:
        errors.append(f'quality labels: {type(e).__name__}: {e}')

    # v89 five problems (22:42 inspection, snapshot 390): FILM foot 8:39 vs
    # red_why 8:38 (rounded-mmss subtraction), ORIGINS 6/7 red unnamed,
    # PIPELINE 1 red edge vs WORKERS 4/4 unexplained, QUALITY 1311/1315
    # shown 100%, BEATS green 124 scorer masking 101 credited.
    try:
        _fp = snap.get('film_pipeline') or {}
        if _fp.get('staged_seconds') and _fp.get('live_seconds'):
            _gap_s = round(_fp['staged_seconds'] - _fp['live_seconds'], 1)
            _fp['runtime_gap_s'] = _gap_s
            _fp['runtime_gap_note'] = f"exact {_gap_s}s = {_fp.get('runtime_gap')}; subtracting rounded {_fp.get('staged_len')}-{_fp.get('live_len')} overstates by 1s — page must use runtime_gap/red_why, never recompute"
        _og = snap.get('origins') or {}; _rows = _og.get('rows') or []
        _na = [{'origin': r.get('origin'), 'status': r.get('status')} for r in _rows if r.get('status') != 'active']
        _og['active_count'] = len(_rows) - len(_na); _og['total_count'] = len(_rows)
        _og['not_active'] = _na
        _og['headline_note'] = ('not active: ' + ', '.join(f"{x['origin']} ({x['status']})" for x in _na)) if _na else 'all origins active'
        _wk = snap.get('workers') or {}; _sw = snap.get('swarms') or {}
        _rr = _sw.get('running_now'); _rr_n = len(_rr) if isinstance(_rr, list) else _rr
        _wk['job_rows_running'] = _rr_n
        # v93: claimed rows include side-lane workers (STD/CTXREV/REVIEW/
        # GAPCLOSE) who never occupy dispatcher SLOTS; a raw delta read
        # -6 as ghost rows (flag 2248-2, 23:45). Name the split.
        _bysw = {}
        if isinstance(_rr, list):
            for _r in _rr: _bysw[str(_r.get('swarm') or '?')] = _bysw.get(str(_r.get('swarm') or '?'), 0) + 1
        _wk['job_rows_by_swarm'] = _bysw
        _wk['job_rows_running_ids'] = [str(_r.get('job') or _r.get('row')) for _r in _rr] if isinstance(_rr, list) else []
        _wk['job_rows_scope_note'] = 'job_rows_running counts every claimed/running row incl. side-lane swarms ' + (', '.join(f'{k}={v}' for k, v in sorted(_bysw.items())) or 'none') + '; workers.running is dispatcher slots only — delta is scope, not ghost count'
        _wk['workers_vs_rows_delta'] = (_wk['running'] - _rr_n) if isinstance(_wk.get('running'), int) and isinstance(_rr_n, int) else None
        _d = _wk['workers_vs_rows_delta']
        _wk['workers_vs_rows_note'] = (f"workers unknown (dispatcher log {_wk.get('log_at')}, {_wk.get('log_age_min')}m ago, last claim {_wk.get('log_running')}/{_wk.get('log_slots')}); {_rr_n} job row(s) status=running incl side-lane swarms — no delta, never 'matches', until writer resumes" if _wk.get('running') is None else f"dispatcher claims {_wk.get('running')} workers busy but {_rr_n} job row(s) status=running — PIPELINE counts rows, WORKERS counts dispatcher claim; " + (f"{_d} claimed worker(s) have no running row (reviews/side chats or idle claim)" if _d and _d > 0 else f"{-_d} running row(s) have no claimed worker (ghost/stale running rows or side-chat workers)" if _d else 'workers claim matches running job rows'))
        _q = snap.get('quality') or {}
        if _q.get('rows'): _q['reviewed_pct'] = round(100 * _q['reviewed'] / _q['rows'], 1)
        if _q.get('reviewed'): _q['effective_pct'] = round(100 * _q['effective'] / _q['reviewed'], 1)
        _q['pct_note'] = f"percentages to 1dp from current counts (reviewed {_q.get('reviewed')}/{_q.get('rows')}, effective {_q.get('effective')}/{_q.get('reviewed')}); never rounded to 100% while pending_review > 0"
        _bt = snap.get('beats') or {}
        if isinstance(_q.get('plan_ready_credited'), int) and isinstance(_q.get('plan_ready_scorer'), int):
            _bt['credited'] = _q['plan_ready_credited']; _bt['scorer'] = _q['plan_ready_scorer']
            _bt['credited_gap'] = _q['plan_ready_scorer'] - _q['plan_ready_credited']
            _g = _bt['credited_gap']
            _bt['headline_note'] = (f"scorer {_bt['scorer']} vs {_bt['credited']} credited (reviewed): {_g} scorer-ready beats not yet credited — tile colour must follow credited, not scorer" if _g > 0 else f"credited {_bt['credited']} exceeds scorer {_bt['scorer']} by {-_g} (reviewed beats lost scorer readiness — churn, not a green gate)" if _g < 0 else f"scorer and credited agree at {_bt['scorer']}")
        _ad = _wk.get('agents_delta_vs_running')
        if _wk.get('running') is None:
            _wk['agents_delta_vs_running'] = None
            _wk['agents_note'] = f"agents_running_all {_wk.get('agents_running_all')} live spawn records (incl. side chats); dispatcher claim unknown (log {_wk.get('log_at')}, last {_wk.get('log_running')}/{_wk.get('log_slots')}) — no delta vs unknown"
        elif isinstance(_ad, int):
            _wk['agents_note'] = (f"agents_running_all {_wk.get('agents_running_all')} live spawn records (incl. side chats) vs dispatcher claim {_wk.get('running')}: {_ad} more agents than claimed workers (side chats/reviews) — neither alone is over-SLOTS" if _ad > 0 else f"agents_running_all {_wk.get('agents_running_all')} below dispatcher claim {_wk.get('running')} by {-_ad}: spawn query can lag the log — neither alone is over-SLOTS" if _ad < 0 else 'agents_running_all matches dispatcher claim')
        if _fp.get('staged_stale') and not _fp.get('staged_note'):
            _fp['staged_note'] = f"staged runtime read at {_fp.get('staged_read_at')} from head {_fp.get('staged_head')}, staging head {_fp.get('staging_head')} — staged_len may lag the newest batch"
        _fl = snap.get('flags') or {}
        if _fl.get('due_ids'):
            _fl['due_note'] = 'past Check, terminal action owed (fix/park/row/close, never re-escalate): ' + ', '.join(_fl['due_ids'])
        _ls = snap.get('lessons') or {}
        if _ls.get('heading_gap_ids'):
            _ls['heading_gap_note'] = f"{len(_ls['heading_gap_ids'])} lesson ids have Applied-by rows but no heading in LESSONS.md (definitions lost to stale-batch overwrites, L-424/L-429) — not owed by Dashboard; owed = dashboard_missing only"
        if _ls.get('stamp_lag_ids') and _ls.get('dashboard_missing'):
            _ls['stamp_note'] = f"stamp file {_ls.get('stamp')} lags latest {_ls.get('latest')} by {_ls['stamp_lag_ids']} ids; owed = dashboard_missing {_ls['dashboard_missing']} (stamp_behind), not the id lag"
    except Exception as e:
        errors.append(f'v89 labels: {type(e).__name__}: {e}')
    # v145: stale strategy backlog beside current pending; stale claimed = ghost (L-701)
    try:
        _st = (snap.get('trajectories') or {}).get('strategy') or {}
        _pend = (snap.get('quality') or {}).get('pending_review')
        if _st and isinstance(_pend, int):
            _st['current_pending_review'] = _pend
            _st['backlog_delta_vs_current'] = None  # v162: pending_review and review backlog are different counts; subtracting them invented a delta
            _op=_st.get('operating_mode') or _st.get('mode')
            _st['face_label'] = f"{_op}{' op. ('+str(_st.get('mode'))+' label)' if _op!=_st.get('mode') else ''} {'stale '+str(_st.get('age_min'))+'m · ' if _st.get('stale') else ''}backlog {_st.get('backlog')}@{str(_st.get('at'))[11:16]} · pending-review {_pend} now (different count) · fin {_st.get('finished_1h')}/h rev {_st.get('reviewed_1h')}/h"
        _dr=(snap.get('trajectories') or {}).get('dir') or {}
        if isinstance(_dr.get('review'),dict) and isinstance(_pend,int):
            _mc=(snap.get('jobs') or {}).get('counts',{}).get('machine_checked')
            _nowtot=(_pend+_mc) if isinstance(_mc,int) else None
            _dr['review']['face_label']=f"waiting-review series {_dr['review'].get('now')} (trend last point) · now {_nowtot} = done-unreviewed {_pend} + machine-checked {_mc} (current counts, not pending_review alone)"
            _dr['review']['pending_review_now']=_pend; _dr['review']['machine_checked_now']=_mc; _dr['review']['now_total']=_nowtot
        if isinstance(_dr.get('pending'),dict):
            _jp=(snap.get('jobs') or {}).get('counts',{}).get('pending')
            _dr['pending']['face_label']=f"pending series {_dr['pending'].get('now')} = pending+needs-target (trend universe) — not jobs.counts.pending {_jp}"
            _dr['pending']['jobs_pending_now']=_jp
        if isinstance(_dr.get('held'),dict):
            _jd=(snap.get('jobs') or {}).get('counts',{}).get('deferred')
            _dr['held']['face_label']=f"held series {_dr['held'].get('now')} = waiting-*/blocked/deferred (trend universe) — not jobs.counts.deferred {_jd} alone"
            _dr['held']['jobs_deferred_now']=_jd
        if isinstance(_dr.get('reviewers'),dict):
            _dr['reviewers']['face_label']=f"reviewers {_dr['reviewers'].get('now')} = 15-min avg busy reviewer agents now — not STRATEGY reviewed_1h {_st.get('reviewed_1h')}/h (verdicts written, trailing hour)"
        if isinstance(_dr.get('workers'),dict):
            _dr['workers']['face_label']=f"workers {_dr['workers'].get('now')} = 15-min avg busy agents (all chats), slots = dispatcher target — not running/slots"
        if isinstance(_dr.get('finished_h'),dict):
            _dr['finished_h']['face_label']=f"finished {_dr['finished_h'].get('now')}/h = trend_dash row flips (done+done-skip, ledger universe) — not STRATEGY finished_1h {_st.get('finished_1h')}"
        if isinstance(_dr.get('reviews_h'),dict):
            _dr['reviews_h']['face_label']=f"reviews {_dr['reviews_h'].get('now')}/h = trend_dash verdict flips — not STRATEGY reviewed_1h {_st.get('reviewed_1h')}"
        for _dk,_dv in _dr.items():  # v160 d1h direction on face, not only sparkline
            if isinstance(_dv,dict) and _dv.get('face_label') and isinstance(_dv.get('d1h'),(int,float)):
                _arrow='▲' if _dv['d1h']>0 else ('▼' if _dv['d1h']<0 else '■')
                if 'last hour' not in _dv['face_label']: _dv['face_label']+=f" · last hour {_arrow}{abs(_dv['d1h'])}"
        _wk2=snap.get('workers') or {}
        _wk2['face_label']=_workers_face(_wk2.get('running'),_wk2.get('slots'),0,_wk2.get('status_mismatch'),_wk2.get('status_busy'),_wk2.get('cron_busy'))
        _ne=snap.get('noema_effect') or {}
        if _ne.get('effective') is None:
            _ne['face_label']=f"unverified — pull-down failed {(_ne.get('branch_sync') or {}).get('at')} {(_ne.get('branch_sync') or {}).get('fail_reason')}; local done60 {_ne.get('done_60m')} is not branch truth"
        else:
            _ne['face_label']=f"{'effective' if _ne.get('effective') else 'not effective'} — done60 {_ne.get('done_60m')} reviewed60 {_ne.get('reviewed_60m')} takeover {_ne.get('takeover')}"
        _gd=[]
        for _r in ((snap.get('swarms') or {}).get('running_now') or []):
            if _r.get('ghost'):
                _age=None
                try:
                    _t=datetime.datetime.strptime(str(_r.get('since_full') or _r.get('fm_updated'))[:16],'%Y-%m-%d %H:%M').replace(tzinfo=TZ)
                    _age=round((NOW-_t).total_seconds()/60)
                except Exception: pass
                _gd.append({'row':_r.get('row'),'job':_r.get('job'),'since':_r.get('since'),'age_min':_age,'stale_gt90':bool(_age is not None and _age>90),'reason':'claimed row, no live agent matched (jobstats ghost); check waiting_for child/deadline in row file'})
        if isinstance(snap.get('jobs'),dict):
            snap['jobs']['ghost_detail']=_gd
            snap['jobs']['ghost_stale_count']=sum(1 for x in _gd if x['stale_gt90'])
            snap['jobs']['ghost_fresh_count']=len(_gd)-snap['jobs']['ghost_stale_count']
        _stale_claimed = []
        for _r in ((snap.get('swarms') or {}).get('running_now') or []):
            try:
                _t = datetime.datetime.strptime(str(_r.get('since_full') or _r.get('fm_updated'))[:16], '%Y-%m-%d %H:%M').replace(tzinfo=TZ)
                _age = round((NOW - _t).total_seconds() / 60)
            except Exception:
                continue
            if _age > 90:
                _stale_claimed.append({'row': _r.get('row'), 'job': _r.get('job'), 'since': _r.get('since'), 'age_min': _age})
        _jb = snap.get('jobs') or {}
        _jb['stale_claimed'] = _stale_claimed
        _jb['stale_claimed_count'] = len(_stale_claimed)
        if _stale_claimed:
            _jb['ghost_jobs'] = sorted(set((_jb.get('ghost_jobs') or []) + [x['job'] for x in _stale_claimed if x.get('job')]))
            _jb['ghost_running'] = _ghost_count(_jb['ghost_jobs'])  # v164 count==list
            _jb['ghost_note'] = 'ghost includes claimed rows with fm stamp >90m old (L-701 claimed+expired waiting is not live work): ' + ', '.join(f"{x['row']} {x['job']} {x['age_min']}m" for x in _stale_claimed)
        (snap.get('workers') or {})['stale_claimed_count'] = len(_stale_claimed)
        # v166: ghost count == ghost_detail list (fresh claims in the jobstats
        # union are not ghosts; B009 claimed 18:36 read ghost 5 beside detail 4)
        _detail_jobs=sorted({x['job'] for x in _gd if x.get('job')})
        _all_ghost=sorted(set(_detail_jobs+[x['job'] for x in _stale_claimed if x.get('job')]))
        _dropped_ghost=sorted(set(_jb.get('ghost_jobs') or [])-set(_all_ghost))
        _jb['ghost_jobs']=_all_ghost; _jb['ghost_running']=len(_all_ghost)
        _jb['ghost_dropped_fresh']=_dropped_ghost
        if _dropped_ghost: _jb['ghost_note']=(_jb.get('ghost_note') or '')+f" dropped fresh/non-ghost from union: {', '.join(_dropped_ghost)} (v166 count==detail)"
        _wk3=snap.get('workers') or {}
        _ge,_go=_ghost_split(_jb.get('ghost_jobs')); _jb['ghost_esc_count']=_ge; _jb['ghost_other_count']=_go
        _jb['ghost_split_note']=f"ghost {_jb.get('ghost_running')} = {_ge} ESC-ALARM ack rows (claimed by addressee, no live agent) + {_go} other claimed rows; ESC-ack ghosts are ack debt, not dead film workers"
        _wk3['face_label']=_workers_face(_wk3.get('running'),_wk3.get('slots'),_jb.get('ghost_running') or 0,_wk3.get('status_mismatch'),_wk3.get('status_busy'),_wk3.get('cron_busy'),_ge)  # v168 ghost split on face
    except Exception as e:
        errors.append(f'v145 labels: {type(e).__name__}: {e}')
    out = OUTDIR + '/snapshot.json'
    json.dump(snap, open(out + '.tmp', 'w'), indent=1); os.replace(out + '.tmp', out)
    with open(OUTDIR + '/collector_runs.log', 'a') as f:
        f.write(f"{snap['generated_at']} ok={not errors} errors={errors} runtime_s={snap['runtime_s']}\n")
    print(json.dumps({'ok': not errors, 'errors': errors, 'bytes': os.path.getsize(out)}))

if __name__ == '__main__':
    # L-200: --help must not run the collector (writes snapshot, burns GH calls)
    if any(a in ('-h', '--help') for a in sys.argv[1:]):
        print(__doc__); raise SystemExit(0)
    # v64 single-run lock (12:50, Hadi 12:25 "stop waiting"): at 12:42-12:52 three to
    # eight collect.py ran at once (refresh + hourly + fix agents), load 13-25, every run
    # 260-301 s and the 150 s refresh timeout killed them all. One collector at a time:
    # a second caller waits for the running one (up to 280 s) and reuses its snapshot.
    import fcntl as _f
    _lk = open(os.path.join(OUTDIR, '.collect.lock'), 'w')
    try:
        _f.flock(_lk, _f.LOCK_EX | _f.LOCK_NB)
    except OSError:
        # v66: refresh caller timeout is 150 s; waiting 280 s guaranteed its
        # kill (13:00 lock wait, snapshot gen 13:00 landed by the other run).
        # Reuse a <15 min snapshot at once instead of waiting; else wait <=120 s.
        if _time.time() - os.path.getmtime(os.path.join(OUTDIR, 'snapshot.json')) < 900:
            try:
                _s = json.load(open(os.path.join(OUTDIR, 'snapshot.json')))
                print(json.dumps({'ok': not _s.get('errors'), 'errors': _s.get('errors', []), 'reused': _s.get('generated_at'), 'reused_reason': 'another collect.py running'})); raise SystemExit(0)
            except (ValueError, OSError): pass
        _t0 = _time.time()
        while _time.time() - _t0 < 120:
            try:
                _f.flock(_lk, _f.LOCK_EX | _f.LOCK_NB); break
            except OSError: _time.sleep(2)
        else:
            print(json.dumps({'ok': False, 'errors': ['another collect.py still running after 120 s wait; snapshot left as is']})); raise SystemExit(0)
        if _time.time() - os.path.getmtime(os.path.join(OUTDIR, 'snapshot.json')) < 300:
            try:
                _s = json.load(open(os.path.join(OUTDIR, 'snapshot.json')))
                print(json.dumps({'ok': not _s.get('errors'), 'errors': _s.get('errors', []), 'reused': _s.get('generated_at')})); raise SystemExit(0)
            except (ValueError, OSError): pass
    main()
    sys.stdout.flush(); os._exit(0)  # v110: atexit cache flush + still-running deadline daemon threads held exit 55s past ok print (06:29)
