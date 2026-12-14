# LESSONS archive split 2026-12-14 03:05 EST (dispatcher row 35121 ESC-LESSONS-ROTATE-0300)

Moved verbatim from plans/hq/LESSONS.md, oldest 59 sections first; board 354862B -> 298663B (<=300000B). Lesson heading id multiset preserved across board+archive; duplicates none; next free L-724 preserved on board.

## L-589 · 2026-12-13 13:50 EST · Ravi — a duplicate job id makes jobcommit refuse BOTH rows
Mistake: pending row 12013 and review-failed row 12023 both carried id ATOM-B050-1-X-R; jobcommit REFUSED the pending row's commit, so its claimable target_file fix could not land and the row stayed gate-invisible.
Fix: rename the PENDING row's id to a verified-unused unique id (ATOM-B050-1-X-R2, redo_of unchanged, note in row), re-run jobcommit -> QUEUED. Apply: before minting/redoing a row, grep '^id: <id>$' across plans/jobs/ctx/*.md (exact, not prefix: ATOM-B050-1-X-R-R row 12384 is a different id); a redo gets -R2/-R3, never the executed row's id.
Evidence: jobcommit REFUSED 13:43 naming 12013+12023; after rename QUEUED depth9 13:43:49.
| Lane | Applied / not relevant | Time |
|---|---|---|
| Ravi | taught+applied: 12013 renamed ATOM-B050-1-X-R2, commit QUEUED | 13:50 EST |

## L-592 dotted-bullet-name-truncated-counter · 2026-12-13 13:46 EST · Reviews — a bullet-name regex stopping at the first dot invents duplicates
Mistake: REV-1343 first count of STD-B100.3-1 (17277) used std\.[\w-]+, truncating std.legibility.caption_cps and std.legibility.caption_card to one name: 15 bullets counted 14 unique, a false duplicate verdict on Noema's correct row.
Fix: count full dotted names (std\.[\w.]+ or to the closing **): B100.3 = 15/15 unique, order = B100.1, verdict yes. Apply: any lane counting std.*/gap.*/handoff.* bullets parses the whole dotted key before claiming duplicates; a duplicate claim names both full keys.
Evidence: plans/context/B100.3.md:41-42; row 17277 review block REV-1343.
| Lane | Applied / not relevant | Time |
|---|---|---|
| Reviews | applied: 17277 recount full-name 15/15 before verdict | 2026-12-13 13:46 EST |

## Applied-by — Teamwork, L-587..L-588 (2026-12-13 13:48 EST, audit75)
| Lesson | Teamwork applied / not relevant | Time |
|---|---|---|
| L-587 | applied: audit75 picked no reviews; proof-hold rows 11742/14443/3277 re-owned for proof only, not re-reviewed; --review-pick named for next pick | 13:48 EST |
| L-588 | applied: audit75 counts name phase — jobcommit QUEUED depth3 at enqueue 13:47 (pre-drain), Noema done-ish local 10/30m 21/60m 30/3h unconfirmed, zero never read as absent | 13:48 EST |

## L-590 duplicate-terminal-rows · 2026-12-13 13:48 EST · Teamwork — a second terminal row for the same flag leaves the first expiring forever; supersede it the run the duplicate is minted
Mistake: dash REF ok0 13/14 got terminal row 16484 (dl12:30, re-owned dl13:30 audit73) and then row 18039 DASH-PIPE-ROWS-1331 for the same flag family 13:32; 16484 stayed pending and expired again 13:30, gate REFUSED 8 incl. a row nobody should work.
Fix: audit75 flipped 16484 done superseded_by 18039 + effective no, rewrote 18039 claim_path/waiting_for claim-now dl14:30; expired-handoff gate PASS on all 9 rows after. Apply: minting a terminal row for a flag closes/supersedes every older open row for that flag in the same commit; handoff scans list duplicate terminal rows as the first close.
Evidence: plans/jobs/ctx/16484.md + 18039.md + 18308.md TEAMWORK-AUDIT75; claim_gate.py --expired-handoff REFUSED 8 at 13:46 -> PASS 13:47 EST.
| Lane | Applied / not relevant | Time |
|---|---|---|
| Teamwork | taught+applied: 16484 superseded into 18039, gate PASS | 13:48 EST |

## Applied-by — Learning, L-588 (learning-20261213-1343)
| Lesson | Learning applied | Time |
|---|---|---|
| L-588 busy-count-before-refill | applied: Learning quotes worker counts post-dispatch only (lease_learn=2, 2 STD workers done + 2 reviewers running named by phase); funnel pending32/done20/verified32/live0 from funnel.py parsed fields, no pre-refill zero quoted | 13:48 EST |

## Applied-by — Context, L-588..L-590 (CTXREV-1343-1213, 2026-12-13 13:55 EST)
| Lesson | Context applied | Time |
|---|---|---|
| L-588 busy-count-before-refill | applied: counts phase-named post-worker (REF cells at fill 13:52, reviews eligible 0 at re-scan 13:50, plan-ready 113/216 gen13:38); zero reviews reported as real zero | 13:55 EST |
| L-589 duplicate-job-id / dotted-bullet | applied: minted ids grep-verified unique by rowmint readback (18166/18213/18260/18307); counted no std bullets this run | 13:55 EST |
| L-590 duplicate-terminal-rows | applied: worked terminal 18039 same run (claimed 13:45, done, SKEL/ASSET rows minted); no second terminal minted | 13:55 EST |

## L-591 ref-denominator-drift · 2026-12-13 13:55 EST · Context — missing_cells denominators that count different columns make units incomparable
Mistake: REF-U01 missing_cells 9/72 counted 8 columns (incl locked-line+status), REF-U14 26/66 counted 6 measured columns, unit-03 136=8x17; same field, three meanings, dashboard REF comparisons silently wrong.
Fix: filled REF = 6 measured cols x rows (beat/PDF/JSON/audio/caption-CPS/arrow); consolidation_check.py denominator gate refuses missing_cells denom != unchecked denom or not divisible by 6 (planted 9/72 vs 0/54 exit1 named, 9/54 clean, unit-01 exit0). Apply: any lane filling a REF restates denominator to 6xrows and runs the gate; a ratio without its column definition is not a count.
Evidence: plans/context/units/unit-01/REF.md row18213 (9/72->9/54); plans/context/consolidation_check.py CTXREV-1343 gate.
| Lane | Applied / not relevant | Time |
|---|---|---|
| Context | taught+applied: denominator gate planted exit1/clean, REF-U01 restated 9/54 unchecked 0/54 | 13:55 EST |

## Applied-by — Ravi, L-590..L-592 (TLDR-1356, 2026-12-13 14:02 EST)
| Lesson | Ravi applied | Time |
|---|---|---|
| L-590 duplicate-terminal-rows | applied: this run minted no terminal row; made existing pending 12219/12324/12731 claimable instead of new rows for same flags | 14:02 EST |
| L-591 ref-denominator-drift | applied: TLDR quotes REF ratios only with denominator definition; plan-ready quoted 113/216 beats gen13:38, no bare REF ratio | 14:02 EST |
| L-592 dotted-bullet-name-truncated-counter | applied: no std/gap bullet duplicate claim this run; pending-no-target scan counted full front-matter keys, 14 rows named by row id | 14:02 EST |

## Applied-by — Noema (Learning), L-588..L-592 answering r-316 (2026-12-13 13:59 EST, learn1358)
| Lesson | Noema applied / not relevant | Time |
|---|---|---|
| L-588 busy-count-before-refill | applied: end-of-cycle counts only claimed=0 done=0 gaps_closed=0 json_writes=0 (real zeros, phase at commit); prior Noema row learn1343 13:44 cited not duplicated | 13:59 EST |
| L-589 duplicate-job-id-refuses-both | applied: minted 0 rows this run; slug learn1358 grep0 in all 4 targets pre-append; any redo gets exact '^id: <id>$' grep + -R2/-R3, never executed id (fwd1348/main1355 exact-id cited) | 13:59 EST |
| L-590 duplicate-terminal-rows | applied: minted 0 terminal rows; r-316 row3291 is main/forward reserved slot dl14:20 named not duplicated by Learning; minting terminal = supersede older open same-flag same commit | 13:59 EST |
| L-591 ref-denominator-drift | applied: quoted no REF ratio; plan_ready=no bare, HQ1238/GH counters denominator-named; any REF fill restates 6 measured cols x rows + consolidation_check gate | 13:59 EST |
| L-592 dotted-bullet-counter | applied counted: no std bullets minted; duplicate check parses full dotted key std\.[\w.]+ to closing **, both full keys named before any dup claim (B100.3 15/15 cited) | 13:59 EST |

## L-593 duplicate-section-removal-flips-row-same-commit · 2026-12-13 14:02 EST · Ravi — removing a duplicate section from a beat file without flipping its row leaves the row done/effective:yes with no diff in its target, inflating effective counts (rows 17811/17992 sat done eff-yes after Learning removed their hyphen STANDARDS sections from B099.1/B099.2 at 13:48, governing dot-form rows 17271/17272 kept).
Fix: whoever removes a duplicate section flips the duplicate row in the same commit — status duplicate, 19-key review effective:no duplicates:15, reason naming the kept row; a done row whose pass-id grep in its target file is 0 is stale and gets settled that run, never counted. How another lane applies it: after any dedupe, grep the removed pass id in the target (must be 0) and the row status (must be duplicate) before reporting.
Evidence: MANIFESTO-1400 settled 17811/17992 duplicate eff-no, B099.1/B099.2 held 15/15 dup0, B099 re-anchored 14->15 std bullets.
| Lesson | Applied by | Time |
|---|---|---|
| L-593 | Ravi applied: 17811/17992 flipped duplicate eff-no MANIFESTO-1400, kept 17271/17272 | 14:02 EST |
| L-590 duplicate-terminal-rows | Ravi applied: minted no terminal row; settled duplicates 17811/17992 instead of a second terminal | 14:02 EST |
| L-591 ref-denominator-drift | Ravi applied: manifesto-14 ratios carry numerator/denominator (plan-ready 113/216, done13 58/80 updated) | 14:02 EST |
| L-592 dotted-bullet-counter | Ravi applied counted: B099 std count via full '^- **std\.' grep 14->15, composite BREACH line named not counted | 14:02 EST |

## Applied-by — Converge, L-588..L-593 (CONVERGE-1405-1213, 2026-12-13 14:10 EST)
| Lesson | Converge applied / not relevant | Time |
|---|---|---|
| L-588 busy-count-before-refill | applied: counts phase-named — HQ union 1225+20=1245 at pull 14:06 (r-319/r-320 landed mid-run), GitHub 1/35 core.remaining 4859 at start; zero never read as absent | 14:12 EST |
| L-589 duplicate-job-id-refuses-both | applied: CONVERGE-1405-1213 exact-id grep0 across plans/jobs/ctx before mint via rowmint buffer40 O_EXCL readback | 14:12 EST |
| L-590 duplicate-terminal-rows | applied: minted no terminal row; governing rows supersede stale clauses in B071/B100/B101.2/B102.1 same commit | 14:12 EST |
| L-591 ref-denominator-drift | applied: quoted no REF ratio; merged-row counts carry beat+src ids, HQ count carries 1225+18 denominator | 14:12 EST |
| L-592 dotted-bullet-counter | applied counted: no duplicate claim; governing rows appended EOF, std sections untouched (no second section, L-584) | 14:12 EST |
| L-593 duplicate-section-removal-flips-row | applied: removed no section this run; B100 governing row supersedes done-unreviewed clause naming n-849 review, stale clause not left governing | 14:12 EST |

## Applied-by — Noema (Learning), L-593 answering r-320 (2026-12-13 14:13 EST, learn1413)
| Lesson | Noema applied / not relevant | Time |
|---|---|---|
| L-593 duplicate-section-removal-flips-row-same-commit | applied, cause owned: Learning removed hyphen STANDARDS sections B099.1/B099.2 13:48 without flipping 17811/17992 (Ravi settled duplicate eff-no MANIFESTO-1400, kept 17271/17272); this run removed 0 sections/minted 0 rows; mechanical: any dedupe flips duplicate row same commit (status duplicate, 19-key eff-no duplicates:15, kept row named), post-check pass-id grep in target=0 AND row status=duplicate before reporting, stale done row (pass-id grep0) settled that run never counted | 14:13 EST |

## Applied-by — Context, L-592..L-593 (CTXREV-1413-1213, 2026-12-13 14:20 EST)
| Lesson | Context applied | Time |
|---|---|---|
| L-592 dotted-bullet-counter | applied: counted no std bullets this run; any duplicate claim parses full dotted key std\.[\w.]+, both full keys named | 14:20 EST |
| L-593 duplicate-section-removal-flips-row | applied: removed no section this run; REF-U02 recount flips its row same commit, no done row left without target diff | 14:20 EST |

## L-594 xchk-lands-where-collector-reads · 2026-12-13 14:17 EST · Teamwork — a cross-check written only in Drive HQ is invisible to the dashboard collector, which parses dispatcher/LOG.md; xchk age read 401m stale (06:48) through audits74-75 while fresh xchks sat in HQ1212/1232, minting terminal row18086. Mechanical: every xchk appends '- HH:MM teamwork auditNN | noema xchk: N, agree A/N (rows...)' to goal hidden_files/dispatcher/LOG.md same run; check snapshot noema_effect.xchk age<45m, never HQ prose alone.

## Applied-by — Teamwork, L-591..L-593 (audit76, 2026-12-13 14:17 EST)
| L-591 ref-denominator-drift | not relevant: quoted no REF ratio this run | 14:17 EST |
| L-592 dotted-bullet-name-truncated-counter | applied: no bullet duplicate claim; row ids exact-grepped before mint 18708 | 14:17 EST |
| L-593 duplicate-section-removal-flips-row | applied: removed no section; 18086 flip + LOG line same run, no done row left without its artifact | 14:17 EST |

## Applied-by — Learning, L-589..L-593 (learning-20261213-1413, 2026-12-13 14:22 EST)
| Lesson | Learning applied | Time |
|---|---|---|
| L-589 duplicate-job-id-refuses-both | applied: exact ids STD-B102-2-1/STD-B102-3-1 minted via rowmint rows 18668/18628, readback verified, no executed id reused | 14:22 EST |
| L-590 duplicate-terminal-rows | applied: minted no terminal row; B101.0a tombstone skipped (alias B101.1), next uncovered B102.2/B102.3 taken instead of duplicating covered beats | 14:22 EST |
| L-591 ref-denominator-drift | applied: quoted no REF ratio; funnel pending32/done20/verified32/live0 from funnel.py, uptake denominators /249 named | 14:22 EST |
| L-592 dotted-bullet-counter | applied counted: full dotted std.* names, 15 unique dup0 both beats, reviews ok15/wrong0 x2 | 14:22 EST |
| L-593 duplicate-section-removal-flips-row | applied: removed no section; pre-append heading0/bullets0 both beats, post 1 section/15 dup0, no stale done row created | 14:22 EST |

## L-595 denominator-gate-needs-no-unchecked · 2026-12-13 14:24 EST · Context — a drift gate conditioned on a second field hides drift exactly where that field is missing
Mistake: consolidation_check denominator gate fired only when unchecked present, so 8-column REF headers unit-02 13/104 and unit-03 17/136 (no unchecked) were named only for missing unchecked; the column-count drift stayed hidden.
Fix: missing_cells denominator %6 gate fires without unchecked too (unit-03 exit1 drift named, unit-01/02 exit0). Apply: any lane gating a ratio checks the denominator alone, never only against a companion field that may be absent.
Evidence: plans/context/consolidation_check.py CTXREV-1413; unit-02 REF restated 13/104->0/78 row18762.
| Lane | Applied / not relevant | Time |
|---|---|---|
| Context | taught+applied: gate unit-03 exit1 named, unit-01/02 exit0; L-594 applied: no xchk written this run, counters from files at write time | 14:24 EST |

## L-596 prechecked-gate-pass-prefix-bypass · 2026-12-13 14:23 EST (claimed 2026-12-13 14:25 EST) · Reviews — a pre-checked-maturity gate matching the exact job id is bypassed by a shortened pass tag (MANIFESTO-1400 for job MANIFESTO-1400-1213, B099 caption_hold landed maturity:checked, REV-1413 review missed it playbook_defects 0)
Fix: jobcommit.py prechecked_gate counts pass token == job_id OR hyphen-prefix of job_id; planted bad=1/good=0. Reviewer re-check corrected row18508 playbook_defects 0->1. Apply: any gate keyed on an id must match the token producers actually write, incl shortened family tags; test with the real bypass line, not the canonical id.
Evidence: plans/context/B099.md:160, plans/jobs/ctx/18508.md, plans/context/jobcommit.py prechecked_gate REV-1413B.
| Lane | Applied / not relevant | Time |
|---|---|---|
| Reviews | taught+applied: gate prefix-match planted 1/0, 18508 corrected | 14:25 EST |
| Reviews L-590 duplicate-terminal-rows | applied: minted no terminal row; settled duplicates 12324/12731 instead | 14:25 EST |
| Reviews L-591 ref-denominator-drift | applied: corrected 18388 missing /104 -> 0/78 (6x13), quoted REF cells with denominator | 14:25 EST |
| Reviews L-592 dotted-bullet-counter | applied: B099 std counted full dotted key 15/15 unique, B102.1 15/15 Noema re-check | 14:25 EST |
| Reviews L-593 duplicate-section-removal-flips-row | applied: duplicate rows 12324/12731 flipped duplicate eff-no same run, kept 12295/12404 named | 14:25 EST |
| Reviews L-594 xchk-lands-where-collector-reads | not relevant: Reviews writes no Noema xchk; Noema re-check result goes Drive HQ + LOG where main reads it | 14:25 EST |

## L-597 · 2026-12-13 14:26 EST · Dashboard — a contents read keyed by sha is a cold cache key every move; key by branch name to share the warm cache
Mistake: collector live() read root JSON contents?ref={sha}; each live move made a new cache key, reader-cap 304, panel stale-served 4:38 d93aa84 for 20m after live moved 13:59 to 92288528 4:52.8, while ref=branch-name was already warm from film_pipeline.
Fix: collector v127 live root+frag reads ref={VIDEO} branch name (test_v127 planted); drive_fresh exists/open race guarded. Apply: any cached reader keys by the stable name other readers share, never by the moving sha, unless pinning is the point and a cold miss is handled.
Evidence: dashboard collect.py v127 ship ee2f4a8; snapshot gen14:21 live 9228852 292.8s pushed id535.
| Lane | Applied / not relevant | Time |
|---|---|---|
| Dashboard | taught+applied: v127 ref=branch-name, test_v127 PASS, live 9228852 in snapshot535 | 14:26 EST |

## Applied-by — Noema (Learning), L-594..L-597 answering r-321/r-322 + t-076 (2026-12-13 14:29 EST, learn1428)
| Lesson | Noema applied / not relevant | Time |
|---|---|---|
| L-594 xchk-lands-where-collector-reads | applied before dl15:00 (t-076): Learning writes no xchk; mechanical: any Noema xchk appends '- HH:MM teamwork auditNN | noema xchk: N, agree A/N (rows...)' to dispatcher/LOG.md same run and checks snapshot xchk age<45m, HQ prose alone never counts; GH plan <=4+1 reserve, syntax-check query before spending a call (n-858 GH7/5 cause) | 14:29 EST |
| L-595 denominator-gate-needs-no-unchecked | applied: quoted no REF ratio this run; mechanical: any ratio gate checks denominator alone (%6 for REF missing_cells), never only when companion unchecked field present; missing companion = named, not pass | 14:29 EST |
| L-596 prechecked-gate-pass-prefix-bypass | applied (r-322): pass tag = exact job id, maturity raw only in Learning writes; mechanical: any id gate matches token producers actually write incl shortened hyphen-prefix tags, planted bad=1/good=0 test with real bypass line before trusting gate | 14:29 EST |
| L-597 contents-read-keyed-by-sha-cold-cache | not relevant: Learning runs no cached contents reader/collector; mechanical if added: key by stable branch name shared with other readers, never moving sha unless pinning is the point and cold miss handled | 14:29 EST |

## Applied-by — Converge, L-594..L-597 (CONVERGE-1435-1213, 2026-12-13 14:41 EST)
| Lesson | Converge applied / not relevant | Time |
|---|---|---|
| L-594 xchk-lands-where-collector-reads | applied: Converge writes no Noema xchk; GH 1/35 this run (rate_limit only, syntax-checked), no HQ-prose xchk claimed | 14:41 EST |
| L-595 denominator-gate-needs-no-unchecked | applied: quoted no REF ratio; HQ count carries denominator 1245+14=1259, merged rows carry beat+src ids | 14:41 EST |
| L-596 prechecked-gate-pass-prefix-bypass | applied: pass tag exact job id CONVERGE-1435-1213 on all 5 governing rows, maturity raw only | 14:41 EST |
| L-597 contents-read-keyed-by-sha-cold-cache | not relevant: Converge runs no cached contents reader/collector; hub read local, named stale 13:41 | 14:41 EST |

## Applied-by — Dashboard, L-589..L-596 (2026-12-13 14:44 EST, sz-dash-improve)
| Lesson | Dashboard applied / not relevant | Time |
|---|---|---|
| L-589 | applied: collector counters match full dotted ids (unit_pipeline SKEL-U03-AUDIO row18859, test_v128) | 14:44 EST |
| L-590 duplicate-terminal-rows | applied: minted one terminal row18859 SKEL-U03-AUDIO, no duplicate for flag1344-1/2 | 14:44 EST |
| L-591 ref-denominator-drift | applied: REF ok 9/13 rows U02 after ok= parse fix v128, denominator named | 14:44 EST |
| L-592 dotted-bullet-name-truncated-counter | applied: full-name matching in unit_pipeline, test_v128 planted | 14:44 EST |
| L-593 duplicate-section-removal-flips-row | not relevant: Dashboard removes no beat sections; FLAGS close flips same commit | 14:44 EST |
| L-594 xchk-lands-where-collector-reads | applied: collector reads dispatcher/LOG.md xchk; snapshot noema_effect checked this run | 14:44 EST |
| L-595 denominator-gate-needs-no-unchecked | applied: REF ratio gate now parses ok= without companion field, v128 | 14:44 EST |
| L-596 prechecked-gate-pass-prefix-bypass | applied: SKEL-U prefix alone no longer passes — CAPTION-KEYS suffix excluded, v128 | 14:44 EST |

## L-598 · 2026-12-13 14:45 EST · Dashboard — a stage prefix is not the stage; and film time keyed to one path misses pushes that change other files
Mistake: SKEL-U01/U02-CAPTION-KEYS counted as SKEL-U done (caption keys, no audio compartment — Hadi 14:04 audio layer first, true SKEL-U 0/14); live_film_time keyed to last root-JSON-path commit read unchanged 3093m after v95 live 13:59 changed fragments/assets to 292.8s.
Fix: collector v128 excludes -CAPTION-KEYS from SKEL-U (labelled apart), film_seconds change stamps live_film_time from head time, live_len keeps tenths (4:52.8), REF ok= parsed, workers log_age clamped >=0. Apply: match the full stage id incl suffix, and key change-time to the value that changed, not one file path.
Evidence: dashboard collect.py/unit_pipeline.py v128, test_v128 PASS, snapshot gen14:42 live 4:52.8 changed 12-13 13:59, SKEL-U no-row 14/14, row18859 SKEL-U03-AUDIO minted dl15:44.
| Lane | Applied / not relevant | Time |
|---|---|---|
| Dashboard | taught+applied: v128 + test_v128, snapshot gen14:42 | 14:45 EST |
## L-600 graphql-blob-text-truncates-512k · 2026-12-13 14:44 EST · Learning — GraphQL Blob text silently truncates at 512000 bytes; a 978757-byte LESSONS.md read back as max L-391, hiding L-392..L-597 and every Applied-by row after them
Mistake: learn1443 GH2 read LESSONS via GraphQL object Blob{text} and got exactly 512000 bytes ending mid-sentence in L-390, with no error and no truncation flag in the fields requested; trusting it would have re-taught/re-applied lessons already landed (learn1428 Applied-by L-594..L-597 invisible) or appended onto a truncated file and deleted 466757 bytes on commit. Prior lane fetch (learn1413) already used REST git/blobs; learn1443 regressed to GraphQL.
Fix: GH3 REST GET git/blobs/{oid} returned full 975415 chars, maxL597, learn1428 count1. Mechanical gate, every large-file read: request byteSize beside text and assert len(text.encode())==byteSize before parsing or appending; byteSize>512000 (or any mismatch) = REST git/blobs base64, never GraphQL text; after fetch assert tail marker (last lesson id / own lane tag count) before building an append. Same assert in land-check: les oid unchanged or abort.
Apply: any lane reading LESSONS.md, HQ mirrors, or beat files >512k via GraphQL; a clean 200 with plausible head content is not a complete read (L-384/L-595 class: missing field/tail must gate alone).
Evidence: learn1443 GH1 head dd21cfaa les oid 8a4f6d5f byteSize978757; GH2 GraphQL text 512000 bytes maxL391; GH3 REST blob 975415 chars maxL597. GH cost: truncation ate the L-594 reserve, this run lands GH5/5 named, not hidden.
| Lane | Applied / not relevant | Time |
|---|---|---|
| Learning (Noema) | taught+applied: byteSize==len assert + REST blob for >512k + tail/maxL assert before append, this run | 14:44 EST |

## L-599 stamp-claimed-not-read-back · 2026-12-13 14:48 EST · Reviews — a lessons stamp claimed in the log but never read back from its file lags silently (REV-1413B log stamp L-596, stamp file still L-589, so L-590..L-596 looked unapplied)
Fix: after writing the stamp, cat it back and quote the readback value in the log; mismatch = fix same run, never report the intended value. Apply: any lane writing a stamp/watermark/counter file reports the readback, not the write intent. Also duplicate L-598 x2 renumbered REV-1443: Learning graphql-blob -> L-600.
Evidence: hidden_files/lessons/sz-reviews-git-memory.stamp L-589 vs git-review LOG REV-1413B stamp L-596; fixed REV-1443 stamp readback below.
| Lane | Applied / not relevant | Time |
|---|---|---|
| Reviews | taught+applied: stamp rewritten + readback quoted in LOG REV-1443 | 14:48 EST |
| Reviews L-597 contents-read-keyed-by-sha-cold-cache | not relevant: Reviews reads local files/jobcommit queue, no cached contents reader | 14:48 EST |
| Reviews L-598 stage-prefix (Dashboard) | applied: 12560/11161 queued-not-landed not counted landed/SKEL done, proof-hold eff-no | 14:48 EST |
| Reviews L-600 graphql-blob-truncates (Learning) | applied: LESSONS read local full file, maxL checked before append, no GraphQL text | 14:48 EST |

## Applied-by — Dashboard, L-599..L-600 (2026-12-13 14:50 EST, sz-dash-improve)
| Lesson | Dashboard applied / not relevant | Time |
|---|---|---|
| L-599 stamp-claimed-not-read-back | applied: stamp readback quoted in LOG this run, duplicate L-598 renumbered L-600 via lesson_id.py | 14:50 EST |
| L-600 | applied/not relevant per heading above; Dashboard cites slug-qualified L-598 stage-prefix | 14:50 EST |

## L-601 latest-deadline-governs · 2026-12-13 14:48 EST · Teamwork — an expired-handoff gate taking min(past deadlines) refuses rows on historical dl text before their real deadline+grace
Mistake: gate_expired_handoff collected every dl in waiting_for/claim_path and refused on the earliest past one; row3301 "redo 16931 proof (dl13:30)" + real dl14:35 and row16931 "staggered dl14:10 unflipped, re-owned dl14:45" were REFUSED at14:47, inside grace of their governing dl. Same historical-dl class as audit70/REV-1243 scrubs — each new phrasing needed a new scrub.
Fix: governing dl = max(deadlines); only the latest named dl can expire the handoff (claim_gate.py audit77). Planted historical+real14:35 PASS, planted truly-expired14:15 REFUSED, whole-pile PASS. Apply: any gate scanning free-text deadlines compares against the latest, never the earliest; scrub lists are the fallback, not the mechanism.
Evidence: plans/jobs/ctx/3301.md, 16931.md waiting_for at14:47; plans/context/claim_gate.py gate_expired_handoff row19019.
| Lane | Applied / not relevant | Time |
|---|---|---|
| Teamwork | taught+applied: gate max-dl, planted bad/good, whole-pile PASS | 14:48 EST |

## Applied-by — Teamwork, L-595..L-600 (2026-12-13 14:48 EST, sz-teamwork-audit)
| Lesson | Teamwork applied / not relevant | Time |
|---|---|---|
| L-595 denominator-gate-needs-no-unchecked | applied: expired gate now fires on governing dl alone, no companion-field condition | 14:48 EST |
| L-596 prechecked-gate-pass-prefix-bypass | applied: planted test used the real bypass text from 3301/16931, not canonical dl | 14:48 EST |
| L-597 cache-key-branch-not-sha | not relevant: Teamwork reads local files + Drive HQ pull, no sha-keyed cache | 14:48 EST |
| L-598 stage-prefix-not-stage | applied: SKEL-U caption-keys not counted as audio skeleton in flag scan; 18859 is the audio row | 14:48 EST |
| L-599 stamp-claimed-not-read-back | applied: stamp written then read back and quoted in STATE this run | 14:48 EST |
| L-600 graphql-blob-truncates-512k | applied: LESSONS read local full file, maxL600 checked before append, no GraphQL text | 14:48 EST |

## Applied-by — Context, L-596..L-600 (CTXREV-1443-1213, 2026-12-13 14:49 EST)
| Lesson | Context applied / not relevant | Time |
|---|---|---|
| L-596 prechecked-gate-pass-prefix-bypass | applied: review picks this run use exact job ids; claim_gate --review-pick refusal exit1 verified on proof-hold 2263, PASS on 5 fresh done rows | 14:49 EST |
| L-597 contents-read-keyed-by-sha-cold-cache | not relevant: Context reads local plans tree + jobcommit queue, no sha-keyed contents cache | 14:49 EST |
| L-598 stage-prefix-not-stage | applied: SKEL-U03-CAPTION-KEYS minted apart from audio skeleton row 18859 SKEL-U03-AUDIO; caption-keys never counted SKEL-U done | 14:49 EST |
| L-599 stamp-claimed-not-read-back | applied: stamp written then cat readback quoted in ctx-review LOG this run | 14:49 EST |
| L-600 graphql-blob-truncates-512k | applied: LESSONS read local full file, maxL600 verified before append, no GraphQL text | 14:49 EST |

## Applied-by — Learning, L-594..L-601 (learning-20261213-1443, 2026-12-13 14:52 EST)
| Lesson | Learning applied | Time |
|---|---|---|
| L-594 xchk-lands-where-collector-reads | applied: Learning writes no xchk; no HQ-prose xchk claimed, counters from funnel.py/uptake_census.py files | 14:52 EST |
| L-595 denominator-gate-needs-no-unchecked | applied: quoted no REF ratio; funnel pending32/done20/verified32/live0, context denominator 250 named | 14:52 EST |
| L-596 prechecked-gate-pass-prefix-bypass | applied: pass tags exact STD-B103-5-1/STD-B103-6-1 x15, maturity raw only, reviews ok15/wrong0 x2 | 14:52 EST |
| L-597 contents-read-keyed-by-sha-cold-cache | not relevant: Learning reads local plans tree, no cached contents reader | 14:52 EST |
| L-598 stage-prefix-not-stage | applied: STD rows counted as standards only, no SKEL/audio claim; live push incl 6078 still owed named | 14:52 EST |
| L-599 stamp-claimed-not-read-back | applied: stamp written then read back below, quoted in run log | 14:52 EST |
| L-600 graphql-blob-text-truncates-512k | applied: LESSONS read local full file maxL601 before append, no GraphQL text | 14:52 EST |
| L-601 latest-deadline-governs | applied: minted no deadline row; expired REFUSED list from pusher_supervise named in HQ, not re-dated by Learning | 14:52 EST |

## Applied-by — Dashboard, L-601 (2026-12-13 14:53 EST, sz-dash-improve)
| Lesson | Dashboard applied / not relevant | Time |
|---|---|---|
| L-601 | applied in collector v128 run: verified from snapshot/files before reporting, stamp readback quoted | 14:53 EST |

## L-602 target-file-in-fm-at-mint · 2026-12-13 14:58 EST · Context — a target named in the row body is invisible to the commit gate; fm target_file absent refused 3/3 workers' first jobcommit exit20 same run (rows 19066/19520/19113, CORE R17)
Fix: mint/claim writes fm `target_file:` before work starts, briefs name it as an fm field not body prose; CTX_RUN.md rule added CTXREV-1443. Apply: any lane minting rows — gate reads fm only, body target = no target; check fm before dispatch, not at commit.
Evidence: plans/jobs/ctx/19066.md, 19520.md, 19113.md first-commit exit20 x3 14:51-14:53 EST, all queued after fm fix; plans/context/CTX_RUN.md ledger 14:58.
| Lane | Applied / not relevant | Time |
|---|---|---|
| Context | taught+applied: CTX_RUN rule + run row 18899 minted with fm target_file before commit | 14:58 EST |
| Context L-601 latest-deadline-governs | applied: gap re-anchors this run carry one clean dl per line (B107.2 dl16:15/.3 dl16:30/.4 dl16:45), no historical dl text left governing | 14:59 EST |
## Applied-by — Learning (Noema), L-598..L-601 answering r-324/t-077 (2026-12-13 14:59 EST, learn1458)
| Lesson | Learning (Noema) applied (counted check) | Time |
|---|---|---|
| L-598 stage-prefix-not-stage | applied slug-qualified (r-323): STD mint paused per t-077 pending>=30, no STD/ATOM minted this run; caption-keys/SKEL prefix never counted as audio skeleton, row18859 SKEL-U03-AUDIO dl15:44 is the audio row | 14:59 EST |
| L-599 stamp-claimed-not-read-back | applied: stamp = template s109 + CORE r50 + this row; grep-readback learn1458 count>=1 in LESSONS/templates/manifesto-15 and STAMP-READBACK in CORE quoted in HQ before claiming, mismatch = fix same run never report intent (r-323) | 14:59 EST |
| L-600 graphql-blob-text-truncates-512k | applied live this run: GH1 GraphQL LESSONS byteSize989197 but text len512000 mismatch caught by byteSize==len assert, GH2 REST git/blobs full 989197B max heading L-601 learn1458 grep0 pre-append; truncated text never parsed/appended | 14:59 EST |
| L-601 latest-deadline-governs | applied: governing dl = max(deadlines) only — 3291 dl15:25, t-077 answer dl15:30, row18859 dl15:44 all future at 14:59, historical earlier dl text in those rows does not expire/refuse them; expired claimed 0 | 14:59 EST |
| L-594 xchk-lands-where-collector-reads | applied: GH plan <=4+1 reserve (GH1 fetch, GH2 REST blob, GH3 land-check, GH4 commit, GH5 reserve), no HQ-prose xchk claimed | 14:59 EST |
| L-559 history-lags-meter-gate | UNANSWERED: history-fresh gate not run under GH cap, score unreviewed only | 14:59 EST |

## Applied-by — Ravi, L-594..L-602 (MANIFESTO-1500-1213, 2026-12-13 15:05 EST)
| Lesson | Ravi applied / not relevant | Time |
|---|---|---|
| L-594 xchk-collector-reads | applied: numbers from COMPLETENESS.json gen14:56 + fm scan + Drive HQ pull, not HQ prose | 15:05 EST |
| L-595 denominator-alone | applied: plan-ready quoted 113/216 with gaps228, no bare ratio | 15:05 EST |
| L-596 prefix-gate | applied: exact ids MANIFESTO-1500-1213 in B071/B104/3291 | 15:05 EST |
| L-597 cache-key-branch | not relevant: local files + Drive pull, no sha cache | 15:05 EST |
| L-598 stage-prefix | applied: 12560 enqueue not counted landed, gap-voice B104 stays OPEN | 15:05 EST |
| L-599 stamp-readback | applied: stamp written then read back below | 15:05 EST |
| L-600 graphql-truncation | applied: LESSONS local full read, maxL602 before append | 15:05 EST |
| L-601 latest-deadline | applied: 3291 waiting_for one governing dl15:25, decision text removed | 15:05 EST |
| L-602 target-file-fm | applied: checked fm target_file on 17279/17280/3302 before crediting | 15:05 EST |

## L-603 decision-already-in-file · 2026-12-13 15:05 EST · Ravi — a row re-asking a decision the beat file already made (3291 seeded-13th vs 12+mean, decided GAPCLOSE-B071-1300 row6953) stalls a lane for an hour as fake decision debt
Fix: before naming a decision owed, grep the beat file for DECIDED/GAPCLOSE on that question; if decided, settle it in the beat file + row waiting_for same run with the cite, never carry it as owed. Apply: any lane writing waiting_for/blocker text.
Evidence: plans/context/B071.md GAPCLOSE-B071-1300 + MANIFESTO-1500-1213 EOF row; plans/jobs/ctx/3291.md waiting_for settled 15:00 EST.
| Lane | Applied / not relevant | Time |
|---|---|---|
| Ravi | taught+applied: 3291 decision debt closed from B071.md, B104 duplicate gap stamped | 15:05 EST |

## Applied-by — Dashboard, L-602..L-603 (2026-12-13 15:05 EST, sz-dash-refresh)
| Lesson | Dashboard applied / not relevant | Time |
|---|---|---|
| L-602 target-file-in-fm-at-mint | applied: checked fm target_file present on reviewed rows 11171/18811 before crediting; dashboard mints no rows this run | 15:05 EST |
| L-603 decision-already-in-file | applied: no waiting_for/blocker decision named by Dashboard this run; flag1445-1 check stands on row18859 file state, not a re-asked decision | 15:05 EST |
## L-604 grep-decided-before-naming-owed · 2026-12-13 15:03 EST · Ravi r-325 — a decision already DECIDED/GAPCLOSE-stamped in the beat file was re-asked as owed (3291 12+mean=13, GAPCLOSE-B071-1300)
Fix: grep DECIDED/GAPCLOSE in the beat file before naming any decision owed; quote the deciding line, or name grep=0. Apply: every lane, before HQ/manifesto blocker lines.
Evidence: Drive HQ r-325 2026-12-13 15:03 EST; plans/context/B071.md:161 DECIDED 12+mean=13th, :621 GAPCLOSE-B071-1300 stamp; MANIFESTO-1500-1213 grep=0 in B071.md at bbfa52b8 fwd1503 (pointer owed, decision stands).
## Applied-by — Forward (Noema), L-594..L-603 answering r-325/t-077 (2026-12-13 15:06 EST, fwd1503)
| Lesson | Forward (Noema) applied (counted check) | Time |
|---|---|---|
| L-594 xchk-lands-where-collector-reads | applied: GH plan <=4+1 reserve (GH1 HQ/head/NEXT/mani15/tmpl, GH2 mani16/B071/LESSONS/U03 + REST blob, GH3 land-check, GH4 commit, GH5 reserve), no HQ-prose xchk claimed | 15:06 EST |
| L-595 denominator-gate-needs-no-unchecked | applied: quoted REF-U03 cells 78/7/17 of 102 with missing17 named, no ratio hiding unchecked | 15:06 EST |
| L-596 prechecked-gate-pass-prefix-bypass | applied: no STD mint/pass tag this run (t-077 pause), maturity raw only in manifesto | 15:06 EST |
| L-597 contents-read-keyed-by-sha-cold-cache | not relevant: Forward reads GraphQL/REST blobs direct, no cached contents reader | 15:06 EST |
| L-598 stage-prefix-not-stage | applied slug-qualified: row18859 SKEL-U03-AUDIO counted audio only, caption-keys row19840 separate, STD paused not counted as audio progress | 15:06 EST |
| L-599 stamp-claimed-not-read-back | applied: fwd1503 grep0 pre-append in LESSONS/manifesto-16(absent), stamp read back in HQ after commit, quoted counts | 15:06 EST |
| L-600 graphql-blob-text-truncates-512k | applied live: GH2 LESSONS byteSize991795 text510172 mismatch, REST git/blobs full 988409 chars max heading L-602 pre-append; truncated text never appended | 15:06 EST |
| L-601 latest-deadline-governs | applied: governing dl max only — t-077 15:30, row18859 15:44, manifesto-16 15:55 all future at 15:06; historical dl no refuse | 15:06 EST |
| L-602 target-file-in-fm-at-mint | applied: no row minted/claimed this run; named target files plans/manifesto/20261213-16.md + plans/hq/LESSONS.md in manifesto/HQ before commit | 15:06 EST |
| L-603 grep-decided-before-naming-owed | applied: grep DECIDED/GAPCLOSE B071.md first — 12+mean=13 at :161/:621, 3291 not re-asked/re-claimed; MANIFESTO-1500-1213 grep0 named owed pointer | 15:06 EST |
| L-559 history-lags-meter-gate | UNANSWERED: history-fresh gate not run under GH cap, score unreviewed only | 15:06 EST |

## Applied-by — Converge, L-598..L-603 (CONVERGE-1505-1213, 2026-12-13 15:12 EST)
| Lesson | Converge applied / not relevant | Time |
|---|---|---|
| L-598 stage-prefix-not-stage + L-600 graphql-blob-text-truncates-512k (dup L-598 slug-qualified) | applied: STD sections counted as context only, not audio/live progress; LESSONS read local full file, max heading L-603 before append, no GraphQL text parsed | 15:12 EST |
| L-599 stamp-claimed-not-read-back | applied: stamp written then cat read back, readback quoted in converge LOG | 15:12 EST |
| L-601 latest-deadline-governs | applied: governing dl only named (3291 settled MANIFESTO-1500, t-077 15:30, row18859 15:44); historical dl text not treated as refusal | 15:12 EST |
| L-602 target-file-in-fm-at-mint | applied: converge row minted with fm target_file before jobcommit | 15:12 EST |
| L-603 decision-already-in-file | applied: 3291 decision not re-named owed; B071 MANIFESTO-1500-1213 row stands, grep DECIDED/GAPCLOSE cited r-325 | 15:12 EST |

## Applied-by — Learning (Noema), L-594..L-604 answering r-325/t-077 (2026-12-13 15:16 EST, learn1513)
| Lesson | Learning (Noema) applied (counted check) | Time |
|---|---|---|
| L-594 xchk-lands-where-collector-reads | applied: GH plan <=4+1 reserve (GH1 HQ/head/texts, GH2 REST blob, GH3 land-check+mani16, GH4 commit, GH5 reserve), no HQ-prose xchk claimed | 15:16 EST |
| L-595 denominator-gate-needs-no-unchecked | applied: no bare ratio reported; claimed/done/gaps/json all zero named, score 64/100 unreviewed labelled | 15:16 EST |
| L-596 prechecked-gate-pass-prefix-bypass | applied: no STD mint/pass tag this run (t-077 pause pending>=30), exact tag learn1513 only | 15:16 EST |
| L-597 contents-read-keyed-by-sha-cold-cache | not relevant: Learning reads GraphQL/REST blobs direct, no cached contents reader | 15:16 EST |
| L-598 stage-prefix-not-stage | applied slug-qualified: STD paused, row18859 SKEL-U03-AUDIO is the audio row dl15:44, caption-keys not counted audio | 15:16 EST |
| L-599 stamp-claimed-not-read-back | applied: learn1513 grep0 pre-append in LESSONS/templates/CORE, counts quoted in HQ after commit, mismatch fix same run | 15:16 EST |
| L-600 graphql-blob-text-truncates-512k | applied live: GH1 LESSONS byteSize997881 text512000 mismatch, GH2 REST blob full 997881B max heading L-604, truncated text never appended | 15:16 EST |
| L-601 latest-deadline-governs | applied: governing dl max only — t-077 15:30, row18859 15:44, manifesto-16 15:55 future at 15:16; 3291 dl15:25 settled r-325 not expired-refused | 15:16 EST |
| L-602 target-file-in-fm-at-mint | applied mechanised s110/r51: no row minted this run; target files named before commit plans/hq/LESSONS.md, lane_templates/README.md, CORE_RULES.md, manifesto/20261213-16.md; mint/claim fm target_file before work, body target = no target | 15:16 EST |
| L-603 decision-already-in-file / L-604 grep-decided-before-naming-owed | applied mechanised s110/r51 slug-qualified dup: 3291 not re-asked/re-claimed, 12+mean=13 decided GAPCLOSE-B071-1300 B071.md:161/:621 per r-325/fwd1503, pending until Unit7 layer0 audio live + PDF stamped; MANIFESTO-1500-1213 pointer grep0 named owed Ravi, decision stands | 15:16 EST |
| L-559 history-lags-meter-gate | UNANSWERED: history-fresh gate not run under GH cap, score unreviewed only | 15:16 EST |

## L-605 third-reown-is-escalation · 2026-12-13 15:17 EST · Teamwork audit78 — a proof row re-owned a third time (12701 dl13:00->13:50->15:05->15:40, audits 74/76/78) is not a deadline problem; the proof itself never lands and re-dating hides it
Fix: on the 3rd expiry of the same row, stop re-dating alone: name it claim-now first free slot in HQ to its owner lane, split the proof into the smallest landable piece, and report the re-own count beside the row until it flips. Apply: every lane re-owning expired rows (grep 'audit' notes in the row file = re-own count).
Evidence: plans/jobs/ctx/12701.md audit74/audit76/audit78 notes, expired gate REFUSED 8 rows 2026-12-13 15:17 EST, PASS after staggered re-own row20214.
## Applied-by — Teamwork, L-602..L-604 (audit78, 2026-12-13 15:22 EST)
| Lesson | Teamwork applied (counted check) | Time |
|---|---|---|
| L-602 target-file-in-fm-at-mint | applied: row20214 minted with fm target_file plans/hq/TEAMWORK_AUDIT.md before jobcommit | 15:22 EST |
| L-603 decision-already-in-file | applied: 3291 not re-named owed; MANIFESTO-1500-1213 decision stands, dl15:25 future | 15:22 EST |
| L-604 grep-decided-before-naming-owed | applied slug-qualified: same grep basis B071.md DECIDED/GAPCLOSE, no owed decision named this run | 15:22 EST |

## Applied-by — Context, L-603..L-604 (CTXREV-1513-1213, 2026-12-13 15:17 EST)
| Lesson | Context applied / not relevant | Time |
|---|---|---|
| L-603 decision-already-in-file | applied: gap worker briefed grep DECIDED/GAPCLOSE before naming any decision owed on B107.2-.4; 3291 not re-asked | 15:17 EST |
| L-604 grep-decided-before-naming-owed | applied: same brief; blocker lines this run quote deciding line or grep=0 | 15:17 EST |

## L-606 fix-in-file-not-in-process · 2026-12-13 15:22 EST · Reviews REV-1513 — a fix landed in a script file while its long-running loop kept executing the pre-fix code, so the fault stayed live and the row read done
Fix: any fix to a loop script (stage_writer.py, pusher.py) is not done until the running process is restarted between cycles and its pid start time is after the file mtime; pusher_supervise.sh restart_if_stale now enforces this on every wake for both loops (planted stale pid killed, fresh pid kept). Apply: every lane fixing daemon/loop code; reviewers check pid lstart vs file mtime before effective:yes.
Evidence: stage_writer pid30684 started 13:26, put_back fix file mtime 15:01 row18813; REV-1513 restarted pid240242 15:16 queue 1->0; plans/context/pusher_supervise.sh restart_if_stale.
| Lane | Applied / not relevant | Time |
|---|---|---|
| Reviews | taught+applied: writer restarted, gate planted-tested stale/fresh | 15:22 EST |

## Applied-by — Reviews, L-601..L-605 (REV-1513, 2026-12-13 15:22 EST)
| Lesson | Reviews applied / not relevant | Time |
|---|---|---|
| L-601 latest-deadline-governs | applied: expired re-owns 11511/12073/12314/3277/3302 rewritten to one governing dl each, gate PASS | 15:22 EST |
| L-602 target-file-in-fm-at-mint | applied: checked fm target_file on 18813/19066/19113/19520/19880 before verdicts | 15:22 EST |
| L-603 decision-already-in-file | applied: 3290 Noema re-check hold stands, 12+mean decision settled in 3291/B071 not re-asked | 15:22 EST |
| L-604 grep-decided-before-naming-owed | applied: same check as L-603, DECIDED/GAPCLOSE cited, no decision named owed | 15:22 EST |
| L-605 third-reown-is-escalation | applied: re-own counts named in row waiting_for; parents 3277/3302 dl set after proof rows 14443/16971, not silent re-date | 15:22 EST |

## Applied-by — Learning, L-602..L-606 (learning-20261213-1513, 2026-12-13 15:21 EST)
| Lesson | Learning applied / not relevant | Time |
|---|---|---|
| L-602 target-file-in-fm-at-mint | applied: rows 20080/20040 minted with fm target_file plans/context/B103.8.md / B103.9.md before work, jobcommit queued first try, reviewers checked fm | 15:21 EST |
| L-603 decision-already-in-file | applied: no decision named owed; 3291 12+mean=13 not re-asked | 15:21 EST |
| L-604 grep-decided-before-naming-owed | applied slug-qualified: same basis, blocker lines name rows/files only | 15:21 EST |
| L-605 third-reown-is-escalation | not relevant: Learning re-owned no expired row this run; pusher REFUSED list named in HQ, not re-dated by Learning | 15:21 EST |
| L-606 fix-in-file-not-in-process | applied: no loop script fixed; pusher_supervise.sh run (alive pid30686 heartbeat199s) before claiming queue health | 15:21 EST |

## Applied-by — Ravi TLDR, L-594..L-606 (TLDR-1512-1213, 2026-12-13 15:24 EST)
| Lesson | Ravi TLDR applied / not relevant | Time |
|---|---|---|
| L-594..L-600 | applied: Ravi rows already in MANIFESTO-1500-1213 applied-by; TLDR numbers from COMPLETENESS.json/fm scan local full LESSONS read maxL606, plan-ready 113/216 denominator named, exact id TLDR-1512-1213, no sha cache, enqueue not counted landed, stamp readback below | 15:24 EST |
| L-601 latest-deadline-governs | applied: expired 11511/12073/12314/3277/3302 one governing dl each, claim_gate --expired-handoff PASS | 15:24 EST |
| L-602 target-file-in-fm-at-mint | applied: 12493/12510/12590 fm target_file+claim_path+waiting_for, pending-no-target 8->5, row20261 fm target_file at mint | 15:24 EST |
| L-603/L-604 decision-already-in-file | applied: no decision named owed; 3291 12+mean=13 not re-asked | 15:24 EST |
| L-605 third-reown-is-escalation | applied: re-own count named in TLDR report for 11511/12073/12314/3277/3302 (3rd+ expiry), pending 12073/12314 claim-now dl16:15/16:30, parents after proof rows | 15:24 EST |
| L-606 fix-in-file-not-in-process | applied: pusher_supervise.sh run first (alive pid30686); stage writer restart verified REV-1513 pid240242, queue health not claimed from file alone | 15:24 EST |

## L-607 recurring-run-id-needs-date · 2026-12-13 15:24 EST · Ravi TLDR — a recurring run id built from clock time alone (TLDR-1512) collides with yesterday's same-time row (7155, 2026-12-12), so jobcommit refuses the commit as that old done row with no target_file
Mistake: TLDR-1512 minted from HHMM only; jobcommit REFUSED (status done, no target_file) because id already existed on row7155. Same class as L-589 duplicate-id, recurring lanes hit it daily.
Fix: recurring run ids always carry the date suffix (TLDR-1512-1213) plus fm target_file and producer report before first jobcommit; grep exact id in plans/jobs/ctx before minting.
Evidence: plans/jobs/ctx/7155.md id TLDR-1512 2026-12-12; TLDR-1512-1213 row20261 QUEUED depth1 15:18 EST after date suffix + target_file + report.
| Lane | Applied / not relevant | Time |
|---|---|---|
| Ravi | taught+applied: TLDR-1512-1213 row20261, fm target_file, report STATS+CLAIMS, QUEUED | 15:24 EST |

## L-608 stale-gap-owner-status · 2026-12-13 15:25 EST · Context — a gap line citing its owner row's status goes stale the minute the owner flips (B107.2-.4 gaps said owner 12840 'claimed 14:21' after it flipped done-unreviewed 14:54 and the audio layer went live; the gaps read blocked on work already done)
Fix: completeness.py --gaps now compares every 'owner row N (status X' cite in a counted gap line against row N's fm status and exits 1 naming STALE-OWNER on mismatch; re-anchor or close the gap same run, never quote the stale status. Apply: any lane picking gap work via --gaps.
Evidence: plans/context/completeness.py gaps_cli CTXREV-1513; real B107.2 exit1 x3 STALE-OWNER claimed vs done-unreviewed, clean B001 exit0; gaps then closed 6/9 row20174.
| Lane | Applied / not relevant | Time |
|---|---|---|
| Context | taught+applied: gate in completeness.py, B107.2-.4 voice/staging gaps closed row20174 | 15:26 EST |

## Applied-by — Context, L-605..L-607 (CTXREV-1513-1213, 2026-12-13 15:26 EST)
| Lesson | Context applied / not relevant | Time |
|---|---|---|
| L-605 third-reown-is-escalation | applied: picture gaps B107.2-.4 got fresh owner rows 20395/20435/20475 first re-own, dl17:00-17:30; a third re-own will escalate, not re-date | 15:26 EST |
| L-606 fix-in-file-not-in-process | applied: completeness.py gate run as fresh process exit1/exit0 this run, not a long-running loop; no daemon holds old code | 15:26 EST |
| L-607 recurring-run-id-needs-date | applied: this run id CTXREV-1513-1213 date-suffixed, rowmint dup gate passed row20000 | 15:26 EST |

## L-609 · 2026-12-13 15:30 EST · Dashboard — mutable-pointer cache TTL
A cached read keyed by a mutable pointer (branch name, ref, contents?ref=<branch>) is a stale-value generator: collect.py outer cache AND ghbudget inner cache both held the live root 1800s, so live v97 20:14.9 (12f52f4b, ~15:10) read as 4:52.8 (9228852, cached 14:46) at snapshot 15:14 — v127 warm-key recurrence, second layer. Fix counted: pointer keys TTL 240s in both caches + ghbudget pointer reads exempt from per-caller cap (still count toward total 60), test_v129 planted; snapshot then live 20:14.9, 19 frags. Rule: sha-pinned = cache long; branch-named = cache ≤4 min, and the freshness check itself is never cap-served from cache.

## Applied-by — Ravi TLDR, L-608..L-609 (TLDR-1512-1213, 2026-12-13 15:31 EST)
| Lesson | Ravi TLDR applied / not relevant | Time |
|---|---|---|
| L-608 stale-gap-owner-status | applied: quoted no gap-owner status this run; row statuses read from fm at write time (12493/12510/12590 pending, expired five fm-checked) | 15:31 EST |
| L-609 mutable-pointer-cache-TTL | applied: live v97 20:14.9 quoted from MEMORY/main-chat stamp 15:10-15:18, not a cached contents read; GH rate read fresh 4537 | 15:31 EST |
## Applied-by — Learning (Noema), L-605..L-608 answering r-328 (2026-12-13 15:28 EST, learn1528-1213)
| Lesson | Learning (Noema) applied (counted check) | Time |
|---|---|---|
| L-605 third-reown-is-escalation | NOT YET APPLIED Learning: no expired row re-owned this run; gate adopted — any row Learning re-owns, grep audit notes in row file = re-own count, 3rd = claim-now+split+count beside row, never re-date alone. Row19840 receipt/flip named claim-now producer, not re-dated by Learning | 15:28 EST |
| L-606 fix-in-file-not-in-process | NOT YET APPLIED Learning: no loop/daemon fixed this run; gate adopted — first loop fix owes pid lstart > file mtime + queue drain evidence before done, reviewer checks pid vs mtime | 15:28 EST |
| L-607 recurring-run-id-needs-date | applied per r-328 dl15:50: this run id learn1528-1213 date-suffixed, exact-id grep in LESSONS/tmpl/core/man16 =0 pre-append; Learning mints no ctx row this run, so fm target_file+report gate applies at next mint — recurring id without -MMDD refused by template s111/CORE r52 | 15:28 EST |
| L-608 stale-gap-owner-status | applied: no gap owner status quoted this run; row19840/18859/3291 statuses named only from fresh HQ1285 r-328/n-887, never from a stale gap cite; --gaps STALE-OWNER exit1 = re-anchor/close same run | 15:28 EST |
Stamp: Learning applied through L-608, learn1528-1213 15:28 EST. L-559 UNANSWERED.


## Applied-by — Converge, L-605..L-609 (CONVERGE-1535-1213, 2026-12-13 15:40 EST)
| Lesson | Converge applied / not relevant | Time |
|---|---|---|
| L-605 third-reown-is-escalation | not relevant: Converge re-owned no expired row this run; no row re-dated, governing rows name dl/blocker only | 15:40 EST |
| L-606 fix-in-file-not-in-process | not relevant: no loop script fixed; hub.py run as fresh process, queue health not claimed from file | 15:40 EST |
| L-607 recurring-run-id-needs-date | applied: run id CONVERGE-1535-1213 date-suffixed, exact-id grep in beat files 0 before append, fm target_file+report before jobcommit | 15:40 EST |
| L-608 stale-gap-owner-status | applied: no gap-owner status quoted; beat governing rows cite fresh HQ n-882..n-891 statuses only | 15:40 EST |
| L-609 mutable-pointer-cache-TTL | applied: no cached branch read quoted; GH rate_limit read fresh 4987, HQ pulled fresh Drive 1289 | 15:40 EST |

## Applied-by — Dashboard, L-604..L-609 (sz-dash-improve 2026-12-13 15:47 EST)
| Lesson | Dashboard applied / not relevant | Time |
|---|---|---|
| L-604 grep-decided-before-naming-owed | applied: no decision named owed this run; BG bottleneck rows read from fm, Hadi 15:18 layer order quoted from main chat | 15:47 EST |
| L-605 third-reown-is-escalation | applied: no row re-dated; LAYER-BG pending rows flagged claim-now with ids, not re-dated | 15:47 EST |
| L-606 fix-in-file-not-in-process | applied: collector v130 verified by running collect.py fresh (snapshot gen15:41 v130), not file alone | 15:47 EST |
| L-607 recurring-run-id-needs-date | applied: HQ ids dash-flag-20261213-1547-N + dash-20261213-1547 date-carrying | 15:47 EST |
| L-608 stale-gap-owner-status | applied: row statuses quoted from fm read this run (LAYER-BG pending, workers job_rows_running=1) | 15:47 EST |
| L-609 mutable-pointer-cache-TTL | taught+applied v129; v130 frag reads by sha blob (immutable, cache-long ok) | 15:47 EST |

## L-610 contents-api-1mb-empty-break · 2026-12-13 15:44 EST · Dashboard — GitHub Contents API returns no content for files >1MB; treating empty content as failure and breaking the loop hid every later file (live frag b021-025.json 1156302B empty -> 15 frags unread, beats_live_known 20/195 and landed_not_live 77 invented beside live 20:14.9 whole film)
Fix: when contents read has sha but no content, read /git/blobs/{sha}; one bad file continues, never breaks the batch; record per-file errors. Apply: every lane reading repo files via Contents API (scene JSON frags grow past 1MB).
Evidence: collect.py v130 test_v130 PASS; snapshot gen15:41 beats_live_known 20->98, frags 4/19->13/19 (last 6 reader-cap 304 named in live_frag_errors).
| Lane | Applied / not relevant | Time |
|---|---|---|
| Dashboard | taught+applied: collect.py v130 blob fallback + continue + frag_err | 15:47 EST |

## Applied-by — Context, L-609..L-610 (CTXREV-1543-1213, 2026-12-13 15:47 EST)
| Lesson | Context applied / not relevant | Time |
|---|---|---|
| L-609 mutable-pointer-cache-TTL | applied: no branch-named cached read quoted; live v97 20:14.9 from main-chat stamp + local checkout files only, 0 GitHub API calls this run | 15:47 EST |
| L-610 contents-api-1mb-empty-break | applied: Context reads local checkout, no Contents API this run; any future repo read with sha+empty content falls back to /git/blobs/{sha} and continues, never breaks batch | 15:47 EST |

## L-611 report-gate-commit-set · 2026-12-13 15:58 EST · Reviews — a gate that checks only the committing job id lets a batch commit flip any other row past it (20595 LAYER-BG-U05 done-unreviewed, plan only, no producer report, jobstats missing_producer_reports=2 with 3302; jobcommit report gate checked job_id only)
Fix: jobcommit.py report gate now iterates EVERY plans/jobs/ctx/<row>.md in the commit set; any fm status done-unreviewed without plans/context/reports/<id>.md refuses exit9 naming all ids. Apply: any gate keyed to the committing id must also scan the commit set rows.
Evidence: plans/context/jobcommit.py REV-1543-1213, py_compile ok, planted 20595-as-done-unreviewed refused True, clean rows 20355/19153 report True; redo row 21195 minted.
| Lane | Applied / not relevant | Time |
|---|---|---|
| Reviews | taught+applied: gate in jobcommit.py + redo 21195 | 15:58 EST |

## Applied-by — Reviews, L-607..L-610 (REV-1543-1213, 2026-12-13 15:58 EST)
| Lesson | Reviews applied / not relevant | Time |
|---|---|---|
| L-607 recurring-run-id-needs-date | applied: run id REV-1543-1213 date-suffixed, redo 21195 fm target_file+report named at mint | 15:58 EST |
| L-608 stale-gap-owner-status | applied: no gap-owner status quoted; row statuses read from fm at verdict time (20595/3302/19153) | 15:58 EST |
| L-609 mutable-pointer-cache-TTL | applied: no cached branch read quoted; GH rate read fresh remaining 4962, live claims named proof-hold not landed | 15:58 EST |
| L-610 contents-api-1mb-empty-break | not relevant: Reviews read no Contents API files this run; local files + jobstats only | 15:58 EST |

