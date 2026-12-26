# PRO-SCORECARD — Dec 25, 2026 02:05 EST (REV-PRO-SCORECARD, request H131)

Independent review of Ravi's self-scores. "Before" = Dec 22–24 work (Units 1–6 as delivered Dec 24). "Now" = the Unit 1 rebuild of Dec 25 00:06–02:05. Scores are 0–100 against how the responsible profession does the work.

**Key caveat:** "now" covers **Unit 1 only**. Units 2–6 are still built the old way: three render routes, baked per-frame keys, and camera-derived grids. Film-wide, the professional share is much lower than the Unit 1 scores suggest. I score both.

## Summary

| Area | Profession | Ravi before→now | Review before→now (Unit 1) | Film-wide now |
|---|---|---|---|---|
| Blender construction | Pipeline/asset TD | 30→75 | **25→70** | ~35 |
| Editorial, finishing, colour, audio | Editor / finishing artist / colourist | 45→60 | **40→55** | 50 |
| Job management | Production manager (ToC + Kanban) | 25→55 | **20→50** | 50 |
| Render management | Render wrangler | 20→45 | **20→40** | 35 |
| Checks | Build/release engineer (CI) | 20→70 | **15→65** | 50 |
| Dashboard/reporting | Production coordinator + process auditor | 30→50 | **25→45** | 45 |
| **Overall** | | ~30→~62 | **~24→~54** | **~44** |

Where I disagree with Ravi: I score every area 5–10 points lower, for two reasons. First, the Unit 1 gains are real but unproven at the second unit. The payoff test is whether Unit 2 rebuilds clearly faster than Unit 1's ~97 minutes from focus start to render. Second, tonight's work was meta-heavy (section 7).

## 1. Blender construction — pipeline/asset TD
**How the profession does it** (Blender manual: Link & Append, Library Overrides; Blender Studio asset/shot split):
- Assets live in library .blend files and are linked, never appended.
- Shots override only what they animate.
- Animators key controls, while rigs (constraints/drivers) stay in the asset.
- Animation uses sparse keys, and visibility uses render-visibility keys.
- Every shot is built the same way.

**Right way now (Unit 1):**
- Re-list 126/126 mapped, and all 59 old shortcut rows have been rebuilt.
- Linked set, dictionary, desk-words and props libraries.
- Dictionary on one control (149 keys → 4 properties).
- Pencil and curve channels driven from overridden object properties (REV-U1-LLM-SMOKE: right way).
- Constant `hide_render` keys instead of 1e-4 scale.
- Sparse arc keys.
- Camera on a single dolly rig.
- One declarative builder, `kit/build_unit.py`.
- Every build step has a recorded right-way review.

**Before:**
- Unit 1 inventory: 59 of 126 rows were shortcuts (47%).
- Older work: REV-METHOD-OLD had 31 shortcut out of 74; REV-METHOD had 11 out of 37.
- Dominant pattern: Python-computed values baked as a key on every frame. Units 5–6 grids came from a camera-derived basis, which is the root cause of Hadi's 30 screenshots.
- Three render routes.

**Still shortcut or random:**
- `kit/exits.py` and `kit/labels.py` key visibility outside `key_presence`.
- The GEN file links the set's spare static camera.
- Pencil proof frames are hard-coded.
- No version control for .blend files. Studios use SVN or Perforce; here only text goes to git.
- No asset catalogs.

**Highest-value next change:** U2-SPEC through the same builder. Atomic job **KIT-PRESENCE-UNIFY** (build, est 10): route `exits.py`/`labels.py` visibility through `key_presence` before Unit 2 uses them.

## 2. Editorial, finishing, colour and audio — editor / finishing artist / colourist
**How the profession does it:**
- Picture goes to a mezzanine/intermediate (EXR or PNG frames, then ProRes/DNxHR) and is conformed and finished once.
- Colour pipeline tagged end to end (BT.709).
- Loudness to a spec (EBU R128 / ATSC A/85).
- No generation loss from repeated lossy encodes.
- Joins checked on the delivered file.

**Right way now:**
- BT.709 tagging plus a classify/normalize step.
- Accurate-rounding 601→709 conversion: the shift fell from 0.68 to 0.02 in the self-test.
- Concat-copy guard on all stream parameters (19/19).
- Unit 1 audio sample-identical to shipped.
- Joined parts bit-identical to their sources.
- Join-step measurement in the assembly (REV-KIT-ENCODE2: right way).

**Before:**
- YUV→RGB→YUV round trips darkened Unit 2 by ~1.15 levels.
- Untagged BT.601 deliveries.
- Music drop at the Unit 1→2 join (Cut 15).
- Shutter baked into the music.

**Still shortcut:**
- The old Unit 2 gets another lossy CRF-15 generation.
- No lossless mezzanine is kept for assembled units.
- No loudness gate (R128) in `assemble_u1.py`, as far as I found.
- The joined preview needed an ad-hoc tail fade (U1-ASSEMBLE-FINISH).

**Next:** **ASM-LOUDNESS-GATE** (build, est 8): measure integrated loudness and true peak of each assembled unit and the join against the film target; fail on a step over 1 LU at a join.

## 3. Job management — production manager (Theory of Constraints + Kanban)
**How the profession does it:**
- Name the constraint and exploit/subordinate everything to it (Goldratt, five focusing steps).
- WIP limits and pull, not push (Anderson, *Kanban*).
- Daily dailies with the director.
- Schedule measured in shots finalled, not tasks opened.

**Right way now:**
- One unit in focus.
- Ready means in-focus (DASH-READY-FOCUS2).
- WIP cap 6 and minimum-three-only-with-independent-jobs, both approved by Hadi at 01:55 and coded in `focus.launch_plan()`.
- Atomic jobs with owners and done-when.
- Locked register writes.
- Reviews copy verdicts onto the reviewed job.

**Before:**
- Worker count maximised.
- Retrofitted standards across four units at once.
- Wait loops and unreachable gates (Unit 2 sat 30+ minutes behind one).
- 0 Unit 1 frames rendered between 00:06 and 01:43, with ~37 workers.

**Still shortcut:**
- 400 register jobs for one 14-unit film is inventory, not a plan.
- The WIP cap is 3 minutes old and unproven.
- Meta/ops share is high (section 7).
- Dailies are not yet routine: one watchable item (01:35) in two hours.

**Next:** **DAILIES-ROUTINE** (ops, est 5): every 30 rendered seconds of film (≈900 frames), or every 60 minutes, encode a preview automatically and log it in `dailies.json`. The first one is due now: frames 1–143 exist.

## 4. Render management — render wrangler
**How the profession does it:**
- A render manager holds a queue with priorities, per-task state, requeue of failed frames, logs and a web monitor. Blender Studio uses **Flamenco**: a Manager plus Workers and an add-on, GPL, used in production.
- On one machine, the Blender manual's own method is acceptable: CLI `-a` with Overwrite off and Placeholders on, so the render is resumable.

**Right way now:**
- Resumable CLI render with no-overwrite and placeholders.
- One render at a time.
- Measured s/frame: 143 frames by 02:03, ≈7.6 s/frame over ~18 minutes.
- Assembly verifies complete PNGs, not placeholders.

**Before:**
- Two parallel renders with memory at 125% (Dec 23).
- A homemade C++ compositor and the `light` renderer (three routes).
- Gates that could never open.

**Still shortcut:** there is no queue. Sessions are "admitted" by Ravi by hand with `flock -w 60`. `flock` is a correct OS mutex; the missing piece is the queue: ordered pending sessions, per-frame state, automatic requeue and a visible history.

**Flamenco on one machine — verdict:**
- Flamenco works with Manager and Worker on the same computer. The Quickstart says the Manager "could be one of the above computers"; community guides run a single PC as both and note it "won't increase render speed, but it does improve convenience".
- **Gain here:** a real queue with priorities, per-task status and requeue. This replaces hand admission and the flock wait.
- **Cost:**
  - Install and setup (~20–30 min).
  - Two extra resident processes on a 1.5-core / 6 GB VM.
  - Jobs submitted via add-on or API.
  - Our scripted sessions (build, dump, gate) are not renders. They would need Flamenco custom job types (JS job compiler) or would stay outside it.
- **Recommendation:**
  - Do **not** switch mid-render tonight.
  - After Unit 1's render finishes, run a timed trial: **RQ-FLAMENCO-TRIAL** (research+ops, est 25). Install on this VM, render the 4-frame Unit 2 benchmark through it, and measure the memory/CPU overhead and s/frame against plain CLI.
  - Adopt it for renders if the overhead is under ~5% and memory under ~300 MB. Keep `flock` only for short scripted Blender sessions, which Flamenco does not model well.
  - If it fails those limits, the professional fallback is a ~50-line FIFO session queue with one runner process (status file per session, auto-advance, no hand admission).

**Next:** RQ-FLAMENCO-TRIAL (above).

## 5. Checks — build/release engineer (CI)
**How the profession does it:**
- Tests run automatically on every change, in seconds.
- Tests themselves are validated by mutation testing or known-bad fixtures.
- The pipeline refuses to build on a red test.
- Flaky or unproven checks get removed.

**Right way now:**
- `check_expect.py` plus `selftest_checks.py` pass 12/12 in ~3 s, passing the reference and failing the known-bads (tonight's three wrong expectations included).
- The builder refuses to start on a red self-test.
- Compare self-test 28/28.
- The gate fails closed on provenance.
- Waiver reasons are validated.
- Per-frame scale-hide rule.
- REV-U1-CHECKS: right way.

**Before:**
- Checks written from notes and first tested inside Blender. Three of four GEN build stops were check bugs.
- The grid check compared grids only to each other, which missed Hadi's main defect.

**Still shortcut:**
- No automatic trigger. Checks run when Ravi or a worker remembers.
- Re-list takes 77–100 s and sits outside the gate.
- Some proofs are hand-wired per job.

**Next:** **CI-RUNNER** (build, est 10). One command (`make check` / `kit/ci.sh`) runs every plain-Python self-test (build checks, compare, gate, encode, focus, jobsdb, constraint) in parallel and prints one PASS/FAIL line. It is required before any Blender admission and run by the dashboard each cycle.

## 6. Dashboard/reporting — production coordinator + process auditor
**Profession for the dashboard job (Hadi's question):**
- **Production coordinator**: writes the daily production report or hot sheet. Shots finalled vs scheduled, what's rendering, blockers, what the director watches next.
- **Internal process auditor** (ISO 9001-style internal audit): checks practice against the written standard and raises nonconformities with corrective actions.
- In Theory of Constraints terms, also the **buffer manager** who watches the constraint.

A coordinator's report is one page read in a minute. It leads with output and blockers, not staff activity.

**Right way now:**
- Binding orders with done-when.
- Last report's orders checked against evidence.
- Gap ledger.
- Constraint strip: slot busy, frames, rate, WIP, dailies age.
- Git history and a PDF of the last 10.

**Before:**
- Led with blocks, jobs and workers (inventory).
- Flags didn't trigger action.
- A 27,890 px image.
- Ordered out-of-focus launches.

**Still shortcut:**
- Runs take ~6 min of work and deliver 10–11 min after the scheduled time, which is over half the interval.
- The headline still isn't film throughput: units locked of 14, seconds of film finalled, the next watchable item.
- The drift/audit role is only now being added (DASH-V2).
- The image is dense for a dyslexic reader.

**Next:** fold into DASH-V2 (running), not a new job. Headline line = "Film: units locked X/14 · Unit N frames R/T · next watchable at HH:MM (estimate) · drift findings D". Cadence from measured run time.

## 7. Meta/ops vs film output tonight
Register jobs with a Dec 25 timestamp: **54**. Many older jobs carry no timestamp, so this undercounts.

| Category | Jobs | Share |
|---|---|---|
| Film output (scene, assets, render, audio, encode, assembly; 4 of the 17 are still scheduled or held) | 17 | 31% |
| Review / QA | 17 | 31% |
| Check and proof tooling | 5 | 9% |
| Meta/ops (dashboard, audits, register, self-files) | 13 | 24% |
| Research | 2 | 4% |

Output: **0 rendered Unit 1 frames from 00:06 to 01:43**, and 143 frames by 02:03.

Context:
- In a studio, production management/coordination is roughly 10–20% of the crew. Reviews are production work, but 17 reviews for one unit is heavy (Hadi-mandated right-way review explains most of it).
- Since 01:47, almost every new job has been meta (dashboard, audits, register sync, scorecard) while the render runs. That is acceptable only because the constraint (the Blender slot) is busy and nothing in focus is waiting.
- **Rule proposed:** while the constraint is idle, meta jobs never outrank a job that feeds it.
- **Target for Unit 2:** meta/ops ≤ 15% of jobs, film output ≥ 40%.

## Proposed atomic jobs (not registered; Ravi decides)
| Job | Type | est_min | When |
|---|---|---|---|
| DAILIES-ROUTINE (Unit 1 frames 1–143 preview now) | ops/publish | 5 | now |
| CI-RUNNER | build | 10 | now (code only) |
| KIT-PRESENCE-UNIFY | build | 10 | before U2-GEN-BUILD |
| ASM-LOUDNESS-GATE | build | 8 | before the 5 AM assembly |
| RQ-FLAMENCO-TRIAL | research+ops | 25 | after the Unit 1 render, with the U2 benchmark |

Sources:
- Flamenco Quickstart: https://flamenco.blender.org/usage/quickstart/
- Single-PC Flamenco: https://blenderartists.org/t/home-render-farm-for-blender/1627757 and https://blog.cg-wire.com/self-hosted-blender-render-farm/
- Blender manual: Link & Append, Library Overrides, Render Output (placeholders/overwrite)
- Goldratt, *The Goal* (five focusing steps); Anderson, *Kanban* (WIP limits)
- ffmpeg concat demuxer docs
- EBU R128
- In-repo: REV-METHOD.md, REV-METHOD-OLD.md, PIPE-UNIFY.md, RECHECK-GEN.json, rev-kit-encode2.md, jobs.json
