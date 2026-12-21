# Skill: Add a local asset (`edit_ops/add_asset.py`)

**When to use it:** any unit of any video. Pass ids as arguments; the tool never hard-codes them.

**Command:** `add_asset.py --tree T --id <id> --file <file> --owner <U04|film> --reason "<why no existing asset serves>" [--kind …]` (exact flags: `--help`)

**Files and keys it touches:** The owning unit's `assets` (or the root for film-level assets, patched in place) plus the file.

**When it refuses (exits non-zero and writes nothing):** It refuses without `--reason` (Hadi: a new asset needs a written reason that no existing asset can serve). It also refuses a byte-identical file that is already registered (use that asset instead), and refuses audio.

**Planted test on Units 1–4 (live head 3e59ba8293c):** PASS ×4

**What blocks it today:** The 6-word minimum for the reason is a tool choice, not a sourced rule.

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
