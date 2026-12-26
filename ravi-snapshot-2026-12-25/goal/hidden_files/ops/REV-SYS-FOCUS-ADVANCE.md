# REV-SYS-FOCUS-ADVANCE — shortcut (narrow)

Reviewed 2026-12-25 05:54 EST. Rule: drift `STALEFOCUS` (`r_focus_advance`)
in drift_check.py + test_drift.py enumeration.

## What holds (reran / recomputed)

- `test_drift.py` under flock cpu.lock nice 15: 18 rules, 36 cases, ALL PASS.
- Live register silent: focus U2, locked [{unit: 1, name: Unit 1 GEN}],
  live slot entries -> `r_focus_advance` = [].
- Historical 05:39 shape fires exactly one finding; both-stale = one;
  allowed_units does not clear a locked primary focus.
- Slot statuses: only `running` silent (all 7 register statuses);
  missing job / kit-ci entry / no-marker / negated (`not`, `no longer`,
  `never`, `was`, `isn't`, `not yet`) / future (`running after…`,
  `running tomorrow`, `running next`) markers silent.
- Locked/focus shapes: dict int unit, `U1` string, dict name, int,
  `Unit 01`, list focus, `U1/U2`, `U1-U2`, single-dict and bare-string
  locked_units all fire correctly; first-id attribution and non-head
  entries correct; `RENDER-S10` does not match job `RENDER-S1`.

## Defects (probed, inside the claimed marker/shape class)

1. **Marker spellings missed.** The claim is a running-marker class
   ("(running/[running/: running/- running style"), and the builder
   included `(running now)` / `(running since …)`, but these state
   markers are silent on a done job: `(still running)`,
   `(currently running)`, `(now running)`, `(is running)`,
   `RENDER-S1 is running`, `{running}` (the regex opens `\{` but `}`
   is not a closing char), `(running.)`, `(running!)`.
2. **Bools parse when nested.** `_locked_units` claims "bools never
   parse", but focus.unit `[True]` fires as locked U1, and locked
   `{"unit": [True]}` parses to U1 (bool is int in focus.parse_units;
   the guard only checks the top value).
3. **Locked dict fallback.** `{"unit": None, "name": "Unit 2 GEN"}`
   is silent: `e.get("unit", e.get("name"))` returns the present None,
   never the name.
4. **Malformed register raises.** test docstring claims malformed
   shapes never raise, but `jobs` as string/dict, `jobs: [None]`, or a
   non-string job id raises AttributeError/TypeError in `_slot_stale`
   (drift runner converts it to RULE-ERROR, so not silent — but the
   rule's own claim fails).

Not defects: bare `RENDER-S1 running` prose (ambiguous, outside the
finite marker list), first-id attribution (stated boundary), cron-body
rule lists (Ravi's edit, flagged by builder).

## Redo

`SYS-FOCUS-ADVANCE-2` + `REV-SYS-FOCUS-ADVANCE-2` registered scheduled:
marker class completed (aux/adverb forms, `{}` and `.`/`!` closers,
`is running`; negations/future still silent), bools stripped at any
nesting, locked unit-None falls back to name, malformed jobs/
deliverables shapes silent, enumeration table extended with every
probed case above. Lesson added to worker_ops Lessons.
