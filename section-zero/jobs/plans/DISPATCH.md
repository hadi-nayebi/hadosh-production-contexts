# Section Zero dispatch rules (parallel, document-driven pipeline)

Written 2026-12-10 22:0x EST by 718cb489 for Ravi (orchestrator), from Hadi's requests 21:43–22:00.
Tools: `tools/sz_job.py` (ledger, timing, locks, branches, API worktrees, commits, integration),
`tools/render_slot.sh` (render queue), `tools/split_scene.py` + `tools/split_config.section-zero.json` (scene split),
`system/capture/scene_include.py` / `MuseScene.resolveIncludes` (generic includes). Playbooks: `playbooks/*.md`
(start with `playbooks/COMMON.md`).

## 1. The flow: five document-driven stages
```
OBSERVE ──observation doc OBS-n──▶ PLAN ──instruction doc PLN-n + execution list──▶ EXECUTE (FIX family, 1 job per row)
   ▲                                                                                    │ execution log EXE-J + commit on muse/sz-<stretch>
   │                                                                                    ▼
 Hadi flags / any job's finding ◀── CONDENSED doc CND-n ◀── integrator merge ◀── VERIFY (REVIEW family) verdict VER-J: PASS/FAIL
```
- Four job families (Hadi 21:49): **FIX** (EXECUTE: JSON edits, asset create/remove, audio, integration), **REVIEW/VERIFY**,
  **PLAN** (incl. CONDENSED), **OBSERVE** (find problems, gather context, explore options e.g. the ending).
- Plan types: a stretch plan (one talking point, usually 4–6 beats) (planning coordinator, `plans/INDEX.md`) or an improvement plan spawned by any
  observation (a single defect, a cross-stretch theme, a generic tool change).
- Every job has its own instruction doc (the upstream doc, or a per-row `PLN-n-<step>`), writes one output doc and makes one
  commit. Docs carry upstream/downstream links (template: `playbooks/COMMON.md` §4).
- Docs: local `plans/{observe,plan,execute,verify,condensed}/`, Drive `Section Zero/working/<stage>/`:
  observe `1U-qvzfs9XowYifD3nuWVcyx-yzNdsZAc` · plan `1fys6iQKMUP1asivREnngJvySJCk8Y-xN` ·
  execute `1YnWuV2Bf1t0mgqRcTsly4hOnK6SQHERg` · verify `1p8UUg7D7dBuMEMXBCZWJaBA7D3Ul6Ghf` ·
  condensed `1qmwtinO0fLGJkKUwd4KKhtgBo0twbl0C` · playbooks (in working/plans) `1jZZEI7ZjNXiiL-0sTUoJ27_jWLJZIcbn`.
  Upload: `/opt/hatch/bin/hatch_gws_cli drive +upload <ABS_PATH> --parent <ID>` (path first).
- CONDENSE (from `plans/PIPELINE_LESSONS.md`): the only stage that shows Hadi anything, one screen, seven parts (shown to Hadi;
  effectiveness verdict, "no effective change" forces an instruction fix in the same run; lessons edited IN PLACE into
  playbooks/STANDARDS/plans; next-run checks; time vs medians; new jobs started; taste items for Hadi), ending
  `CONDENSE GATE — PASS`. Sent to Hadi by the main chat once per merge, only after VERIFY fully passed. Template: COMMON §4.
- Adopted rules (COMMON §4b): each job is a real folder `plans/jobs/<J>-<slug>/` (objective, instruction, timestamped run
  records, done.md); docs short (job summaries < 600 words), stale state replaced not stacked; OBSERVE ends with a blind-spot
  check and Hadi's flags enter as observations; PLAN writes success checks before execution; deviations go back to PLAN in
  writing; VERIFY per change = owner's-eye (phone size, in motion) + touched checks, full panel per finished unit; a FAIL never
  blocks, it becomes the next fix in the same run; verdicts are signals, not gates; no gates/scores/kill rules Hadi didn't ask
  for; retire a job whose objective is wrong.

## 2. Independent parts: who owns which file
The scene is a ROOT file plus one FRAGMENT per stretch (4–6 beats around one talking point; list in the split config) (built by `tools/split_scene.py`, joined by the generic
`$include`, proven frame- and sample-identical to the monolith):
- `system/scenes/section-zero-b001-035.final.json` = **root**: objective, story, units, set, grade, warps, cameras, master,
  score clips, shared assets/cues/tracks (everything that existed before the split), room + table, shell groups.
- `system/scenes/section-zero/bNNN-MMM.json` = **fragment** (22 on v19: b001-005 … b106-107; 23 after P017 integrates: b001-005 … b036-040, b041-044, b045-048 … b105-107, see `plans/observe/OBS_stretches.md`): its beats, the render subtrees it
  owns, its voice clips, its `-bNNN` signals/cues, and new assets/cues/tracks/signals it adds.
- Subtree ownership is in `tools/split_config.section-zero.json`. Objects that live across stretches are owned where they
  start (motor yacht, runabout: b021-025; arrows/pulses/kayak/canoe sets: b026-030). A B031 job that moves the motor yacht
  locks **b021-025**. That is the one honest limit of a per-stretch split: list such cross-stretch rows in the plan so the
  dispatcher serialises them.

Rules:
1. **One owner per file at a time.** A FIX job declares the files it edits: `sz_job.py job start ... --lock b021-025[,root]`.
   The lock is an atomic directory `plans/locks/<name>`; a second job asking for it is refused and its JOBS row is marked
   `queued`. `job end` releases it. **Root is never locked by a build or review (P130):** `job start/resume/lock --lock root`
   is refused unless `--force-reason "<why>"` (logged in `plans/LOCKS_LOG.md`). Commit root edits (grade, master, score,
   shared assets, include lines, slate drops) on your branch; `sz_job.py integrate` takes root itself for the merge step only
   (seconds), re-reads live at commit time and structurally merges root/slates.json changes that don't touch the same value
   (include added, slate dropped), so stretches integrate back to back. A legacy holder integrates with `--job <its id>`.
   A time insert (root `duration` changed) is never auto-merged: sync, re-run the shift, integrate. Any sz_job call warns when
   root is held >2 min; `sz_job.py locks` shows holder, age, last commit and OVER 2 MIN / STALE (>10 min, no commit) flags.
2. **One branch per stretch** `muse/sz-<stretch>` (plans/observe/verify docs: `muse/sz-plans`), created from the integration
   branch by `sz_job.py branch`. A job works in an API worktree (`sz_job.py worktree <branch> <dir>`: the film tree at that
   branch head; identical files come from the local mirror, the rest is downloaded) and commits with `sz_job.py commit`
   (refuses if the branch moved: `sync` first). This is the git flow without a local clone (the token connector is API-only;
   the existing push helpers already used the git data API). Never force, never HQ.json/main/opening-1d/dashboard.
   Voice takes: only Ravi requests them in HQ, using the template in `plans/knowledge/VOICE_FAL.md`, and only for Hadi-approved final text (Hadi 01:17); drafts/placeholders = Ravi's TTS.
3. **Asset files are namespaced**: `system/scenes/assets/opening/muse/<stretch>/<job>-<name>.<ext>`; registered in that
   stretch's fragment `assets`. Never overwrite a shared asset file in place.
4. **Shared assets are made once by one job** (the plan names it; others depend on it). If two stretches need the same new
   asset, it goes in the root (committed on the branch, merged by integrate) or in the earlier stretch's fragment.
5. **Generic player/tool changes** (anything under `system/compiler`, `system/capture`, `tools/`) are their own PLAN →
   EXECUTE → VERIFY with an identity proof (frames + audio unchanged where intended), integrated alone.

## 3. How many workers at once (measured, this VM)
Measured basis:
- cgroup: **1.5 CPU, 6 GB** (VM shows 4 nproc / 8 GB; the cgroup is the real limit).
- 21:46: 441 MB available, swap in use, 3–4 Chromium renderers of other workers at 0.4–0.75 GB each.
- 21:59: 36 Chromium processes, 3.5 GB RSS; one capture/review Chromium with the film decoded ≈ 0.7–0.8 GB.
- **22:00 (Ravi): load average 51 (1 min) / 43 (5 min) with ~10 workers; a 247-frame render took 6:00 instead of ~1:10 (×5).**
- 22:01: load 44 / 43 / 26 (1/5/15 min).
- Blender: scene peak ≈ 240 MB (logs), but CPU-bound: a 1.5-CPU box is saturated by one Cycles render
  (stickers ~106–155 s per image alone).
- Conclusion: renders do not run faster in parallel here; two concurrent renders each run ≥ 2× slower and push memory into
  swap, and three or more stall everything (the 22:00 measurement). Throughput is best with **one render at a time**.

- **/tmp is a 512 MB tmpfs** since the 22:10 VM restart (it was disk before): frame dumps, WAVs and clips must go under
  `~/workspace/...` (e.g. the job folder), never /tmp. A full /tmp killed a capture (`OSError: No space left on device`) at 22:30;
  the review audio cache `/tmp/muse-review-cache` also lives there (88 MB at 22:30).

Caps and lanes (P031, Hadi 00:29: "fast jobs have to have their own lane so they're not clogged by long-running jobs"):
| lane | examples | lock | rule |
|---|---|---|---|
| **FAST** `RENDER_LANE=fast` | label / JSON-value check, ≤ 40 frames, warm review server | `plans/render.fast.lock` | refused above 40 frames; killed at 120 s per hold; nice 0 |
| **HEAVY** (default) | Blender, frame sequences, full proxies, ffmpeg encodes, `--audio-only` mixes, live screenshots | `plans/render.lock` (`RENDER_SLOTS=2` only when free mem > 2 GB and load(1m) < 3) | nice 19; **chunked: one hold ≤ 120 s** |
| light | reading, planning, docs, JSON edits by script, validator, git API, Drive | none | up to the worker cap (§10) |
One canonical queue, outside every worktree; worktree copies of `tools/render_slot.sh` are 2-line wrappers that exec it:
```
RENDER_LANE=fast ~/workspace/section-zero/polish/tools/render_slot.sh <≤40-frame command>     # e.g. review.py --time A B --fps F
~/workspace/section-zero/polish/tools/render_slot.sh <heavy chunk>                           # e.g. blender -b … -s 1 -e 24
```
**FIFO, strictly in arrival order (P044, 02:00 EST 2026-12-11):** every call takes a numbered ticket in
`plans/render_queue/<lane>/` and only the lowest ticket(s) (1, or `RENDER_SLOTS` on heavy) may try the lock — no more "whoever
wakes first wins" (before: J0051 waited 4:25 and never got the heavy lock; J0053 waited 343 s on fast). Tickets of dead callers
(pid gone or reused) are removed by the next waiter and logged `STALE-TICKET`; a killed waiter's trap removes its own ticket. A
chunked heavy render re-queues at the BACK after each chunk, so other jobs interleave. `jobwatch.py` prints `queue <lane>: #1 T12
pid… (J0059) → …` and tags a job `[queued fast#1]`. Tests: `plans/jobs/J0059-slot-fifo/test_fifo.sh`.
Every hold is logged to `plans/render_slot.log` (EST start | lane | pid | wait s | hold s | rc | frames | T<ticket> cmd); the holder
is in `<lock>.owner`. Put the job id in the command's paths (e.g. `plans/jobs/J0033-…/`) so waits are attributed to the job.
- **Chunking (heavy):** a Blender/sequence render is called once per chunk sized so one hold ≤ 120 s (measure s/frame on the
  first chunk, then chunk = 120 s ÷ s/frame), re-queuing between chunks so fast checks and other jobs slip in. A hold over 120 s
  is logged `OVER-HOLD` and is a defect in that job's instruction.
- **Full-size PNG checks go through the warm review server (P045):** never call `capture2.py --only` cold for a check; call
  `RENDER_LANE=fast RENDER_FRAMES=<n> tools/render_slot.sh $PY ~/workspace/section-zero/polish/tools/warm_png.py <root scene> - --only f1,f2 --png-dir <job dir>`
  (same arguments as capture2). It sends a `png` job to the warm `review.py serve` page (one browser, no extra RAM), which draws
  with capture2's exact draw + screenshot: **md5-identical to cold capture2** on 5 frames incl. the B021 tilt (proof
  `plans/jobs/J0060-fast-warm/PROOF.md`). Measured holds, 5 frames: cold **57–69 s**; warm, scene unchanged since the last check
  **8–10 s**; warm after a JSON/asset edit (scene reloads, images stay decoded) **~21–31 s**; first job after a server start ~50 s.
  It falls back to cold capture2 by itself when the server is down/too old, when the job's player code differs from wt's
  (player edits must render with their own player), or with `RENDER_COLD=1`. Batch your frames into one call (reload once).
  ACTIVE since 02:31 EST 2026-12-11 (live 9a6f50d, J0067). Restart after a VM reboot: `bash plans/jobs/J0067-warm-activate/restart.sh` — OUTSIDE render_slot (J0081: a server started inside a hold inherited the heavy lock and blocked every render ~8 min; render_slot now runs commands with fd 9 closed and `review.py serve` refuses to start holding a render lock).
  Warm server = `pipeline/wt/system/capture/review.py serve` (root wt = live head, §9.0); a VM restart kills it — Ravi restarts
  it (render_slot warns). Measured 00:37 EST: with a heavy hold active, a 5-frame check waited **0 s** on the fast lane vs
  **120 s** on the old single lock.
- Machine guard: if load(5 min) > 6 or available memory < 900 MB, start no new worker; /tmp is a 512 MB tmpfs — frames go under
  the job folder.

**Watchdog (Ravi, every turn, not only at TLDRs):** run `python3 ~/workspace/section-zero/polish/tools/jobwatch.py` (exit 1 =
something flagged). For each running job: elapsed vs reference (job-level median of done jobs of that category, n ≥ 3, else
20 min), slot wait, minutes since its last TIMINGS row. Every flag is diagnosed the same turn — never "let it run":
- **OVER (> 2× reference):** find the cause (slot wait in render_slot.log, stuck process in `ps`, oversized instruction) and fix it
  (split the job, chunk the render, kill the stuck process) or close and re-queue a smaller job.
- **SILENT (> 10 min with no TIMINGS row):** check the worker (`subagent_list`, its job folder, `ps`). Dead or idle → close it and
  re-queue the job; alive but not logging → tell it to log (a job that doesn't log can't be measured).
- **SLOT (> 60 s waiting):** the job is queueing, not working — move fast checks to the fast lane, chunk the holder.
- **CPU hog:** any non-render process > 30 % CPU for > 10 min is killed (00:30: a stuck `tail|rev|cut|rev` shell ate ~⅓ CPU for 95 min).
- **Job time = one job.** A job's clock starts at its own JOBS.md start and stops at its end. An agent that runs several jobs
  (af27e3ff ran J0026, J0030, J0033) is never shown as one 92-minute bar; the board shows the current job's elapsed only.
- **No long-lived coordinators.** One coordinator per run (one stretch's EXE→VER→CND, or one planning pass); it ends when its run
  condenses. Standing "planning coordinator" style agents are not used: they hide stalls (TOOL-3DLINE sat silent 55 min under one).

## 4. Review before merge
- A FIX job's own checks never count as the verdict. A **different** worker runs REVIEW on the exact commit
  (`playbooks/REVIEW.md`), writes `VER-<J>`, and ends with `--status pass|fail --commit <sha>`.
- FAIL never blocks: the failing items become the instruction of a new FIX job on the same stretch, started in the same run
  (same lock rules). A wrong verdict means the REVIEW playbook gets fixed.
- Scope: per change = owner's-eye check at 412×915 in motion + the checks the change touches; full panel per finished stretch.
- Only the integrator (Ravi, or one named worker; one integration at a time) runs `sz_job.py integrate muse/sz-<stretch>
  --review <J>`. It refuses unless that REVIEW passed on the branch head, and unless the live branch has not touched the same
  files since the fork. It makes ONE squashed commit on `muse/section-zero-polish` (one version step on Hadi's live player),
  then forwards the stretch branch. Then the live page is checked at 412×915 (PUSH-INTEGRATE playbook). Hadi's live player
  only ever gets reviewed changes.

## 5. Who decides what (Hadi 22:15)
- **The plan decides every minor/standard choice** from `plans/STANDARDS.md` (easing, pulse timing, contrast, pauses, loudness,
  motion arcs, label placement, shadow/material per the progression rule, fixing any defect, matching the approved Doc text).
  These are not sent to Hadi as taste; the plan cites the standard and they run automatically.
- **Only story-leading-edge decisions go to Hadi**: the ending, the text-calculator landing, the Attention and Prediction
  sections, wording/story changes, new directions for a unit. The plan lists them as proposals; Ravi brings them to Hadi one at a
  time; only his approved answer becomes execution-list rows.
- Beats 021+ work still waits for Hadi's go per stretch (his consolidation of the stretch plan); plans can be ready earlier.

## 6. Job ledger and timing (every job)
`plans/JOBS.md` (written only by `sz_job.py`, file-locked):
```
| job | family | category | stretch | agent | title | start (EST) | end (EST) | took | status | effective | commit | deliverable | note |
| J0007 | REVIEW | REVIEW | b021-025 | 1a2b3c4d | verify J0005 label contrast | 2026-12-10 22:40:01 | 2026-12-10 22:51:13 | 11:12 | pass | effective: min contrast 2.1→6.3 | [abc1234](https://github.com/.../commit/abc1234…) | [VER-J0007](drive link) | |
```
- family ∈ FIX (= EXECUTE), EXECUTE, REVIEW, PLAN, OBSERVE; category = playbook name, checked by the tool: atomic JSON-1,
  ASSET-ADD, ASSET-SWAP, ASSET-REMOVE, ASSET-FLIP, PULSE-ADD, LABEL-EDIT, CUE-RETIME; larger JSON-M, JSON-P, IMG-T, IMG-C,
  BL-S, BL-SEQ, AUD-V, AUD-M, RND-R; COMPOSITE; REVIEW, OBSERVE, PLAN, CONDENSED, PUSH-INTEGRATE (+ legacy TOOL, PIPELINE,
  RES, CHK, PUSH, AUDIT until they get playbooks). P090: every `job end` carries --effective and --lesson; REVIEW needs
  --of and a different agent; CONDENSE every 5 jobs per category (COMMON §5).
- status: queued → running → done (FIX) / pass / fail (REVIEW) / blocked → merged (integrator sets it on the FIX and REVIEW rows).
- effective = set by CONDENSE (and corrected by Ravi's audit): `effective: <metric before→after>` | `no effect` | `faked`.
- commit = the job's commit link (REVIEW: the commit it reviewed); deliverable = Drive link of its output doc.
- `job start` / `job end` take the real EST clock; `job end` appends the matching TIMINGS.md row
  (`| MM-DD HH:MM:SS–HH:MM:SS | <category> | J… family stretch: title (status) | took | id8 | commit deliverable |`).
  Sub-steps worth their own median (each RND-R render, each Blender run) are logged as extra TIMINGS rows with
  `TZ=America/New_York date` taken at start and end.
- Workers also log spawn/finish in `tldr/AGENT_LOG.md` (`| id8 | role | YYYY-MM-DD HH:MM:SS | running |`).
- The TLDR reads JOBS.md for workers by family (running/queued per family, pass/fail counts, lag vs the category median).
- Every playbook ends with: **append/update your JOBS.md row.**

## 7. Plan owns both lists; effectiveness is measured (Hadi 22:15)
- **PLAN writes the EXECUTION LIST and the VERIFICATION LIST** (plus the context each job needs). EXECUTE jobs only run their
  execution-list rows: they never invent steps or write their own checks (a step that cannot be done as written goes back to
  PLAN in writing). VERIFY jobs only run the verification list (plus the universal validator/identity checks); a check they
  think is missing is reported to PLAN as a finding, not improvised into the verdict.
- **Every plan defines before/after numbers** that prove its observation is resolved: the metric, how it is measured
  (script/command), the BEFORE value measured now, and the target AFTER (e.g. "min label contrast B030 188.2–195.9 s:
  2.1:1 → ≥ 4.5:1, `tools/contrast_probe.py`"; "pulse peak − onset: 120 ms → ≤ 45 ms"; "one-frame pops: 3 → 0").
- VERIFY measures the AFTER with the same command and records both numbers with evidence. CONDENSE marks each job
  **effective** (metric met, observation resolved), **no effect** (metric unchanged or observation still visible) or
  **faked** (claimed but evidence missing/contradicting), and writes it to the `effective` column. "No effect" forces an
  instruction fix in the same run; "faked" also triggers the audit below on that agent's other jobs.

## 8. Fakery audit (Ravi, regularly)
Every ~30 min while jobs run, and before each CONDENSE is sent to Hadi, Ravi (or a REVIEW worker he names, never the job's
own agent) samples finished jobs (all jobs since the last audit when ≤ 5, else 5 incl. every PASS that is about to merge):
1. **Evidence exists**: every claim in the EXE/VER doc links a file/frame/clip/commit that exists (open it; Drive link resolves,
   commit sha is on the branch via `gh.py`, PNG/clip is not empty and shows the claimed beat/time).
2. **Checks actually ran**: the command output quoted in the doc can be reproduced: rerun the cheapest check (validator
   SUMMARY line, one metric probe, md5 of 2 identity frames) and compare. A quoted number that does not reproduce = faked.
3. **Clock is real**: JOBS/TIMINGS start/end agree with git commit times and Drive upload times (no future or back-filled times).
4. **Numbers moved**: the plan's BEFORE/AFTER metric values are measured, not copied from the target.
5. **Diff matches the instruction**: the commit's changed files/keys equal the execution-list rows (no extra edits, no missing rows).
Result per job: OK / FAKED (+ which item). FAKED → `effective` set to `faked`, the job's commit is reverted on its stretch branch
by a new FIX job (never force-push), the agent is not reused, and the audit line goes into the next CONDENSE and the TLDR.
Log the audit as a REVIEW job (`--cat AUDIT`) in JOBS.md.

## 9. Dispatch procedure (Ravi)
0. **Watchdog + warm server first:** run `tools/jobwatch.py` and act on every flag (§3). **Warm review server (CND-1):** before the first EXECUTE job of a run, the integrator starts the shared warm review
   server (`system/capture/review.py serve`) and confirms it answers; every EXECUTE/REVIEW clip then uses it (both B016–020
   EXE clips rendered cold without it).
   **Base worktree:** base worktree `pipeline/wt` must equal live head; refresh after every merge (J0054, EXE-wt-refresh.md). Use `python3 plans/jobs/J0121-music-merge/refresh_wt.py` (blob-compares and updates only what changed; `sz_job.py sync pipeline/wt` does NOT work — no state file).
1. Take the next approved PLN doc; for each execution-list row in dependency order: check its lock is free and the render
   queue length; spawn a worker with the row as instruction (playbook name, lock list, branch, upstream doc link).
2. When a FIX row ends `done`, spawn its REVIEW worker (different agent).
3. On PASS, integrate (one at a time), check live at 412×915, then a CONDENSE job writes CND-n; the main chat sends Hadi that CND
   (one screen + voice). Nothing else is shown to Hadi as progress.
4. Keep OBSERVE workers sweeping integrated ranges (fresh eyes on legibility, motion, sync) so Hadi only flags taste.

## 10. Pending queue and running mix (Hadi 22:53)
- New work becomes a PENDING job immediately: `plans/jobs/pending/P###.md` with a 50–100 word objective, stage, stretch/lock, upstream link; listed in `plans/QUEUE.md`.
- Ravi keeps about 9 jobs running at all times (never 10+), spread across stages: some big PLAN/OBSERVE, some EXECUTE, some VERIFY/REVIEW, 1–2 specific tool jobs. Render cap (§ caps) still holds: render jobs queue on the slot.
- When a job finishes, Ravi picks the next pending job that has its locks and inputs free, marks it running in QUEUE.md, and spawns it. No asking Hadi.

## 11. Stretches are 4–6 beats by talking point (Hadi 23:17)
- A stretch = consecutive beats around ONE talking point; 4–6 beats is the starting distribution (3 or 7 only with a written
  `size_reason`). Source of truth: `tools/split_config.section-zero.json` → `stretches: [{id, from, to, talking_point}]`;
  `tools/split_scene.py` refuses gaps, overlaps and out-of-range sizes. Evidence and the B001–107 grouping: `plans/observe/OBS_stretches.md`.
- Beat ids are stable: never renumber. A new beat takes the previous id plus a letter (B042a, B042b); a deleted id is never reused;
  display order = order in the joined beats. Membership is positional (between `from` and `to`), so an inserted beat joins its stretch
  and the stretch id / fragment file name never change. Plans, jobs, branches and locks use the stretch id (`muse/sz-b041-044`).
- Regrouping touches the root include lists, so it lands as one integration (integrate takes `root` for the merge) while no job
  holds an affected fragment. Finished/in-flight stretches keep their ids.

- Watchdog nudge lesson (01:23 EST 2026-12-11): a nudge to log a row can make a worker end its job; nudges must say "log the row, then CONTINUE your job".

## 12. Every merge adds a change-log card (Hadi 01:32)
The live player's loading page shows the last five updates as cards from `section-zero/muse-polish/CHANGELOG.json` (newest first), then a Play button (no autoplay). So:
- **Every merge to `muse/section-zero-polish` adds one card in the same commit:** `sz_job.py integrate <branch> --review J#### -m "…" --card card.json`. The tool fills version, date and commit; it refuses without a card unless `--no-card "<why>"` (nothing to see or hear).
- card.json: `title` (≤8 plain words — the tool refuses more; count before writing a brief, J0213/J0211 had to cut Ravi's titles, e.g. "Beats 21–25: clearer labels"), `bullets` (1–3 short lines of what Hadi will see or hear, ≤45 characters each, no jargon, no job numbers), `beats`, `timecode` (m:ss–m:ss), `tag`: `LIVE CHANGE` (picture/sound changed) · `STORY` (script/voice/story decision) · `TOOL` (how it's built, nothing to see).
- Story or tool jobs that matter to Hadi (arc locked, new layer merged) may add a STORY/TOOL card by editing CHANGELOG.json directly (prepend an entry, same fields + `version`, `date`, `commit`, `branch` if not the live branch). HQ-only commits: no card, or one grouped "Voice requests to ChatGPT" STORY card.
- Write cards in plain words, British Dyslexia Association style: short lines, one idea per line, no italics, no all-caps.

## 13. Job branch (P103, Hadi 2026-12-11 04:38)
plans/ is a synced copy of `muse/sz-jobs` (folder `section-zero/jobs/`), shared with Noema (second Muse). Every `sz_job.py job start|pause|ready|resume|end|set` and `lesson-condensed` is one commit there (`J0123 <verb> P078-R <stretch>: <title>`), pulled first and pushed fast-forward only: first push wins a lock/claim; a refused push re-runs the command on the fresh state. Job documents: `sz_job.py jobs push -m "J0123 doc P078 b082a-082d: <what>" [paths]`. `jobs pull` / `jobs status` to see others' changes. Heavy files never go there: Drive Section Zero/working/jobs/<J>/ + DRIVE_FILES.md. Waiting >2 min: write RESUME.md, `job pause J --resume "<step>"` (locks kept); whoever frees the wait runs `job ready J`; the next worker runs `job resume J --agent <id>`. Noema's rows: `SZ_ASSIGNEE=noema`.
Hourly sync (TLDR, one line, from ~/workspace/section-zero/polish): `python3 pipeline/wt/tools/sz_job.py jobs push -m "sync: hourly $(TZ=America/New_York date +%H:%M) EST"` — pushes every changed job doc + ledger as one commit, makes no commit when nothing changed (takes ~1–2 min; never every turn). A command that refuses its own checks (e.g. `job end` without `--effective`) makes no commit and leaves files as they were (P111); only a lock-held `job start` commits its `queued` row. After every pull, two versions of the same JOBS row (same id/start/agent) collapse to the latest state; two different jobs with one id are kept, warned and listed by `job audit` — renumber the newer one.
