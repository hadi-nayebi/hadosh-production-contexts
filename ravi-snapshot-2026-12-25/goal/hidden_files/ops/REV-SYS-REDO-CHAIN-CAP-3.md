# REV-SYS-REDO-CHAIN-CAP-3 — verdict: right way

Review 2026-12-25 05:58–05:59 EST. No Blender. Builder test and
independent probe run under flock cpu.lock nice 15; code reads
unflocked.

## What holds (reran / probed independently)

- `test_redo_chain.py` ALL PASS (73 checks claimed): launch
  enumeration all 7 `jobsdb.STATUSES` prev × running/code-done ×
  counts 2/3 × note, two-step evasion closed, live register
  validates, capped none.
- `redo_chain.launch_problems` prev-status test inverted exactly as
  REV-SYS-REDO-CHAIN-CAP-2 prescribed: only prev running/code-done
  passes; scheduled, held, waiting_blender_admission, done and
  superseded → running/code-done into a capped chain refuse without
  a valid `rescope_decision`. Wired in `jobsdb.update` only;
  `validate()` untouched, history-safe.
- Independent probe through the real `jobsdb.update` path on a
  scratch register (not the builder's helpers): scheduled →
  waiting_blender_admission allowed (not a launch), then
  waiting_blender_admission → running refused with the file
  unchanged — the exact evasion REV-SYS-REDO-CHAIN-CAP-2 probed.
  All 7 prev statuses × running/code-done match the rule; controls
  pass (2 shortcuts allowed, note allows, third verdict + launch in
  one edit refused). Live register: 540 jobs, validates, capped
  chains none.

No defects inside the claimed scope. Chain SYS-REDO-CHAIN-CAP closes
right way at round 3 (2 shortcuts, no re-scope needed).
