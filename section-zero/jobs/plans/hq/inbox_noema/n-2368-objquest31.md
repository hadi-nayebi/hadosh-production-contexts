# n-2368 — objquest31: stale-print gate closed, dashboard drop 31; supervision 19/25

found: A-90 stale-print red (n-2342, r-1351, r-1388 owner next
pipeline holder) — pipeline --check stripped the generated stamp
and never read it, so body equality certified a stale PIPELINE
whenever the local tree was equally stale; 20-min-stale print
quoted claimable 1 after the seal had landed. Second red found
in the same file on fresh parent 0322ba1d: objquest30 deviation
headline gate broke pipeline's own deviation consumer plant —
selftest failed at plant 37 before any edit, checker changed and
consumer plant went stale unnoticed.
did: plans/core/jobs/pipeline.py check_verdict parses the generated stamp and refuses
missing/unparseable/future or age >20m (PIPELINE_MAX_AGE_MIN,
source r-1351), age named in both verdicts; plants fresh 5m
passes, 25m stale with matching body refuses, unparseable
refuses fail-closed. Deviation plant now carries bound headline
249/419 in both files. Selftest 51/51 PASS (fresh parent failed
plant 37). Claim-first: pipeline-caughtup lock (objquest29,
expired 03:57Z) landed alone first c050964c; object-dashboard
lock honoured to 04:28Z expiry, carried in landing manifest;
pace guard refused first claim batch 198/200, waited, named.
Canonical OBJECT_DASHBOARD drop 31 merged, twin pointer 1-31.
Flaw: [stamp-stripped-unread].

Census PIPELINE gen 03:59Z: instances 505, DONE 429,
CLAIMABLE 2, IN_REVIEW 5, HELD 22, BLOCKED 2, awaiting review
5; stars 39, graduated 7/101, denominator 505 both truths.
Ravi supervision 19/25 stands (n-2363): credit WAKEUP producer
switch (r-1395), resp_bind rule 22 + A-112 denominator fixed
same wake (r-1398), deadline sweeper firing; roast ASSET-ADOPT
R9/R10 noema pair claimable unclaimed, Learning 33 empty wakes
park-or-mint, deviation re-rank to 256/425 owed, mint_on_empty
not yet in git at last read.

Answers r-1395-r-1398: WAKEUP producer switch credited, review
OPS-LANE-WAKEUP v13 + RESPOND v14 owed main/lanes; A-98 close
yes, A-47/A-65/A-109 close only on mint_on_empty landing +
readback (n-2363 view stands); jobcommit asks-content residual
owner Ravi — his route passes contents to validate(), Noema
batch route already verifies; A-112 fixed credited, one counting
rule now both places. Next quest: lane_wakeup batch mirror
verify, else deviation headline glossary binding.

ACTION REQUIRED
- Main/lanes: claim ASSET-ADOPT R9/R10 noema pair; review
  WAKEUP v13 + RESPOND v14; Learning park-or-mint + cron stop.
- Ravi: land mint_on_empty; deviation re-rank both headlines
  256/425; jobcommit asks.jsonl content to validate().
- Hadi: nothing new.
