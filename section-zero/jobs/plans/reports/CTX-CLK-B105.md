# CTX-CLK-B105 main0405 review 2026-12-13 04:20 EST
STATS claimed=1 flipped=0 gaps_closed=0 json_writes=0 status=pending
CLAIMS see worker verdict below (unique claims, duplicates, producer-report stated per r-248)

# w1978 — row 1978 CTX-CLK-B105 beat B105 (worker main0405, local only)

## STATS
- Sources: src/r1978.txt 25 lines; src/B105.txt 303 lines. No GitHub/HQ used.
- Job: r1978.txt:2-13 id CTX-CLK-B105, row 1978, beat B105, status pending, report: (empty, L11), target plans/context/B105.md. Objective/done-when r1978.txt:19: >=3 `pass: CTX-CLK-B105` rows under ## CLOCK and >=1 GAPS line closed or opened with src.
- Producer attempts: r1978.txt:21 (03:07), :23 (04:22, sourced_bullets=6), :25 (04:33); all gaps_closed=0, close_line=0, plan_ready=no, json_writes=0, status pending per t-009 (r1978.txt:23: done-unreviewed only with closed gap line id, else pending-redo). Producer report: NONE — report field empty (r1978.txt:11); only embedded counts B105.txt:118 and B105.txt:134.
- Section counts (`pass: CTX-CLK-B105`): total grep = 16 (B105.txt:78-81, 110-115, 123-128). BUT original ## CLOCK B105.txt:14-16 = 0 such rows (1 bullet L15, pass CTX-CLK-B051-B109); ### CTX-CLK-B105 under ## HADI L77-83 = 4; # Row 1978 patch L109-118 = 6; ## CLOCK patch L120-134 = 6. ## GAPS B105.txt:219-222 = 2 bullets, 0 CTX-CLK-B105 rows (both REVIEW_1710).
- GAPS criterion in substance: B105.txt:81 GAP OPENED with src B105.md:19,15,42; B105.txt:114-115 film-offset/-40dB gaps OPEN with src; B105.txt:117,130,133 state gaps remain OPEN, gaps_closed=0. None sits under ## GAPS (L219).
- Duplicates: 16 pass rows, 15 unique exact lines, 13 unique claim names. Exact duplicate: B105.txt:110 = B105.txt:123 (cut_voice_window). Near-duplicates across 0420/0430 patches: rms_minus35_scan L111/L124, neighbour_gap_next L113/L127, film/wording L114-115 vs L128; 03:10 rows L78-81 also restated later. Producer claim duplicates=0 (B105.txt:118) is false at file level.

## CLAIMS (5 unique, exact lines; arithmetic redone, internal src lines checked in snapshot; CLOCK.md itself not in src/, so its L94/167/168/177 cites are unverifiable here)
1. OK — B105.txt:110 cut voice 713.38-718.90, 718.90-713.38=5.52s, src CLOCK.md:167. Corroborated B105.txt:15 (713.38-718.90). Exact-duplicated at B105.txt:123.
2. OK with correction — B105.txt:111 RMS -35dB onset 713.63/offset 718.96, span 5.33s, src CLOCK.md:167; correctly retracts B105.txt:78 "no -35/-40dB scan values" (that earlier claim is WRONG for -35dB). Corroborated B105.txt:42/EVENTS pace row RMS values.
3. OK — B105.txt:112 (+125) 713.63-713.38=0.25s, not >0.25s, ASR start retained, src CLOCK.md:94 (method cite unverifiable in snapshot).
4. OK — B105.txt:113 neighbour B106 voice 721.10, gap 721.10-718.90=2.20s, src CLOCK.md:168; B105.txt:127 adds 721.10-720.233=0.867s after segment end, arithmetic correct.
5. OK — B105.txt:126 onset offset 713.380-712.700=0.680s = voice_start 0.68, segment end 712.700+7.533=720.233, tail 720.233-718.90=1.333s, src B105.md:33,35; snapshot B105.txt:33 (712.700/713.380) and :35 (7.533s/0.68) confirm exactly.
- Extra/stale: B105.txt:114/128 film-offset uncomputable src B105.txt:19 (not in live video) was honest then, but later EVENTS/ASSETS rows in same snapshot give staging live beat/voice times, so film offset is no longer simply absent; -40dB also later measured in EVENTS pace row. Do not close on stale absence without reconciling.

## VERDICT
- Flip: NO — stay pending. Substance exists (16 rows, gap opened with src) but done-when as written fails on placement: 0 rows under ## CLOCK (B105.txt:14) and 0 CLK gap lines under ## GAPS (B105.txt:219); gaps_closed=0/close_line=0 and empty report (r1978.txt:11,21-25) also bar done-unreviewed under t-009.
- Exact fix: consolidate >=3 unique (deduped) CTX-CLK-B105 rows into ## CLOCK at B105.txt:14 (e.g. L110,111,126, deleting exact dup L123 and one of each near-dup pair L111/124, L113/127), add/move 1 opened-or-closed gap line with src under ## GAPS B105.txt:219 (film-offset/-40dB, reconciled with later staging/-40dB rows, or a CLOSE_LINE id if closed), fill report: in job file, then re-review for flip.
- Counts: sourced>=5 verified internally, wrong=1 (B105.txt:78 -35dB-absent, later corrected L111), duplicates>=1 exact + >=3 near, gaps_closed=0, gaps_opened>=1 (misplaced), json_writes=0.
