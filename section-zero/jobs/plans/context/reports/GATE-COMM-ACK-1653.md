# GATE-COMM-ACK-1653 producer report (row 55651, learning-1743 2026-12-14 17:47 EST)
STATS: new_items=3 sourced_items=3 gaps_closed=0 json_writes=0
CLAIMS:
1. comm_audit.py mint_ack_rows() mints/assigns exact-id ack rows via rowmint (lane=addressee, claimed_by=lane, dl now+30m, dedupe by id); CLI --mint-acks.
2. Planted --test GATE-COMM-ACK-1653 PASS: dash-promo-20261214-1544 ack row lane main dl+30m, re-mint same row, answered ask mints none; SELFTEST PASS.
3. Live --mint-acks not run: current faults are legacy HQ asks answered in git inbox_ravi.
