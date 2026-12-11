# Job types — repeatable, atomic (Hadi 2026-12-11 10:31). Every job ≤5 min, hard kill 10. One worker, one doc, one TIMINGS row.

| Family | Type | Playbook | Target | Output |
|---|---|---|---|---|
| ADD | BEAT-ADD (one new beat: voice + few assets + JSON fields) | playbooks/BEAT-ADD.md | ≤5 min | branch muse/sz-beat-<id> → live |
| REPLACE | BEAT-REPLACE (garbage beat → rebuilt from cut assets) | playbooks/BEAT-REPLACE.md | ≤5 min | muse/sz-replace-<id> → live |
| UPDATE | JSON-1 (one value) | playbooks/JSON-1.md | ≤1 min + render | fix branch |
| UPDATE | JSON-M (motion/camera keys) | playbooks/JSON-M.md | ≤3 min | fix branch |
| UPDATE | CUE-RETIME (keys onto voice cues) | playbooks/CUE-RETIME.md | ≤3 min | fix branch |
| UPDATE | LABEL-EDIT (text/position/size) | playbooks/LABEL-EDIT.md | ≤2 min | fix branch |
| IMPROVE | PULSE-ADD (pulse on spoken name) | playbooks/PULSE-ADD.md | ≤2 min | fix branch |
| IMPROVE | ASSET-SWAP (better asset, same slot) | playbooks/ASSET-SWAP.md | ≤3 min | fix branch |
| IMPROVE | ASSET-ADD (new asset + node) | playbooks/ASSET-ADD.md | ≤4 min | fix branch |
| REVIEW | REVIEW (separate worker: diff + validator + frames vs cut → PASS/FAIL) | playbooks/REVIEW.md | ≤3 min per beat/fix | verdict |
| REVIEW | OBSERVE (live chunk review → FIX jobs) | playbooks/OBSERVE.md | ≤5 min per 30 s of film | FIX-<n>.md docs |
| PUSH | PUSH-INTEGRATE (root lock, apply onto live head, card, verify blob, refresh wt) | playbooks/PUSH-INTEGRATE.md | ≤2 min | live head |

Flow: ADD/REPLACE/UPDATE/IMPROVE → REVIEW (not author) → PUSH-INTEGRATE. FAIL never blocks: it becomes the next fix job.
Rules in every job: cut's camera moves only; no boat-name words while that boat's image shows; JSON+assets only (player = TOOL job); warm render ≤3 frames/call; one validator at a time.
Allocation: Ravi workers build forward (BEAT-ADD queue BA-B046…); Noema gets REVIEW/OBSERVE/IMPROVE/UPDATE on built beats.
