# Skill: Split a beat (incl. audio split) (`edit_ops/split_beat.py`)

**When to use it:** any unit of any video. Pass ids as arguments; the tool never hard-codes them.

**Command:** `split_beat.py --tree T --beat B047 --new-id B047.1 --cut-s 1.49 --pause-s 1.77 --second-asset <ravi take id> [--narration2 …]`

**Files and keys it touches:** The owning unit file only:
  - the new beat;
  - first-segment `len` on the clip **and on every voice variant** (Codex point 2: otherwise the ravi variant plays the full first take, 2.478 s overlap);
  - `pause_after_s`;
  - anchors at or after the cut, and `beat_end` anchors, moved to the new beat;
  - the scene end;
  - words at or after the cut, renamed.

**When it refuses (exits non-zero and writes nothing):** It refuses without a real second-half take. Hadi's rule: regenerate it now with the Ravi voice, with a pause between; the clone voice only swaps files at the final run. It also refuses if moved words are used in another file.

**Planted test on Units 1–4 (12b3cd29891):** BLOCKED by Phase B rows legacy→layers + times→anchors (the legacy `timing.src` window must be re-cut by hand, which adds one S5 finding) and by a regenerated Ravi take. The refusal case PASSES.

**What blocks it today:** Phase B legacy→owner layers, times→anchors.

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
