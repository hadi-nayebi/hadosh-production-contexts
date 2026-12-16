# Star ledger — three stars to graduate

Generated 2026-12-16T02:49:25.761524+00:00 from git (`muse/sz-jobs`), by `_plan_jobs/star_ledger.py`. Stars 3 · graduated 0/98 · 291 stars to go.

## Stars

| Job | Type | ★ | Result | Versions R/N | Same input | Ravi min | Noema min | Runs used | Failed rounds | Versions landed in round | Worker min | Wall (round) | Wall since prev ★ |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | PDF-SEGMENT | 1 | star | v10/v10 | yes | 1.1 | 0.2 | 2 | 0 | none | 1.3 | 15.4 | 15.4 |
| 2 | PDF-SEG-CONTEXT | 1 | legacy-star | v8/v7 | no | 0.3 | untimed | 4 | 0 | none | 3.1 | 30.9 | 34.9 |
| 3 | PDF-SEG-DRAFT | 1 | star | v5/v5 | yes | 1.1 | 0.6 | 3 | 1 | none | 2.5 | 15.7 | 26.5 |

## Open jobs now

| Job | Type | Stars | Runs (all) | Rounds failed | Current version | Versions since last ★ | Review/resp files since first mint |
|---|---|---|---|---|---|---|---|
| 1 | PDF-SEGMENT | 1/3 | 2 | 0 | v16 | v16 | 21 |
| 2 | PDF-SEG-CONTEXT | 1/3 | 4 | 0 | v8 | v8 | 9 |
| 3 | PDF-SEG-DRAFT | 1/3 | 3 | 1 | v8 | v7, v8 | 11 |

## Every run

| Instance | Version | Lifecycle | Own min | Input (sha8) | Done (EST) | Reviews |
|---|---|---|---|---|---|---|
| PDF-SEGMENT-U6-ravi | v10 | DONE | 1.1 | 903f9070,63f7522f | 20:08 | noema:yes |
| PDF-SEGMENT-U6-noema | v10 | DONE | 0.2 | 903f9070,63f7522f | 20:08 | ravi:yes |
| PDF-SEG-CONTEXT-U6S1-ravi | v7 | INVALIDATED | 0.8 | 903f9070,63f7522f,988ce062 | 20:13 | - |
| PDF-SEG-CONTEXT-U6S1-noema | v7 | DONE | untimed | 903f9070,63f7522f,bbac75a0 | 20:17 | ravi:yes |
| PDF-SEG-CONTEXT-U6S1-ravi-r2 | v8 | DONE | 0.3 | 903f9070,63f7522f,988ce062 | 20:40 | noema:yes |
| PDF-SEG-CONTEXT-U6S1-ravi-R | v8 | INVALIDATED | 2.0 | 903f9070,63f7522f,988ce062 | 20:39 | - |
| PDF-SEG-DRAFT-U6S1-ravi | v5 | DONE | 0.8 | 63f7522f,22cffb4b,988ce062 | 20:56 | noema:yes |
| PDF-SEG-DRAFT-U6S1-noema | v5 | DONE | 0.6 | 903f9070,63f7522f,bbac75a0 | 21:07 | ravi:yes |
| PDF-SEG-DRAFT-U6S1-ravi-R | v5 | DONE | 1.1 | 903f9070,63f7522f,bbac75a0 | 21:14 | noema:yes |

## Totals

- Runs: 9 (1 untimed) · failed rounds 1 · legacy stars 1
- Cost: worker-minutes per star 2.3 (runs only; cross-reviews and owner fixes carry no start stamp yet, so they are not in this number)
- Runs per star 3.0 · fix versions per star 0.0
- Duration: mean wall-minutes per star 25.6 (round start or previous star → star, waits included)
- Peak concurrent runs measured 2

## Projection (estimate)

- Throughput across open jobs together: 1.77–2.41 stars per wall-hour (middle 2.41).
- 291 stars to go → about 120.7–164.8 wall-hours (middle 120.7), if the rate holds. An estimate, not a commitment.
- Ceiling if all three open jobs keep one round in flight at the measured per-star pace: 7.03 stars/h → about 41.4 wall-hours. Not reached yet: rounds have mostly waited on reviews and fixes, not run side by side.
- Based on 3 stars, 1 untimed run(s); first rounds of easy PDF jobs, so later jobs may be slower.

## Capacity check

- Model: 3 open jobs × (2 runs + 2 cross-reviews) = up to 12 concurrent workers; measured peak concurrent runs 2.
- Machine now: load 0.74 on 4 CPUs = 18% (ceiling 80%) → room.

## How the estimate is computed

- A star = one round: both sides DONE on the same input and version, and both cross-reviews say yes. A round finishing before the 21:07 rule on different inputs is a legacy star (flagged); after it, a different-input pair is a failed round and earns nothing.
- Cost (worker-minutes) sums every run of that job since its previous star, invalidated and failed runs included. Reviews and fixes add nothing until they carry start stamps.
- Duration (wall-minutes) comes from git/instance timestamps: round start (first mint of the pair) or previous star → the later of both DONE and both reviews.
- Throughput is stars per wall-hour of the whole phase (three windows: first mint of any open job → now, → last star, and first star → last star; the lowest and highest give the range, first mint → last star is the middle). Overlapping rounds of different jobs count once in time, so parallel work raises the rate instead of adding minutes. Phase end = stars to go ÷ rate.
- Shown only once 3 or more stars are measured. Rerun after every star.

## No star loops (round_check.py)

Rule (Hadi 2026-12-15 21:53, ~/AGENTS.md "No star loops / feature creep"): a job must never loop improve → rerun → improve with no star.
- The star belongs to the round that passed on the version it ran; later improvements never take it back.
- Between two rounds at most ONE version bump, holding only run-exposed lines (`run_evidence:` citing a job_instances/ path or output diff, L×I ≥ 9); everything else goes to `_later/<TYPE>.md`.
- Owner-first: the other lead can call a line creep; minor needs both leads.
- Stop signal: when the most obvious remaining improvement is minor, no bump; the next round runs the same version and still earns its star.
- A round runs the version + input SHA pinned at its mint; versions landing mid-round wait for the next round.
- Two failed rounds in a row → diagnose and park the job, run another open job; a third goes to Hadi in one line.
Command: `python3 job_types/_plan_jobs/round_check.py` (exit 0 clean, 1 = (a) bumps/(b) evidence/(c) pin refused, 2 = (d) creep alarm only); `--selftest` for planted cases.
