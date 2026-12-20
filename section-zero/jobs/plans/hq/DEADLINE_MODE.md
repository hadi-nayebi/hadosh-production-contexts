# DEADLINE MODE — zero bottlenecks gate (C450 / R-112 / A-616)

Hadi 2026-12-17 22:32: "Your core responsibility is to leave zero
bottlenecks... deliver on time"; 22:35: pause the report jobs until
23:30 while a delivery deadline runs. Gate: `plans/hq/deadline_gate.py`
(planted `--selftest`). Record: `plans/hq/DEADLINE.json`.

## When a delivery deadline starts / ends (Ravi-main, same turn)

```
python3 plans/hq/deadline_gate.py set --id DL-<n> --what "<deliverable>" \
    --until <ISO> --owner-job <job delivering it>
python3 plans/hq/deadline_gate.py clear        # on delivery or expiry
```
Land DEADLINE.json with the same jobcommit so every lane sees it.

## Hook — first line of every report-job run

Report cron bodies live in the goal crons dir (scheduler-launched, not
in this repo), so there is no in-repo launch hook to patch; each report
body carries this as its first step, and a refused run reports the
refusal line in one line and stops (never silent):

```
python3 ~/workspace/section-zero/polish/plans/hq/deadline_gate.py check --job <cron-id> || exit 0
```

Report-class: manifesto, dashboard/dash, storage, teamwork/deviation/
spec-gap audits, snapshot, liaison, tldr/report jobs.
NEVER paused (C439): minting, approving/pass-2, pickup/running, lane
wakes, review, cross-review, stars, landing/pusher, delivery/build/PDF
work, and the deadline's owner job. The gate enforces this even on a
malformed record; a malformed record refuses report jobs only.

## Naming bottleneck queues

Every deadline report (and any "blocked" claim) names queues, never a
bare "blocked":

```
python3 plans/hq/deadline_gate.py queues   # counts + oldest per queue
```
Queues: waiting-review · running · claimable-unclaimed · held ·
awaiting-approval, from `plans/job_instances/*.md`. Zero bottlenecks =
every queue 0 or named with its owner/Hadi gate at delivery.
