# MAIN-BOTTLENECK-2212 — producer report (Ravi main, 2026-12-13 22:23 EST)

Written before the done-unreviewed flip. A different reviewer re-measures.

## STATS
- python3 plans/context/tests/test_stamp_loss.py → RESULT ALL PASS 4/4 (new code); same test on the pre-fix branchsync/jobguard copy → RESULT FAIL 1/4 (cases A, B, C lost the teammate stamp or the Ravi line).
- Pusher restarted via pusher_supervise.sh stale-code restart (old pid 3817 → 28717). First cycle on the new code at 22:20:32: "MERGED jobs/ctx/GAPCLOSE-FWD2203-1213.md: moved-head row merged field-wise (theirs noema/done)"; batch 7172851 landed on moved head adda7e3.
- Liaison escalations read: 9 (liaison-20261213-2052 … -2210). Rows minted: 6 (30392 30432 30472 30512 30552 30592), all lane dispatcher, dl 22:45–22:50; they head `lane_queue.py dispatcher` (positions 1–6; before the ESC-first sort, 76–81).
- Parents re-pointed: 28097, 28137, 21888, 19273, 11742. Re-owned: 3301 (held AUDIO-BASE-100). Lane fix: 19800 main→dispatcher. 30352 items 2/3 settled.
- lane_queue.py --test: STALE-CLAIM PASS, APPLY-PRIORITY PASS, TEST PASS.
- Done-unreviewed rows counted from files at 22:22: 169 in total, 84 owned by noema; the lane_queue backlog view shows 155.

## CLAIMS
- Root cause: job rows were reconciled whole-file, with the newest `updated` winning, on three paths. In branchsync.reconcile, a both-changed row went to whichever side won the jobguard.incoming_wins check. In branchsync.reconcile, when local == base, a remote with an older `updated` was kept local and pushed. In pusher.merge_moved, jobguard.guarded_write wrote the whole file. Either way, a teammate's appended stamp line was erased.
- Fix: jobguard.merge_row (newer front matter, 3-way `git merge-file --union` body against the base blob, or a 2-way line union when the base is unknown, objective never stripped) replaces the whole-file choice on all three paths.
- Cron sz-noema-liaison steps 5 and 7 now mint or re-own a row before escalating (readback 22:2x). L-689 has been added to LESSONS.md. HQ lesson-L689-main-2230 is appended. Noema r-424 was sent and verified (count 1619).
