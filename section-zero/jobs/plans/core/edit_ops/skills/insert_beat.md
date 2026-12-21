# Skill: Insert a beat (silent hold) (`edit_ops/insert_beat.py`)

**When to use it:** any unit of any video. Pass ids as arguments; the tool never hard-codes them.

**Command:** `insert_beat.py --tree T --after B043 --new-id B043.1 --hold-s 1.0 --declare-visible <node ids>`

**Files and keys it touches:** The owning unit file: the beat, the scene and unit range ends, and `scene_id`.

**When it refuses (exits non-zero and writes nothing):** It refuses when the picture at that point is legacy-only and nothing visible is declared (Codex point 5: a bare hold shows a blank frame). To hold the last frame instead, use `pause_after_s` on the previous beat.

**Planted test on Units 1–4 (12b3cd29891):** BLOCKED by Phase B row legacy→layers (the edit is correct, but the legacy picture is blank during the hold). The refusal case PASSES.

**What blocks it today:** Phase B legacy→owner layers.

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
