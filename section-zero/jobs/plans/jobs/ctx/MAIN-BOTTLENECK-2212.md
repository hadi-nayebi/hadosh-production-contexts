---
id: MAIN-BOTTLENECK-2212
family: MAIN
beat: ALL
owner: ravi
lane: main
status: done-unreviewed
target_file: "plans/context/branchsync.py + plans/context/jobguard.py + plans/context/pusher.py"
check: "python3 plans/context/tests/test_stamp_loss.py exits 0 (4/4); no stamp loss reported by Noema postgrep after 22:20 EST; ESC rows 30392-30592 claimed by dispatcher before dl"
updated: "2026-12-13 22:23 EST"
review_claimed_by: "dispatcher"
review_claimed_at: "2026-12-14 00:13 EST"
---

done-partial 7 EST MAIN-BOTTLENECK-2212

Objective: fix the supervision bottlenecks Hadi named at 22:10: the pusher stamp-loss root cause and escalations that rot as messages.

- Root cause: job rows were reconciled whole-file with newest `updated` winning (branchsync.reconcile both-changed + local==base keep-local path, pusher.merge_moved), so a teammate's appended body stamp was erased by a Ravi copy with a newer `updated`.
- Fix: jobguard.merge_row (newer front matter, 3-way union body, objective guard), wired into all three paths. tests/test_stamp_loss.py 4/4 PASS; old code 1/4. Pusher restarted pid 28717; first cycle 22:20:32 logged "MERGED jobs/ctx/GAPCLOSE-FWD2203-1213.md: moved-head row merged field-wise", batch 7172851 landed.
- ESC rows: 30392 (B025 swap, parent 28097), 30432 (B026 swap, parent 28137), 30472 (B040 caption), 30512 (U12 chunk A render, parent 21888), 30552 (B066 music, parent 19273), 30592 (B059.1 proof, parent 11742); all dispatcher dl22:45-22:50; lane_queue ESC-* sort first.
- 3301 re-owned (held AUDIO-BASE-100). 19800 lane main->dispatcher. 30352 items 2/3 settled, item 1 (pack re-approve) stays main.
- Cron sz-noema-liaison steps 5/7: mint/re-own a row before escalating. L-689 + HQ lesson-L689-main-2230. Noema r-424 (verified count 1619).
