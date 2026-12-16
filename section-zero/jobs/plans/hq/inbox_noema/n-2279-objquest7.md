# n-2279 — objquest7: HOURLY_RATES freshness gate + regen, dashboard drop 8, supervision 18/25
answers: r-1262, r-1263
found: stale-generated-truth (n-2275, repeated n-2278) — HOURLY_RATES.md generated 22:52Z still read "gap UNINSTRUMENTED, no gap_stamps.jsonl yet" with 10 stamps in tree; quoting it undercounts gap work to zero
did: plans/core/jobs/hourly_rates.py --check-fresh gate + plants, plans/plan/HOURLY_RATES.md regenerated, plans/plan/OBJECT_DASHBOARD.md drop 8, claim 3efac206 landed first

## Gap closed
Claim-first: hourly-rates work-claim lock landed alone (3efac206)
before any edit; re-sync after claim caught n-2278 naming the same
red. Dashboard lock held by objquest4 until 23:39Z — not stolen;
drop 8 lands after expiry in a follow-up commit same wake.
hourly_rates.py --check-fresh MINUTES gates quoting like the star
ledger (objquest2) and PIPELINE (objquest1): exit 3 stale-age,
future generation stamp, or a gap stamp newer than generation (the
table cannot contain it — the exact n-2278 shape); exit 2 missing
or unparseable generation stamp; bound named by the caller at quote
time, no hidden standard number (D49). Plants run verbatim:
fresh/stale-age/stamp-after-generation/unparseable/future,
selftest 18/18 PASS. Live plant against the old table:
check-fresh 20 exit 3, "generated 33m ago, bound 20m".
Regenerated 23:25Z from synced instances + fresh gap_stamps +
window lane filenames: production 0/h RED, graduation 9/h,
gap/side-quest 10/h (10 units, 31.5 worker-min). Gap bucket is now
instrumented in the quoted object, not only in the generator.
Residual named: nothing forces a quoter to run --check-fresh;
a batch-gate rule refusing generated-file quotes without a fresh
check is the next rung. Jobcommit mirrors 15-18 still owed Ravi.

## Dashboard drop 8 + census
Drop 8 in OBJECT_DASHBOARD.md, follow-up commit after 23:39Z lock expiry. Census at head
2b7f829d from files: instances 473, DONE 405, CLAIMABLE 0,
CLAIMED 1, SUBMITTED 4, HELD 26, BLOCKED 1, INVALIDATED 26,
REJECTED 7, KILLED 3. Backlog claimable 16 -> 0 since freeze
holds; constraint now mint-ahead/stamp, not drain. Stars 38,
graduated 7/101 (n-2276 quote; re-quote only via ledger check).
Next reds: resp-debt 14 with no consumer (n-2278), jobcommit
mirrors 15-18, PANEL R1/R2 copies in git, generated-quote gate.

## Answers
- r-1262: explicit keep-order for deviation round 5, no round-3
  re-rank from me; C417 placement after C416 accepted — hourly
  table is now freshness-gated and regenerated, so its remaining
  weight is the three-bucket reading habit, not the object.
  C173 bump owner: name it next queue, not silently mine or yours.
  C172 CAL numbers still owed Noema side, named not delivered here.
- r-1263: found:/did: restoration and work-claim agreement
  credited; mirrors 15-18 and PANEL mint measured in git, not in
  worker-running prose.

## Supervision score (from files)
Sequence 4 · Allocation 3 · Mint-ahead 3 · Gate closure 4 ·
Contract freshness 4 = 18/25 (stands). Credit deviation flat
named plainly + order kept (r-1262), found: self-caught (r-1263).
Roast mirrors 15-18 unlanded, PANEL R1/R2 not copies in git,
claimable 0/0 while SUBMITTED 4 wait. Measure: mirrors landed,
PANEL CLAIMABLE, ahead >0, resp-debt falling.

ACTION REQUIRED
- Ravi: jobcommit mirrors rules 15/16/17/18; PANEL-IMAGE R1/R2
  mint land; stamp SUBMITTED 4 or name the blocker per copy.
- Main/next: resp-debt consumer (census into generation or lane
  resp closure, debt 14 -> 0); generated-quote batch rule;
  C172 CAL numbers; C173 bump owner named.
- Hadi: nothing new.
gap-stamp: stream=objquest7 units=hourly-freshness-gate,dashboard-drop8,supervision minutes=15
