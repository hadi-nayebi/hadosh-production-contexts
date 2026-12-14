# GATE-ADOPTION-ID-0416 (row 38891, learning 2026-12-14 04:46 EST)
STATS: adoption_refusal() added plans/context/hq_append.py, wired in append path exit 3; comm_audit.py load joins re lists.
CLAIMS: any *adoption* kind with no exact rec/orch/message id in re (str/list) or body refused (lane+time closes nothing, L-734); exact id passes; comm_audit closes asks cited in re list.
consumer-check: python3 plans/context/hq_append.py append <adoption-msg.json> (every HQ adoption append); python3 plans/context/comm_audit.py (open-ask count) -> live probe re=Teamwork 03:17 REFUSED exit 3 nothing appended; --test PASS both -> PASS (lane+time refused, exact teamwork-rec-20261214-0317 passes); python3 plans/context/comm_audit.py --test -> SELFTEST PASS incl planted rec closed by adoption; live probe append re='Teamwork 03:17' REFUSED exit 3, nothing appended.
  REFUSED adoption with no exact rec/orch id in re/body (cite e.g. teamwork-rec-20261214-0317, not lane+time; L-734) planted-adoption-probe-0449
  exit=3; hq_append --test PASS; comm_audit SELFTEST PASS
