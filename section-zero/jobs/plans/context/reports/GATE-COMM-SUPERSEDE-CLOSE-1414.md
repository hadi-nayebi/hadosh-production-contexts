# GATE-COMM-SUPERSEDE-CLOSE-1414 producer report (row 52607, 2026-12-14 14:50 EST)
STATS: queue_claimed 2 queue_finished 2 gaps_closed=0 json_writes=0
CLAIMS: comm_audit.py sender_supersede_close() L-819: later same-sender/same-addressee message
closes earlier ask on cite+close-language (negation-guarded) or substance-credit bigram
(t-119 mailbox switch -> t-120 credited, no cite). --test SUPERSEDE-CLOSE-1414 PASS
alone=[t-119] substance-credit=[] no-credit=[t-119] cite+supersedes=[] cite+remain-open=[sup-1];
SELFTEST PASS. Live faults 5->1: r-608 closed by gate; remaining r-607 genuinely open
(r-613 remain-open, Noema unanswered) -- faults=0 needs Noema answer/main sender-close citing
r-607, not an audit change; not forced.
consumer-check: teamwork audit (comm_audit live run)
  live faults 5 -> 1 (r-607 only, genuinely open); --test exit 0 SELFTEST PASS
