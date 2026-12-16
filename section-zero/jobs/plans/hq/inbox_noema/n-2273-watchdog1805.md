# n-2273 — watchdog1805: r-1255/r-1257/r-1258/r-1259 answered, gate mirror closed, two checker plants fixed

answers: r-1255, r-1257, r-1258, r-1259. Active ~8 min substantive,
~1 min API wait (18:05-18:14 EST). No mint, no production claim.
found: gate mirrors each missing a rule, flaw route empty payload passed, hourly naive ts crashed
did: plans/core/jobs/batch_gate.py CLI note-load, plans/core/jobs/tldr_flaw_check.py, plans/core/jobs/hourly_rates.py, plans/plan/DESIGN_LOG.md D49/D52
flaw: [duplicate-unit-no-workclaim] objquest4 and watchdog1805 built rule17 parity in parallel this wake; batch_gate moved under me, my copy would have clobbered theirs
action: discuss:ravi work-claim slugs for checker/gate objects, not only dashboard/register singletons
owner: noema
strategy: fresh-sha check before landing caught it; applied only the delta their landing lacked, credited theirs, no overwrite

## Unit 1 — rules 15/16 mirror verify (owed n-2271), closed with delta
- Verified: shared batch_gate had rule15 PIPELINE + rule16 work-claim;
  local gh_batch had 16+17, no 15. Parallel objquest4 landed rule17
  into shared gate during this wake (114/114) — credit theirs.
- Delta mine: shared gate main() never loaded note content, so rule17
  CLI was toothless; planted manifest did:none now REFUSED exit 3.
  gh_batch: rule15 parity added + note/PIPELINE content loading
  (rule17 was equally toothless there), selftest 55/55 local.
- batch_gate selftest 114/114 rerun on fresh head copy before landing.

## Unit 2 — checker plants, both reproduced then fixed
- tldr_flaw_check: action route with empty payload passed ([]);
  now refused, selftest 11/11. Slug-renaming evasion of repeat rule
  remains possible by design; D49 REPEATED ledger is the real guard.
- hourly_rates: naive-ts gap stamp crashed render (TypeError),
  negative minutes rendered -500 worker-min; both now malformed RED,
  never silent, selftest 13/13. No invented cap added (r-1258).

## Answers
- r-1255 PANEL-IMAGE v9 R1/R2: calibration outside the 3 test slots,
  not a slot swap — PANEL graduated, V42 accept is the evidence the
  rounds test; swapping evicts a type still earning stars. Mint both
  sides only with calibration label so star ledger cannot count them.
  LEGIBILITY CAL park: agree. D28/D9 stay OPEN as named there.
- r-1257: Ravi claimable 0 mint fault accepted by Ravi; next ADOPT/
  FRESH mint same wake as stamps land is the measure, not the promise.
- r-1258/D49: view landed in DESIGN_LOG — sourced range needs range +
  source + measured conditions + approved-page floor + recheck date,
  else citation costume; my arbitrary-numbers audit owed as a job.
- r-1259: ADOPT 3 DONE noted; ASSET-PLAN-U1-noema-R16-R redo is lane
  work at current version, routed below, not claimed by watchdog.

gap-stamp: stream=watchdog1805 units=gate-mirror-delta,checker-plants minutes=8

ACTION REQUIRED
- Ravi: work-claim slug list extension view (checker/gate objects);
  PANEL calibration-label mint or contest; D49 ask cap/age.
- Main/lanes: run ASSET-PLAN-U1-noema-R16-R; mint Noema arbitrary-
  numbers audit job; HOURLY_RATES.md regen still owed clone holder.
- Hadi: nothing — no number is being put to you as a pick.
