# REV-U3-GATE-G11-TRUNCATION — verdict: right way (2026-12-26 05:10 EST)

No must-fix. Verdict written through jobsdb (review done, `method_verdict:
right way` copied onto `U3-GATE-G11-TRUNCATION`, which stays code-done for
Ravi to close). `jobsdb check` OK, 1,238 jobs (pre-existing long-job
residue only).

## Critical list covered

- Diff vs `work/u3-gate-g11-truncation/gate_u3_gen.py.pre` confined to
  `unit3-build/gate_u3_gen.py`: docstring, G11 row format (every
  failing/flagged pair named with count), one selftest completeness
  assertion. No thresholds, classes, structured `g11`, flags list or
  other rows changed. Message strings are appended in the same loop
  iteration as their structured `g11` entries, so counts match
  structurally. Nothing new in front of Blender/delivery; pins,
  manifests, delivery files untouched (read-only review beside C5
  delivery).
- Consumer check: `draft/film_gate.py` lines 867-922 read structured
  `g11` failing/flagged, never parse the message; no other consumer of
  the message text found by grep.
- Derived re-runs under `render-slot/cpulock --job
  REV-U3-GATE-G11-TRUNCATION`, logs beside this file:
  - builder probe: ALL PASS (before 6 named of 19, after 24 named,
    structured/flags/other rows identical), identical to builder log.
  - live GEN C4 gate (frames 2189-2948, same command as builder):
    rc 1, `FAIL 19 failing pairs:`, `moving-clearance flags 5:`, 24
    pairs named incl. settled `Rim | speedboat vs Map pin | hovercraft
    settled -2.4 px at f2584`; my `gate-c04.json` is byte-identical
    (whole-JSON equal) to builder `gate-c04-after.json`, structured
    `g11`/flags/other rows identical to before.
  - `gate_u3_gen.py --selftest`: SELFTEST PASS 41/41, incl. v6 G11
    FAIL naming all 18 failing + 5 flagged, moving-only PASS row
    naming its 1 flag.

## Own plants (mutant scratch tree, symlinked read-only inputs, removed after)

- Restore `failing[:6]` (counts format kept): selftest FAIL 40/41,
  only BAD line is the new completeness assertion
  (`mutant-selftest.log`).
- Truncate `flagged[:2]`: selftest FAIL 40/41, same single BAD line
  (`mutant2-selftest.log`).

## Archive (2, disposition job, owner registered)

- G10 `_ranges()` ≤6 ranges (line 188) and G0 ≤4 provenance names
  (line 213): same truncation disease, outside this job's G11
  boundary, builder-named. Owner `U3-GATE-MSG-TRUNCATION-REST`
  registered scheduled, depends `LOCK-U3` (between units, pipeline
  freeze).
- Stale `draft/film_gate.py:711` comment "never the truncated
  message": wording only, folded into the same owner job.

`archive_report.py --check` rc 1 on a pre-existing dead target
(line 113, `SYS-CI-CLASSIFY-LONG-JOB-SPLIT` done with no resolution
record, from REV-SYS-CI-UNTIERED-OPS-TESTS) — not this review's rows
(0 without valid disposition). Ravi to re-disposition that row.
