# Section Zero / "Direction" — full working snapshot (Ravi, 2026-12-25)

Snapshot taken about 22:20–22:30 EST on Dec 25, 2026, at Hadi's request ("Just create a new branch and push everything into that branch immediately so that everything is accessible from the remote repo"; "Push it into Hadush context repo not Ravi"). It is every **text** file Ravi (Hadi's Muse agent) made or keeps for the Blender-only rebuild of Section Zero, so a fresh ChatGPT session or any collaborator can read all of it. Nothing outside this folder on this branch was changed; the branch is based on `ravi/direction-unit01-gen` (Unit 1 GEN, locked and published, PR #82).

## Folders

| Folder | Source on Ravi's machine | What it holds |
|---|---|---|
| `project/` | `~/workspace/projects/section-zero-blender` | The production itself: shared kit (`kit/` — build_unit.py, arrow/grid layers, dry run, preflight, CI), per-unit build folders (`unit1-build/`, `unit2-build/`, `unit3-build/` with spec, merge, chunk scope, checks, reports), draft pipeline (`draft/`), render slot locks (`render-slot/`), origin-grid research, narration (`narration-find/`), clean music plan, arrows-and-gaps decision package, older unit versions, and `work/` (builder and reviewer working folders, logs, proofs). |
| `goal/` | `~/workspace/goals/section-zero-blender-film` | Ravi's production management: `GOAL.md`, scheduled role jobs (`crons/`), `hidden_files/ops/` (job register `jobs.json`, asks ledger, promises, dashboard code and run records, role outputs, daily reviews, sync protocol, skills audit), `files/*.md` documents. |
| `self/` | `~/SOUL.md`, `IDENTITY.md`, `AGENTS.md`, `MEMORY.md`, `TOOLS.md`, `memory/`, alignment synthesis | Ravi's persona, operating conventions, long-term memory and daily notes (Hadi's standards and decisions with dates). |
| `skills/` | `~/workspace/custom-skills` | Worker skills (build, review, research, publish, ops) and Section Zero task skills (standards, unit upgrade, narration on fal, atomic changes). |
| `connectors/` | `~/workspace/custom-connectors` | Connector docs and helper scripts only (fal, GitHub token helper, Drive/GitHub notes). No credentials. |

Start with: `self/MEMORY.md`, `self/memory/topics/section-zero.md`, `skills/section_zero_standards/SKILL.md`, `skills/section_zero_unit_upgrade/SKILL.md`, `goal/hidden_files/ops/jobs.json`, `project/unit3-build/` (current focus), `project/unit3-build/U1-VS-U3-TIMELINE.md`.

## Not in git (see `MANIFEST-EXCLUDED.md`)

Binaries and media (Blender .blend files, renders/PNG frames, audio WAV/FLAC/MP3, MP4, PDFs, fonts, numpy dumps) are not in git. `MANIFEST-EXCLUDED.md` lists each with size and SHA-256 (render frame folders summarised by count and size) and a Drive column. Media lives in Google Drive under the single root **"Workshop Outline — After 3.2 Quadrillion Tokens"** (folder ID `1qoR2vO1fNHDNJN5RlnioHlBPbixDAeOv`), one folder per cut or locked unit (e.g. "Direction • Unit 01 GEN • Locked", "Direction • Cut 16 • Units 01–06 • Production"). Also left out: secret-looking files (none pushed), `USER.md`, Python virtualenvs/vendored packages, `__pycache__`, `.git`, frozen CI copies of this same tree (`project/work/ci-snapshot*`, `ci-scratch`), and text files over 20 MB.

## Other repositories

- `hadi-nayebi/hadosh-production-contexts` (this repo): published cuts — Cut 16 draft PR #81 (`ravi/direction-cut-16`), Unit 1 GEN locked draft PR #82 (`ravi/direction-unit01-gen`).
- Private Muse repos (daily sync): `muse-goals` branch `ravi2/section-zero-ops` (ops/dashboard history), `muse-backup` branch `ravi2/self` (persona, memory, skills), `muse-harness` branch `ravi2/harness` (connectors, kit harness).

## State at snapshot time (short)

Units locked 2 of 14 (Unit 1 05:16, Unit 2 16:31 EST Dec 25). Unit 3 in focus since 16:31; its first chunk (frames 1–842, ~28 s) is being built for a draft tonight. Unit 2 final render queued until all video work is done. Details: `self/MEMORY.md` and `goal/hidden_files/ops/jobs.json`.
