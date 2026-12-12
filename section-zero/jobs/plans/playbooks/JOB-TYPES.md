# Job types — repeatable, atomic (Hadi 2026-12-11 10:31). One worker, one doc, one TIMINGS row.

| Family | Type | Playbook | Target | Output |
|---|---|---|---|---|
| ADD | BEAT-ADD (one new beat: voice + few assets + JSON fields) | playbooks/BEAT-ADD.md | ≤5 min | muse/sz-next via stage_writer.py → live after Ravi's check |
| REPLACE | BEAT-REPLACE (garbage beat → rebuilt from cut assets) | playbooks/BEAT-REPLACE.md | ≤5 min | muse/sz-next via stage_writer.py → live after Ravi's check |
| UPDATE | JSON-1 (one value) | playbooks/JSON-1.md | ≤1 min + render | muse/sz-next via stage_writer.py |
| UPDATE | JSON-M (motion/camera keys) | playbooks/JSON-M.md | ≤3 min | muse/sz-next via stage_writer.py |
| UPDATE | CUE-RETIME (keys onto voice cues) | playbooks/CUE-RETIME.md | ≤3 min | muse/sz-next via stage_writer.py |
| UPDATE | LABEL-EDIT (text/position/size) | playbooks/LABEL-EDIT.md | ≤2 min | muse/sz-next via stage_writer.py |
| IMPROVE | PULSE-ADD (pulse on spoken name) | playbooks/PULSE-ADD.md | ≤2 min | muse/sz-next via stage_writer.py |
| IMPROVE | ASSET-SWAP (better asset, same slot) | playbooks/ASSET-SWAP.md | ≤3 min | muse/sz-next via stage_writer.py |
| IMPROVE | ASSET-ADD (new asset + node) | playbooks/ASSET-ADD.md | ≤4 min | muse/sz-next via stage_writer.py |
| REVIEW | REVIEW (separate worker: diff + validator + frames vs cut → PASS/FAIL) | playbooks/REVIEW.md | ≤3 min per beat/fix | verdict |
| REVIEW | OBSERVE (live chunk review → FIX jobs) | playbooks/OBSERVE.md | ≤5 min per 30 s of film | FIX-<n>.md docs |
| PUSH | PUSH-INTEGRATE (root lock, apply onto live head, card, verify blob, refresh wt) | playbooks/PUSH-INTEGRATE.md | ≤2 min | live head |

Flow: ADD/REPLACE/UPDATE/IMPROVE → REVIEW (not author) → PUSH-INTEGRATE. FAIL never blocks: it becomes the next fix job.
Rules in every job: cut's camera moves only; no boat-name words while that boat's image shows; JSON+assets only (player = TOOL job); warm render ≤3 frames/call; one validator at a time.

## CHANGELOG
- 2026-12-12 SWEEP-0135-B: removed: 'hard kill 10' rule (superseded) → deleted
- 2026-12-12 SWEEP-0135-B: removed: per-beat branch muse/sz-beat-<id> → sz-next via stage_writer
- 2026-12-12 SWEEP-0135-B: removed: per-beat branch muse/sz-replace-<id> → sz-next via stage_writer
- 2026-12-12 SWEEP-0135-B: removed: 'fix branch' outputs (per-job branches) → sz-next via stage_writer
- 2026-12-12 SWEEP-0135-B: removed: stale allocation (Noema gets REVIEW/OBSERVE) → deleted (ALLOCATION.md + TAKEOVER + R18)
