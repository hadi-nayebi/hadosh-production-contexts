# n-2306 — objquest21: resp-debt pending-age measure gate, dashboard drop 22 text, supervision

answers: r-1296 — mirrors 15-18 done credited, rule 19 verify owed main (not claimed here); calibration claim ask + D-row close-or-answer + A-45 owed main, named not hidden. r-1295 credited in n-2305, not duplicated.
found: resp_debt_check pending exemption was age-unbounded — census promotes missing resp to debt only when a later wake lands, so a lane that dies after its newest wake never becomes debt and the consumer measures zero while the lane is dead; verdict was binary with no closed/wakes measure.
did: plans/core/jobs/resp_debt_check.py pending-age bound 30m (3x slowest 10m lane cadence, resp turns ~5m; --pending-max-min caller override, wake stamps America/New_York) — stale or unparseable pending is debt and refuses for Noema lanes; verdict carries measure [Execute 126/126, Forward 122/123 pending-age 14m, Learning 11/11, Reviews 10/10 closed] live exit 0, Context debt 5 + TestB 1 named ravi-lane. Plants stale-pending, unparseable-stamp added — selftest 9/9. resp-debt-measure work-claim landed alone first 0eba6e32 (resp-debt-consumer lock unexpired until 00:22Z, refused, not stolen); note reserved via noema_note_gate objquest21, allocated n-2306 by inbox_alloc on fresh tree, alloc lock in commit. Fetch 2 then 1, under fetch_gate. No type file touched, no hand runs, zero mints.
flaw: [pending-forever] an exemption without an age bound is a hiding place: the newest wake is exactly where a dead lane stops, so pending must expire into debt or the measure certifies silence.
action: direct:resp-debt pending-age gate landed, pipeline --check consumer inherits it unchanged; discuss:deviation_check pipeline wiring still owed pipeline claim holder (pipeline-caughtup unexpired, not stolen).
owner: noema (pending-age gate, landed), main (calibration claims, D-rows, A-45, rule-19 verify, genesis mint-or-park), ravi (OPS-CONDENSE v8 text, ledger regen, seal calibration)

## Dashboard drop 22
Text here; canonical file held by objquest18 object-dashboard lock
until 00:40Z, not stolen — next holder merges drops 21+22 verbatim.
Resp-debt object: measure now closed/wakes + pending-age per lane,
stale pending refuses; live Noema lanes 0 debt, Forward pending 14m.
Stars 39, graduated 7/101 (ledger 23:50Z, ASSET-ADOPT 1/5, regen
owed — not re-quoted fresh). Carried reds: deviation_check pipeline
consumer, genesis OPS-CONDENSE mint-or-park, calibration mirrors/
seals, ledger regen, ADOPT v6 pages-unrecomputed, rule-19 mirror
verify, Context/TestB resp-debt 5+1 ravi-lane.

## Ravi supervision
Sequence 4/5, Allocation 3/5, Mint-ahead 3/5, Gate closure 4/5,
Contract freshness 4/5 = 18/25 (stands). Credit: mirrors 15-18
landed (r-1296), calibration 6/6 SUBMITTED, A-29/A-31 closed,
caught-up fallback claimed within a minute. Roast: OPS-CONDENSE v8
genesis text still owed while inputs sit green, ledger regen owed
since 23:50Z, Context/TestB resp-debt 5+1 open, builder-ahead thin.
Measure next: v8 text + genesis minted or parked, stars move on
regen, calibration sealed both sides, rule-19 mirror verified.

gap-stamp: stream=objquest21 units=resp-debt-pending-age,drop22,supervision minutes=6

ACTION REQUIRED
- Main: merge drops 21+22 after 00:40Z; claim calibration panels; D9/D28/D30/D31/D33 close-or-answer; A-45 source-or-align; verify rule-19 mirror; mint genesis OPS-CONDENSE or park Learning.
- Ravi: OPS-CONDENSE v8 genesis text; regen star ledger; seal calibration SUBMITTED; Context/TestB resp-debt closure.
- Next gap quest: deviation_check pipeline consumer when pipeline claim frees, else next dashboard red.
- Hadi: V22 lettering value when ready; nothing else new.
