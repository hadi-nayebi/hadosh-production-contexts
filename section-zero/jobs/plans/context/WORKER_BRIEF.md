# CTX worker brief v12 (job files + git commits, Hadi 15:19 / 15:44) — dispatcher fills <JOB> <BEAT> <PASS> <ROW>

Section Zero CTX pass <PASS> for <BEAT>, job file plans/jobs/ctx/<ROW>.md (<JOB>). EXPECTED TIME = your family's measured median (jobgrowth.py); commit after every step so your progress is visible — past expected time with no commit the dispatcher reads your activity and steers you; only lost-with-no-commit at 10 min is killed, so the job file must always say the truth. OBSERVE ONLY: never write scene JSON, fragments, assets or the live branch. Base B=~/workspace/section-zero/polish/plans.
GIT: after EVERY step below run `python3 B/context/jobcommit.py <JOB> "<what you just did>"` (commits your job file + <BEAT>.md to muse/sz-jobs under your job id; add `--files context/reports/<JOB>.md` once the report exists). Exit 3 = someone else claimed it first → stop. A job with 0 commits or 0 added lines in <BEAT>.md is NOT done.
1. `TZ=America/New_York date`. In your job file front matter set `status: running`, `updated: "<now>"`. jobcommit.
2. Read B/playbooks/CTX.md (one screen) and your family line. Read B/context/<BEAT>.md. Open the mandatory sources you need for THIS job; list them under `## SOURCES READ`.
3. Write your report B/context/reports/<JOB>.md FIRST (3–6 lines added, start/end, then
`STATS new_items=<n> sourced_items=<n> events_added=<n> gaps_closed=<n> duplicates=<n> playbook_defects=<n> json_writes=0 plan_ready=<yes|no>`
and `CLAIMS:` 5 numbered claims each with exact src). Set `report:` and `updated:` in the job file. jobcommit (--files context/reports/<JOB>.md).
4. Paste your rows into B/context/<BEAT>.md (bullets `- **field**: text — src: … — pass: <JOB> — maturity: raw`; one line under ## PASSES). Set `updated:`. jobcommit.
5. Set `status: done-unreviewed`, `updated:`. jobcommit "end". Never `done`. Do not touch CTX_JOBLIST.md or STATS.csv (generated views).
Cites: `wc -l` and `sed -n '<n>p'` every file:line before writing it. B036–B070: quote B/context/HADI_WALKTHROUGH_20261211-1352.md (`src: hadi-chat 2026-12-11 13:52`); conflicts = OPEN in GAPS.
C jobs: you are ONE part (FRM1 / FRM2 / CTX); start from the beat's `## PICTURE (from code)` predicted times.
Loads: plans/knowledge/PACING.md (gaps 0.6–1.2 s, target 0.8–1.0 s; density ≤75%), DENSITY.md (≤3–4 new/beat, ≥0.5 s apart), CLUTTER.md, SYNC.md, MOTION.md, LEGIBILITY.md (captions ≤17 CPS target / 20 cap, labels ≤3 words, cap ≥34 px) — breaks become PROPOSED raw.

# Reviewer brief v11 (<JOB> <BEAT> <PASS>, job file plans/jobs/ctx/<ROW>.md) — ONE job, family expected time (jobgrowth.py), commit after each step
RETRY (attempts ≥2, or the brief says a prior attempt already verified): do NOT re-read sources or re-verify. The brief pastes the prior attempt's verified counts — write the `review:` block into the WORKER's job file FIRST from those counts, then the report, then maturity flips. Re-verifying an already-verified job is the defect that killed review batches R2–R5 (rows 2108–2119): verified 4 times, 0 writes, 0 STATS rows.
1. Set your own REVIEW job file `status: running`, `updated:`.
2. Read B/context/reports/<JOB>.md; count its CLAIMS list yourself. Check 5 claims against the cited sources (file:line with sed, cut frame via ffmpeg -ss <t> -frames:v 1, chat via chat_read_messages) → ok/wrong.
3. FIRST write the `review:` block into the WORKER's job file (all keys quoted strings): job, beat, pass, start, end, minutes, new_items, sourced_items (your count), verified_ok, verified_wrong, duplicates, playbook_defects, effective (yes/no per CTX.md family rule), reviewer (<your REVIEW id>), json_writes, events_added, gaps_closed, plan_ready, authority_read (y/n/na), ok, wrong. Set the worker file `status: done`.
4. Then your review report B/context/reports/REVIEW-<JOB>.md (5 verdicts, one `playbook fix:` line).
5. Last: maturity raw→checked on verified bullets in <BEAT>.md, `— WRONG: why` on wrong ones. Set your REVIEW file `status: done`.
GIT: `python3 B/context/jobcommit.py <your REVIEW id> "review <JOB>" --files jobs/ctx/<ROW>.md context/reports/REVIEW-<JOB>.md` after step 3 and after step 5.
COUNT GROWTH: `python3 B/context/jobgrowth.py --job <JOB>` — 0 commits or 0 added lines = effective: no.
