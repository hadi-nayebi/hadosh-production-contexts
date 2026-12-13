# Playbooks: common rules (read this first, every job)

Pipeline (Hadi 21:43–21:53): **OBSERVE → PLAN → EXECUTE (FIX) → VERIFY (REVIEW) → CONDENSED**.
EXECUTE is SINGLE (1–2 atomic steps: JSON-1, ASSET-ADD/SWAP/REMOVE/FLIP, PULSE-ADD, LABEL-EDIT, CUE-RETIME) or COMPOSITE
(ordered steps, each following its own playbook): `COMPOSITE.md` (Hadi 03:30). Atomic medians: `ATOMIC_MEDIANS.md`.
Every job has its own **instruction doc** (written by the job that created it) and produces exactly one
**output doc** plus one **git commit**. Rules for dispatch, worker caps, branches: `../DISPATCH.md`.

## 1. Every job, start to end
```
POL=~/workspace/section-zero/polish; T=$POL/pipeline/wt/tools        # tools (after the split lands: in your worktree, tools/)
J=$(python3 $T/sz_job.py job start --family FIX --cat JSON-M --stretch b021-025 --agent <id8> --title "<short>")
#   prints J00NN and appends a 'running' row to plans/JOBS.md with the real EST clock
...work...
python3 $POL/plans/context/stage_writer.py enqueue $J --root <worktree> --base-from <pristine> --msg "execute/ready: <what>" <rel paths>   # lands on muse/sz-next; never a job branch
python3 $T/sz_job.py job end $J --status done|pass|fail|blocked --deliverable "<Drive link of your output doc>"
#   fills end/took in JOBS.md and appends the matching TIMINGS.md row (same clock readings)
```
- Clock: only `sz_job.py` or `TZ=America/New_York date '+%Y-%m-%d %H:%M:%S'` at the moment. Never typed afterwards.
- Spawn/finish row in `$POL/tldr/AGENT_LOG.md`: `| id8 | role | YYYY-MM-DD HH:MM:SS | running |` → set finish time + `done`.
- Every render-heavy command (Chromium capture/review, Blender, ffmpeg, `--audio-only`) runs through the render queue:
  `tools/render_slot.sh <cmd>` — two lanes (DISPATCH §3, P031). **Fast checks: `RENDER_LANE=fast tools/render_slot.sh …`, ≤ 10 frames per call**
  (own lock, warm review server, killed at 120 s; a 20-frame call waited ~4 min then hit the cap, two 10-frame calls passed — J0221). Everything else is HEAVY (one at a time, nice 19) and must be **chunked so one
  hold ≤ 120 s** (call render_slot once per chunk). Keep your job id in output paths so waits are attributed. Light work goes on while you wait.
- **Waits > 2 min release the worker (P100, Hadi 04:16).** Never sit in render_slot behind a queue or a long render: queue it with
  `tools/render_request.sh $J [--lane fast|heavy] -- <cmd>` (one per render; `--only` lists >20 frames are split into ≤20-frame holds),
  then `python3 $T/sz_job.py job pause $J --resume "wait render: <exact next step>"` and END (name the wait: render|lock|review|input).
  The render runner marks the job `ready` when its renders finish; the next free worker runs `sz_job.py job resume $J --agent <id8>`.
  Short checks with nobody queued may still run directly.
- Audio/voice/transcript work: follow `plans/knowledge/VOICE_FAL.md` (fal clone only for Hadi-approved final text; drafts use Ravi's TTS).
- Never edit `push/section-zero/muse-polish/` (shared read-only mirror) or another job's worktree. Never HQ.json, main,
  section-zero/opening-1d, dashboard. Never force-push. 403/429 rate-limit from GitHub = hard stop, report.
- **BEAT COMPARTMENTS (2026-12-13, schema `plans/context/JSON_COMPARTMENTS.md`): film time is NEVER stored below the
  root.** Beats are an ordered sequence of closed compartments in beat-local seconds; the compiler derives every start.
  A beat stores only `timing` (`src` picture range | `lead_s`+`tail_s` spoken | `hold_s` silent, + `pause_after_s`
  value); a voice clip stores `beat` + `at` (beat-local speech onset, one onset for all voice modes — variants differ
  only by asset id, a variant `time` field does not exist); cross-beat items anchor to beat ids (`["@B037", 1.2]`,
  music `at: ["B049", 0]`). Writing a `start`/`end`/`time`/`duration_s`/`at_s` into a beat/clip/unit/music edit =
  validator ERROR (validate_scene runs validate_compartments). An insert is a pause VALUE
  (`tools/audio_layout.py ROOT --pause B016 2.0`), never time_insert. After a pause/take change:
  `tools/sequence_cache.py ROOT` + `tools/music_fill.py ROOT --write`. New visuals: `beat.visual.nodes` /
  `unit.visual.nodes` with explicit ends; speech-coupled events anchor to `word_id`.
- Edit rule (Hadi): a change lives in exactly one of two places: the scene JSON (your stretch fragment) or an asset file.
  Never in the player/compiler for video-specific decisions. Generic player features = their own PLAN + REVIEW.
- Never copy an objective defect; never apply a story-leading change Hadi has not approved; standard choices come from the plan (DISPATCH §5).

## 2. Paths after the split
- Root scene: `system/scenes/section-zero-b001-035.final.json` (film-wide: objective, story, units, grade, warps, cameras,
  master, score, shared assets/cues/tracks, room/table, shell groups).
- Stretch fragment: `system/scenes/section-zero/bNNN-MMM.json` = `{beats, nodes{slot:[subtrees]}, audio_runs{slot:[clips]},
  signals{}, cues{}, tracks{}, assets{}}`. New assets/cues/signals for your stretch go in YOUR fragment's dicts
  (a duplicate key anywhere = load error, by design). Asset srcs and includes are relative to the ROOT file.
- Ownership of each subtree: `tools/split_config.section-zero.json` (e.g. motor-yacht-set is owned by b021-025 even
  when B031 animates it; such a job must hold the b021-025 fragment lock).
- New asset files: `system/scenes/assets/opening/muse/<stretch>/<job-id>-<name>.<ext>` (namespaced, no clashes).
- Joined view for any script: `python3 -c "import sys;sys.path.insert(0,'system/capture');import scene_include as s;..."`
  `scene_include.load(root)` returns the whole film. To EDIT, load and write only your fragment file
  (`json.dump(frag, f, ensure_ascii=False, indent=1)` + newline, same as split_scene.py).

## 3. Universal verification (every FIX job, before commit)
1. `python3 tools/validate_scene.py system/scenes/section-zero-b001-035.final.json` → `0 errors, 0 warnings`, smoothness hits 0.
2. Look at the result: warm PNG frames of the changed beats (+1 s each side, every 0.5 s) as a contact sheet; motion props checked
   against their surface frame by frame; audio changes listened on the take files. NO REVIEW CLIPS (Hadi 2026-12-13 14:04): never render an MP4 review proxy/clip. Look = warm PNG frames (tools/warm_png.py … --only) + motion stats from frames; listen = the take files / live link once pushed. Hadi watches the live link only.
3. Label legibility across the changed range (AGENTS 21:33): every text/label readable at every sampled frame.
4. Untouched ranges unchanged: identity frames outside your range (`tools/warm_png.py … --only` before vs after on the fast lane, md5 equal — DISPATCH §3).
The REVIEW job repeats all of this independently; your own check is not the verdict.

## 4. Doc templates (one per stage; local mirror `plans/<stage>/`, Drive `Section Zero/working/<stage>/`)
Every doc starts with this header block, links filled in (Drive links once uploaded, `—` if none):
```
# <DOC-ID>: <title>
- stage: OBSERVE | PLAN | EXECUTE | VERIFY | CONDENSED      - job: J00NN (JOBS.md)   - agent: <id8>
- upstream: <doc id + link that ordered this>                - downstream: <docs this spawned; appended later>
- stretch/scope: <stretch id, e.g. b041-044> | whole film | <topic>             - branch / commit: muse/sz-... @ <sha7 link>
- started / finished (EST, real clock):
```
Doc ids: `OBS-<n>`, `PLN-<n>`, `EXE-<J id>`, `VER-<J id>`, `CND-<n>`. Body per stage:

**OBSERVE (observation doc)**: what was looked at (beats, frames, audio, sources) → findings table
`| # | time/beat | what is wrong or could be better | evidence (frame/clip link) | objective defect, standard choice (plan decides) or story-leading (Hadi) | severity |`
→ context gathered (files, standards cited) → options explored (for open questions, e.g. the ending) → recommended next
plans (each becomes a PLAN instruction).

**PLAN (instruction doc + execution list + verification list)**: goal and why (link observation / Hadi words) → context the
jobs need → standards cited (`plans/STANDARDS.md`) → decisions (minor/standard choices decided here from STANDARDS, auto-applied)
vs proposals (only story-leading-edge: ending, text calculator, Attention, Prediction, wording → Hadi) → **effectiveness metric**
`| metric | measured by (command) | BEFORE (measured now) | target AFTER |` → **execution list**
`| step | job category | fragment/asset owned | exact change (node id, track, values, asset spec) | depends on | playbook | verify by |`
→ **verification list** `| check | for rows | method/command | pass condition | evidence to attach |` (VERIFY runs exactly
this, plus validator + identity outside the range; EXECUTE never writes its own checks). Each execution-list row becomes one EXECUTE job with this doc as its
instruction (or the PLAN writes a short per-job instruction `PLN-<n>-<step>`).

**EXECUTE (execution log)**: instruction followed (link) → what was done, per step with real timestamps → files changed
(paths, blob sha7) and commit link → self-check results (validator line, frame sheets) → deviations from the
instruction and why (none allowed silently) → open issues.

**VERIFY (verdict)**: commit reviewed (sha) + instruction + execution log links → effectiveness metric BEFORE / AFTER (same
command as the plan) → checks table (the plan's verification list, row by row)
`| check | method | result | evidence image/clip |` (motion f-by-f, pops, rim crossings, label legibility over time, sync,
pulse rule, material progression, untouched-range identity, validator) → **PASS** or **FAIL** with the failing items as a
new instruction for a fix job.

**CONDENSED (CND-n)**: format from `plans/PIPELINE_LESSONS.md` §4 (Luna's Condense, with Hadi's corrections). One screen;
written only after the integrator merged work whose VERIFY fully passed; it is the one thing the main chat sends Hadi per
merge (with voice):
```
# CND-<n>: <stretch/topic> → v<NN> (<sha7 link>)       upstream: VER-J… / EXE-J… / PLN-n      agent, start/end EST
1. SHOWN TO HADI (only VERIFIED + MERGED): one line per change, beat + time, before/after image or clip link;
   live player checked at 412×915: yes/no.
2. EFFECTIVENESS: per job effective (metric before→after met) | no effect | faked (written to JOBS.md `effective`); what this cycle changed that matters (defects closed / beats improved), or NO EFFECTIVE CHANGE + why
   (that forces an instruction fix in this same run).
3. LESSONS → INSTRUCTION LAYER, applied IN PLACE (not appended): file (playbooks/<CAT>.md, STANDARDS.md, DISPATCH.md, a plan),
   passage old → new, the evidence, label demonstrated | candidate. At least one unless the evidence shows none was taught.
4. NEXT-RUN CHECKS: a named probe per change for the next OBSERVE/VERIFY to run first: TOOK EFFECT / DID NOT / NOT YET TESTABLE.
5. MEASURED TIME: jobs merged, per-category durations vs STATS.md medians (lagging flagged).
6. NEW JOBS STARTED: OBS/PLN ids created from what this taught, or "none: <reason>".
7. TASTE ITEMS WAITING FOR HADI (one at a time), or none.
CONDENSE GATE — PASS  (names the file + line edited in 3 and the evidence)
```

## 4b. Rules adopted from PIPELINE_LESSONS (Hadi's corrections to Luna's system)
- **Each job is a real folder** `plans/jobs/<J id>-<slug>/`: `objective.md` (one paragraph), `instruction.md` (or a link to the
  upstream doc row), timestamped run records `run-<HHMMSS>.md`, `done.md` (outcome + links). The stage doc (OBS/PLN/EXE/VER/CND)
  is the job's output; job summaries < 600 words. Replace stale state in place; never stack overrides.
- **OBSERVE first**, never jump to action. Every OBS ends with a **blind-spot check** (what was NOT looked at and why: ranges,
  audio, phone size, motion, legibility). **Hadi's flags enter as observations** (an OBS row with his words and time).
- **PLAN writes the success check of every execution-list row before execution** (what VERIFY will look at, at phone size, in motion).
- **Deviations go back to PLAN in writing**: an EXECUTE job that cannot follow its instruction stops that row, writes why in its
  log, and the plan is amended (new PLN revision) before it continues.
- **VERIFY per change = owner's-eye check** (the rendered thing at phone size, playing, as Hadi sees it) **+ the checks the change
  touches**; the full panel (REVIEW.md steps 3–10) only per finished unit (a stretch). Grade against the professional reference,
  never against our own previous version.
- **A FAIL never blocks**: it is written as the next fix instruction and that fix runs in the same run. Verdicts are signals, not
  gates: if a verdict is wrong, fix the reviewer's instruction. (Merging into the live branch still needs the PASS: Hadi's rule
  "only verified changes reach the live player".)
- **Fix defects in the same run**; reporting a failure fixes nothing. Counting/reviewing without effect is not work.
- **No gates, scores or kill rules Hadi did not ask for.** Retire a job whose objective is wrong (new folder), don't patch it.

## 5. Last step of every playbook (P090, Hadi 03:30)
1. **Lesson (≤ 1 min):** if the job taught something (a trap, a faster way, a wrong estimate), edit the passage in the
   playbook IN PLACE (its `## Lessons` list or the step itself; replace stale lines, don't append overrides). Read it back.
2. **End the job:** `sz_job.py job end $J --status ... --effective "<effective: metric before→after | no effect: … |
   faked: … | pending: <metric> BEFORE <n> | n/a: why>" --lesson "<playbook>: old → new" | "none: <why>"
   --deliverable <Drive link>`. Both flags are required; the tool logs `plans/LESSONS.md`.
3. If it prints **CONDENSE DUE: <category>** (5 jobs since the last condense), create that CONDENSED row yourself (plans/jobs/ctx/<next row>.md,
   target = that playbook; it merges the 5 lessons into the playbook, re-measures the median, marks effectiveness,
   then `sz_job.py lesson-condensed <cat> CND-<n>`).
4. Add your doc's link to the `downstream:` line of the upstream doc.

Ledger rules: never write or edit a JOBS.md row by hand (the J number comes only from `sz_job.py job start`; hand-written
rows caused the J0025/J0029 duplicates and 15 short rows). REVIEW jobs start with `--of <J>`; the tool refuses the agent
that did that job. `sz_job.py job audit` lists duplicates, short rows, missing effectiveness, self-reviews, stale running.

- **Yacht model trap (P008, 2026-12-10):** `assets-intake/spatial/yacht.blend` = the approved MOTOR yacht; `src/ceramic-direction/assets/atlas/models/yacht.blend` = ChatGPT's SAILING yacht. Always name the motor model by its full path.

## Job copies (2026-12-11 10:41, WT-INTEGRITY)
Never `cp -al` (hard links) for a job copy: an in-place edit silently changes pipeline/wt and every other copy, and reviews end up rendering live. Use `cp -a`, or after `cp -al` copy-replace every JSON/JS (cp to tmp, rm, mv). Before rendering a change, `cmp` the job file against the intended file. Replace files by rm+copy or temp+mv, never write in place in a shared tree.

- **Validator wait (2026-12-11 10:55):** never `while pgrep -f validate_scene` — it matches its own shell and waits forever (killed BA-B040 at 11 min). Run the validator directly with `timeout 120`; if you must wait, use `pgrep -x python3 -a | grep validate_scene` for at most 60 s.

- **Continuity check in every review (Hadi, 2026-12-11 11:00):** a fix that moves a prop must keep it where it is in the beats before and after (FIX-6 moved the leaf/key booklet onto the tray rim for safe area; reverted). Render the neighbour beats and compare prop position; continuity beats safe area.

## CHANGELOG
- 2026-12-12 SWEEP-0135-B: removed: job start on a per-stretch branch → branch arg removed
- 2026-12-12 SWEEP-0135-B: removed: commit on job branch → stage_writer enqueue
- 2026-12-12 SWEEP-0135-B: removed: worker waits on Ravi to queue CONDENSED → worker creates the row
