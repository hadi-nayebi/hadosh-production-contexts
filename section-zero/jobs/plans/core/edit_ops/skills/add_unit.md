# Skill: Add a unit (`edit_ops/add_unit.py`)

**When to use it:** any unit of any video. Pass ids as arguments; the tool never hard-codes them.

**Command:** `add_unit.py --tree T --id U15 --name "…" [--purpose …] [--scene U15-S1 --beat B200 --hold-s 2] [--full]`

**Files and keys it touches:** A new `section-zero/unit-NN.json` (unit, scenes, beats). In the root, only `$include` lines are inserted: 3 (units, scenes, beats), and with `--full` also every other section the previous unit file uses (assets, cues, signals, spaces …). The root is changed only by text insertion.

**When it refuses (exits non-zero and writes nothing):** It refuses to take over a unit that is defined inline in the root (e.g. U05); that is a migration row instead.

**Planted test on Units 1–4 (12b3cd29891):** PASS (planted U15: unit-15.json + root, −3/+12, nothing re-timed, S1/S2 0)

**What blocks it today:** The root needs up to 14 include references per full unit today. A Phase B row brings that down to one line per unit.

## Route (every op)
1. **Investigate (5 min or less, read-only).** Run the op with `--dry-run` on a copy of the fresh live scenes tree. Read the files and keys it prints, and the consumers it lists.
2. **Change (5 min or less).** Make it one train row: a queue item whose builder calls this script on the tree the train hands it. Never batch it with another op.
3. **Gates**, in order:
   - validator;
   - `edit_ops/keys_check.py` (resolved keys ascending);
   - `checks/object_continuity.py`;
   - `checks/structure_gate.py` no-regress;
   - timing;
   - browser startup gate;
   - publish with force=false, then read-back.
4. **Frames.** Real-player frames at both joins, entry and exit, plus a listen where audio moved.
5. **Record.** Timing line, ledger row and LIVE_LOG.

Generic: every id is an argument. Per-video paths come from `plans/context/structure.json`. Planted test ids come from `plans/context/edit_ops_cases.json` (`tests/run_tests.py`).

## Codex PR #74 facts (tested, folded 2026-12-21)

- Root containers a full unit mounts into (8 rows + `spaces` when used):
  `units`, `scenes`, `beats` array includes; `audio` run include;
  `assets.$include`, `signals.$include`, `cues.$include`, `tracks.$include`
  map pointers. An array pointer must select an array; a map pointer an
  object with unique keys. Include each run once. This is the LOAD-1 cost:
  one root line per unit is the Phase B proposal, not current form.
- Unit and scene `beats` are two inclusive endpoints, even for one beat.
  The expanded `beats` array defines playback order; labels and description
  order cannot reorder it. Legacy `nodes` blocks are mounted inside the
  root picture tree — copying one into a new file alone does not mount it.
- Before/after proof with `check_edit.mjs`: the planted exercise added one
  unit, one scene, two beats and exactly 1.000 s, marker spanning the join.
