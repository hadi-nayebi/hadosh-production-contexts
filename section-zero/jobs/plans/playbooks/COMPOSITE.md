# COMPOSITE: an execute job made of other jobs (Hadi 03:30 EST 2026-12-11)
Family: EXECUTE. Output: `EXE-<J>` (one log for the whole composite). One `stage_writer.py enqueue` per composite (muse/sz-next; no job branch).

Workers are generic. A worker takes ONE job doc. If the doc is a composite, the worker walks its step list in order and,
for each step, opens that step's playbook and follows it exactly (atomic playbooks: `JSON-1`, `ASSET-ADD`, `ASSET-SWAP`,
`ASSET-REMOVE`, `ASSET-FLIP`, `PULSE-ADD`, `LABEL-EDIT`, `CUE-RETIME`; bigger ones: `JSON-M`, `IMG-T`, `IMG-C`, `BL-S`,
`BL-SEQ`, `AUD-V`, `AUD-M`; RND-R retired 2026-12-13). A composite can list another composite as a step.

## Job types (where each one comes from)
| type | does | written by | output |
|---|---|---|---|
| OBSERVE | generic observation, or a specific review of one thing | Ravi / any finding / Hadi's flag | OBS doc |
| PLAN | turns one observation or review into an instruction doc: execution list + verification list | Ravi dispatch | PLN doc + job docs |
| EXECUTE single | 1–2 atomic steps from one playbook (seconds to minutes) | the PLAN | EXE log |
| EXECUTE composite | ordered steps, each pointing at a playbook; outputs hand forward | the PLAN | EXE log |
| VERIFY | runs the plan's verification list, different agent | Ravi dispatch | VER verdict |
| CONDENSED | every 5 jobs of a category: lessons into playbooks, effectiveness | `sz_job.py` prints CONDENSE DUE | CND doc |

## Composite job doc format (`plans/jobs/pending/P###.md`)
```
# P### — <one line>
- type: EXECUTE composite · from <PLN id + link> · staging muse/sz-next via stage_writer.py (--base-from) · locks <fragments>
- objective (50–100 words) · effectiveness metric: <metric> BEFORE <n> → target <n> (VERIFY measures)
## Steps
| # | playbook | input (from step / file) | exact change | output (handed forward) | target |
|---|---|---|---|---|---|
| S1 | BL-S | yacht.blend (full path) | 3 views 0/45/90° | `px/yacht-v*.webp` | 1:35 each |
| S2 | ASSET-ADD | S1 output | register 3 assets in b021-025 | asset ids `yacht-v0..2` | 0:23 |
| S3 | JSON-M | S2 ids | views node keys … | node `yacht-views` | 4:30 |
| S4 | PULSE-ADD | S3 node + word times | pulse on "yacht" | signal id | 1:11 |
| S5 | CHECK (end of composite) | all | validator + warm PNG frames f1,f2,… (no proxy clip) | evidence links | — |
## Verification (VERIFY runs this, not the worker)
| check | method | pass |
```
Rules:
- **Outputs hand forward by name.** Each step writes its output (asset id, node id, file path, cue time) into the EXE log
  table before the next step starts; the next step's input cell names it. No step re-derives what an earlier one made.
- **Check once, at the end.** Inside a composite, atomic steps run only their 1-line self-check (validator, or one warm PNG
  frame for picture steps). The composite's last step runs the full COMMON §3 check once (validator, frames, legibility,
  identity outside range). Standalone single jobs run their own short check.
- **Locks:** the composite takes every fragment lock its steps need at `job start --lock`, releases at `job end`.
- **Timing:** `sz_job.py job start/end` for the composite; one TIMINGS row per step with real `date` start/end and the
  step's playbook as category, so every atomic type gets its own median.
- **Deviation:** a step that can't be done as written stops; the worker writes why in the EXE log and returns it to PLAN.
  Steps that don't depend on it may continue.
- **Lesson:** at the end, one lesson per playbook that taught something (see COMMON §5), edited in place.

## Worked example (real)
`plans/jobs/pending/P060.md` (B021 tilt JSON), rewritten into this format by P090.

## Stretch builds (4–6 beats, space3d) — lessons edited in place, newest wins (condensed CND-8, 5 builds)
- **Measured:** build median **24:56** (J0189 28:37, J0170 24:47, J0192 24:56, J0177 22:58 + resume 11:05, J0171 46:41),
  plus a frame-check resume 11–12 min when the first frame request stalls. Target 20–30 min; J0171's 46 min came from 8
  audit grid-search rounds that then needed no render (worth it).
- **Generator + params.json, keys off `v-<beat>` cues + word onsets** of the placed takes (J0189, J0192): a time insert or
  voice swap moves only the cues; tunables live in params.json so a fix is a param change + re-gen. Space camera/point
  keys are absolute and do not move with `time_insert` yet (P121): note them in the EXE log. A fragment hand-edited after
  generation (offsets, fades) gets the same change in params.json/generator in the SAME commit, or the next re-gen undoes it
  (J0213 left b078/b086b params stale; J0217 fixed P142 in gen_b086b.py itself and it carried).
- **Own opaque background, node clock** (J0220, P071 FAIL): every stretch draws its own full-frame opaque background from
  its first frame; never rely on a slate or an earlier layer to hide what is underneath (the old tray showed through all of
  B046–B050 once slates dropped). Node/track times = film − 2.1333 after film 33.47; signals/cues stay film time. Check:
  your first node time = the slate node it replaces; render the first 2 s with slates dropped.
- **Slate seam:** the last slate before a built stretch holds its plate opaque until the stretch's background is opaque,
  then dissolves ~0.4 s (P135 B077 → B078). Both this and the card cross-fade between touching slates live in
  `tools/slate_xfade.py`, which gen_slates.py and slate_drop.py both run (P136/J0224); after any hand edit of slates.json
  run `python3 tools/slate_xfade.py .` and `plans/jobs/J0224-p136/coverage.py` (must show 0 frames < 0.9).
- **Start state = the previous stretch's end, read live from its fragment; fail loudly if it changed** (J0189 errors if
  J0177's end camera moved). After an upstream stretch is fixed or rebased, re-run the generator before integrating.
  A label the previous stretch moved must keep its new position here too (J0198, 225 px jump).
- **Labels at 34 px cap from the first draft** (STANDARDS): J0200 had to raise B088–B092b chips 25→28 and panel labels
  17→27 px; J0205 30→34. Run the safe-area and label-vs-arrow passes in the audit (JSON-M step 5).
- **Land a chip after its arrow stops**; a chip fading in while the arrow still turns gets swept (J0205 made/store).
- **Frames: sync pipeline/wt's player.html/player.js/audio.js into the job copy before rendering** (else the cold capture
  hits the 120 s cap, J0192/J0205), batch all frames in one call after the audit is clean, check `pgrep -f render_runner`
  after a VM replacement (P133). A build whose last tune was never frame-checked must say so; VERIFY renders those frames
  first (J0189 → J0200 found 2 labels under 27 px and 1 off-frame).
- **End paused-for-verify, never integrate**; root include lines stay on the branch for the integrator (J0170–J0205).

## CHANGELOG
- 2026-12-12 SWEEP-0135-B: removed: commit on job branch → stage_writer
- 2026-12-12 SWEEP-0135-B: removed: doc template names a per-job branch → sz-next
