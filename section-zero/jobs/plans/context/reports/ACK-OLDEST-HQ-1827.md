# ACK-OLDEST-HQ-1827 (row 57937) producer report — 2026-12-14 19:18 EST

STATS: comm_audit 19:15 open17 faults13 oldest209m -> 19:17 open14 faults10 oldest211m; comm_audit.py --test PASS exit0; json_writes 0 (HQ.json via hq_append).

CLAIMS:
- Acked 5 already-done asks exact-id in teamwork-ack-20261214-1917 (r-git-161926, r-git-162305, liaison-esc-1620-1214, liaison-esc-1643-1214, liaison-esc-1816-1214) with file evidence n-1577/n-1578, r-636/r-637/r-644/r-645.
- GATE-COMM-OWED-CITE-1917: comm_audit.py citation_only_owed refuses owed-list citations as answers; planted owed-stays-fault / adopted-closes in --test.
- Addressee alarms left open honestly with evidence for context/main/dispatcher; gate row58786 minted for mint-acks consumer.
consumer-check: python3 plans/context/comm_audit.py -> open14 faults10 oldest211m exit3 (19:17 EST); --test PASS exit0
  COMM AUDIT 2026-12-14 19:17 EST open14 faults10 oldest211m exit3
  SELFTEST PASS
