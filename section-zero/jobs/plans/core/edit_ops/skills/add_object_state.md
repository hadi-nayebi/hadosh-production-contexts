# Skill: Add an object state / change a node's state (`edit_ops/add_object_state.py`)

**When to use it:** any unit of any video. Pass ids as arguments; the tool never hard-codes them.

**Command:** `add_object_state.py --tree T --object <id> --state <name> --asset <asset id>` (new state), or `--object <id> --state <name> --node <node id> --in <unit file>` (switch a node) (exact flags: `--help`)

**Files and keys it touches:** A new state edits only the object file. A state change edits only the node's `object_state` in its owning unit file and never writes `asset`.

**When it refuses (exits non-zero and writes nothing):** It refuses objects that are still inline in the root (e.g. u3-runabout) until they move to `objects/`. State values must be a single asset id.

**Planted test on Units 1–4 (live head 3e59ba8293c):** PASS ×3

**What blocks it today:** OBJ rows (inline objects).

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
