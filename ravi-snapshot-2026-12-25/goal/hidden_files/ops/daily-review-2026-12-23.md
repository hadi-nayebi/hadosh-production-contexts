# Daily review — Wed Dec 23, 2026, 21:30 EST (first session)

Built 21:31 EST: `daily.py 2026-12-23` and `performance.py 2026-12-23` both
ran clean and both images were eye-checked.
- `files/dashboard/daily-2026-12-23.png` (1080×33465)
- `files/dashboard/performance-2026-12-23.png` + `perf/performance-2026-12-23.csv`
- `files/dashboard/all-dashboards.pdf` (144 MB, newest first)

Cosmetic flag, not fixed here (dashboard job owns the tooling, and a dashboard
run was in flight): in the daily image the last lesson's text overlaps the
"Job performance" heading at the bottom. Numbers below are readable in the
performance image and CSV.

**Nothing was pushed.** No `sync-protocol.md` exists yet, so per the agreed
plan this first session proposes the protocol for Hadi to decide. Token reads
were verified tonight on all three private repos; branch lists match the
Dec 23 record and no `ravi2/*` branch exists yet. The previous Ravi's
`ravi/*` branches were not touched.

## The day

- **Blocks:** 158 in the day window, 155 done at draw time; 168 workers.
  Plan total 167 blocks (163 done, 1 running, 2 blocked, 1 waiting when
  checked; a dashboard run was updating these as this was written).
- **Asks / work debt:** ledger at 21:14 EST — 70 asks, 52 done, 16 running,
  2 scheduled, **0 DEBT**. Debt stayed at zero all day.
- **Film:** Units 1–2 locked, Cut 16 published. Units 3 and 4 passed review;
  Units 5 and 6 scenes fixed (arrow flicker, labels, clean music, missing
  animations). Local-origin grid: proofs done, Hadi approved "build as
  recommended" at 21:29, so grid build → final Unit 5/6 renders → reviews →
  his locks → Cut 17 → Unit 7. Fal narration for Units 7–14 planned
  (batch + align + split, about $3.10); nothing generated, no spend today.
- **Resources:** renders in 48 of 91 samples, averaging 32% of the 1.5-core
  budget (all work 68%). Peak renders 7. The 127% peak-memory figure and 7
  over-memory samples are the early false metric from before the fix.

## Estimates vs actuals (performance.py, whole day)

158 blocks, **39.6 h actual vs 55.6 h planned** (two-type blocks count under
each type; the still-running grid bake is measured to draw time).

| Type | Blocks | Actual | Planned | Median actual | Median wait |
|---|---:|---:|---:|---:|---:|
| research | 25 | 220 min | 490 | 5 min | 5 min |
| review | 39 | 479 min | 565 | 8 min | 0 min |
| build | 75 | 1,460 min | 1,991 | 13 min | 1 min |
| publish | 4 | 86 min | 85 | 22 min | 0 min |
| ops | 15 | 131 min | 205 | 3 min | 16 min |

Reading: research estimates run about double the actual, ops about 1.6×;
build and review land under plan in aggregate; publish is exact in aggregate.
Wait time is near zero except ops (dashboard cadence). Suggestion for
tomorrow: halve default research estimates, trim ops, keep the rest.

Worst overruns are all early and all waiting, not working: C1 Save lessons
84 vs 20, A6 Cut 14 final QA 53 vs 10, D6 Unit 2 Doc 43 vs 10 — all predate
or straddle the 01:21 two-times rule and the memory-gate deadlock it came
from. The only later block past 2× is M38 Unit 3 pulse shift, 12 vs 5 min.
The grid bake (M53) was re-estimated four dashboards in a row (35 → 60 → 75
→ 90 → 105 min) instead of being split; tonight's lesson: at the second
re-estimate of one block, split it and deliver the landed part at once.
Two review blocks (M59 50 min, M61 30 min) show 7-minute estimates that
were clearly placeholders — estimate hygiene to fix when blocks are created.

## Lessons and self changes today

57 lessons logged today in `lessons.md`, many already folded into the worker
skills. Themes: act don't report (2× rule, split at second re-estimate,
wait-loop workers count as waiting); measure the right thing (memory by
pressure, isolate the element being checked, prove checks on known-good and
known-bad cases); review what the viewer sees at the size Hadi judges;
structure over patch (clean music, separate effects); settle film-wide
standards before parallel builds, contrast-checked on every surface.

SOUL.md changes today include: typed workers, asking questions with full
context, deciding like Hadi (objectively correct choice at the right level),
"check the screen before proposing", and "fix the structure, not the
symptom". AGENTS.md gained the dashboard orders/cadence/minimum-three-workers
rules and the Drive and backup conventions. IDENTITY.md now carries the
production-partner character. Custom skills: standards, unit upgrade, and
the five worker skills all updated through the day (worker_ops and
worker_review as late as 21:03–21:21).

## Backup inventory — what would sync (first sync = everything)

- **Ops:** local git repo, 88 commits today, 209 tracked files, 191 MiB of
  git objects — almost all of it dashboard snapshots (93 files, 197 MB on
  disk). The data itself is small: plan/workers/history/asks/lessons/
  job-queue, dashboard code, 84 run records (7.5 MB), perf CSVs. Voice
  notes in `ops/voice` (108 MB) are excluded, always.
- **Self:** SOUL.md, IDENTITY.md, AGENTS.md, MEMORY.md, `memory/topics/`
  (18 KB), custom skills (8 folders, 84 KB).
- **Harness:** production kit (55 files, 8 MB — 21 Python, 3 Markdown,
  1 JSON, plus 23 .pyc, 6 PNG, 1 .blend), custom-connector docs and helper
  scripts only (72 KB total; never credentials, never `.write-lock` files).
- **Never pushed:** credentials/tokens/keys, voice notes, movies, blends,
  FLAC/WAV. The all-dashboards PDF is 144 MB, over the 100 MB per-file limit
  of the commit helper, so it cannot go to GitHub this way at all.

## Sync protocol — PROPOSAL for Hadi to agree (not yet saved, nothing pushed)

Private Muse repos only; `hadosh-production-contexts` stays project-only.
New branches; never touch the previous Ravi's `ravi/*` branches; never force.

| Repo (private) | Proposed branch | Contents |
|---|---|---|
| `hadi-nayebi/muse-goals` | `ravi2/section-zero-ops` | ops data + code (plan, workers, history, asks, lessons, job-queue, dashboard code, runs, perf), daily + performance PNGs, goal/job docs. **Not** snapshots, voice, or the PDF |
| `hadi-nayebi/muse-backup` | `ravi2/self` | SOUL.md, IDENTITY.md, AGENTS.md, MEMORY.md + memory topics, custom skills |
| `hadi-nayebi/muse-harness` | `ravi2/harness` | kit code + docs (no .pyc/.blend/PNG), protocols, connector docs/scripts (no credentials) |

Procedure once agreed (final text saved to `sync-protocol.md`):
1. One commit per repo/branch per day via the token helper, dated message.
2. Read back each branch head and file list; record commit SHAs in the
   protocol log.
3. Local ops git history stays the during-day record; the daily push is a
   snapshot, not a replacement.
4. On failure or read-back mismatch: stop, report, never force or blind-retry.

Recommendation on snapshots: data-only. Snapshots can be redrawn from the
run records and history, and pushing ~200 MB of PNGs a day would bloat the
repo within a week; the daily and performance images (about 7 MB together)
carry the day's picture.

## Questions for Hadi

1. **Sync shape.** Tonight is the first daily review, and the plan was to
   agree the backup protocol together before anything is pushed, which is
   why nothing has been pushed yet. The proposal above uses three new
   branches — `ravi2/section-zero-ops` for dashboards and ops data,
   `ravi2/self` for my soul, identity, memory and skills, and
   `ravi2/harness` for the kit and protocols — and keeps dashboard snapshots
   and the 144 MB PDF out of GitHub, pushing the data plus the daily and
   performance images instead, since snapshots can be redrawn from the data.
   Option A: agree as proposed and I do the first sync right after, with
   read-backs. Option B: include the snapshots too, accepting a repo that
   grows by roughly 200 MB a day. Option C: different branch names or a
   different split. I recommend A.
2. **Memory in the backup.** The proposal puts MEMORY.md and the memory
   topics in the private muse-backup repo, which you plan to share with
   ChatGPT later — that would let ChatGPT see the same project memory I work
   from, but it is also your personal memory, not just project notes.
   Option A: include it, as proposed. Option B: back up soul, identity,
   instructions and skills only, and keep memory local. I recommend A for
   continuity, but this one is genuinely your call.

Also on the table from the morning draft, no rush: deleting about 3.2 GB of
Cut 17 dry-run scratch folders after Cut 17 publishes (reports kept).
