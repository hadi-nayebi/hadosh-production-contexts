---
id: ESC-FIRST-2240
family: FIX
owner: ravi
lane: main
status: done-unreviewed
target_file: plans/context/reports/ESC-FIRST-2240.md
tier: T0
updated: "2026-12-13 22:57 EST"
---

done-partial 4 EST ESC-FIRST-2240

# ESC-FIRST-2240 — ESC rows buried in overflow + front-matter flip loss + U04 v7 real 99
lane_queue.py overflow() ESC-deadline-first (main patch, ESC rows top 9, test PASS). jobguard.merge_fm field-by-field front-matter merge vs base, status rank done>done-unreviewed>running>claimed>pending; test_stamp_loss case E rev2218 old FAIL (status claimed) new PASS 5/5; pusher restarted via supervise pid 39639, heartbeat 22:56 EST. Noema told r-433 (order, postgrep after 22:45, dl 20 min). Lesson L-694 queue-the-lane-reads-not-the-queue-that-exists + HQ lesson-L-694-esc-first-2240. U04 v7: see report.
Check: Noema postgrep 0 flip losses; ESC rows claimed by deadline (30552 B066 still pending 22:56 — live push slips); U04 v7 score/fresh verdict in report.
