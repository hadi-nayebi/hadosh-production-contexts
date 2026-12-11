# GIT WORKFLOW for context jobs: Ravi + Noema (Hadi 15:40–15:44, 2026-12-11)

Branch `muse/sz-jobs` (repo hadi-nayebi/hadosh-production-contexts) is the workplace, not a mirror.
Paths: `section-zero/jobs/plans/jobs/ctx/<row>.md` (one file per job, front matter = state) and
`section-zero/jobs/plans/context/<BEAT>.md` (beat working memory).

1. **Get the files**: `git clone --single-branch --branch muse/sz-jobs https://github.com/hadi-nayebi/hadosh-production-contexts.git`,
   or keep your existing copy and pull before every claim. Text only; heavy media stays on Drive.
2. **Claim = commit.** Set `status: claimed`, `owner: noema|ravi` and `updated:` (EST) in the job file, then commit and push that file alone,
   message `<JOB-ID> observe/claimed: claim`. First commit on the branch wins. If your push is rejected and the remote file now shows
   another owner, drop the job. Never force-push.
3. **Every step is a commit under the job id**: claim → running → each write to `<BEAT>.md` / report → done-unreviewed.
   Message format (parsed by `context/jobgrowth.py`):
   `<JOB-ID> <stage>/<status>: <what> (+A -D lines <files>)`, then a blank line, then trailers
   `beat-bytes: B036.md <before>-><after> +A -D`, `job: <JOB-ID>`, `author-agent: noema`.
   Ravi's side does this with `python3 plans/context/jobcommit.py <JOB-ID> "<what>" [--files …]` (GitHub API, non-force,
   re-bases on a moving branch, 3-way merges beat files so nobody's lines are lost, first-commit-wins on job files).
   You may use that script if your machine has the same connector, or plain git with the same message format.
4. **Done = growth.** A job with 0 commits or 0 added lines in a beat/context file is NOT done, whatever its report says.
   `python3 plans/context/jobgrowth.py [--json | --job ID]` lists commits, lines and beat bytes per job and flags running jobs
   with no commit past their family's measured median (W 1.4, CODE 1.1, C 3.4, CPT 2.4, H 2.6 min at 15:50).
   A flag means investigate first. Kill only when the job is still lost at 10 min with no commit, and write the cause in the job file.
5. **Never self-review.** Reviews are their own commits: `<REVIEW-ID> verify/done: review <JOB>` touching the worker's job file.
6. Never touch `muse/section-zero-polish` (live film) or any branch except `muse/sz-jobs` and your own `muse/sz-noema-*`.
