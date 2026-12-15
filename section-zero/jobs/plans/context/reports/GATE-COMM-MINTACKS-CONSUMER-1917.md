# GATE-COMM-MINTACKS-CONSUMER-1917 producer report 2026-12-14 19:49 EST
STATS: comm faults before 10, ack rows minted+enqueued 10 (59614..60037 dl20:17), re-call throttled age3s, comm_audit --test PASS.
CLAIMS: comm_audit.py --consume-mint-acks (stamp+flock 25min throttle) wired into pusher_supervise.sh every wake; planted fresh-stamp throttles, stale mints once, answered mints none; live pusher_supervise run minted the 10.
consumer-check: comm_audit.py --consume-mint-acks (stamp+flock throttle 25min, minted rows enqueued via jobcommit) wired into pusher_supervise.sh after expired-handoff scan (runs every wake, before pusher-alive exit). 
output: {"ran": true, "faults": 10, "minted": 10 ack rows 59614..60037 dl20:17 enqueued exit0}; re-call {"ran": false, "why": "throttled age=3s<1500s"}
