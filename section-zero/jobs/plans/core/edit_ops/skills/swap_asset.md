# Skill: Swap an asset's file (`edit_ops/swap_asset.py`)

**When to use it:** any unit of any video. Pass ids as arguments; the tool never hard-codes them.

**Command:** `swap_asset.py --tree T --asset <id> --file <new file> [--shared] [--note …]` (exact flags: `--help`)

**Files and keys it touches:** The owner's `assets` entry: `src` and a new `sha256`. The new file is copied into `assets/`.

**When it refuses (exits non-zero and writes nothing):** It refuses when the asset id is used outside its owning unit unless `--shared` is given, and it lists those consumers. For computer-void that is 36 references at head 3e59ba8293c, so a local look should use a private id instead. Voice and audio entries are refused; they go through the audio route.

**Planted test on Units 1–4 (live head 3e59ba8293c):** PASS ×4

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
