# REV-U4-BEAT-TIMING-AUDIT (Dec 26 2026)

Verdict: right way, no must-fix. Evidence: census.py/census.log,
known-bad/run re-run logs beside this file (scratch copy under
cpulock, diff-empty, beats/events/named CSVs byte-identical).

Critical list covered:
- Known-bad re-run diff-empty: late-finish LATE-FINISH, lands-on
  LANDS-ON-WORD, before LANDS-BEFORE-WORD, NaN/bool/settle-before-
  first NONFINITE, beat overrun/early SPEECH-OVERRUN, silent
  NO-SPEECH, NaN margin NONFINITE, lowercase/duplicate/synonym
  near-miss named, all through classify()+judge(). Locked Unit 3
  reference beats 17 PASS 17, end_margin min 5.2, same beat judge;
  named-event reference scope stated as synthetic control.
- Census re-derived from CSVs (census.log): beats 13 PASS 13,
  allotted sum 1962, speech sum 1484.1, pause sum 477.9, words sum
  180, onset_off 2.1..11.4, end_margin 22.5..51.4, pause-heavy 0;
  events 956 entrance 446 exit 508 camera-segment 2, speech 631
  pause 325, outside 0; named 11 LANDS-ON-WORD 3
  LANDS-BEFORE-WORD 7 LATE-FINISH 1 (Photo rim settle 718 vs
  word_end 717). Beat census source 15 judged 13 named 2 (Unit 3
  duplicates B035.1/B036); events source 956 judged 956.
- Decisions (1)-(5) verified in U4-GEN-INPUTS task text; its
  depends_on includes U4-BEAT-TIMING-AUDIT. Named limits accepted
  on builder evidence (speech span first-to-last hop, word end =
  next onset, settle basis proxy, named rows exact representatives,
  grow/move timed only for named rows, Unit 3 reference beat judge
  only). Every named word's next word is in the same beat
  (census.log wordpos), so no word_end crosses a beat boundary.
- Unseen-spelling census: beat ids in takes/Cues/Words Unit 4
  outside B036-B048 count_outside 0; takes == EXPECTED exactly.
  Reviewer plants builder did not contain: judge_beat string onset
  and judge_named string settle raise TypeError; settle==word_end
  LANDS-ON-WORD; onset/margin 0 PASS; words 0.5 PASS; classify B36
  and cut other unnamed, B049/entrances/Entrance/B040.1 near-miss
  named. Drawn f1 968 / last 906 have no entrance/exit transition
  event by construction.

Archive: 3 rows, archive_report.py --check rc 0, lesson folded into
worker_research same hour.
