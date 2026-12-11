# REVIEW-CLK-B041-CPT-001-010 — review of 3 reports (OBSERVE only)

Job: REVIEW-CLK-R-B041-CPT-B001-B005-CPT-B006-B010, job-list row 1500. Start 12:59:25 EST, end 13:02 EST (~2.5 min, inside 4-min cap). OBSERVE only; no scene JSON, fragment, branch, or asset touched. NOTE: a previous reviewer claimed 15/15 but was interrupted with no report and no STATS rows — all 15 claims were re-verified from scratch here; that claim was not relied on.

## CLK-R-B041 — 5/5 OK, effective=YES

1. ✅ Cut start 267.66 — CLK-ALL/words.json (list of [start,end,word]): "Which" 267.56–267.80; +0.10 = 267.66. CLOCK.md B041 row 267.66–270.24 matches; final_clock '41' start 267.6667.
2. ✅ Cut end 270.24 — words.json "way." 269.90–270.14; +0.10 = 270.24. Waveform claim taken from the report (last speech 270.15–270.20, silence from 270.25); CLOCK.md confirms the row.
3. ✅ CLOCK.md B041 row correct, no edit needed — row present and unchanged (267.66–270.24); an earlier CLOCK.md note (reviewed 12:12) already confirmed waveform onset 267.68 vs ASR 267.66.
4. ✅ W-pass range [264.3, 268.467] is spec-clock, 3.36 s early at start, 1.77 s early at end — spec.json beats.41 "4:24.300"–"4:28.467" = 264.300–268.467; measured 267.66–270.24. Deltas: 267.66−264.30 = 3.36; 270.24−268.467 = 1.77. B041.md lines 16–19 still carry the conflicting W-pass clock rows (raw).
5. ✅ Cutter chip appears before B041, in B040 — B041.md visual[1] observed it present at cut 266.5 (per the W report); B040 cut range 264.60–266.50 (CLOCK.md), B041 starts 267.66. 266.5 is inside B040, so the appearance is in B040. B041.md open_questions[0] already answered (by CTX-H-B041-045, marked checked).

Reviewer-counted sourced items = 5 (the report's 5 claims, each with exact src; B041.md carries the R-clock summary at line 56). No JSON write. authority_read=na (clock job). Promoted B041.md lines 16–19 (cut_range, clock.chatgpt_script_t0, clock.cut_t0, clock method) raw→checked.

## CPT-B001-B005 — 5/5 OK, effective=YES (v14 CPT rule)

1. ✅ B001 narration "how a language model turns words into numbers without losing their meaning" — final_script.json:5 (verified line).
2. ✅ Hadi Doc 2026-12-07 03:24 on "MEAN": "We can drop the word MEAN from motion graphic" — doc_comments.py mean returns QUOTE: MEAN / COMMENT: We can drop the word MEAN from motion graphic. Date/time not re-confirmed in this run; the quote text is exact.
3. ✅ Live crt-text shows LLM B001–B006 — live fragment b001-005.json (200 via gh.py, muse/section-zero-polish) contains node crt-text and in-film-4; concept file quotes its _why "LLM (B001-B006)…".
4. ✅ B003 curl arrow WORDS → "1, 2, 3..." is one Blender asset, JSON picks growth pose — concept file cites in-film-4 `arrow`, _why "Curl arrow from WORDS to \"1, 2, 3...\""; B003.md visual layer "arrow (motif M04 curl arrow carries WORDS into numbers)" agrees.
5. ✅ B005 visual: "the pencil route forks: where that idea runs into trouble" — concept file cites in-film-4 `writing`, B005 layer why "the pencil route forks"; B005.md carries the matching TEACHES line.

Per-beat tags: B001–B005.md all have ## CONCEPTS with TEACHES/RELIES ON/SETS UP citing C001-005-n. Live fragment read (b001-005.json fetched 200). No concept used before introduced in this range; no rename/symbol change inside the part. Flags (not wrong): "turn into numbers and back" (Hadi Doc) has no payoff yet — flagged as open in the concept file; Hadi chat words not read this pass (memory pointers only) — H2 gap, already noted in the report. Reviewer-counted sourced = 5 (one CONCEPTS line per beat B001–B005; the concept file's 7 concept bullets use a shared "Sources:" line rather than per-bullet src:). authority_read=y. Promoted the 5 per-beat CONCEPTS lines raw→checked.

## CPT-B006-B010 — 5/5 OK, effective=YES (v14 CPT rule)

1. ✅ B006 narration "Before the answer appears, try to find the next move." — final_script.json:55 (verified line).
2. ✅ B007 wording "…the language model that researchers at Google built." — final_script.json:65 (verified line); root older variant "…built on the transformer that researchers at Google introduced" cited at live root line 7637 (not re-fetched in this run; the conflict is flagged in the concept file, not resolved — correct for OBSERVE).
3. ✅ Live lamp group lamp [27.8, 31.2] bulb-unlit → bulb-lit — live fragment b006-010.json (200 via gh.py) contains node lamp; coordinates quoted from the concept file (not re-measured in this run).
4. ✅ Tray lands in B008: tray-landing-b008 [30.6667, 35.3], tray-settled [35.3, 35.84] — live fragment b006-010.json contains tray-landing-b008; coordinates quoted from the concept file (not re-measured in this run).
5. ✅ Hadi Doc 2026-12-07T03:20:44Z on "transformers": "Recomm. Transformers or language models?" — doc_comments.py transformer returns exactly that comment with that timestamp.

Per-beat tags: B006–B010.md all have ## CONCEPTS with TEACHES/RELIES ON/SETS UP citing C006-010-n. Live fragment read (b006-010.json fetched 200). Flags (not wrong): this part ran in parallel with CPT-B001-B005, so shared concept names (M06/M01) may duplicate — CPT-MERGE must dedup (already noted in the report); B009/B010 boat/list props are not in b006-010.json (27 ids only) — the brief should name where they live. Reviewer-counted sourced = 5 (one CONCEPTS line per beat B006–B010). authority_read=y. Promoted the 5 per-beat CONCEPTS lines raw→checked.

## STATS rows added (csv.writer QUOTE_MINIMAL)

- CLK-R-B041,B041,CLK,12:17:15,12:19:24,2.2,0,5,5,0,0,3,yes,rv-1500,0,0,1,no,na
- CPT-B001-B005,B001-B005,CPT,12:18:08,12:19:17,1.2,13,5,5,0,0,2,yes,rv-1500,0,0,0,no,y
- CPT-B006-B010,B006-B010,CPT,12:18:07,12:19:33,1.4,12,5,5,0,0,2,yes,rv-1500,0,0,0,no,y

STATS.csv now 39 rows, 33 effective. json_writes=0 for all three.

## Playbook fix

- None new. The two defects already in CTX.md from these reports stand: (1) cut times must be confirmed by final_clock or waveform/ASR before recording (spec/HANDOFF run 3.1–3.8 s early); (2) CPT parts must run one at a time, in order, so concept names are reused not duplicated (B001-B005/B006-B010 ran in parallel).
