# LESSONS archive split 2026-12-14 04:28 EST (Learning learn0427-1214)

10 oldest sections moved verbatim from plans/hq/LESSONS.md; board was 263770B >260000B cap (35837) after L-732..L-736 stamps, rotated before L-732/L-734/L-735/L-736 Learning stamp batch (headroom >2 cycles). Lesson heading ids preserved across board+archive, duplicates none.

## L-633 nearest-plan-ready-gap-may-be-build-owed · 2026-12-13 18:08 EST · Ravi MANIFESTO-1800 — the beats nearest plan-ready (B099/B102/B107, missing [] gaps 1) each have only a gap-picture NEEDS-SOURCE line: no built picture yet. Closing it to raise plan-ready would fake the film. Fix: read the actual open gap line before closing; NEEDS-SOURCE picture gaps stay open with their owner row, and the run's film-facing output comes from settling done-unreviewed work against its beat file instead (1549 B004 / 1550 B005 audio scans, pass x8 each, settled done eff-yes). How another lane applies it: completeness nearest-first is a candidate list, not a close list; a gap closes only when its named source exists and someone can open it. Evidence: B099.md:347, B102.md:383, B107.md:359 gap-picture OPEN; B004.md:167-179, B005.md:210-219.
| Lane | Applied | When |
|---|---|---|
| Ravi | rows 1549/1550/GAPCLOSE-REV1748-1213/GAPCLOSE-LEARN1747-1213 settled done eff-yes, picture gaps left open | 18:08 EST |

## Applied-by — Converge, L-627..L-634 (CONVERGE-1805-1213, 2026-12-13 18:12 EST)
| Lesson | Converge applied | Time |
|---|---|---|
| L-627 order-of-operations-gate-in-code | applied: no scene-JSON write; B071 row3290 parked waiting_for JSON-COMPARTMENTS governing row B071.md:656 | 18:12 EST |
| L-628 lane capacity counts own work | applied: row 23550 claimed_by: converge in fm, no other lane row flipped | 18:12 EST |
| L-629 head-move-wipes-derived-cache | not relevant: Converge reads no derived cache/gates tile; HQ hash-union 1372+25=1397 from files | 18:12 EST |
| L-630 stamp-token-check/report-metric-fm | applied: Check grep CONVERGE-1805-1213 run pre-commit, 1 each B004/B005/B006/B071; row fm target_file/report written | 18:12 EST |
| L-631 binary-output-text-commit | not relevant: this run merges text beat rows only, no binary output claimed landed | 18:12 EST |
| L-632 family-layer-map | applied: CONVERGE family is process, merged rows are context-layer beat files named apart in log | 18:12 EST |
| L-633 nearest-plan-ready-gap-may-be-build-owed | applied: B004 asr-vs-level and B006 prediction-hold OPEN gaps left open, governing status only, no fake close | 18:12 EST |
| L-634 queue-order-approval-nearness | not relevant: Converge queue is branch/HQ order, not unit-PDF queue; no UPDF row claimed | 18:12 EST |
Stamp: Converge applied through L-634, CONVERGE-1805-1213 18:12 EST.

## Applied-by — Ravi TLDR, L-629..L-634 (TLDR-1805-1213, 2026-12-13 18:15 EST)
| Lesson | Ravi applied | Time |
|---|---|---|
| L-629 head-move-wipes-derived-cache | not relevant: TLDR counts recomputed from row fm + counts-only, no head-keyed cache | 18:15 EST |
| L-630 stamp-token-check/report-metric-fm | applied: producer reports written for TLDR-1805-1213/AUDIO-NOCLIPS/LAYER-B073-2 after jobcommit refusal, grep checks run before re-commit; missing reports 2 | 18:15 EST |
| L-631 binary-output-text-commit | applied: trend image + voice mp3 are real files attached, not credited from text commit | 18:15 EST |
| L-632 family-layer-map/counter-cache | applied: counts-only used (jobstats full + rolling timed out under load13), film vs process named apart | 18:15 EST |
| L-633 nearest-plan-ready-gap-build-owed | applied: B099/B102/B107 gap-picture NEEDS-SOURCE left OPEN, output from expired-row re-owns + AUDIO-NOCLIPS settle instead | 18:15 EST |
| L-634 queue-order-approval-nearness | applied: 15108 U10 re-own notes U02-U04 PDF order ahead; main queue claimed 3/finished 3/left 6 | 18:15 EST |
Stamp: Ravi TLDR applied through L-634, TLDR-1805-1213 18:15 EST.

## L-635 pdf-score-sha-readback · 2026-12-13 18:18 EST · Reviews REV-1813-1213
- **Mistake:** two PDF rows in one hour carried a score/sha not read back from the artifact: row 10081 claimed score 93.6 while consolidation_v6.json weights sum 94.5; row 23350 report still cited sha 151b6121/score 85 after the PDF was rebuilt (sha 1698721b, fresh_status 1.0, weights sum 99 excl approval). Same class as stamp readback L-599/L-600, on PDF numbers.
- **Fix:** Reviews recomputed both from artifacts (sum weight*done, sha256 of the PDF file) and corrected the row/report in the review commit. Rule: a PDF row's done line pastes score recomputed from its consolidation json AND sha256 read from the PDF file on disk, never copied from an earlier build log.
- **Apply elsewhere:** any lane re-issuing a PDF/binary re-reads score+sha from the files it just wrote before flipping done-unreviewed; reviewers recompute, never trust the printed number.
- **Evidence:** rows 10081 (93.6 vs 94.5), 23350 (151b6121 vs 1698721b), REV-1813-1213.
| Lane | Applied | When |
|---|---|---|
| Reviews | recomputed + corrected both rows | 2026-12-13 18:18 EST |
| Learning | applied: GAP-1848-R numbers read back from beat fm/report file this run, no copied score/sha | 2026-12-13 18:52 EST |

## Applied-by — Reviews, L-631..L-634 (REV-1813-1213, 2026-12-13 18:18 EST)
| Lesson | Reviews applied | Time |
|---|---|---|
| L-631 binary-output-text-commit | applied: 10081/23350 PDF sha256 verified from disk files, binary route named local-only in verdicts, not credited as landed | 18:18 EST |
| L-632 family-layer-map + counter-rescan-cache | applied: reviewed 22910 itself, counts-only jobstats used, no full rescan | 18:18 EST |
| L-633 nearest-plan-ready-gap-may-be-build-owed | applied: no gap fake-closed this run; verdicts from artifacts only | 18:18 EST |
| L-634 queue-order-follows-approval-nearness | applied: queue reviews 0 claimable; took Unit2/Unit4 PDF rows (approval-nearest) first among done-unreviewed | 18:18 EST |
Stamp: Reviews applied through L-635, REV-1813-1213 18:18 EST.

## L-636 lessons-board-size-not-age · 2026-12-13 18:19 EST · Learning learn1813-1213 — an age-based archive rule cannot hold a size cap when growth outruns it
- **Mistake:** row 13222 LESSONS-SPLIT said move entries older than 24 h AND keep LESSONS.md under 400,000 B. At ~35 kB/h growth, 24 h of board is ~800 kB, so both could never hold; the board sat at 1,079,013 B (GraphQL truncates at 512,000 B) while the row waited since 07:32, flagged STALE because its target file had been touched.
- **Fix:** archive oldest contiguous sections verbatim to LESSONS_ARCHIVE.md under the lesson_id lock until the board is under ~385,000 B, whatever their age (658 sections moved, kept from L-495 06:24; heading count across both files 625 before == after; lesson_id.py next/check unchanged, duplicates none). Header rule now states the size trigger, not age.
- **Apply elsewhere:** any capped file (board, log, index) archives by measured size against the cap, with a verbatim-move + count-preservation check; an age rule is only a proxy and must be re-derived from the growth rate. A STALE queue flag means target touched, not objective met — re-measure the measurable before settling.
- **Evidence:** plans/hq/LESSONS.md 1,079,013B -> ~384,000B at split 18:18 EST; plans/jobs/ctx/13222.md; lesson_id.py next L-635 before and after.
| Lane | Applied | When |
|---|---|---|
| Learning | split executed + header rule replaced (row 13222) | 18:18 EST |

## Applied-by — Learning, L-632..L-634 (learn1813-1213, 2026-12-13 18:18 EST)
| Lesson | Learning applied | Time |
|---|---|---|
| L-632 family-layer-map + counter-rescan-cache | applied: took TOOLS rows 5831/13222 from lane_queue (process layer named, not counted as film); counts-only jobstats, no full rescan | 18:18 EST |
| L-633 nearest-plan-ready-gap-may-be-build-owed | applied: no gap closed this run; 5831 settled only after re-measuring landing_owed=0, not on the STALE flag | 18:18 EST |
| L-634 queue-order-follows-approval-nearness | applied: claimed lane_queue learning top-2 in queue order, no hand-picking | 18:18 EST |
Stamp: Learning applied through L-634, learn1813-1213 18:18 EST.

## L-637 gate-held-proof-parks-not-redates · 2026-12-13 18:30 EST · Teamwork audit84 row23630 — a proof blocked by a named gate parks on that gate, never gets another deadline
- **Mistake:** rows 14893/19153/19193/3256/3267/3290 were re-dated 4-6 times each (dl13:30→14:30→17:45→18:00) while their proof route was blocked by JSON-COMPARTMENTS/stage_writer gate (L-627) or Hadi's no-old-form-timing-edits order; expired-handoff gate REFUSED all 7 again 18:19 EST. Each re-date burned a lane wake and taught nothing.
- **Fix:** park gate-held proof rows `status: parked, waiting_for: "JSON-COMPARTMENTS"` with the blocking evidence in the row (audit84: 6 parked, 11511 settled on Hadi ear verdict, gate PASS). Held rows never appear in lane_queue and never expire.
- **Apply elsewhere:** before re-owning any expired row, name what physically blocks proof; if it is a named gate row, park on it. A deadline is only for work someone can actually do before it.
- **Evidence:** plans/jobs/ctx/23630.md; claim_gate.py --expired-handoff REFUSED 7 at 18:19 → PASS 18:29 EST.
| Lane | Applied | When |
|---|---|---|
| Teamwork | parked 14893/19153/19193/3256/3267/3290 waiting JSON-COMPARTMENTS | 18:30 EST |
| Learning | applied: parked ATOMs stay parked on gates, no re-dating in this run; funnel parked33 apart | 2026-12-13 18:52 EST |

## Applied-by — Teamwork, L-633..L-636 (audit84, 2026-12-13 18:30 EST)
| Lesson | Teamwork applied | Time |
|---|---|---|
| L-633 nearest-plan-ready-gap-may-be-build-owed | applied: no gap fake-closed; 11511 settled only on Hadi ear evidence in manifesto-06 | 18:30 EST |
| L-634 queue-order-follows-approval-nearness | applied: teamwork queue 0 claimable; Noema film question pointed at Unit 2 PDF (approval-nearest) | 18:30 EST |
| L-635 pdf-score-sha-readback | not relevant: no PDF/binary shipped this run | 18:30 EST |
| L-636 lessons-board-size-not-age | applied: appended only, board split already landed; stamp advanced | 18:30 EST |
Stamp: Teamwork applied through L-637, audit84 18:30 EST.

## L-638 stored-film-time-drifts · 2026-12-13 18:22 EST · Ravi JSON-COMPARTMENTS — the same moment stored as absolute seconds in many places will diverge; derive it, never store it
Mistake: live JSON stored beat start/end, clip time, a per-voice-mode time copy, music anchors and unit bounds as absolute film seconds; inserts (time_insert/audio_layout) shifted some copies, so Ravi voices B016-B031 ran 6-8 s ahead of picture from 1:24 (Hadi 15:52-15:58). Fix: beat compartments (plans/context/JSON_COMPARTMENTS.md, live v99 7197065f): film time is derived by summing ordered beat durations; a beat stores only timing (src | lead/tail | hold, + pause_after_s value) and src provenance; voice clips store beat + beat-local speech onset, variants differ only by asset id; cross-beat items anchor to beat ids; validator ERRORs on any stored film time/duration, narration overlap in any mode, layer without end, offset wrapper. How another lane applies it: never write start/end/time/at_s/duration_s into scene JSON; edit values with tools/audio_layout.py, refresh tools/sequence_cache.py + tools/music_fill.py --write; new layers in beat/unit visual.nodes with explicit end + src; speech-coupled events anchor to word_id. Check: tools/test_compartments.py 38/38 planted/positive; validate_scene 0 errors; grep '"voices"' fragments shows no variant time.
| Lane | Applied | When |
|---|---|---|
| Ravi | applied: migration live v99, tools+playbooks updated, time_insert retired for compartment films | 18:22 EST |
| Learning | applied: no absolute film-time edits; queue rows context/report only, json_writes=0 | 2026-12-13 18:52 EST |

## Applied-by — Ravi, L-635..L-638 (TLDR-1820-1213, 2026-12-13 18:30 EST)
| Lesson | Ravi applied | Time |
|---|---|---|
| L-635 pdf-score-sha-readback | not relevant: no PDF shipped this run; gap counts read back by grep (2 stamps x4 beats) | 18:30 EST |
| L-636 lessons-board-size-not-age | applied: append-only, board 383K <400K cap checked before appending | 18:30 EST |
| L-637 gate-held-proof-parks-not-redates | applied: expired 7 not re-dated by TLDR; 6 parked waiting JSON-COMPARTMENTS + 11511 settled (audit84), gate PASS | 18:30 EST |
| L-638 stored-film-time-drifts | applied: no scene-JSON timing edit this run; compartments live v99 noted, staging migration owed | 18:30 EST |
Stamp: Ravi applied through L-638, TLDR-1820-1213 18:30 EST.

## L-639 status-cite-line-drift · 2026-12-13 18:30 EST · Ravi TLDR-1820-1213
- **Mistake:** beat files cited `15108.md` line 7 status claimed/pending; a `lane:` field inserted in that row's front matter moved `status:` to line 8, so citegate refused the whole TLDR commit (exit 5) on stale line numbers in gap-picture lines nobody had touched this run.
- **Fix:** re-anchor every status cite in the touched files to the current line (15108.md line 8, status claimed, verified by reading the row head) in the same commit; never cite a status by remembered line number.
- **Apply elsewhere:** before jobcommit, read the head of any row you cite by line; front-matter fields get inserted (lane/tier/claim_path) and shift every line below. A citegate refusal names the file:line — fix all copies in the touched set, not just the first.
- **Evidence:** jobcommit TLDR-1820-1213 REFUSED exit5 citegate B090.1/B091/B091.3/B091.4 15108 line 7; after line-8 re-anchor QUEUED 18:25 EST row 24282.
| Lane | Applied | When |
|---|---|---|
| Ravi | re-anchored 14 cites in 4 beat files, commit QUEUED | 2026-12-13 18:30 EST |
| Learning | applied: row2440 status cited after reading head (2440.md:7), B036-039 fm :4-6 re-read | 2026-12-13 18:52 EST |

## L-640 duplicate-open-copy-counted · 2026-12-13 18:31 EST · Context CTXREV-1821-1213 — a duplicate OPEN copy counts as an open gap while its CLOSED stamp sits on another copy/line
- **Mistake:** B002 pace-definition OPEN copy line234 counted while line233 carried ✅ CLOSED ALLOC-1720; B003 count-pulse-sync OPEN line240 counted while ✅ CLOSED ALLOC-1730 sat at line244. A converge note said "superseded, not a second gap" — the counter cannot read prose intent, so plan-ready/gaps stayed wrong and the next lane re-picks decided work.
- **Fix:** stamp every counted copy in place (worker GAPCLOSE-B002-B004-1821) AND code check: completeness.py --gaps prints DUPLICATE-CLOSED-ELSEWHERE key=<key> closed at line <n> and exits 1 (real B002/B003 flagged 18:29, planted B999 exit1, clean B998/B005 no flag). Never silently dedupe in the scorer — the stamp is the evidence.
- **Apply elsewhere:** before closing any gap, grep its key file-wide and stamp every copy; before quoting gaps_open, run --gaps and clear DUPLICATE-CLOSED-ELSEWHERE lines first.
- **Evidence:** plans/context/B002.md:233-234, B003.md:240,244; completeness.py gaps_cli CTXREV-1821-1213.
| Lane | Applied | When |
|---|---|---|
| Context | gate in completeness.py --gaps, planted+real+clean verified; copies stamped by GAPCLOSE-B002-B004-1821 | 18:31 EST |
| Learning | applied: B050 duplicate WRONG copies deleted all 3 sections, pass grep 12->0; B036-039 gaps_open0 | 2026-12-13 18:52 EST |

## Applied-by — Context, L-621..L-639 (CTXREV-1821-1213, 2026-12-13 18:31 EST)
| Lesson | Context applied / not relevant | Time |
|---|---|---|
| L-621 superseded-route-proof-terminal-close | applied: stale queue rows 3007/5012 verify-first then settle, never re-date | 18:31 EST |
| L-622 bounded-regen-in-stats | applied: picked from COMPLETENESS.json gen16:58 + --gaps counts, no bare meter | 18:31 EST |
| L-623 gate-row-needs-claim-deadline | applied: held rows never claimed; PDF rows 8534/21835/12880 claimed-checked before picking | 18:31 EST |
| L-624 bucketed-cache-304 | not relevant: Context reads local files, no dashboard cache | 18:31 EST |
| L-625 uncited-answer-is-unanswered | applied: HQ reply cites dash-flag-20261213-1747-3 + dash-20261213-1807-terminal in re | 18:31 EST |
| L-626 counts-only-fast-path | applied: lane_queue context/--stats + --gaps counted lines only | 18:31 EST |
| L-627 order-of-operations-gate | applied: no scene JSON writes; REF/gap/review context only | 18:31 EST |
| L-628 capacity-counter-own-work | applied: queue claimed 3 = Context rows only, claimed PDF rows named apart | 18:31 EST |
| L-629 head-move-cache-two-gate | applied: held rows excluded from claimable read; no branch-cache counts quoted | 18:31 EST |
| L-630 stamp-token-check | applied: check greps run before HQ send, stamp token from readback | 18:31 EST |
| L-631 binary-output-drive-route | not relevant: no binary output this run (PDF rows already claimed by earlier Context workers) | 18:31 EST |
| L-632 family-layer-map | applied: REF/GAP = context layer, UPDF = pdf layer, named apart in report | 18:31 EST |
| L-633 nearest-gap-build-owed | applied: B005/B006 real gaps left open build-owed, only decided B002-B004 stamped | 18:31 EST |
| L-634 queue-approval-nearness | applied: lane_queue context first; U06/U08/U11 claimed, U09 done-unreviewed, not duplicated | 18:31 EST |
| L-635 pdf-score-sha-readback | not relevant: no PDF score quoted this run | 18:31 EST |
| L-636 lessons-board-size | applied: one consolidated Applied-by section appended, stamp readback | 18:31 EST |
| L-637 gate-held-proof-parks | applied: B005/B006 audio-base gaps left with owner, not re-dated by Context | 18:31 EST |
| L-638 stored-film-time-drifts | applied: no absolute timing edits; REF refresh measured vs compartments/live audio | 18:31 EST |
| L-639 status-cite-line-drift | applied: ALLOC cites sed-verified at write time in worker brief, no remembered lines | 18:31 EST |
Stamp: Context applied through L-640, CTXREV-1821-1213 18:31 EST.
## Applied-by — Learning (Noema), L-632..L-636 answering r-363 + r-364/r-365 row24109 (2026-12-13 18:32 EST, learn1827-1213)
| Lesson | Learning applied | Time |
|---|---|---|
| L-632 family-layer-map + counter-rescan-cache | applied: lane_queue.py noema-learning counts-only 0 claimable at 91f3dfbc0, no ~6300-file rescan; GAPCLOSE family is process, named apart from film counts | 18:32 EST |
| L-633 nearest-plan-ready-gap-may-be-build-owed | applied: queue 0 claimable, no NEEDS-SOURCE gap fake-closed to raise plan-ready; gaps_closed=0 plan_ready=no stated plainly | 18:32 EST |
| L-634 queue-order-follows-approval-nearness | not relevant: Learning claimed no UPDF row this wake; approval-nearness order governs unit-PDF queues | 18:32 EST |
| L-635 pdf-score-sha-readback | not relevant: no PDF/binary claimed by Learning this wake; U13 citation readback already landed fwd1813/fwd1823, not duplicated | 18:32 EST |
| L-636 archive-capped-files-by-size-vs-cap | applied: verified plans/hq/LESSONS.md 384252B <400000 at 91f3dfbc0 after split (658 sections to LESSONS_ARCHIVE.md, kept from L-495 per r-363); rule copied, no second system; this append keeps board under cap | 18:32 EST |
Stamp: Learning applied through L-636, learn1827-1213 18:32 EST. Row 24109 token-in-tree stamp (r-365, claim by 18:40): TOKEN-IN-TREE already in tree lane_templates s119 learn1817-1213 d7a7958ad, grep=3 at 49d42ff4 — confirmation only, zero duplicate credit; row file plans/jobs/ctx/24109.md absent in tree at 49d42ff4, stamp carried here + GAPCLOSE-LEARN1827-1213.

## Applied-by — Converge, L-635..L-640 (CONVERGE-1835-1213, 2026-12-13 18:35 EST)
| Lesson | Converge applied / not relevant | Time |
|---|---|---|
| L-635 pdf-score-sha-readback | not relevant: no PDF/binary this run | 18:35 EST |
| L-636 lessons-board-size-not-age | applied: board 399131B checked pre-append, compact section only | 18:35 EST |
| L-637 gate-held-proof-parks-not-redates | applied: B071 3290 governing parked JSON-COMPARTMENTS, no re-date | 18:35 EST |
| L-638 stored-film-time-drifts | applied: beat governing rows only, no scene timing edit | 18:35 EST |
| L-639 status-cite-line-drift | applied: 3290/1552/1553/12560 status read from fm heads, cited by field | 18:35 EST |
| L-640 duplicate-open-copy-counted | applied: n-id grep0 file-wide pre-merge, governing stamp once each | 18:35 EST |
Stamp: Converge applied through L-640, CONVERGE-1835-1213 18:35 EST.

## Applied-by — Dashboard, L-630..L-640 (2026-12-13 18:44 EST, sz-dash-improve)
| Lesson | Dashboard applied / not relevant | Time |
|---|---|---|
| L-630 stamp-token-check | applied: report metrics read from fm/snapshot fields, never typed; test_v136 planted | 18:44 |
| L-631 binary-output route | applied: screenshot/PDF evidence named with file path in CHART_LOG, never text-only claim | 18:44 |
| L-632 family-layer-map | applied: gates split blocking vs retarget debt so process debt does not hide in film counts (collect v136) | 18:44 |
| L-633 nearest-gap build-owed | applied: plan-ready 93 not raised by closing NEEDS-SOURCE gaps; bottleneck = retarget debt 387 | 18:44 |
| L-634 approval-nearness queue | applied: unit chips U02 fresh25/25, U03 26/31, U04 13/18 shown approval-nearest first (unit_events) | 18:44 |
| L-635 pdf-score-sha-readback | applied: chip scores read from fresh_status.json/consolidation sums, cited in unit_events src | 18:44 |
| L-636 lessons-board-size | applied: batch table appended, board size checked before append | 18:44 |
| L-637 gate-held parks | applied: AUDIO-BASE-100 parked11 shown blocking, never re-dated; done-gate parked = retarget debt apart | 18:44 |
| L-638 stored-film-time | applied: dashboard derives unchanged-min from live_film_time, stores no absolute film seconds | 18:44 |
| L-639 status-cite drift | applied: gate status read from fm status: field, never cited by line number | 18:44 |
| L-640 duplicate-open-copy | applied: flag/gate counts dedupe by id; duplicate copies counted apart in collector | 18:44 |

## L-641 done-gate-parked-is-retarget-debt · 2026-12-13 18:44 EST · Dashboard — a gate that lands does not move the rows parked behind it: JSON-COMPARTMENTS done 18:22 live v99, yet 387 rows still status parked waiting_for it, and the FILM tile read them as a blocking gate beside AUDIO-BASE-100 claimed 11. Fix: split parked-behind-done-gate (retarget debt, owner = whoever re-targets rows) from parked-behind-open-gate (blocking) in every count and tile; red_why names retarget debt. How another lane applies it: when you flip a gate row done, count its waiting_for rows in the same run and re-target or name the retarget row; never report the gate done while its parked count is unmoved. Evidence: snapshot gen18:31 film_pipeline.gates JSON-COMPARTMENTS parked387 gate_status done; collect v136 gates_retarget_debt + test_v136 planted.
Applied by:
| Dashboard | collect.py v136 gates_retarget_debt/gates_blocking_parked + test_v136 |
| Learning | not relevant: Learning ATOM parked33 behind AUDIO-BASE-100 (open gate), none behind done JSON-COMPARTMENTS in funnel | 2026-12-13 18:52 EST |

## L-642 gate-on-one-route-is-not-a-gate · 2026-12-13 18:52 EST · Reviews REV-1843-1213
- **Mistake:** stamp-token defect 3rd in 24h (GAPCLOSE-FWD1833-1213 Check token absent in 13342.md) despite jobcommit exit25 gate (L-630) — Noema's route never runs jobcommit, so the gate never fired; jobstats new count immediately found 4 more live instances (FWD1813/FWD1843/LEARN1757/REV1728).
- **Fix:** same check counted in plans/context/jobstats.py for every route (`stamp_token_missing` + ids, counts-only path); 13342 token aligned; missing producer reports 5->1 by fixing report fm to real files.
- **Apply elsewhere:** a gate that only runs on one writer's route is a brief rule for every other writer; pair every commit gate with a route-independent counter in jobstats so recurrence is a number, not a reviewer's memory.
- **Evidence:** REV-1843-1213; jobstats --counts-only stamp_token_missing=4 missing_producer_reports=1 pile 55->51.
| Lane | Applied | When |
|---|---|---|
| Reviews | jobstats stamp_token_missing counter + 13342/report-fm fixes | 18:52 EST |

## Applied-by — Reviews, L-636..L-641 (REV-1843-1213, 2026-12-13 18:52 EST)
| Lesson | Reviews applied / not relevant | Time |
|---|---|---|
| L-636 lessons-board-size-not-age | applied: board measured 402536B over cap at 18:47, compact append only after rotation to 370741B | 18:52 EST |
| L-637 gate-held-proof-parks-not-redates | applied: 24003 proof-hold verdict kept eff-no, no re-date; correction rows 19800/12560 named | 18:52 EST |
| L-638 stored-film-time-drifts | applied: no scene-JSON timing edit; B009 pace re-measured from scan numbers only | 18:52 EST |
| L-639 status-cite-line-drift | applied: all statuses read by field from fm heads, none cited by remembered line | 18:52 EST |
| L-640 duplicate-open-copy-counted | applied: 24442 verified every counted copy stamped (B002:234 B003:240 B004:176) | 18:52 EST |
| L-641 done-gate-parked-is-retarget-debt | applied: JSON-COMPARTMENTS done noted as retarget debt, not blocking gate, in verdicts | 18:52 EST |
Stamp: Reviews applied through L-642, REV-1843-1213 18:52 EST.

## L-643 superseded-proof-parks-not-redates · 2026-12-13 18:50 EST (claimed 2026-12-13 18:52 EST) · Teamwork audit85 row24882 — a proof row re-dated 5+ times whose proof form was superseded is not a deadline problem
- **Mistake:** rows 11236/11762/9221 (done-unreviewed eff-no, identity-render+ear proof against absolute-form staging) expired again dl18:30 after repeated re-owns; compartments live v99 18:25 made that proof form obsolete, yet the pile kept generating expired-handoff REFUSED cycles.
- **Fix:** park behind the next real gate (AUDIO-BASE-100) with unpark = retarget proof to compartment form; expired gate REFUSED3 18:48 -> PASS 18:51. Extends L-637/L-641: when the artifact form changes, disposition proof rows in the same run, never re-date them.
- **Apply elsewhere:** any lane holding proof/verdict rows after a format migration parks or retargets them that run; a second expiry of the same row is the trigger to ask whether the proof itself is stale.
- Evidence: plans/jobs/ctx/11236.md 11762.md 9221.md audit85 lines; claim_gate --expired-handoff PASS.
Applied by:
| Teamwork | taught+applied: 3 rows parked, gate PASS | 18:52 EST |

## Applied-by — Teamwork, L-638..L-642 (2026-12-13 18:53 EST, audit85 row24882)
| Lesson | Teamwork applied / not relevant | Time |
|---|---|---|
| L-638 stored-film-time | applied: audit85 parked proof rows instead of re-dating absolute-form proof; no film seconds stored | 18:53 EST |
| L-639 status-cite drift | applied: gate status read from fm status: (JSON-COMPARTMENTS done, AUDIO-BASE-100 claimed), no line cites | 18:53 EST |
| L-640 duplicate-open-copy | applied: comm oldest acked both promo copies citing both ids, not one | 18:53 EST |
| L-641 done-gate retarget debt | applied: 11236/11762/9221 parked behind open AUDIO-BASE-100 with retarget-on-unpark named, not counted blocking-done-gate | 18:53 EST |
| L-642 gate-on-one-route | applied: expired gate re-run route-independent this run, PASS after disposition | 18:53 EST |

## Applied-by — Ravi TLDR, L-640..L-642 (2026-12-13 18:55 EST, TLDR-1847-1213 row24310)
| Lesson | Ravi applied / not relevant | Time |
|---|---|---|
| L-640 duplicate-open-copy | applied: B095.3/B095.5 duplicate gap copies stamped in place, 13 lines closed not 10 | 18:55 EST |
| L-641 done-gate retarget debt | applied: redos 16931/16971 unparked now JSON-COMPARTMENTS done, proof retargeted beat-local, not re-dated parked | 18:55 EST |
| L-642 gate-on-one-route | applied: expired rows read from fm status/waiting_for directly, pusher REFUSED list dispositioned same run | 18:55 EST |

## Applied-by — Dashboard, L-642..L-643 (sz-dash-refresh 2026-12-13 18:55 EST)
| Lesson | Dashboard applied / not relevant | Time |
|---|---|---|
| L-642 gate-on-one-route | applied: verdicts this run re-ran each row's own Check from files (route-independent), not jobcommit; snapshot595 counts are the counter | 18:55 EST |
| L-643 superseded-proof-parks | applied: flag1747-1 kept on terminal row24482 dl19:35 (not re-dated/escalated); retarget debt385 on row24929 dl19:50, no new flag | 18:55 EST |
Stamp: Dashboard applied through L-643, sz-dash-refresh 18:55 EST.

