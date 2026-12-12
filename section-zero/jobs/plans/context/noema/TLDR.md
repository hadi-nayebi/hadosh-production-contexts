# CTX playbook v18 — one screen (Hadi 15:19 job files; 15:44 git is the workplace; 16:36 paste-before-report, write-first review)
Old v5–v15 text (48 kB) archived: playbooks/archive/CTX-v15-20261211-1526.md. Read it only to trace a rule's history.

## STATE = THE JOB FILE (only source of truth)
- One file per job: `plans/jobs/ctx/<row>.md`, YAML front matter: id, row, beat, family, stage, status (pending/claimed/running/done-unreviewed/done/skipped/duplicate), owner (ravi|noema), updated ("YYYY-MM-DD HH:MM" EST), attempts, report, review{…}.
- Nobody edits `CTX_JOBLIST.md` or appends `STATS.csv`. Both are views: `python3 context/jobviews.py` regenerates them. Counts: `python3 context/jobstats.py [--json]` (ghost = running, updated > 5 min ago).
- **GIT IS THE WORKPLACE** (Hadi 15:44): every job step is a commit on `muse/sz-jobs` under the job id: `python3 context/jobcommit.py <JOB-ID> "<what>" [--files …]` at CLAIM, after EVERY write, at END. It commits the job file + the job's beat file(s) at once, so Noema sees it live. Exit 3 = someone claimed first → drop the job. Full note: context/GIT_WORKFLOW.md.
- **DONE = GROWTH IN GIT**: a job with 0 commits or 0 added beat/context lines is NOT done, whatever its report says. `python3 context/jobgrowth.py` (also `jobstats.py --json` → `growth`) shows commits, lines, beat bytes per job and flags running jobs with no commit past their FAMILY's measured median.
- Noema's lane: pending CODE/DOC/W for B049–B068. Ravi: everything else.

## LIFECYCLE (a kill must leave the file truthful)
1. Dispatcher: spawn claimed jobs FIRST (backlog from prior runs before new claims), claim + spawn in the FIRST 60 s of a loop run; reconciliation (ghosts, pull/push, views) only AFTER every spawn is out. One job per worker, sized for 2.5 min.
2. Worker at start: status running, updated now. Before any long step and after every write: updated now (+ `report:` path once the report exists).
3. Worker end: beat-file rows written FIRST, then the report, then status done-unreviewed. Never `done`.
4. Reviewer (one job each): writes `review:` block FIRST from the report's counts, jobcommits it, THEN verifies 5 claims (amend only on contradiction); then its report, then maturity edits; sets status done.
5. No commit past the family's expected time (jobgrowth flag) → INVESTIGATE first (agent alive? last tool call? lost?): productive-but-slow → leave; lost → steer back with subagent_send; still lost with no commit at 10 min → kill, status pending, write the cause in the job file (`timed-out HH:MM: <cause>`), jobcommit. Third failure = split, never a third identical retry.

## OUTPUT = plans/context/<BEAT>.md (OBSERVE only; json_writes 0, never scene JSON/fragments/assets/live)
- Front matter (beat, collection, plan_ready, passes_done, gaps_open, sources_read) is computed by `context/beat_fm.py`; don't hand-edit it.
- Sections: CLOCK · SOURCES READ · STABLE · EVENTS (`event | cut t | live t | delta | src`, cut every 0.5 s, each side aligned on its own voice start, >0.25 s or missing = ⚠) · PICTURE (from code) · CONCEPTS · AUDIO · ASSETS · HANDOFF · PROPOSED (`- **field**: text — src — pass — maturity raw|checked|ready`) · HADI · GAPS · PASSES.
- Mandatory sources: live fragment (`section-zero/muse-polish/system/scenes/section-zero/<frag>.json` on muse/section-zero-polish), cut every 0.5 s, SOURCE_MAP authority package (match by speech), `frag_log.py`, `doc_comments.py`, Hadi's own chat words (memory search → chat_read_messages, quote with date), B036–B070: `HADI_WALKTHROUGH_20261211-1352.md` (conflict = OPEN gap, never resolved). ALL beats: `context/HADI_ARC_20261211-1635.md` = the section skeleton (ARC-1…17); every PROPOSED row names its ARC step, cite `src: hadi-chat 2026-12-11 16:35 ARC-<n>`; a beat serving no ARC step = GAP. Local spaces always = 13 arrows (labels 13 early, 5–8 later; ARC file §THIRTEEN-ARROW RULE). Clock only from CLOCK.md. Memory notes = pointers.
- Cites: `wc -l` + `sed -n` the line before citing; nonexistent or off-by-a-few = WRONG. BGR→RGB. Fades are ranges. Pulses checked at cut word onsets (CLK-ALL).
- Load: plans/knowledge/PACING.md (gaps 0.6–1.2 s, target 0.8–1.0 s; density ≤75%) · DENSITY.md (≤3–4 new/beat, ≥0.5 s apart) · CLUTTER.md (≤4 at a glance, ≤8 chunks, ≤6 labels) · SYNC.md (pulse −40..0 ms) · MOTION.md (spline, peak ≤6 px/frame) · LEGIBILITY.md (captions ≤17 CPS target / 20 cap, labels ≤3 words, cap ≥34 px) · MUSIC.md (ducked music 10–14 LU under voice, duck ~40 ms / 500–750 ms, every score edit on a downbeat — this film's 29.3 dB ducked gap is Hadi-approved, do not flag) — record breaks as PROPOSED raw. STD: Drive hq/brief/STANDARDS.md v1.1 (R-016, rule → number → source) — use its numbers for every measurement.

## FAMILIES (one beat per job; pair for HAND; collection for DOC/STYLE)
- **CODE** — ChatGPT scripts (SOURCE_MAP) — first-open GitHub timeline.json (R-023) for frames/narration/visualDirection → `## PICTURE (from code)`: objects, camera, colours, scene t→cut t, every line file:line. Code vs cut: cut wins, conflict to GAPS. Rows B001–B009, B021–B035, B036–B068. B010–B020: no script exists. Effective: ≤1/5 wrong + PICTURE rows in file + cites verified.
- **C** — cut frames, from the code: list PICTURE's predicted events, read the cut every 0.5 s AND at each predicted start/end ±0.1 s, mark CONFIRMED / OFF by x s / MISSING / NEW. Split FRM1 (first half) · FRM2 (second half) · CTX (concepts/gaps). No PICTURE yet → CODE first where a script exists. B046–B050 open noema_vs_cut sheet (R-041) first; B036–B086 CHATGPT_MATCH sheets (R-043). Review-cut mp4s R-069–R-072 on Drive for cut-parity checks (record which cut + coverage first).
- **DOC** — Hadi's Doc (`doc_comments.py` + body) → dated quotes under HADI, deduped. Effective: ≤1/5 wrong + quotes in file.
- **S** — story/visual rows. Needs C+W+H (B041+: CODE+DOC+H may stand in for C). B091: also plans/observe/OBS_ness-highway.md (Muse design doc — verify vs cut). B036–B109: PLN-CUTPARITY.md (R-034) + HADI_WALKTHROUGH (R-033).
- **W / H / L / CLK / STYLE / G** — workspace / Hadi direction (range rows cover their beats) / live sync / clock / style sheet / gap passes. Close ≥2 gaps. Wording changes: review-clips marked-narration Doc (R-021) + "Wording review in context — cards (P042b)" (R-022) — one card per change, cut before → new words → cut after, with video times.
- **P** — our player frames every 0.5 s via warm review server, ≤40 frames, ours|cut sheet under plans/jobs/<JOB>/.
- **AUD / ASSET / HAND** — audio+pulse table / asset inventory / hand-off A>B (needs C both beats). Effective: ≤1/5 wrong + table rows in file. B055–B105: HOLD doc (Drive working/, R-012) gives retained-take durations — cite durations, takes on hold, never approved wording. B015/B027/B030/B032/B033: delivery log working/Section-Zero-Muse-delivery.md (R-017) verifies which take is final before judging any take. B021–B035: PULSE_ONSETS_B021-035.md (R-044, waveform onsets + keep/drop); B021–B029: recovered.zip manifest (R-042, per-beat stem seconds). B079: three-direction wav (R-073).
- **CPT** — concept ids + TEACHES/RELIES ON/SETS UP per beat, 5/5 ok. CPT-MERGE only after every part file + review. B087+: alternate-beat forks (Hadi 16:05, B060/B087/B107-ALT-*.md as pattern); Cost+Phrase Source zip (R-074) for B087+.
- **REVIEW** — one job per reviewer; samples 5 claims counted from the REPORT FILE (not the summary); review block first.
- General effective: reviewer-counted sourced ≥3 + ≥1 event/gap + wrong ≤1/5 + json_writes 0 + authority read.

## PLAN-READY
EVENTS whole beat at 0.5 s (cut AND our P frames) · CLOCK.md clock · style cited · CONCEPTS ids · Hadi checked · AUD · ASSET · HAND both edges. Plan-ready = status line to HQ only; P148/P150 stay HELD.

## DISPATCH
- Lease from HQ (current 6: 2 slow C/P/S + 4 fast, ≥4 fast on CODE/DOC; HQ 1526b moved 2 to Learning — re-read the newest HQ lease each run, never assume 8). Count running job files, not spawned agents.
- One dispatcher: flock `plans/CTX_JOBLIST.lock`; the loop owns :02–:07; other chats never dispatch inside it.
- Never more than 6 running; no PLAN/EXECUTE/JSON work here — propose to HQ.- Graph-gap jobs: CONTEXT_SPACE.md (R-046) — 0-cite packages, paste-only reports, leverage points; re-run ctxgraph.py hourly.
