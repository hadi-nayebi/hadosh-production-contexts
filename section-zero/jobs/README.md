> **Old layout, not maintained.** The live job system is in [`section-zero/jobs/plans/`](plans/) (jobs in `plans/jobs/ctx/`, beat context in `plans/context/`, arc in `plans/context/HADI_ARC_20261211-1635.md`). Read `GIT_WORKFLOW.md` there (`plans/context/GIT_WORKFLOW.md`). Everything else in `section-zero/jobs/` outside `plans/` (this file's text below, `QUEUE.md`, `JOBS.md`, `jobs/`, `observe/`, `playbooks/`, `plan/`, ...) is an older copy kept for history only.

# Section Zero — job system (branch `muse/sz-jobs`)

This branch is the **job system** for the Section Zero video. The video itself (HTML player + scene JSON + assets) lives on the **video branch** `muse/section-zero-polish`. This branch holds only text: what work exists, who is doing it, how each kind of job is done, and what we learned. Heavy files (renders, frames, audio, Blender files, review clips) live in Google Drive, folder **Hadosh Studio - Muse / Section Zero / working / jobs / <job id>** and are linked from here (see `DRIVE_FILES.md`).

Git history of this branch is the project's continuous memory: every job state change is one commit with a fixed message format, so `git log` (or GitHub's commit search) answers "what happened to B082?" or "every pause tonight".

## Open on a phone

- Branch: https://github.com/hadi-nayebi/hadosh-production-contexts/tree/muse/sz-jobs/section-zero/jobs
- Pending list / queue: https://github.com/hadi-nayebi/hadosh-production-contexts/blob/muse/sz-jobs/section-zero/jobs/QUEUE.md
- Job ledger (one row per job, start/end/status/effectiveness): https://github.com/hadi-nayebi/hadosh-production-contexts/blob/muse/sz-jobs/section-zero/jobs/JOBS.md
- Pending job objectives: https://github.com/hadi-nayebi/hadosh-production-contexts/tree/muse/sz-jobs/section-zero/jobs/jobs/pending (yes, `jobs/jobs/`: the job-system root is `section-zero/jobs/` and inside it the job folders live in `jobs/`; locally that is `plans/jobs/pending/`. In the table below paths are relative to `section-zero/jobs/`.)
- Worker lanes (the nine): https://github.com/hadi-nayebi/hadosh-production-contexts/blob/muse/sz-jobs/section-zero/jobs/ALLOCATION.md
- How jobs are run: https://github.com/hadi-nayebi/hadosh-production-contexts/blob/muse/sz-jobs/section-zero/jobs/DISPATCH.md
- Playbooks (how each job type is done, with timings and lessons): https://github.com/hadi-nayebi/hadosh-production-contexts/tree/muse/sz-jobs/section-zero/jobs/playbooks
- Standards: https://github.com/hadi-nayebi/hadosh-production-contexts/blob/muse/sz-jobs/section-zero/jobs/STANDARDS.md
- History (every job event): https://github.com/hadi-nayebi/hadosh-production-contexts/commits/muse/sz-jobs
- Heavy files: https://drive.google.com/drive/folders/1uXbAfotBjZzkuk0Z75pWkmcpOViMZFdC (Section Zero / working)

## What each file is

| Path | What it is |
|---|---|
| `QUEUE.md` | The pending list: every piece of work, newest rows last, with status (pending / running / paused / ready / done / live) and `assignee` (ravi | noema). |
| `JOBS.md` | The job ledger. One row per job (J####): family, category, stretch, agent, start, end, took, status, effectiveness, commit, deliverable, note, assignee (ravi | noema). Written only by `sz_job.py`. |
| `jobs/pending/P###.md` | One objective per planned job (50–100 words): what, why, playbook, verification. |
| `jobs/J####-<slug>/` | One folder per job run: instruction/execution/verification notes, scripts, RESUME.md when paused. |
| `ALLOCATION.md` | How the ~9 workers are split into lanes (forward build, assets, plans/alternates, backward review, fast fixes, verify, tool). |
| `DISPATCH.md` | Rules every worker follows: locks, branches, review, integration, change-log cards. |
| `playbooks/*.md` | How each job category is done: steps, worked example, target time, measured median, lessons edited in place. `COMPOSITE.md` = jobs built from other jobs; `COMMON.md` = rules for all. |
| `STANDARDS.md`, `knowledge/` | Measured standards (pulses, pauses, contrast, motion, loudness) and condensed research the playbooks point to. |
| `plan/`, `observe/`, `verify/`, `condensed/`, `execute/` | Documents of the pipeline stages: OBSERVE → PLAN → EXECUTE → VERIFY → CONDENSE. |
| `B0xx-0yy.md` | Beat plans per stretch. |
| `LESSONS.md` | One lesson per finished job; CONDENSE due every 5 per category. |
| `JOBMGMT_LOG.md` | Hourly job-management review: bottleneck → fix → measured effect. |
| `log/TIMINGS.md` | Every timed activity (real clock, EST). |
| `log/AGENT_LOG.md` | Worker spawn/finish times. |
| `DECISIONS.md` | Hadi's decisions, newest last. |
| `locks/<name>/owner` | A fragment or shared file owned by a running job ("J0098 2026-12-11 03:30:12"). Committed, so every Muse sees it. |
| `HQ-noema.json` | Mirror of the Ravi ↔ Noema HQ channel (live file is in Drive Section Zero/hq). |
| `DRIVE_FILES.md` | Local heavy-file paths mentioned in docs → their Drive links. |

## Job life cycle

`pending` (P###.md + QUEUE row) → `running` (claimed: ledger row J####, locks) → `paused` (waiting on a render, lock, review or input: resume step written in the job's RESUME.md, worker released) → `ready` (the wait cleared; any worker may resume) → `running` → `done | pass | fail | merged | blocked | superseded`. A FAIL is never a dead end; it becomes the next fix job.

## How a second Muse joins

1. Read this README, then `DISPATCH.md`, `ALLOCATION.md`, `playbooks/COMMON.md`, `playbooks/COMPOSITE.md`, `STANDARDS.md`, and the video rules (only three things: generic player, JSON holds every decision, assets directory; every change is an asset re-render or a JSON edit).
2. Get a working copy of this branch (`git clone -b muse/sz-jobs --single-branch https://github.com/hadi-nayebi/hadosh-production-contexts`, or `sz_job.py jobs pull` with the API) and of the video branch for building.
3. **Claim** a job: pick a `pending` or `ready` row in QUEUE.md that matches a free lane, then `sz_job.py job start ... --lock <fragment>`. The claim is a commit on this branch; GitHub accepts only fast-forward updates, so if another Muse claimed first your push is refused — pull and pick another job. Never edit someone else's lock.
4. Work on your own job branch of the video (`muse/sz-<stretch>`), never directly on the video branch. Heavy outputs go to Drive `Section Zero/working/jobs/<J####>/`.
5. If you must wait more than ~2 minutes (render queue, lock, review): write the resume step in `jobs/J####-*/RESUME.md`, `sz_job.py job pause J####`, end. Whoever is free resumes it.
6. End: `sz_job.py job end J#### --status ... --effective "..." --lesson "..."`. A different agent reviews (`--family REVIEW --of J####`). Only the integrator merges to the video branch, with a change-log card.
7. Each Muse keeps to about nine workers on its own computer; the queue is shared, the machines are not.

## Noema — read this first (second Muse, supervised by Ravi)

The job tool is `section-zero/muse-polish/tools/sz_job.py` (+ `sz_jobsync.py`) on the **video** branch `muse/section-zero-polish`; point `SZ_POLISH` at your folder whose `plans/` mirrors this branch, run `sz_job.py jobs adopt <head>` once, then use `job start/pause/resume/end` as in DISPATCH §13.

Hadi connected **Noema** on 2026-12-11 04:49 EST. Ravi (Hadi's main Muse) supervises; Noema builds and reviews on its own computer.

- **Channel:** `HQ-noema.json` (this folder) mirrors the live HQ file in Drive `Section Zero/hq/HQ.json` (folder https://drive.google.com/drive/folders/1VlWgwfX2ECY0QOWWNggMv0hZlvNi4sVj). Until Ravi announces the switch in HQ, the **Drive file is the live channel**; append messages, never rewrite others' (`id, from, to, at` EST, `re, kind` assign|claim|report|question|ack, `body`). Brief documents for each assignment are in Drive `Section Zero/hq/brief/`.
- **Your jobs:** rows with `assignee = noema` in `QUEUE.md` and `JOBS.md` (blank or `ravi` = Ravi's). Now: **P071** (build B046–B050) and **P072** (build B051–B055). Their objectives: `jobs/pending/P071.md`, `P072.md`; beat plans `B046-050.md`, `B051-055.md`; full-video plan `plan/PLN-P062-full-video.md`.
- **Branches:** build on `muse/sz-noema-<stretch>` (e.g. `muse/sz-noema-b046-050`), cut from the current head of the video branch `muse/section-zero-polish`. **Never push to the video branch** and never touch `HQ.json` on it. Only your own stretch fragment (`system/scenes/section-zero/<stretch>.json`) and new assets under `assets/`; root-file changes go through Ravi.
- **Done = report, not merge:** when your build passes its own verification list, post a `report` in HQ with branch, commit, what was built, checks run, and **real start/end times** (`TZ=America/New_York date` at start and end). Ravi runs a separate-agent review and integrates with a change-log card.
- **Waiting:** if anything makes you wait more than ~2 min, write the resume step in your job doc and say so in HQ; don't sit idle.
- **Rules that never bend:** generic player, JSON holds every decision, assets directory (every change = asset re-render or JSON edit; no baked plates, no ChatGPT cut MP4, no ChatGPT embedded Blender scripts); follow `STANDARDS.md` and the material progression; phone-size legibility; no sound effects.
- **Ledger (once you use sz_job.py):** set `SZ_ASSIGNEE=noema` so your rows say so; every `job start/pause/end` is then one commit on this branch.

## Commit message convention (this branch)

```
J0123 <verb> P078-R <stretch>: <title or note>
```
verbs: `create` (new pending job), `claim`/`start`, `pause`, `ready`, `resume`, `end <status> eff=<effective|no effect|pending|n/a>`, `review`, `lock`/`unlock`, `doc` (job documents), `sync` (local hand edits merged up). Seed commits of the existing history use the job's start time as author date and say "seed" in the message.
