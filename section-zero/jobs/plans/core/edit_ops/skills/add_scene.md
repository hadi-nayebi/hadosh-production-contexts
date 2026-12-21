# Skill: Add a scene with beats (`edit_ops/add_scene.py`)

**When to use it:** any unit of any video. Pass ids as arguments; the tool never hard-codes them.

**Command:** `add_scene.py --tree T --id U1-S2b --first B006 --last B006 [--title …]`

**Files and keys it touches:** The owning `unit-NN.json` only: the new `scenes[]` entry, the neighbouring scene's range, and `scene_id` on the moved beats.

**When it refuses (exits non-zero and writes nothing):** It refuses when a node in the shrinking scene has a key anchored to a beat that would leave it (e.g. U3-S5 `@B035.1`). It also refuses a non-contiguous range.

**Planted test on Units 1–4 (12b3cd29891):** PASS (U1-S2b; refused case PASS)

**What blocks it today:** None.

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
