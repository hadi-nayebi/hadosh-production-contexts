# Skill: Reorder beats (`edit_ops/reorder_beats.py`)

**When to use it:** any unit of any video. Pass ids as arguments; the tool never hard-codes them.

**Command:** `reorder_beats.py --tree T --beat B004 --after B002`

**Files and keys it touches:** The owning unit file: beat order, scene and unit range ends. Then `keys_check` runs.

**When it refuses (exits non-zero and writes nothing):** It refuses and rolls back when resolved keys would run backwards (Codex point 3: the B043/B044 swap made `u4-s3-join-glow` play 0 instead of 0.18).

**Planted test on Units 1–4 (12b3cd29891):** PASS (B004 after B002); refusal case B044 after B042 PASSES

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

## Codex PR #74 facts (tested, folded 2026-12-21)

- A B043/B044 swap resolves cleanly but leaves the join glow at opacity 0
  instead of 0.18: sequence validity is not join validity. Rebuild affected
  join keys in actual playback order and check pre-roll, overlapping motion,
  visual focus and word accents at both joins, not only key order.
- Timing form travels with the beat: a `timing.src` source window is kept
  on a pure move; on a source window the picture clock holds at its end, so
  check the end pose including layers expiring at that boundary.
