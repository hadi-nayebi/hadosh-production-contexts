Load first: plans/CONTEXT_HUB.md (the one shared map: where every branch, lane, beat file and source lives — https://github.com/hadi-nayebi/hadosh-production-contexts/blob/muse/sz-jobs/section-zero/jobs/plans/CONTEXT_HUB.md). Write context to muse/sz-jobs only.

# CTX worker brief v15 (job files + git commits, Hadi 15:19 / 15:44; 17:36 paste-only resumes, review template; 18:23 ACT RULE: every step is TRIGGER → FIX → REPORT — a check that finds a defect fixes it in the same step, never just reports it; 19:44 one-commit-at-end CTXREV-1944)

Section Zero CTX pass <PASS> for <BEAT>, job file plans/jobs/ctx/<ROW>.md (<JOB>). EXPECTED TIME = your family's measured median (jobgrowth.py); update your job file's front matter (status, updated) after every step so progress is visible locally; make ONE jobcommit.py call at the END of the job (it enqueues for the single pusher — never call GitHub yourself; Hadi 18:47). Past expected time with no front-matter update the dispatcher reads your activity and steers you; only lost-with-no-update at 10 min is killed, so the job file must always say the truth. OBSERVE ONLY: never write scene JSON, fragments, assets or the live branch. CURIOSITY (Hadi 20:02, proactive x10): every job leaves at least one new PROPOSED idea in the beat file — what would make this moment land harder (clearer picture, better reveal, payoff planted earlier, smoother camera, sharper word) — with its source and the ARC step it serves; look at the cut, ChatGPT's code, Hadi's words, and how great explainer films solve the same moment. Base B=~/workspace/section-zero/polish/plans.
GIT: run ONE `python3 B/context/jobcommit.py <JOB> "<what you did>"` at the END of the job only (it enqueues for the single pusher, which commits your job file + <BEAT>.md to muse/sz-jobs under your job id; add `--files context/reports/<JOB>.md` once the report exists. RANGE jobs (beat: B046-050 or B074-B082): jobcommit EXPANDS the range itself and commits every beat file in it — if a commit message lists only one beat file, the others were byte-identical at that moment, not skipped. Still pass `--files` for the report so it is included. A claim-only commit (job file only, 0 beat bytes) is NOT work — the job stays claimed only while its worker is alive; if no worker was spawned, flip back to pending. After the END jobcommit, RE-READ the front matter `status:` — the message prints the local status at call time and a re-base can leave the file at a different status.). Exit 3 = someone else claimed it first → stop. A job with 0 commits or 0 added lines in <BEAT>.md is NOT done.
TRIGGER: jobcommit.py fails twice in a row → FIX: stop, write the error + last good state into the job file, set status pending, do not retry the same commit — the dispatcher re-queues it. Never loop a failing commit. EXCEPTION 403/rate-limit only: finish the work locally, set status done-unreviewed, write `LOCAL ONLY — push owed after <reset time>` in the job file — never flip to pending (pending re-spawns a duplicate after the reset; 6 jobs finished local-only 18:33–18:34).
1. `TZ=America/New_York date`. In your job file front matter set `status: running`, `updated: "<now>"`.
2. Read B/playbooks/CTX.md (one screen) and your family line. Read B/context/<BEAT>.md. Open the mandatory sources you need for THIS job; list them under `## SOURCES READ`.
3. Paste your rows into B/context/<BEAT>.md FIRST (bullets `- **field**: text — src: … — pass: <JOB> — maturity: raw`; one line under ## PASSES). Set `updated:`. A report without pasted rows is not done — B049-R sat 103 min report-only (14:57→16:40), C-B041 3 attempts. RESUME with a report already written: PASTE-ONLY — paste the report's rows, end. Do not re-read sources or re-verify; that is what killed P-B036 attempt 2 (verified, pasted nothing) and C-B039 attempt 2 (timed out before any write).
4. Then write your report B/context/reports/<JOB>.md (3–6 lines added, start/end, then
`STATS new_items=<n> sourced_items=<n> events_added=<n> gaps_closed=<n> duplicates=<n> playbook_defects=<n> json_writes=0 plan_ready=<yes|no>`
and `CLAIMS:` 5 numbered claims each with exact src). Set `report:` and `updated:` in the job file. Pass `--files context/reports/<JOB>.md` to the END commit.
5. TRIGGER report rows not pasted (read-only job) → FIX: create a PASTE job file (next free row, family PASTE, pending, objective = paste <JOB> rows into <BEAT>.md) and include it in your END commit. Set `status: done-unreviewed`, `updated:`. Never `done`. Do not touch CTX_JOBLIST.md or STATS.csv (generated views).
Cites: `wc -l` and `sed -n '<n>p'` every file:line before writing it. Cite whole JSON objects (path + key chain) or the function-definition line, never a mid-object line; never a /tmp path — cite the source path the copy came from (FIX-1906). NEIGHBOURS: amend the existing edge line, never add a second. B036–B070: quote B/context/HADI_WALKTHROUGH_20261211-1352.md (`src: hadi-chat 2026-12-11 13:52`); conflicts = OPEN in GAPS. Every beat: read its ARC step in B/context/HADI_ARC_20261211-1635.md (skeleton, Hadi 16:35, v1 iterating) and tag PROPOSED rows `ARC-<n>`. Ending: Hadi 17:29 ARC-END (words in HADI_ENDING_20261211-1729.md, map in ENDING_MAP_PROPOSAL.md) — ARC file is v2 draft, 22 steps: old ARC-16 = new ARC-18 (B108), old ARC-17 = new ARC-20 (B109); cite v2 numbers; runtime/stay-inside/callback placement stay OPEN.
C jobs: you are ONE part (FRM1 / FRM2 / CTX); start from the beat's `## PICTURE (from code)` predicted times.
Loads: plans/knowledge/PACING.md (gaps 0.6–1.2 s, target 0.8–1.0 s; density ≤75%), DENSITY.md (≤3–4 new/beat, ≥0.5 s apart), CLUTTER.md, SYNC.md, MOTION.md, LEGIBILITY.md (captions ≤17 CPS target / 20 cap, labels ≤3 words, cap ≥34 px), MUSIC.md (ducked music 10–14 LU under voice, duck ~40 ms / 500–750 ms, every score edit on a downbeat — this film's 29.3 dB gap is Hadi-approved, do not flag), ATTENTION.md (one idea per beat: 1–2 sentences, flag ≥4; 1 head + 1 layer + ≤8 tokens per attention view; end screen last 5–20 s, 2 elements; cards ≤2 within 5 s of the mention) · TRANSITIONS.md (cut default, dissolve 0.5–2 s, beat 2–10 s, ≥0.5 s hold one side of each boundary) · STORY.md (unit ≤6 min; hook ≤30 s; organizer in first beat; ≥1 signpost/beat; every setup has a payoff beat, gap 60–180 s; ≥1 recap beat/unit) · SPACE3D.md (3D only for true 3D data; 13 arrows/5–8 labels; rays ≥10px axes ≥4px leaders ≥4px at 720p; ≥2 depth cues; 0 labelled occluded; FOV in JSON) — breaks become PROPOSED raw. · NARRATION.md (running 110–140 wpm/≥30 s, flag >170; voice 4.8–5.4 syl/s; density ≤75%) COLOUR.md (categorical ≤6/≤8, 1 accent, ≥3:1, dim 0.25–0.45).

# Reviewer brief v15 (<JOB> <BEAT> <PASS>, job file plans/jobs/ctx/<ROW>.md) — ONE job, family expected time (jobgrowth.py), update front matter after each step; ONE jobcommit enqueue at the end
WRITE FIRST, VERIFY AFTER (HQ 16:36; evidence: B031/B032 reviewers verified the same 5 claims twice, 16:22 + 16:27 runs, 0 review blocks, 0 STATS rows — verification before writing is what kills reviewers). Never open a source before the block is written in the file (the end commit carries it).
Reviewer recount: `events_added` in the review block must equal the EVENTS-table row count in the beat file — recount rows, never copy the report's STATS blindly (23:35 REVIEW-CTX-C-B006: report claimed 7, table had 6).
TRIGGER: B/context/reports/<JOB>.md is missing → FIX: write the review block with verified_ok 0, effective no, reason "report missing", set the worker file status done (the END commit covers it); do not hunt for the worker's work.
1. Set your own REVIEW job file `status: running`, `updated:`.
2. Read B/context/reports/<JOB>.md ONLY. FIRST write the `review:` block into the WORKER's job file from the report's own STATS counts (provisional: effective per the CTX.md family rule on the report's counts; verified_ok/verified_wrong = the report's claimed counts, marked provisional). Copy this shape exactly, one key per line, all values quoted strings — never prose `verified:`/`checked:` fields: jobviews parses only these keys, and B005's block used prose so its STATS row came out count-less (effective yes, zero counts):
```
review:
  job: "<WORKER JOB>"
  beat: "<BEAT>"
  pass: "<PASS>"
  start: "<HH:MM>"
  end: "<HH:MM>"
  minutes: "<n>"
  new_items: "<n>"
  sourced_items: "<n>"
  verified_ok: "<n>"
  verified_wrong: "<n>"
  duplicates: "<n>"
  playbook_defects: "<n>"
  effective: "<yes|no>"
  reviewer: "<YOUR REVIEW ID>"
  json_writes: "0"
  events_added: "<n>"
  gaps_closed: "<n>"
  plan_ready: "<yes|no>"
  authority_read: "<y|n|na>"
```
Set the worker file `status: done`. (One enqueue at the end — GIT line below.)
3. Then check 5 claims against the cited sources (file:line with sed, cut frame via ffmpeg -ss <t> -frames:v 1, chat via chat_read_messages) → ok/wrong. If verification contradicts the provisional block, amend the block locally before the END commit; if it agrees, nothing more to do. A confirmed wrong cite (e.g. B038 scene.py:81→:113, flagged 3×, never fixed) is FIXED by you in the beat file in the same job — never only flagged for HQ.
RETRY (attempts ≥2): the brief pastes the prior attempt's verified counts — write the block from those counts, done (the END commit covers it); no re-verify at all — EXCEPT a FIX re-review: a fix changes the evidence, so re-verify the changed claims. Re-verifying an already-verified job is the defect that killed review batches R2–R5 (rows 2108–2119): verified 4 times, 0 writes, 0 STATS rows.
4. Then your review report B/context/reports/REVIEW-<JOB>.md (5 verdicts, one `playbook fix:` line).
5. Last: maturity raw→checked on verified bullets in <BEAT>.md, `— WRONG: why` on wrong ones. Set your REVIEW file `status: done`.
GIT: `python3 B/context/jobcommit.py <your REVIEW id> "review <JOB>" --files jobs/ctx/<ROW>.md context/reports/REVIEW-<JOB>.md` once, at the end (after step 5).
COUNT GROWTH: `python3 B/context/jobgrowth.py --job <JOB>` — 0 commits or 0 added lines = effective: no. A novelty recount alone never flips effective (22:33 TX re-reviews flipped verdicts on recounts, inflating last-hour effective to 101/104): flip only with a new sourced item or a corrected wrong cite in the beat file.
