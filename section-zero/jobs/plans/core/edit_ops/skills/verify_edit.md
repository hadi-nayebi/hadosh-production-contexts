# Skill: Verify a contained edit (`edit_ops/check_edit.mjs`)

Adopted from ChatGPT/Codex PR #74 (`60db5451d3a`, verify-video-edits +
check-edit.mjs), rewritten to our route. Evidence:
[EVIDENCE-codex-20261221.md](../EVIDENCE-codex-20261221.md), PR #74 section.

**When to use it:** before and after any atomic edit, any unit of any video.
It runs the film's own `player.js` + `audio.js` unmodified (node:vm sandbox,
no fs, no media fetched), so the numbers are the player's, not a twin's.

**Command:**
`node check_edit.mjs --system <system-dir> [--entry scenes/FILE.json] [--baseline problems.json] [unit-id ...]`

- `--system` is the folder holding `compiler/v2/` and `scenes/`. Without
  `--entry`, the sole `scenes/*.final.json` is the root.
- Unit ids select strict ownership checks; the reference scan always covers
  the whole resolved film (root picture tree, layers, audio, spaces, objects).
- Snapshots go under `~/workspace/scratch/…`, never `/tmp`.

**What it catches:** duplicate/missing ids; unit/scene ownership and ranges;
dangling `asset`, `signal` and `object_id`/`object_state` references
film-wide, root tree included (a missing object is reported, not a crash;
`object_id` + `asset` on one node is a problem); descending numeric track
keys anywhere, root tree included — `keys_check.py` scans layers only, so
this is the root-tree coverage; inherited-`len` voice overrides in every
voice mode. The summary digests beats, voices, layers, root picture, cameras,
**spaces** and **objects**, so a before/after diff shows exactly what moved
(a `spaces.*.camera` key shift changes the spaces digest; keygate still owns
the fragment/space-local clock class).

**Baseline compare:** `--baseline FILE` (JSON array of problem strings, or a
previous summary) lists known findings without failing; exit 1 only on NEW
problems (`newProblems` in the summary). Pin the baseline to a fresh head,
never a stale pin. Current live baseline (c4a1be6a853): 1 known finding,
`origin-dot-lifted` descending opacity keys in root `b036-world`.

**Compare by identity (before vs after):**
- Unchanged beats at the same local offset; after the edit point, starts
  differ only by the expected cumulative shift. In a move, also compare the
  material between old and new positions.
- Voice windows in every mode: no overlap, gap, missing onset or repeated
  phrase; `len`/`sourceStart` set on each voice override, not only the base
  clip.
- Every consumer of a retired id (signals, music, cues, story, A/B, shared
  objects) traced, not just the edited unit.
- A new silent/hold beat needs its own or a parent picture; a bare hold is
  blank except wash/vignette layers.

## Route (every op)
1. **Investigate (5 min or less, read-only).** Run the checker on a copy of
   the fresh live tree; save the before summary + baseline. Read the op's
   `--dry-run` files/keys/consumers.
2. **Change (5 min or less).** One train row; the train is the only writer
   to live. Never batch, never publish by hand.
3. **Gates**, in order: validator; `edit_ops/keys_check.py`;
   `edit_ops/check_edit.mjs` (baseline compare); `checks/object_continuity.py`;
   `checks/structure_gate.py` no-regress; `checks/migration_acceptance.py`
   where the op is an acceptance case; timing/keygate; browser startup gate
   (cold + reload, 0 missing assets); publish force=false, then read-back;
   staging mirror.
4. **Frames.** Real-player frames at both joins, entry and exit, plus a
   listen where audio moved. A matching summary is not editorial approval.
5. **Record.** Timing line, ledger row and LIVE_LOG.

**Wiring state:** not in the train yet. Warn-mode wiring is a later row,
after the `origin-dot-lifted` fix lands; then hard once the baseline is 0.

**Planted tests:** `tests/test_check_edit.py` — deleted signal caught;
missing object reported (not crash); `origin-dot-lifted` descending keys
caught on current live; baseline run exits 0. 4/4 PASS on c4a1be6a853.
