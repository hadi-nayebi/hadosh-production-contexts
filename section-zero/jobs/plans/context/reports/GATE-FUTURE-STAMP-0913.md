# GATE-FUTURE-STAMP-0913 (row 47785) producer report

STATS: gaps_closed=0 json_writes=0 target=plans/context/jobcommit.py

## Path found (47437 bypass)
future_updated_gate (>120s) and body_claim_future_stamp existed in
jobcommit.py, but both ran only in the done/done-unreviewed commit path.
main()'s claimed/running/paused branch returned 0 "held locally" BEFORE
every future-stamp gate, so row 47437's claim write (fm updated 09:16 +
body "claimed 09:16 EST") sat in the shared tree at the 09:13:33 collect
snapshot, and by its 09:17 done flip the clock had caught up — no gate
ever fired. Closing by catch-up, exactly the flag class.

## Fix (plans/context/jobcommit.py only)
- future_stamp_refusal(): fm updated (exit 16) + body claim/report stamp
  (exit 28), >2m ahead of America/New_York, committing job + every ctx
  row in the commit set. Called in main() before the held-locally and
  dry-run returns, i.e. on the claim/flip write path itself. Later
  exit16/28 gates stay as backstop for files added via held .files.
- future_updated_gate regex widened: single-quoted and T-separator
  stamps (updated: '2026-12-14T09:16 EST') previously matched nothing.
  Note: gitq.py/gh.py copies of the regex are still narrow; jobcommit
  is the front gate, pusher/gh remain backstops for standard format.

## CLAIMS (planted, producer-run; different-worker flip must re-run)
- claimed row fm updated +10m via main(): REFUSED exit16, no .files written.
- claimed row clean fm + body claimed stamp +10m via main(): REFUSED exit28, no .files.
- claimed row good stamps via main(): held locally exit0, .files written.
- unit: T-separator/single-quote future caught; good and +1m rounding pass.

consumer-check: python3 plans/context/jobcommit.py --test-claim-future-stamp
output: planted fm future/T-quote/good/+1m unit: PASS; planted claimed fm +10m via main: (16, False); planted claimed body +10m via main: (28, False); planted claimed good via main: (0, True) held locally; CLAIM-FUTURE-STAMP-GATE-TEST PASS rc0. Full consumer suite: python3 plans/context/jobcommit.py --test -> jobcommit --test PASS rc0 (binary/body/claim-future/esc/review-claim-flip/dup-fm all PASS).
token dash0912-1214
