# Skill: Gate: resolved keys ascend (`edit_ops/keys_check.py`)

**When to use it:** any unit of any video. Pass ids as arguments; the tool never hard-codes them.

**Command:** `keys_check.py --tree T` or `--selftest`

**Files and keys it touches:** Read-only.

**When it refuses (exits non-zero and writes nothing):** It fails on any descending keyframe time in the resolved unit/scene/beat layers.

**Planted test on Units 1–4 (12b3cd29891):** PASS (base 0 findings; planted B043/B044 swap 1 finding)

**What blocks it today:** Wire it into the train after the validator (row).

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
