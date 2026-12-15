# Contract gaps found walking BEAT-TEXT-FILL v5 (2026-12-15 ~18:45 EST)

This is a read-only diagnosis. No type files were edited; owners write the fixes. Evidence comes from the local tree at `~/workspace/section-zero/polish/plans` and GitHub contents/tree API reads at about 18:40 EST.

## Gap A: where the unit compartments live (the branch split), and two copies of the units

**Evidence**
- TEMPLATE `git_schema.submit` says one commit carries `[job_file, target_files, inbox_file]`, and that "jobs and comms share muse/sz-jobs".
- The compartments/3 unit files are on **`muse/sz-jobs`**, at `section-zero/jobs/plans/context/compartments/unit-{01,02,03,05..14}.json`. That is 13 files. `unit-04.json` is missing.
- `plans/context/compartments.config.json` points `check_all` at those 13 files. Its root still points at `work/c3-staging/section-zero-b001-035.final.json`.
- The live branch **`muse/section-zero-polish`** has a second, different set: `section-zero/muse-polish/system/scenes/section-zero/unit-04..09.json`. This is an older shape with top-level keys `_readme, units, beats, assets, audio_runs` and no `compartments/3` schema. `unit-06` is 16.8 KB on live and 36.1 KB on jobs. The live player still reads `section-zero-b001-035.final.json`.
- **`muse/sz-next`** (the real staging name; `sz-next` gives a 404) has no unit compartment files.
- Neither `commit_check.py` nor `jobs.py` is branch-aware. Only `jobcommit.py` names a branch.
- 21 types write a unit or video compartment file as a deliverable: ASSET-RELINK, BEAT-AUDIO-LINK, BEAT-CHOREO-ADD, BEAT-CREATE, BEAT-TEXT-FILL, BEAT-VISUAL-ADD, JSON-CHECK, SCENE-CREATE, SCENE-FILL, UNIT-APPLY, UNIT-AUDIO-FEEL, UNIT-AUDIO-PASS, UNIT-AUDIO-POLISH, UNIT-CREATE, UNIT-FILL-PDF, UNIT-FINAL100, UNIT-JSON, UNIT-STAMP80, UNIT-SYNC-PDF, UNIT-TRANSITION, VIDEO-CREATE. A wider grep finds 33 types that mention `unit_file`, `scene_file`, `video_config` or `video.json`.

**What it means**
- Today the one-commit rule does work, because the units and `job_instances/` are both on sz-jobs.
- It contradicts the branch-purpose rule in AGENTS.md, which says sz-jobs holds types, reviews, claims, inboxes and plans, and film staging belongs on `sz-next`.
- There are two sources of truth for the same units: compartments/3 on jobs, and the old shape on live. Nothing in the catalog names how a compartment reaches live. LIVE-PROMOTE would have to translate or copy between the two shapes and two paths. That is not written down, and unit-04 exists only on live.

**Risk**
- Two divergent copies, with no promote path from jobs to live: **L4 × I5 = 20**. Every film job writes the jobs copy, and the player reads a different file. Approved work would then never reach live, or would reach it stale. This is above the bar: DO NOW, at planning.
- The branch purpose versus the one-commit contract: **L3 × I3 = 9**. It is only a problem if Ravi moves the units to staging. If they stay on sz-jobs, the fix is a written ruling. This is at the bar: decide before minting.

**Proposed fix (Ravi decides, as architecture)**
1. **Ruling:** the working compartments (unit files plus `video.json`) live on `muse/sz-jobs` under `plans/context/compartments/`, next to the job records, so one commit carries both. `sz-next` stays the staging area for the compiled player and asset build. Record this in AGENTS.md Branches as an amendment to the purpose list. This option needs no change to commit_check.
2. **Promote edge:** LIVE-PROMOTE (or a new `JSON-PROMOTE` type) copies `plans/context/compartments/*` at a pinned sz-jobs sha onto `muse/sz-next`, then onto live, in the same path layout. Its check: `cmp` of every unit at both shas, plus `check_all` exit 0 on the promoted copy. Retire the old-shape `system/scenes/section-zero/unit-*.json` on live once the player reads compartments/3. Produce or migrate `unit-04.json` (SCHEMA-MIGRATE).
3. **If the units instead move to staging** (not recommended): split the contract into two commits. The film commit on `muse/sz-next` comes first. Then the job-record commit on sz-jobs carries the trailer `Film-Commit: <sha>`. commit_check would need a new rule (trailer present, the sha exists on sz-next, and the film commit touches exactly the `target_files`). The `submit` rules for `missing_targets`, `extra_files` and `json_outside_target_paths` would have to read the target diff from the film sha instead of the same commit. All 21 types above would need `git_schema` overrides or a TEMPLATE default change.

## Gap B: no producer for `before_file`

**Evidence**
- 11 types compare a before copy with the after file through `diff-scope --before`. They use six different token names:
  - `<before_file>`: BEAT-TEXT-FILL, SCENE-CREATE, UNIT-APPLY
  - `<before_dir>/<unit_file>`: BEAT-CREATE
  - `$BEFORE_DIR/<video_json>`: UNIT-CREATE
  - `<before_unit_file>`: BEAT-CHOREO-ADD
  - `<unit_before>`: ASSET-RELINK
  - `<base_file>`: AB-FORK
  - `<before_text_file>`: TX-AMEND
  - `<stuck_instance_before>`: OPS-QUEUE-REPAIR
- 19 types mention a before copy in some form. Two more name `before_file` only in prose (SCHEMA-MIGRATE, UNIT-AUDIO-POLISH), and PDF-APPLY uses it for a PDF.
- Who makes it is said inconsistently. UNIT-APPLY says "materialised at claim from git show <source_sha>:<unit_file>", UNIT-AUDIO-POLISH says the same in its step, and SCENE-CREATE says "the unit file at source sha". BEAT-TEXT-FILL says nothing.
- No tool creates it. `jobs.py mint` and `claim` never write a before copy. `jobs.py check --before-dir` reads one, but nothing fills it. OPS-INSTANCE-CREATE never mentions it.

**Risk**
- **L4 × I3 = 12.** Every pinned JSON fill hits this on its first run. The diff-scope deliverable cannot run, so the job stalls, or a worker improvises a before copy from the working tree. An improvised copy taken after the edit makes `--require-change` fail, and one taken from a moved head hides collateral edits. This is above the bar: DO NOW, at planning, as one shared fix and not 11 per-type fixes.

**Proposed fix**
1. **Producer:** `jobs.py mint` (called by OPS-INSTANCE-CREATE) writes, for every pinned source file in `target_files`, `plans/job_instances/<instance_id>.before/<path>` = `git show <source_sha>:<path>`. It records the path and the sha256 in the instance front matter (`before_files: [{path, sha, sha256}]`).
2. **One token:** standardise on `<before_dir>/<target path>`, with `before_dir = plans/job_instances/<instance_id>.before`. Old names stay as aliases until each owner's next version bump. check_types should warn on any `--before` token outside the alias list.
3. **Check:** `python3 plans/core/jobs/instance_checks.py before <instance_id>` exits 0 only if every before file exists and its sha256 matches `git show <source_sha>:<path>`. Planted fails: a missing before file gives exit 1, a before file copied from the edited working file gives exit 1, and a wrong source sha gives exit 1. Add it to the claim step, as "claim refuses when before files are missing".
4. **commit_check:** a `.before/` folder may be created only by the mint commit and never edited after (it joins the identity fields).

## Summary

| gap | L×I | bucket |
|---|---|---|
| A1 two unit copies, no jobs→live promote path, unit-04 only on live | 4×5=20 | DO NOW (planning) |
| A2 branch purpose vs one-commit contract | 3×3=9 | DO NOW, a ruling only |
| B before_file has no producer, six token names | 4×3=12 | DO NOW (one shared mint fix) |
