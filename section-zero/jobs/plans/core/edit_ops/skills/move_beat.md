# Skill: Move a beat to another scene (`edit_ops/move_beat.py`)

**When to use it:** any unit of any video. Pass ids as arguments; the tool never hard-codes them.

**Command:** `move_beat.py --tree T --beat B006 --to-scene U1-S3`

**Files and keys it touches:** The owning unit file: both scene ranges and `scene_id`.

**When it refuses (exits non-zero and writes nothing):** It refuses when nodes of the old scene still anchor to the beat (B045: the U4-S3 carry/edge/join keys must be re-pointed first, each as its own row). It also refuses if a scene would become non-contiguous.

**Planted test on Units 1–4 (12b3cd29891):** PASS (B006); refusal cases B045 and B043 PASS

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

- Moving B043 after B046 does not compile in the player (the Python twin
  silently accepts it — trust the player, `check_edit.mjs`). Its glow keys
  move from U4-S3 to U4-S4 before B047's keys; narration follows the beat
  id. Review the camera path at the old gap and both new joins: position,
  heading, velocity and lighting carry across.
- Cross-unit transfer also updates `unit`, both unit ranges, audio
  ownership and private assets; shared resources stay available to every
  consumer. A scene cannot anchor outside itself.
