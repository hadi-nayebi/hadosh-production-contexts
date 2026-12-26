# REV-SYS-FOCUS-ADVANCE-2 — right way

Reviewed 2026-12-25 05:57 EST against REV-SYS-FOCUS-ADVANCE.md defects
1–4 and the SYS-FOCUS-ADVANCE-2 claim_proof boundary. Independent probe
(/tmp/probe_focus2.py, read-only) plus `test_drift.py` rerun under
flock cpu.lock nice 15: 18 rules, 36 cases, ALL PASS.

## What holds (independently probed)

1. Marker class complete within its documented finite list: on a done
   job, `(still/currently/now/is running)`, bare `JOB is [still]
   running`, `{running}`, `(running.)`, `(running!)`, `(running?)`,
   `: is currently running`, `— still running`, `[running]`,
   `; now running`, `(RUNNING)`, `(running now)`, `(running since …)`,
   `- running` each fire exactly one STALEFOCUS. All 7 register
   statuses: only `running` silent.
2. Negations/future stay silent: not / still not / not still / isn't /
   is not still / no longer / never / was / not yet running, running
   after/tomorrow/next (incl. still running after), bare `JOB running`
   prose, no-marker and kit/ci.py entries.
3. Bools never parse at any nesting: focus `[True]`, `[[True]]`, `True`
   and locked `{"unit": [True]}`, `{"unit": [[True]]}`, `[True]` silent;
   a real unit beside a bool (`[True, "U1"]`) still fires.
4. Locked fallback: `{"unit": None, "name": "Unit 2 GEN"}` and missing
   unit fire for focus U2, silent for U3; a present unit wins over name.
5. Malformed shapes silent, never raise: jobs string/dict/[None]/None/
   non-string id, deliverables string/list/None, locked [None], slot
   dict/int/[None,7], focus dict-in-list/None, reg None/string, empty
   ctx; junk job entries beside a real done job with a marker still fire.
6. Live register silent: focus U2, locked Unit 1 GEN, live slot entries
   -> `r_focus_advance` = [].

## Flags (outside the finite list, no redo)

- Hyphenated/quote/ellipsis spellings are silent: `(still-running)`,
  `(running-now)`, `(running…)`, `'running'`, and a compound
  `(not running, still running)`. The marker list is documented finite
  in drift_check.py and enumerated in test_drift.py; these spellings are
  outside it, and no live slot entry uses them.
- Locked `{"unit": False/[]/"", "name": …}` does not fall back to name;
  the claimed fallback is unit-None/missing only.

Verdict written via `review_verdicts` on REV-SYS-FOCUS-ADVANCE-2 and
copied onto SYS-FOCUS-ADVANCE-2 by jobsdb.
