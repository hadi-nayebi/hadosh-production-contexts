# Space page versions (section-zero-dashboard)
Page source is managed by the artifact builder, so its history lives here: one line per version, newest first.
Ask: artifact_status slug section-zero-dashboard lists the full request text per version.
- page edit 2026-12-13 16:24 (collector v130 snapshot555) — VISUAL UNITS 2/14 + audio 14/14 live sub, FILM chain frags read 14/19 · not a funnel, staged<live amber, QUALITY/BEATS/WORKERS sublines one line, history tap-deep. Builder probe 390px overflow0, audit pass.

- v17 (2026-12-11 21:57) — activity dashes for unknown median/wasted, hq-silent amber + quiet grey, Noema 6 of 74 reviewed (8%), TX normal swarm row + sum/delta footnote deep, Live tile edge from staging freshness (green 4m) not live push age. Top 9 tiles unchanged. Builder probe 390px, 0 overflow; quiet state in code, not in live data to screenshot.
- v16 (2026-12-11 ~20:49) — Waiting/Deferred states, staging sz-next row, swarm waiting counts, owners. Builder verified 390px. (Backfilled 21:44 from git 17d162c — line was never written.)
- v15 (2026-12-11 ~19:51) — Pipeline stale pill + Last-hour from origins, Noema per-branch error. Builder verified 390px, 0 overflow. (Backfilled 21:44 from git 8883a21.)
- v13 (2026-12-11 evening) — nine tiles + live staleness + real Ravi counters + 22 ARC steps, no Groups; inspection verified on deployed page. (Backfilled 21:44 from git 48cfe8e.)
- v14 (2026-12-11 ~18:36) — shipped with collector v22/v22.1 (git ac13d6b); detail in that hour's LOG. (Backfilled 21:44.)
- v12 (2026-12-11 ~17:21) — ARC decision bars + growth (git 1994901). (Backfilled 21:44.)
- v11 (2026-12-11 ~17:02) — Video tree = 17 ARC steps (Hadi 17:02). (Backfilled 21:44 from git a4b8cf6.)
- v10 (2026-12-11 16:47) — Versus fix: Noema's two "no data" cells (jobs done/running, null joblist_rows by design) removed; Noema now shows only noema.stats (16 rows / 7 reviewed / 4 effective / 9 pending-review) + commits/reports; tile headline Noema number reads stats.rows so it can no longer show "no data". Ravi side unchanged (125 done / 3 running / 77 reviewed / 59 effective). Top level untouched. Builder audit passed (screenshot read, no console errors, no mobile overflow). Caveat: sandbox probe width, no true 412×915 capture yet.
- v9 (2026-12-11 16:22) — Hourly-inspection fixes: Duplicate is a sixth hatched amber-grey Jobs state (tile, bar, by-pass, detail; tiles sum to total); Noema pending-review (9) in Ravi·Noema + Quality; Jobs footnote compares job files vs view (lag 6 at 16:20, was 31 at probe); by-pass names + header no longer wrap; scorer rule under the tree score. Probe at 390 px (412×915 preset unavailable): 0 px overflow, no clipping. Top level unchanged.
- v8 (2026-12-11 16:07) — Video tree on the one strict scorer: tile 10% (was 32%), top level = 6 groups 10/20/47/4/0/0, n/a rows grey, synced 34/124, plan-ready 0/124. Builder audit passed (groups visible in landscape, two per row). Lesson: group boundary rule (beat-number vs time range) still open — asked Context.
- v7 (2026-12-11 16:00) — Video tree tile (units > collections > beats, 11 chips, context-file links, sync ticks) + landscape reflow (4 tiles/row rotated phone, 6 wide). Built on the old loose scorer (32%); superseded within minutes by the strict one-scorer data (10%) — v8 correction building. Lesson: agree the scorer with Context BEFORE showing a number.
- v6 (2026-12-11 15:49) — branch links, top screen untouched (Hadi 15:47): Live film tile → Watch live + Video branch (muse/section-zero-polish); Jobs tile → Job branch (muse/sz-jobs); small History link under tiles → muse/sz-dashboard.
- v5 (2026-12-11 15:40) — PROGRESSIVE DISCLOSURE + VARIED TYPE rebuild (Hadi 15:34: dashboard got LESS dyslexic-friendly). Top = 11 big tiles on one phone screen (one number + name, red/amber edge); tap tile → rows; tap row → detail (sentences, source, read time only there); one tile open at a time, open state remembered. Type: Baloo 2 numbers, Oswald section names, Work Sans labels, Atkinson Hyperlegible detail. Open: fonts not seen in audit captures (CDN blocked there) — confirm on Hadi's phone; 11 tiles may still be too many.
- v4 (2026-12-11 15:17) — hourly fixes: dormant swarms fold into "N waiting" strip; header shows collector version + age; ghost jobs dashed grey "no agent"; amber "numbers disagree" on mismatch rows; amber unlabelled targets. Lesson: added strips/labels → Hadi judged it LESS readable.
- v3 (2026-12-11 12:50) — ORIGINS section (main/context/learning/reviews/Noema) + Noema mirror block.
- v2 (2026-12-11 12:42) — SKIPPED state shown (J 0/124 ⏭ 124, fifth job tile), lane age labels clamped, FLOW reflow < 480 px.
- v1 (2026-12-11 12:34) — create: FLOW, SWARMS, LANES, film, jobs, quality, agents, stretch board, beat grid, Ravi vs Noema; push_snapshot/get_latest actions.
- **v11** (2026-12-11 17:12 EST) — Video tree first level = 17 ARC steps from tree.arc (collector v14+): number, short name, bar %, beats; shared ranges (1/2, 5/6, 8/9, 10–13) dashed amber + bracket 'split not decided'; 6 groups behind Groups toggle; tap step → Hadi sentence/camera/hint → collections → beats (chips, link, sync); deepest 'Open questions': status, tagged/firm, gaps, rule, ARC link. Landscape two columns. Builder probe phone width, no clipping. Not checked on Hadi's phone.

## v15 — 2026-12-11 20:04 EST (hourly improve, collector v24 + page v15)
- Pipeline tile carries the amber "stale HH:MM" pill from activity.stale/stale_since (v14 pill style); hidden on the live snapshot (activity fresh — learning loop wrote TIMINGS.md 19:50), positive case verified in a sandbox-only stale copy ("Pipeline stale 18:55", pill on Pipeline only).
- Pipeline detail "Last hour" row reads origins context last_hour_jobs (115), labelled "context jobs finished last hour" — never activity.h3.jobs (3 vs 253 agents finished in 3h; logs miss dispatcher jobs).
- Pipeline detail shows one amber line "logs miss dispatcher jobs — see agents panel" when activity.h3 is under a fifth of agents 3h finished.
- Swarm speeds render real (REVIEW ~61/h, AUD 13/h, CPT 12/h); lanes bars render (27); Noema ctx branch shows its own compare-404 error in amber, other branches 1 ahead today, panel fresh.
- Video tree renders all 22 ARC steps; tree.groups no longer read anywhere (snapshot no longer carries it). Top level still 9 tiles. Builder probe 390 px + three audits, 0 px overflow, no clipping. Caveat: final audit's content review skipped (critique budget exhausted); two earlier audits confirmed the items.
- Lesson: Hadi 19:58 — stop calling context work "garbage". TLDRs report context progress toward building; only real faults get named.

## v14 — 2026-12-11 18:55 EST (hourly improve, collector v22.1 + page v14)
- Top level still 9 tiles. "RAVI · NOEMA" fits on one line at 390 px (nowrap + width-scaled tile-name font).
- Video tree step names break only between words — step 21 "BIRTH OF TRANSFORMERS" stays whole.
- Quality minutes chart: alternate value/beat labels staggered onto a second row, shortened beat labels, reserved label height — no overlap, no clipping, source row fully visible.
- Amber "stale HH:MM" pill under the tile name on Live film, Ravi·Noema and Video tree whenever their panel is stale (live/tree stale:true, Noema github_stale). Verified in builder probe with a sandbox-only stale snapshot (all three pills render); the live snapshot id 99 is fresh, so the pills hide until the next GitHub block. Builder audit passed, no mobile overflow. Lesson: a block that outlives the quota recovery keeps good data looking stale — v22.1 clears the block on the first successful GitHub call.

## v13 — 2026-12-11 18:03 EST (hourly improve, collector v20 + page v13)
- Top level 12 → 9 tiles: Flow/Swarms/Last hour/Agents grouped under one Pipeline tile (tap to see the four rows); "Last 60 min" renamed "Last hour".
- Live film tile shows time-since-push on the closed tile ("7h 2m since push", amber edge when >60 min).
- Versus Ravi column reads real collector counters (done 162, pending review 0, branch commits 33, reports 62); no "—" anywhere; null rows omitted.
- Video tree renders all steps from the snapshot (22 after ARC v2), Groups toggle and all G1–G6 views removed; step names wrap, SHARED chips unclipped.
- Jobs/Quality details show the view-vs-files drift with amber flags ("view 36 rows behind files · 18 done behind · view 33m old").
- Independent inspection 98b41aee verified all of the above on the deployed page (9 tiles, 0 px overflow). Remaining: "Ravi · Noema" wraps to two lines at 390 px instead of fitting one line; step 21 breaks mid-word ("BIRTH OF TRANSFORM/ERS"); Quality chart labels crowded — carried to next run. Lesson: the builder's probe and an independent inspection can disagree on "fixed" (wrap vs one line) — verify the exact defect, not the category.

## v12 — 2026-12-11 17:36 EST (Hadi 17:29 "adopt the expanded map")
- Video tree first level = 17 firm ARC steps only; Groups toggle and every G1–G6 view removed (Hadi 17:15 rule).
- Every step / collection / beat: two labelled bars, context % and decisions %; growth sparkline per step from stored snapshots (ARC-4 49%→56% over 12 snapshots).
- Beat detail: 11 context chips + 10 decision chips + ARC tag. Deepest level: "proposed split — not yet confirmed" + Hadi's 17:29 ending expansion.
- Builder probe at phone width + desktop, audit pass. Not yet checked on Hadi's phone.

## v16 — 2026-12-11 20:49 EST (hourly improve, collector v25 + page v16)
- Jobs detail: WAITING 374 + DEFERRED 1,132 states; states sum to 3,443 total; unknown future counts keys get their own tile.
- Live film detail: Staging row "sz-next · 20f0e19 · 1h 4m ago" (muse/sz-next, three-branch model); closed tile unchanged, top level still 9 tiles.
- Swarms: pending/waiting/deferred muted counts when >0 (LAYER-* "1 pending · 84 waiting", SKEL deferred chip); REVIEW-N separate 50/171; no "unlabelled" anywhere.
- Ravi·Noema detail: Job owners Ravi 1,619 · Noema 640 · Unassigned 1,201 (amber).
- Builder probe 390 px on pushed snapshot id 123: 0 px overflow, no clipping, no console errors. Not yet checked on Hadi's phone.
- Lesson: new job statuses/families land hourly — collector must carry unknown buckets through and label families generically, or the board silently drops hundreds of jobs.

## v18 — 2026-12-11 22:45 EST (hourly improve, collector v30)
- Jobs detail: JOB OWNERS ✓ 1,828/702/1,201 (tap: sum = 3,731 = total, owners reconcile exactly); ▶ 8 AGENTS RUNNING · 2 files claimed.
- Pipeline: no stale pill on fresh spawns.json headline; "log windows stale since 21:41 EST" deepest Activity level only.
- Swarms: Δ footnote hidden at delta 0; "CTX ×2 view-only, not counted" deepest; ALT/SETUP/SKEL-FIX/VERIFY-SKEL normal labelled rows.
- Ravi reviewed 314 / effective 233 (job files); Origins Context ⚡123/h = swarm sum. Top level still 9 tiles.
- Builder probe 390px (narrower than 412×915 requested): 0 overflow, no clipping/console errors, EST times. Not yet checked on Hadi's phone.
- Lesson: headline counts and owners must come from ONE scan — a cached headline beside live owners contradicts itself within one snapshot.

## v19 — 2026-12-11 23:53 EST (hourly improve, collector v32)
- Top level still 9 tiles, unchanged. Quality deep: reviewed 422, effective 319/422, ⏳ 218 pending review (job files; STATS view deepest only).
- Video tree plan-ready 13 (was stale 5), root-cached line deepest, no stale pill. Live film deep: amber staging mismatch (stage batch not on GitHub head b84ecff).
- Origins Main: QUEUE.md stale 12:46 amber + HQ open/lessons split. Noema branch unavailable "—", never 0/error_raw.
- Jobs deep: 🎓 Lessons count + dashboard applied; OTHER breakdown waiting-hadi/done-skip.
- Builder probe 390px snapshot id 164: 0 overflow, no console errors, EST. Lesson: unavailable ≠ zero; cross-check heads (L-026).

## v20 — 2026-12-12 00:53 EST (hourly improve, collector v33)
- Top level still 9 tiles, unchanged. Jobs deep: 🎓 Lessons 29/40 + owed L-030…L-040 ids (rows filled same run, next snapshot 40/41).
- Ravi·Noema deep: sz-jobs today Ravi 8 · Noema 7 (was capped 748/252), ≥+note only if truncated. Quality deep: dead STATS_LATEST headline hidden, "dead 545m" deepest.
- Live deep: staging mismatch "(rechecked 00:43)" amber — real lag, proposed to HQ. Ghost-cleaned line deepest when present.
- Builder probe 390px snapshot id 177: 0 overflow, no console errors, EST. Lesson L-041: a cache key dropping since= serves the wrong window.

## v21 — 2026-12-12 01:48 EST (hourly improve, collector v38 1157584)
- FLAGS tile top screen (open count, red edge while escalate_due>0, amber unacked); rows owner/age/ack/delivered/escalate, closed folded.
- WORKERS tile 8/8 green (dispatcher LOG/SLOTS, CORE R10); deep log time + all-agents-incl-side-chats.
- Origins age_min beside status (amber ≥30m cadence lanes, Noema ineffective red); Live tile "stale Xm" beside recomputed staging age.
- Builder probe 390px: FLAGS 5 red "4 escalate", WORKERS 8/8, LIVE 57m staging stale 5m, 0 overflow, EST. Lesson: stale last-good must recompute ages on serve, never freeze them.

## v23 — 2026-12-12 03:50 EST (hourly improve, collector v42 a801e77)
- Flow VERIFY/CONDENSE amber "dead 20h/19h" from source_age_h/source_stale (was n=0 reading as no work); tap detail explains.
- Workers delta_reliable=false: amber 6/8, sub "log 54m old", no Δ as idle capacity. Versus owner_note deepest only; Ravi 1368/697/149 owner-scoped.
- UNIT/VISION normal labelled swarm rows. Builder probe 390px snapshot 232, 0 overflow, EST. Lesson L-139: versus columns owner-scoped.

## v22 — 2026-12-12 02:56 EST (hourly improve, collector v39 c18663e)
- FLAGS tile amber while open>0 (red escalate-due/unacked, green only 0) + "N escalated" sub; was green with 4 escalated.
- Origins '⚠ unverified' chip (Noema stale-local, L-112); Ravi·Noema amber "⚠ Noema unverified · N/10 local", red stop only branch-truth effective=false, verdict one tap deep.
- Jobs deep: ghost ids + view lag rows; Quality pending-review row; Lessons duplicate_ids row.
- Builder probe ~398px (no 412x915 preset; audit 390px overflow 0): Flags 4 amber "4 escalated", Origins 5/6 amber, Noema unverified chip, ghost 5 ids named, pending 223 matched. Advisory: small-widget caption truncates ~7px.

## v24 — 2026-12-12 04:54 EST (hourly improve, collector v47 d6841d1+0726f23)
- Done-unreviewed reads "◐ TO REVIEW" (Jobs/by-pass/swarm rows, deep "done-unreviewed"); partial only when >0. Swarm waiting_hadi/other deepest only.
- Flow VERIFY "job reviews last hour" + CONDENSE "HQ reports today", no dead-source amber; retired docs/source deepest.
- Origins 6/7 with Dashboard row (HQ msgs/h); running chips job·swarm·since EST·ghost from job files; lessons owed/dup behind tap.
- Builder probe 390x844 (412x915 preset unavailable) snapshot 04:46 v47: 11 tiles, 0 overflow, no label-owed, no partial=193. Lesson L-158: list beside count derives from same scan.
- v25 2026-12-12 08:57 EST collector v55 snapshot 290: plan-ready scorer vs credited labelled (tile headline = scorer, grid tally separate), Noema job-file numbers with sampled STATS-NOEMA stale-labelled, lessons duplicate_count, Origins queue age; mobile probe Beats 40/124 scorer ≤28 credited, 0 overflow. Lesson: tile headline must read the field its label names (44 grid labelled scorer vs 47 scorer).
- v26 2026-12-12 09:52 EST collector v56 snapshot 294+: workers 6/6 amber future +Nm chip (was stale1432/null), Flags red 4 overdue + check-by deep, Lessons owed chip, Jobs running_latest everywhere + ghost ids deep, Quality minutes — with note. Builder probe 390x844 0 overflow, no null/blank/? top. Lesson L-226 future-stamp wrap.
- v27 2026-12-12 10:52 EST collector v57 snapshot 300: Flags 5 escalated · next 11:00 (no false overdue), Origins Dashboard 7 HQ/h, Beats reviewed-or-ready 124/124 deep, Quality verified_note deep, Versus joblist view labelled deep; probe 390x844 0 overflow, 11 tiles one screen. Lesson L-236 latest-marker-wins for deadlines.
- v28 2026-12-12 11:46 EST collector v60 snapshot 307: live age 1477m+pushes_note deep, Origins HQ 9 work/86 lessons/51 acks apart, Lessons 43 unique/46 headings, tree units_note 10 root (U09/U10 empty) vs 21 beat units; probe 390px 0 overflow, 11 tiles one screen, no null top. Lesson L-246 open-count by kind.
- 2026-12-12 13:03 EST page edit (after v28) collector v63-v66 snapshot 314: owner-lane-only flag acks (dashboard follow-ups grey status-only, never green), next check reads next_check_by/overdue, flag rows wrong Xm + must-act + STUCK chip, minutes-per-job 16 real bars unique ordered labels + 5-min cap, PLAN-READY no mid-word wrap, Beats 41 credited from snapshot, NOT EFFECTIVE 166/1062 same universe as reviewed (claims deepest), JSON WRITES blue. Builder probe 390x844 0 overflow; collect warm 462s->10.5s via per-file mtime cache (panelcache.py). Hadi screenshots 12:16/12:25.
- 2026-12-12 14:50 EST page edit build c76b41d8 (DASH-FILMPIPE-1410, Hadi 14:03): FILM PIPELINE first tile — live_len 4:38 red edge, subline 'staged 13:17 · Nh Nm ahead'; tap: PLAN-READY 73/124 → BUILD DONE 72/73 → ON STAGING 112/124 → LIVE no data (4/8 fragments), RUNTIME bars 278.9 vs 797.3 s + red_why; deepest '⋯ source'. Verified by builder audit on v70 at mobile width (390 px, not 412) and by inspection on snapshot 330/v71 (closed tile, desktop + page text); 390 px capture of v71 did not settle; source row never opened in a capture.
- 2026-12-12 16:01 EST page edit build b92624f5 (collector v75/v76 snapshot 340/342): FILM chain sub-line 88->114->108->20 live-known + staged 13:17 red 16h43 ahead, LIVE staging age from staging_ahead_min agreeing red, LESSONS tile (owed/dup), FLAGS 4 open/1 parked wrong-for+must-act, Video tree 21 context units U1..U21 one tap deep; builder audit 390x844 all 13 tiles one screen 0 overflow (412x915 preset unavailable), drill-downs probed.
- 2026-12-12 16:28 EST page edit build c6477d8e (collector v77 snapshot 344, Hadi 16:00/16:03 trajectory layer): TRENDS 24H tile (2nd of 14) sparkline finished/h 43 ▲15; tap = 4 stacked line charts on one America/New_York axis — (1) Ravi workers/reviewers/SLOTS dashed/Noema planned faint labelled, (2) pending+review left, held own right axis, merged batch markers, no-transition-log span shaded, (3) finished + reviews per hour, effective dashed, (4) plan-ready + completeness % right; ▲/▼ chips from trajectories.dir; gaps break lines; source deepest. Series = trend_dash.py export_series() (same as TLDR chart), last points equal. R20 at 390x844 (412x915 unavailable): batch labels merged/unclipped, subagents line removed, axis tops 1.6k/16, 14 tiles fit one screen. CHART_LOG 16:24 Space.
- 2026-12-12 16:55 EST page edit build 6f3dd45a (collector v78 snapshot 347/349): WORKERS amber "log fresh, format drifted" + parser_note deep, TRENDS rows_defs deepest + panel 3 axis capped 180/h with 433/h clipped marker, FILM ids notes (60 shown of 97) + staging_ahead_note, FLAGS due_note; builder probe 390x844 (412x915 unavailable) 14 tiles one screen, 0 overflow. Lesson L-313 definition-beside-number.
- 2026-12-12 18:00 EST page edit build 60d9045f (collector v79 snapshot 354/356): FLAGS open_total headline + unacked reason, WORKERS slots_note + unified unknown wording, FILM labelled chain plan→built→staged→live-known + staging waiting once + build gap B097a, LESSONS owed-only + overdue, TRENDS stale amber chips with age, JOBS done/of-total + QUALITY effective/reviewed labels; builder audit 390x844 14 tiles 0 overflow (412x915 unavailable).
- 2026-12-12 19:12 EST page edit build 7672fd68 (collector v80 snapshot 361/363): TRENDS "worker trend stale Nm" own line + "N finished/h", WORKERS "slots · log Nm ago", FLAGS headline open only (parked sub-line), FILM staged→live pair + dot beats chain + red_why B097a, LESSONS "N owed", thousands separators, Noema failing criterion named; deep: agents Δ/note, drift_note, dir_now, lessons stamp. Audit 390x844 14 tiles 0 overflow (412x915 unavailable).
- 2026-12-12 19:55 EST page edit build d6ae4565 (collector v83 snapshot 367/369): FILM chain /124 balanced wrap + red_why wait-vs-gap, PIPELINE labelled job rows, WORKERS newest cycle/STATUS, FLAGS open+parked arithmetic + due_ids deep, RAVI·NOEMA verdict headline 7/9 eff, LESSONS dashboard-only, QUALITY %, BEATS credited=reviewed, STRETCHES amber threshold reason; audit 390x844 14 tiles 0 overflow (412x915 unavailable).
- 2026-12-12 21:06 EST page edit build 0c84c376 (collector v85 snapshot 374-378): WORKERS ?/slots + writer-stalled/corroborated, FLAGS open-only + parked grey + overdue aged, TRENDS finished/h now + stale-since, % definitions (tree context complete, quality coverage, jobs %, beats credited), FILM gap 8:39 non-funnel, LESSONS red only >1h overdue, Noema sample + never green takeover-on. Builder audit 390px 0 overflow (412 critique checked), deep views probed, sandbox null/stale variants verified.
- 2026-12-12 22:12 EST page edit build ada30b6e (collector v87 snapshot 383-386): FILM 'beats of 124', FLAGS amber when parked + dropped_rows deep red, Noema last-60m scope visible, QUALITY denominator/threshold, BEATS scorer/credited order, TRENDS -24h/now axis + plan-ready lag deep, STRETCHES live_known amber, LIVE fragments_note + ACTIVITY durations_scope deep. Builder audit 390px 0 overflow, 14 tiles, deep probes ok (412x915 unavailable). Lesson L-382 dropped-rows diagnostic.
- 2026-12-12 23:00 EST page edit build 227dfd01 (collector v89 snapshot 392/394): FILM exact 8:38 + staged green, ORIGINS not-active sub, PIPELINE vs workers Δ, QUALITY pct 1dp, BEATS amber credited gap, wrap orphans shortened; audit 390px 0 overflow (412x915 unavailable). Lesson L-400 sign-aware delta notes.
- 2026-12-12 23:46 EST page edit build b59e991e (collector v91/v92 snapshot 399/401): BEATS amber credited_gap!=0 + headline_note deep, QUALITY separators/pending/plain red reason, FILM staged-stale chip, Noema no-rows-60m wording, VIDEO TREE 17 context units, WORKERS agents_note deep; audit 390px 0 overflow (412 unavailable). Lesson L-408 cache-key/tombstones.
- 2026-12-13 01:12 EST page edit build 00cc7dfa (collector v96 snapshot 408): TRENDS pill wraps inside tile plain words, BEATS credited line always shown ('credited not in snapshot' when absent), PIPELINE/WORKERS/STRETCHES plain words, loading label with wait seconds + cached snapshot age, get_latest no longer revalidates 50 payloads; builder probe 390px tiles render pill inside, overflow 0; attested finding: one capture still loading at 8s — verify next run.
- v47 · 2026-12-13 02:40 EST · BEATS grouped by unit (state chips, point ids, locked order, Unit 7 flipped), Stretches = units with Transcript/Seen/Live/Verify/Hadi stages, denominator-change labels, faster first paint (get_latest snapshot-only + separate get_growth) — Hadi 01:40 staleness screenshot. Builder probe pass at phone width, 0 overflow; open: cold paint >8 s under load not proven.
- v48 · 2026-12-13 03:55 EST · held chip red style (Unit 11 HELD), BEATS Unit10 v6/Unit11 held/Unit5 91.9 chips snapshot425; builder probe 390px 0 overflow, expanded BEATS verified. Lesson: new unit state needs chip colour same run.
- v49 · 2026-12-13 10:54 EST · FILM held IDs deep + funnel cue + exact gap, FLAGS headline total 3, TRENDS amber stale edge + sparkline min/max, UNIT PIPELINE part-ok U6 8/10, BEATS scorer source; builder probe 390px overflow0, expanded FILM IDs verified. Lesson L-557.

## v50 — 2026-12-13 12:13 EST (hourly improve, collector v123 snapshot502)
- UPDF cells show PDF version+score from stage_label (v9 100%, v3 94.25, v4 92.75...), full label in detail; was generic pend/run/part.
- FILM closed foot = chain line only; counts-overlap/held/red_why deep. STRETCHES renamed UNITS LIVE.
- WORKERS 2/4 + amber STATUS busy=4 ≠ cron busy 2; FLAGS promo-stale sub (candidate refreshed 73b32e0 14:24).
- Builder probe 390px overflow 0, expanded UNIT PIPELINE/FILM/FLAGS verified. Lesson L-568.
- v131 2026-12-13 17:16 EST page edit (collector v132 snapshot568): FILM gates line (JSON-COMPARTMENTS parked368, AUDIO-BASE-100 11, LAYER-B076 no-gate-row red) + changed 12-13 16:34 marker + trimmed chain, UNIT chips U02 v4 85/U03 v5 80/U04 v6 face + REF stale Nm deep, FLAGS zero dedupe, LIVE FILM head/pushes not duplicate runtime. Builder audit mobile overflow0; FLAGS zero-state source-confirmed not rendered (live flags=3).
- v132 2026-12-13 20:00 EST page edit (snapshot605 inspect): FILM done-gate '385 to retarget' amber apart from blocking, chain of195/not-a-funnel/staged age, workers live spawns, flags as-of overdue pill, PDF scores normalised; builder audit 390px overflow0.
- v133 2026-12-13 21:51 EST page edit: FOCUS tile (F1-F5+last_set, tap areas+shared_pack), FILM staged-not-live 0 universe-only tokens deep, waiting-review delta+universe apart; builder probe390 overflow0. Collector v139 chip_stale guard.
- v134 2026-12-13 22:55 EST page edit: FOCUS face requests-open count (6 open amber, ids deep); rejected red + UNIT PIPELINE approved/rejected + staged amber re-verified (U05 v6b no longer rejected); F0 not emitted — FOCUS.md is exactly F1-F5, face derives range. Probe390 overflow0. Collector v141.
- v135 2026-12-13 23:56 EST page edit (collector v142 snapshot659/660): TRENDS SURGE strategy band (backlog101 finished112 vs reviewed89 slope-38.9), FILM red_why gate reason face + deduped gates, ORIGINS learning9/context19 lane counts wrap, UNIT PIPELINE U01 100% approved + U05 88.55% + U07 no score, FLAGS routed-register qualifier, QUALITY subset label. Builder probe390 overflow0; 412 not captured.
- v136 2026-12-14 00:54 EST page edit (collector v145 snapshot673): TRENDS amber strategy face_label stale101->pending44, FILM blocking21 face + intentional96 deep, UPDF score bars U4 85/U5 ≤79/U12 66 U7/U9/U10 no-score dashed, ghost deep 18859/21888. Builder probe ~412px overflow0, BEATS units1-14 approved3/locked11 point ids visible.
- v137 2026-12-14 01:56 EST collector v146 snapshot686: FILM red edge + red_why face (AUDIO-BASE-100 28), TRENDS sparkline min/max separator, JOBS all-rows / QUALITY review-eligible scope labels, REF stale cells no bar/%/?; builder probe 390px overflow0, U04 99% chip verified.
- v138 2026-12-14 03:46 EST page: FILM blocking held split (45 held 28 parked+17 pending), U05 face chip, BEATS 3 approved+11 locked units — builder audit pass 0px overflow 390px snapshot711
- v139 2026-12-14 07:16 EST page edit (collector v152 snapshot754): face_labels rendered — TRENDS ESC7 red + plan-ready history119 amber expanded, FOCUS shared pack 5/5, VIDEO TREE film15/context14, EST labels, BEATS locked-not-approved wording; builder audit 390px overflow0, 412 not directly checkable.
- v140 2026-12-14 09:49 EST page edit (collector v155 snapshot787): TRENDS ELEVATED prominent, SURGE stale-label pill, face/operating/projected/oldest/ESC labels EST; JOBS duplicate-fm 16 dangerous rows one tap deep; builder audit 390px overflow0, BEATS 195/14 approved5 locked9 point ids; 412 by construction (fluid, narrower 390 clean).
- v141 2026-12-14 10:50 EST: U07 desc-v5 face chip slot, plan-ready scorer/credited-no-data, Trends window labels + backlog age, ESC expansion unbroken ids, Quality red reason — inspect 390px overflow0, builder probe mobile verified all 14 chips one tap deep (snapshot799 v156)
- v142 2026-12-14 11:48 EST page edit (collector v157 snapshot814): JOBS drift face_label amber, ORIGINS Noema HQ-msg note, UNIT PIPELINE REF stage_label, EST on dl/read times; builder audit mobile390 overflow0, U07 PDF v4 · no score · desc v6 in progress verified; 412 by wider wrapping, expanded TRENDS/BEATS not captured

- v143 2026-12-14 12:50 EST ESC line wrap + operating NORMAL (adopted) label; mobile clipped=[] overflow0 (390px probe)
- v144 2026-12-14 18:53 EST page: Workers face ghost segment amber (ghost4, full face_label one tap deep, ghost>0 blocks green) + ESC line wraps; builder probe 390px overflow0 clipped[] BEATS 195/14 point ids, 412 not directly probed (390 narrower clean)
- v145 2026-12-15 00:01 EST page edit (collector v171 snapshot971): FILM/TRENDS closed faces trimmed to headline+one line (red_why/ESC ids one tap deep), FOCUS names F0 MULTI-DAY PLAN FIRST first, WORKERS 0/slots plan-first pause annotation, BEATS '195 beats · 14 units'; builder audit mobile390 overflow0, FILM/FOCUS/TRENDS/FLAGS/WORKERS/BEATS headlines first screen
