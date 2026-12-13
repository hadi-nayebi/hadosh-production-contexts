# REF-U13-BUILD-0943 report — row 15068, 2026-12-13 09:51 EST

## STATS
- Locked lines 17 (B103..B104.6), words 310 recount exact; REF rows 17.
- Status partition: ok 0, missing_rows 17, mismatch_rows 0; missing_cells 36/136 (staging JSON+caption x17 + audio/ASR x17 + arrow-count x2), cells filled 100/136.
- Beat-file column: exact locked string found 17/17 in plans/context/<BEAT>.md at line 18, 0 drift, mismatches_fixed=0.
- PDF column: desc_v1.json P01-P18, panel balloon text concatenates to locked per beat (script-asserted); unit-13-storyboard-v1.pdf.
- JSON/audio: local work/alt-wt fragment b102-109.json only, no B103/B104 beats, 0 caption keys; no takes yet, TX-U13-LOCK row 12560 pending, desc times 5.1 syl/s estimates not ASR.
- Caption chars/s = panel chars / hold to next panel t0 desc_v1; worst B104.5 P17 20.6 FAIL, B103.2 P03 20.4 FAIL; PASS only B103/B103.1/B103.5, rest FLAG.
- Arrow-count from desc_v1 moves 15/17, B103/B104.4 per-word counts not stated = missing.
- gaps_closed=0 json_writes=0 plan_ready=no; curiosity PROPOSED appended plans/context/B103.5.md.

## CLAIMS
- plans/context/units/unit-13/REF.md line 1 totals match table rows and script counts.
- Every row carries locked text, beat path:line, panel, JSON key+caption, audio+ASR, caption chars/s, arrow-count or missing, status.
- 1-in-5 recount owed different worker (CORE R18); row done-unreviewed.
