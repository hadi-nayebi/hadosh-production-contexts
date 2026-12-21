# Skill: Time a key to a spoken word (`edit_ops/retime_to_word.py`)

**When to use it:** any unit of any video. Pass ids as arguments; the tool never hard-codes them.

**Command:** `retime_to_word.py --tree T --in <unit file> --node <id> [--track …] [--key i] [--time start|end] --word <word id> [--offset s]` (exact flags: `--help`)

**Files and keys it touches:** One key in one node. It stores the beat pointer the player plays (e.g. `["@B013", 2.256]`) with the word as its source. The track is rewritten into key-object form with values unchanged, so the diff stays inside that node.

**When it refuses (exits non-zero and writes nothing):** It refuses film-second literals (`--at 61.788`).

**Planted test on Units 1–4 (live head 3e59ba8293c):** PASS ×2

**What blocks it today:** The player resolves word anchors only on pulse signals (Phase B row: word anchors on any node). A refresh step after an audio swap is still owed.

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

- Word onset in beat seconds:
  `word.onset_s = clip.time[0] - beat.start + file_word_s - sourceStart`
  (absent `sourceStart` = 0), from the clip selected after applying the
  voice mode. Recompute after any audio change; a shared first onset does
  not guarantee identical internal pacing across voices.
- The compiler subtracts a pulse's attack once: B042 "houseboat" word at
  0.46 s, desired peak 0.605013 s, offset +0.145013 s, attack 0.15 s, pulse
  begins 0.455013 s. A word table alone animates nothing; the pulse/key must
  point at the word.
- Measure speech edges, don't guess: B042 take is 48 kHz mono, 2.240917 s,
  stored speech interval [0.07, 2.08] s. Silence detection gives outer
  limits only; inspect quiet consonants and listen. New/split takes are
  regenerated with the Ravi voice (Hadi 2026-12-20 22:54); never edit audio
  by hand. Verify both voice modes (`mixed`, `ravi`) at the joins.
