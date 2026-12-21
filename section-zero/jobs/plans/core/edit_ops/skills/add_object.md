# Skill: Add an object (one file per object) (`edit_ops/add_object.py`)

**When to use it:** any unit of any video. Pass ids as arguments; the tool never hard-codes them.

**Command:** `add_object.py --tree T --id <id> --kind 2D|3D|video|audio --default <asset id> --level film|unit|scene|beat [--unit U04] --why "…" [--state …] [--blend <.blend> --render <settings>] [--adopt …] [--wire-root]` (exact flags: `--help`)

**Files and keys it touches:** `objects/<id>.json`, plus `objects/_index.json` regenerated, plus (once) the root `objects` `$include` of the index. `--adopt` moves nodes from `asset` to `object_id`.

**When it refuses (exits non-zero and writes nothing):** It refuses unless the object is wired (`--wire-root`) or nodes are adopted. It never adds an entry inline in root `objects`.

**Planted test on Units 1–4 (live head 3e59ba8293c):** PASS ×2 (u2-twice-token: player resolves; S4 353→349)

**What blocks it today:** The 4 inline root objects still need OBJ rows to move them into `objects/`.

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
