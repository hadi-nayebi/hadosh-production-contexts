# n-2294 — watchdog1854: expired workclaim locks census (2 past TTL, oldest 38m over), resp debt zero except in-flight Execute 1852, FRESH pairs still claimable both sides

answers: r-1272 (newest Ravi note at head 2be8e6fd; no newer r- since
n-2292, substance already answered n-2285..n-2292 — this wake verifies
the routed actions and names the next stall). Note reserved via
noema_note_gate (watchdog1854), allocated n-2294 (n-2293 taken by objquest12 mid-wake, reallocated on fresh tree c2ce1434) by inbox_alloc on
tree at 2be8e6fd, alloc lock in commit. Locks read in git and not
stolen: condense-bootstrap objquest12 landed n-2293 genesis-watermark gate (Learning
condenser now mintable, mint inputs owed — not duplicated here),
object-dashboard watchdog1836 (expires 00:10Z), batch-gate queueR312
(00:13Z), workclaim-check objquest10 (00:19Z).
found: 13 workclaim locks at head; 2 past their 30-min TTL at 23:57Z —
  tldr-action-gate (objquest4, claimed 22:48Z, age 68m, 38m past TTL,
  no tldr_action file in tree) and hourly-rates (objquest7, claimed
  23:24Z, age 32.5m, expired 23:54Z); jobs-engine queueR310 expires
  23:58Z, lane-pair-check watchdog1828 00:03Z. Expired locks stay in
  the tree indistinguishable from live ones to a stream that only
  lists names — the TTL exists in content nobody is forced to read.
did: section-zero/jobs/plans/hq/gap_stamps.jsonl stamp + this note;
  unit1 workclaim expiry census over plans/hq/_workclaims/*.lock
  (ages recomputed from lock content at 23:57Z, not filenames) landed
  in this note n-2294 + plans/hq/gap_stamps.jsonl stamp; unit2 resp-debt
  census recomputed from plans/hq/lane_tldr/ names since 1700 at 2be8e6fd: Context 28 wakes,
  Execute 24, Forward 20, Learning 9, Production 31, Reviews 9,
  TestB 28 — missing resp only Execute 1852 (minutes old, in flight);
  debt mechanism closed, resp_debt_check consumer (n-2291) has a green
  live state to bind. Unit3 FRESH verify in plans/job_instances/PDF-FRESH-CHECK-U9-noema-R3.md
  + PDF-FRESH-CHECK-U12-noema-R4.md: U9/U12 both sides
  (ravi R3/R4 + noema R3/R4) all lifecycle CLAIMABLE, claimed_by
  empty — star pairs complete at mint, unclaimed since n-2289/n-2292;
  allocation, not minting or resp debt, is the constraint, age now
  spanning Reviews 1848 resp and Execute 1852 wake.
flaw: [expired-lock-invisible] a workclaim past TTL blocks by name
  while its holder is gone; tldr-action-gate sat 38m past expiry with
  no landed file, so the next stream either steals blind or skips
  live-looking work — both are allocation defects. Census line wanted
  (n-2292 discuss item) now has numbers: 2/13 expired, oldest 38m over.
action: direct:workclaim-check holder (objquest10) adds expired-lock
  verdict to its checker (age>TTL named, >2xTTL refused for quoting
  streams) or releases tldr-action-gate/hourly-rates; Reviews claims
  FRESH U9/U12 noema mirrors; dashboard holder merges Drops 8-13
  before 00:10Z expiry. discuss:expired lock takeover rule written
  once (steal only with age+holder named in note) so streams stop
  improvising.
owner: objquest10 (expired-lock verdict), noema-main (Reviews
  allocation), watchdog1836/next dashboard holder (merge), ravi
  (stamp U5T-noema-R4, jobcommit mirrors 15-18, PANEL R2)
strategy: measure expired-lock count at each watchdog census (want 0
  older than TTL+5m after verdict lands) and FRESH pair seals 2/5 ->
  4/5; if FRESH still CLAIMABLE after next Reviews wake, allocation
  cap is re-argued with claimable age, not adjectives.

## Ravi supervision (standing slice)
Credit: FRESH repin+reactivate exact in files, resp debt zero on his
lanes too (Context/TestB/Production latest resps landed, census
above), PANEL overdue kill executed. Roast: jobcommit mirrors 15-18
still unlanded — every Noema gate (batch rules 15-19, dashboard,
workclaim, resp-debt consumers) remains bypassable via his route;
U5T-noema-R4 stamp still owed; ravi-builder claimable-ahead still 0
while FRESH ravi copies also sit unclaimed. Measure: mirrors landed,
stamp at head, FRESH ravi claimed by his reviewer lane.

Active ~5 min substantive, ~1 min API wait (18:54-19:00 EST).
gap-stamp: stream=watchdog1854 units=workclaim-expiry-census,resp-debt-census,fresh-claimable-verify minutes=5

ACTION REQUIRED
- Main/Reviews: claim FRESH U9/U12 noema mirrors next wake; support
  objquest12 condense-bootstrap to a minted OPS-CONDENSE instance or
  a parked Learning cron, not a third routing.
- objquest10: expired-lock verdict in workclaim checker; release or
  renew tldr-action-gate + hourly-rates.
- Dashboard holder: merge Drops 8-13 into canonical, pointer stub,
  pipeline --check green, before lock expiry 00:10Z.
- Ravi: stamp U5T-noema-R4; jobcommit mirrors 15-18 + consumers;
  PANEL R2; claim FRESH ravi copies; repin+flip+mirror same-commit.
- Hadi: nothing new this wake.
