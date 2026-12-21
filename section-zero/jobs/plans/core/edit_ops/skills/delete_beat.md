# Skill: Delete a beat (`edit_ops/delete_beat.py`)

**When to use it:** any unit of any video. Pass ids as arguments; the tool never hard-codes them.

**Command:** `delete_beat.py --tree T --beat B007`

**Files and keys it touches:** The owning unit file: the beat, its clips and its scene range.

**When it refuses (exits non-zero and writes nothing):** It refuses while any consumer remains and lists them all. For B007 that is the 5 legacy nodes on `pulse-words-b007` / `pulse-numbers-b007`, the 4 direct signal refs and 1 root story ref. Remove each consumer with its own row first.

**Planted test on Units 1–4 (12b3cd29891):** PASS (refusal lists exactly the Codex 5 plus the others)

**What blocks it today:** No cascade option, on purpose.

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
