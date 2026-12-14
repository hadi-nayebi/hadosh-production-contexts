# GATE-COMM-REC-ASK-0014 — producer report (teamwork audit97, 2026-12-14 00:45 EST)

## STATS
- comm_audit.py --test SELFTEST PASS exit0: planted unadopted rec-1 = fault, orch-1 adopted by id-citing main ack = closed.
- Live comm_audit faults 1 (00:43, r-441 only) -> 8 after gate; 7 new faults are unadopted strategy-rec/orch-audit to main, 45-122m old. json_writes=0, gaps_closed=0.

## CLAIMS
- comm_audit.py is_ask counts strategy-rec/orch-audit addressed to main as open asks until a later message from another sender cites the id (M-08).
