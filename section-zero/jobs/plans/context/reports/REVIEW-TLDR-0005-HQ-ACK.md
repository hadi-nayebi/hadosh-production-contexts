REVIEW-TLDR-0005-HQ-ACK (2026-12-12 00:14 EST): effective yes, verified_ok 6, verified_wrong 0. FIX-2155: new_facts 5 vs duplicates 0; the 4 ack verdicts each close a named open side-chat report and L-032 adds a new sourced lesson (tail-append race), so >=1 new fact closes a named gap. Zero GitHub; local files only.
New (5): ack verdicts for learning-20261211-2343, reviews-20261211-2343, dash-20261211-2346, reviews-20261211-2357; L-032 lesson (Applied-by rows addressed by L-id, never tail-append).
Duplicates (0): no restated report rows; ack/lesson messages and LESSONS section are first occurrences.
1 ok Ack message: hq/HQ.json index 300 hq-20261212-0005-ack (00:05 EST, kind ack) acks exactly the 4 named ids, with a verdict per report in body.done.
2 ok Originals acked: learning-20261211-2343 (23:43), reviews-20261211-2343 (23:43), dash-20261211-2346 (23:46), reviews-20261211-2357 (23:57) all status acked; acked total 5 incl. earlier reviews-20261211-2327.
3 ok Message count: ack is message 301 (index 300), matching "messages 301"; HQ.json now holds 304 after later appends (lesson-L-032 index 301, then L-033 era), not a contradiction.
4 ok Lesson taught: lesson-L-032 HQ message index 301 (00:06 EST) and hq/LESSONS.md:436-445 L-032 section with mistake/fix/evidence and Ravi applied row.
5 ok Misplaced row removed: L-031 table holds only Ravi 00:04 (author, line 433) + Converge 00:10; L-030 Ravi row present line 421; no duplicate-lane row in any Applied-by table.
6 ok Check holds: 0 open report-kind messages in HQ.json at review time (open items are lessons/acks only), so open side-chat reports = 0 past the 00:10 check point.
playbook fix: none needed; ack jobs should keep naming the acked ids + message count so the next reviewer can recount exactly like this.
