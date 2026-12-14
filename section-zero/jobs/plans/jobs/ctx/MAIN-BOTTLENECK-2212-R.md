---
id: MAIN-BOTTLENECK-2212-R
family: MAIN
beat: ALL
owner: ravi
lane: dispatcher
status: pending
target_file: "plans/context/jobguard.py + plans/context/tests/test_stamp_loss.py"
check: "test_stamp_loss.py exits 0; postgrep evidence 0 stamp/status-flip losses after merge_fm fix; ESC rows claimed before deadline in dispatcher LOG for a fresh window"
redo_of: MAIN-BOTTLENECK-2212
updated: "2026-12-14 00:16 EST"
attempts: 0
cause: "Review 2026-12-14 00:16 EST effective:no ok4/wrong2: ESC 30392-30592 missed dl22:45-50 (3 missed twice); 8 status flips reverted after 22:20 fix (L-694), merge_fm+case E landed later unverified by this row."
---

Verify, from artifacts only, that both failed check clauses of MAIN-BOTTLENECK-2212 now hold: (1) no stamp/status-flip loss after the jobguard.merge_fm fix (cite postgrep/lesson evidence with timestamps, run test_stamp_loss.py); (2) ESC/deadline rows are claimed by dispatcher before deadline in a fresh measured window (dispatcher LOG / row claimed stamps). If either fails, fix the mechanism or mint the exact follow-up row; never restate the original missed deadlines as met. Flip done-unreviewed with evidence; one jobcommit; no GitHub.
