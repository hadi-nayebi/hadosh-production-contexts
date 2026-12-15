# AUDIT-ACKDEBT-CONSUMERS-2242 producer report audit142 2026-12-14 23:16 EST
STATS: comm_audit --test GATE-ACKDEBT-CONSUMERS-2242 PASS (good untouched, stamped repaired dl kept); lane_queue --test ESC-REOWN PASS; claim_gate --expired-handoff REFUSED row2400 only.
CLAIMS: lane_queue reown + comm_audit reown_expired_esc agree pending ack_owner claimed_by empty = good, stamped = repair; claim_gate is dl-only named disagreement, backstop refuses past waiting_for dl+grace. L-878 Teamwork applied-by present, stamp L-878.
