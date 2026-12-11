# EXE-wt-refresh — J0054: base worktree `pipeline/wt` refreshed to live head

- Job J0054 · family PIPELINE/TOOL · agent 8565a95b · 2026-12-11 01:24:30–01:33:05 EST
- Why: VER-P032 (J0049) found `pipeline/wt` (the comparison base and the warm review server's root) carried four scene files older than v23, so any "base" render or scene copied from wt showed pre-v23 picture.

## What was stale (git blob compare of every file in `system/` vs tree of e5e7323)
- **Differing (4):** `system/scenes/section-zero-b001-035.final.json`, `section-zero/b011-015.json`, `section-zero/b016-020.json`, `section-zero/b031-035.json` — exactly the four files the v23 merge (B016–020 clean-up: teaching clock in root, brass rule/numbers in b011-015, B035 pulse in b031-035) changed.
- **Missing (39):** old per-batch scenes/NOTES/match/manifests (`section-zero-b001-0NN.*`), `section-zero-b001-035.final.{NOTES.md,assets.manifest.json,fixlog.json}`, `beat-009.camera.json`, `beat-018*.json`, `opening-1d-source*.json`, `live-latency-test.json`. None used by the live player; added so `system/` equals head.
- **Player, compiler, capture, audio.js, live.js, assets.manifest.json, all assets:** already equal to head (blob-identical, 1,816 files checked).
- **Extra in wt, not on head (12, left in place):** stand-in `sfx-*.wav`, `tray-impact.wav`, `score-bed-b0*.wav` — the root scene lists them only as "removed (no longer referenced)". Not deleted because job worktrees symlink `system/scenes/assets` to wt.

## How
- Fetched the 43 head blobs via git blobs API (custom.github-pat), checked each blob SHA-1, wrote each into wt as temp file + `os.replace` (atomic). Old copies kept: `plans/jobs/J0054-wt-refresh/wt_before/`.
- No render ran during the swap. Running users of wt checked first: J0051 (P039 clip) reads wt tools/capture and the shared assets symlink — its scene copies were already built from head-level files (b016-020 identical to head), so the swap does not change its clip. P001 children use `wt/tools` only (unchanged).
- Warm server (pid 1717): re-reads the scene JSON on every job (review.py header; assets get a file-change rev URL), so no reload was needed.

## Verification
- After: blob compare `system/` vs e5e7323 → **diff 0, missing 0** (`after.json`); sha256 of each of the 43 written files = sha256 of the GitHub blob.
- Identity: 5 frames (2850, 2865, 3000, 3600, 3615 = 95.0/95.5/100.0/120.0/120.5 s), fast lane, wt scene vs a fresh scratch copy built only from blob-verified live-head files (`live/`): **5/5 byte-identical** (`identity.txt`). Frame 03600 inspected: v23 picture (galleon, marker, c. 1600 tag). Renders used `capture2.py --only` PNG (pixel-exact identity method, as J0049) through `render_slot.sh` fast lane, holds 79 s and ~4 s after 50–58 s waits, not the warm server's MP4 path.

## Rule added
DISPATCH §9 step 0: base worktree `pipeline/wt` must equal live head; refresh after every merge.

Files: `plans/jobs/J0054-wt-refresh/` (before.json, after.json, tree_e5e7323.json, wt_before/, id/, identity.txt, id_*.log).
