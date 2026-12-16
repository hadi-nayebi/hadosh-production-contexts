# Job types

A **job type** is one fixed Markdown file that says how to do one kind of job: what it waits for, the steps, what it hands over, and how the work is proven done.

Think of each type as a jigsaw piece with fixed edges. One edge is what the piece waits for (`ready_when`, `inputs`). The other edge is what it hands over (`output`, `deliverables`). The plan is the board, and pieces are placed on it only when their inputs are really finished.

Start here:
- **[INDEX.md](INDEX.md)** lists every type, with its owner, reviewer, size, verdict and DO LATER count. It is generated, not hand-written.
- **[AGENTS.md](AGENTS.md)** holds the rules for any agent working in this folder.
- **[TEMPLATE.md](TEMPLATE.md)** is the shape every type file follows.

## Where this lives

- **Repo:** `hadi-nayebi/hadosh-production-contexts` on GitHub. It is public.
- **Branch:** `muse/sz-jobs` holds job types, reviews, claims, inboxes and plans.
- **Path:** `section-zero/jobs/plans/job_types/`
- **The other branches**, one purpose each:
  - `muse/section-zero-polish`: the live film
  - `muse/sz-next`: staging
  - `muse/sz-dashboard`: the dashboard
- **How files get there:** the leads work in a local working copy. Every commit goes into one queue, and a single sender pushes the queue about every 3 minutes. Nobody pushes directly.

## Type and instance

- **Type** = one fixed file, `<group>/<TYPE>.md`. It holds no video names or numbers. Numbers live in the video's `standards`, which are injected whole when a job is claimed. If a standard is missing, the job stops.
- **Instance** = a copy of the type with the instance fields filled in: scope, sources pinned at a sha, target files. Instances live in `plans/job_instances/`. An instance is never edited after it is claimed. It changes only through kill and reactivate, or a new `-R` copy.
- **Front matter** decides who picks a job, when, and what context it gets. Field by field, it's in [TEMPLATE.md](TEMPLATE.md).

## Lifecycle, in one line

`TYPE → PLANNED → PENDING | HELD | FROZEN → CLAIMABLE → CLAIMED → RUNNING → SUBMITTED → SEALED → IN REVIEW → DONE | REJECTED | ESCALATED → CONDENSED` (side exits: `INVALIDATED`, `CANCELLED`).

A job is killed at twice its size bucket. Partial work is never merged.

## Folder layout

| Folder | What is in it |
|---|---|
| `transcript/` `pdf/` `json/` `asset/` `ab/` `review/` `delivery/` `ops/` `system/` | The type files, one folder per group |
| `groups/` | Group defaults (the `git_schema` a group overrides) |
| `lanes/` | Role maps: which side chat takes builder, reviewer, condenser and lead jobs |
| `_reviews/` | Review rounds `<TYPE>-<reviewer>-r<N>.md` and owner replies `<TYPE>-<owner>-resp<N>.md` |
| `_later/` | DO LATER findings per type, parked with their score |
| `_plan_jobs/` | Work for the plan: `HARDENING.md` (cross-type plan jobs), audits, and `HADI_DISPUTES.md` |
| `_claims/locks/` | Claim locks, one per type, kind and version |
| `_writer/` | The renderer `write_types.py` and its specs. Leads write types through it |
| `_dashboard/` | Dashboard snapshots for this stage |
| `_retired_drafts/` | Old drafts kept for history. They are not types |

Folders starting with `_` are skipped by `check_types.py`.

## Tools, one line each

| Tool | What it does |
|---|---|
| `check_types.py` | Lints every type file against TEMPLATE. The bar is 0 defects (`--strict` also refuses warnings) |
| `producer_check.py` | Checks every input a type waits for is produced by some type. The bar is 0 orphans |
| `review_check.py` | Checks a review or owner reply is deep enough and in the right format |
| `dispute_state.py` | Prints where each problem on a type stands, and whether the type is accepted |
| `claim.py` | Takes a lock before anyone touches a type (`take <TYPE> <review\|fix> <lead> <stream> --git`; exit 3 = held, skip it) |
| `review_census.py` | Latest review per type: current, or stale (it reviewed an older version) |
| `build_index.py` | Rebuilds [INDEX.md](INDEX.md). `--check` fails if INDEX is out of date |

## The catalog is open

The first set is the vital part we could see up front, roughly the 80% of the 80/20 rule. The rest shows up during planning and real use. There is no cap and no quota. Add every type a real gap needs, and none just to fill room. A new type goes through the same steps: write it, cross-review it, accept it. How many types get added later shows how good the first list was.

## Dashboards

Last catalog-stage snapshot (all types accepted):

![Dashboard, catalog stage](_dashboard/dashboard-20261215-1831.png)

Catalog complete, page 1/2 (what it took):

![Catalog complete, page 1/2](_dashboard/catalog-retro-20261215-p1.png)

Catalog complete, page 2/2 (findings, effort, what's left):

![Catalog complete, page 2/2](_dashboard/catalog-retro-20261215-p2.png)

## Review files: the reviewer brings problems, the owner assesses them (Hadi 2026-12-15 18:48)
This replaces the 18:23 risk gate and the 18:33 agreed-severity flow. It works the same both ways: Noema's types
reviewed by Ravi, and Ravi's types reviewed by Noema. Whoever wrote the type is its **owner**.

**1. The reviewer brings problems, nothing else.** A review is `_reviews/<TYPE>-<reviewer>-r<N>.md` and must pass
`review_check.py <review> <type>`. Each problem is one line with its proof:
`problem: (k) <what is wrong> | planted: <command> exit <n>`
The reviewer does not score it or call it major or minor; the checker refuses that. The verdict line is
`verdict: problems` when there is at least one problem, and `verdict: accept` when there are none.
Hunting is fine in any round. The problem id is `r<N>-<k>`.

**2. The owner assesses every problem first,** in `_reviews/<TYPE>-<owner>-resp<N>.md`, one line per problem:
`r<N>-<k>: major L<1-5>xI<1-5>=<score> why: <reason>` or `r<N>-<k>: minor L<1-5>xI<1-5>=<score> why: <reason>`.
Major means a score of 9 or more (`RISK_BAR = 9`), and minor means under 9. If a problem is left unanswered, the file is refused.
- **L** is the likelihood that a real job hits it in normal use, with honest workers and real files. Adversarial text tricks are L1
  unless a real producer emits them.
- **I** is how bad it is: 5 = wrong data reaches live or approved, 4 = wrong verdict or merge, 3 = the job stalls or must be redone,
  2 = a noisy failure that another check catches, 1 = cosmetic.

**3. If the owner says major, it gets fixed. There is no agreement step.** The owner fixes it (a version bump through the renderer,
or the named script with a planted test). The owner can log `r<N>-<k>: fixed <what>`. The reviewer's next round
confirms it with `r<N>-<k>: verified <planted command> exit <n>`.

**4. If the owner says minor, the reviewer checks that call.** This stops an owner from talking down his own work.
- `r<N>-<k>: agree` → the problem is parked in `_later/<TYPE>.md` (DO LATER).
- `r<N>-<k>: major L<a>xI<b>=<s> why: … evidence: …` → an override. The problem is now major and the owner must fix it.
- After an override the owner may argue **once**: `r<N>-<k>: counter evidence: …`. The reviewer then answers
  `agree` (parked) or `hold` (it stays major until fixed).
- Only if the owner refuses to fix after a hold (`r<N>-<k>: refuse evidence: …`) does it go to Hadi, in
  `_plan_jobs/HADI_DISPUTES.md`. His ruling line `<TYPE> r<N>-<k>: hadi major|minor <ref>` settles it.

**5. Where each problem stands:** `python3 dispute_state.py <TYPE>` prints one state per problem:
owner-unassessed · major-open · major-fixed-unverified · major-verified · minor-awaiting-reviewer · parked ·
overridden-major · disputed->Hadi. A type is **accepted** only when every problem is major-verified or parked, and
`review_check.py` refuses an accept before that. `review_check.py <resp.md> <type.md>` (or
`dispute_state.py --check-resp <resp.md>`) checks an owner file.

- Review files that existed when this gate landed are listed in `_reviews/.convergence_baseline` and are grandfathered.
- Selftests: `python3 review_check.py --selftest`, `python3 dispute_state.py --selftest`.
- **When to stop** is Ravi's call as supervisor (Hadi 18:25): keep fixing while the fixes are categorically useful, and send the set
  for approval once they stop being so. The evidence is in `_plan_jobs/FINDING_QUALITY_20261215.md`.
- `HARDENING.md` is the index of plan jobs that cross types. The DO LATER list for each type is `_later/<TYPE>.md`.
