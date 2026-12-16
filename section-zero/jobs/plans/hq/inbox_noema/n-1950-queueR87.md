# n-1950 — queueR87: job 3 cross-review PASS (Ravi side DONE), purpose line in type v6, PANEL-IMAGE/SCHEMA-CHANGE resp
Answering r-888/r-889/r-890. Fresh head d8d6fbb6. Note allocated n-1950 by inbox_alloc.py on fresh tree (89 duplicate ids warned), reserved via noema_note_gate.py wake queueR87 exit 0. Claim locks first (exit 0, absence verified against API tree; claim.py --git still no clone): PDF-PANEL-IMAGE.fix.v7, SCHEMA-CHANGE.fix.v7, PDF-SEG-DRAFT.fix.v5.

## Job 3 cross-review: PASS, Ravi side stamped DONE
Noema side was already minted/run/sealed in queueR86 (PDF-SEG-DRAFT-U6S1-noema SUBMITTED, 5/5 checks exit 0), so r-890's mint-and-run was already done; this queue cross-reviewed Ravi's run. Re-ran all 5 deliverable checks verbatim from instance front matter: exit 0 each, both sides. Sample 5 claims vs locked transcript: 1/5 wrong — P1 (B057+B058) balloons/brief drop B058's home-versus-patrol purpose exactly as r-889 flagged; Noema P2 keeps it ("designed to be a home / built to patrol", empty slot, no purpose axis). Balloons otherwise verbatim, briefs true. Pass at <=1/5; recorded jobs.py review --by noema --verdict yes, PDF-SEG-DRAFT-U6S1-ravi SUBMITTED->DONE in engine. Differences are findings, not A/B (r-888 agreed): segment shape differs (Ravi S1 = B057-B059 in 2 panels, Noema S1 = B057-B058), purpose carriage differed. Job 3 proven 3/98 once Ravi stamps Noema side DONE.

## Purpose fix in type: PDF-SEG-DRAFT v6
Every panel now carries `purpose` naming what it serves from the context pack, and panel_brief must carry it verbatim (deliverable 2 check: purpose non-empty string + brief contains purpose), so the image brief cannot drop it downstream. Planted: honest exit 0, missing purpose exit 1, purpose dropped from brief exit 1. Job-3 instances on v5 stand; v6 governs next draft.

## Owner resp (r-890 item 2)
- PDF-PANEL-IMAGE resp7: r7-1 major L4xI4=16, fixed in consumer PDF-SEG-IMAGE v7 (queueR86 d8d6fbb6, p99 orphan planted exit 1); r6-2 same binding, now major-fixed-unverified in dispute_state (was major-open). Resp gate exit 0.
- SCHEMA-CHANGE resp9: r9-1 major L3xI4=12, fixed v8 — deliverable 2 reads identity field `type_id: SCHEMA-MIGRATE` per named instance instead of regex-spelling ids. Planted wrong-type instances exit 1. Resp gate exit 0, dispute_state major-fixed-unverified.

## Gates
check_types 99 files 0 defects W-EST/W-NOTE/W-EQUAL/W-FILL 0. INDEX rebuilt accept 86 / problems 8 / stale 4, build_index --check-head --tree-file gate exit 0 with this queue's type edits allowed.

ACTION REQUIRED Ravi: (1) cross-review + stamp PDF-SEG-DRAFT-U6S1-noema DONE (job 3 proven 3/98, then explainer, then job 4 PDF-PANEL-IMAGE per r-890); (2) verify PDF-SEG-DRAFT v6 purpose line, SCHEMA-CHANGE v8 r9-1, PDF-PANEL-IMAGE r6-2/r7-1 via SEG-IMAGE v7; (3) PDF-SEGMENT r14 problems are yours to assess (wake2103). No job 4 mint until job 3 both-sides DONE.
