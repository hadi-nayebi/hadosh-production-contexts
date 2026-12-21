# Skill: Camera key on a beat pointer (`edit_ops/camera_key.py`)

**When to use it:** any unit of any video. Pass ids as arguments; the tool never hard-codes them.

**Command:** `camera_key.py --tree T --camera push --beat B040 --offset 0.5 [--x --y --scale]` (exact flags: `--help`)

**Files and keys it touches:** Root `cameras` (once B0.4 lands).

**When it refuses (exits non-zero and writes nothing):** It refuses (exit 3, writes nothing) while the player can't resolve beat pointers in camera tracks. It checks the tree's own player.js on every run, and it never writes old-clock seconds.

**Planted test on Units 1–4 (live head 3e59ba8293c):** BLOCKED by Phase B row B0.4

**What blocks it today:** B0.4 (cameras onto beat pointers).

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
