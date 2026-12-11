# COMPOSITE: an execute job made of other jobs (Hadi 03:30 EST 2026-12-11)
Family: EXECUTE. Output: `EXE-<J>` (one log for the whole composite). One commit per composite on its job branch.

Workers are generic. A worker takes ONE job doc. If the doc is a composite, the worker walks its step list in order and,
for each step, opens that step's playbook and follows it exactly (atomic playbooks: `JSON-1`, `ASSET-ADD`, `ASSET-SWAP`,
`ASSET-REMOVE`, `ASSET-FLIP`, `PULSE-ADD`, `LABEL-EDIT`, `CUE-RETIME`; bigger ones: `JSON-M`, `IMG-T`, `IMG-C`, `BL-S`,
`BL-SEQ`, `AUD-V`, `AUD-M`, `RND-R`). A composite can list another composite as a step.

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
- type: EXECUTE composite · from <PLN id + link> · branch muse/sz-<x> · locks <fragments>
- objective (50–100 words) · effectiveness metric: <metric> BEFORE <n> → target <n> (VERIFY measures)
## Steps
| # | playbook | input (from step / file) | exact change | output (handed forward) | target |
|---|---|---|---|---|---|
| S1 | BL-S | yacht.blend (full path) | 3 views 0/45/90° | `px/yacht-v*.webp` | 1:35 each |
| S2 | ASSET-ADD | S1 output | register 3 assets in b021-025 | asset ids `yacht-v0..2` | 0:23 |
| S3 | JSON-M | S2 ids | views node keys … | node `yacht-views` | 4:30 |
| S4 | PULSE-ADD | S3 node + word times | pulse on "yacht" | signal id | 1:11 |
| S5 | CHECK (end of composite) | all | validator + warm PNG frames f1,f2,… + one RND-R proxy | evidence links | 1:23 |
## Verification (VERIFY runs this, not the worker)
| check | method | pass |
```
Rules:
- **Outputs hand forward by name.** Each step writes its output (asset id, node id, file path, cue time) into the EXE log
  table before the next step starts; the next step's input cell names it. No step re-derives what an earlier one made.
- **Check once, at the end.** Inside a composite, atomic steps run only their 1-line self-check (validator, or one warm PNG
  frame for picture steps). The composite's last step runs the full COMMON §3 check once (validator, proxy, legibility,
  identity outside range). Standalone single jobs run their own short check.
- **Locks:** the composite takes every fragment lock its steps need at `job start --lock`, releases at `job end`.
- **Timing:** `sz_job.py job start/end` for the composite; one TIMINGS row per step with real `date` start/end and the
  step's playbook as category, so every atomic type gets its own median.
- **Deviation:** a step that can't be done as written stops; the worker writes why in the EXE log and returns it to PLAN.
  Steps that don't depend on it may continue.
- **Lesson:** at the end, one lesson per playbook that taught something (see COMMON §5), edited in place.

## Worked example (real)
`plans/jobs/pending/P060.md` (B021 tilt JSON), rewritten into this format by P090.
