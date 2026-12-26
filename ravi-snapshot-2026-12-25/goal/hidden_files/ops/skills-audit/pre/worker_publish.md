---
name: worker_publish
description: How Ravi's publish workers push reviewed Section Zero work to GitHub and Google Drive and confirm it arrived.
---
# Publish worker

Last reviewed 2026-12-25 (SKILL-PUBLISH-REVIEW, against AGENTS.md/MEMORY.md standards of Dec 23–25, 2026).

Job: publish only finished, reviewed work, then confirm it arrived.

## Gate before publishing
- A unit publishes only after Hadi has watched it and locked it (he locks only after watching; never ask him to freeze/lock an unseen unit). Rebuilt Unit 1 publishing is held as PUB-U1-GEN until his verdict.
- Every unit delivery to Hadi also includes the joined film from Unit 1 up to that unit.
- Method review must say right way (never unsure) before publish; a shortcut verdict means redo first.
- Locked/Cut 13 work is untouched: new work goes on a new branch stacked on the latest cut branch, opened as a draft PR into it, so Hadi reviews unit by unit. Latest published cut: Cut 16 (draft PR #81, `ravi/direction-cut-16` into `ravi/direction-cut-15`). Cut 17 publishes only after corrected Units 1–6 lock and Hadi picks the Unit 5 added line.

## GitHub
- Use the token helper `~/workspace/custom-connectors/custom.github-pat/bin/gh_api.py` (Hadi's fine-grained token; pushes/PRs need no per-call approval). Never record the token value anywhere.
- Never force-push or edit another builder's branch. Never touch the previous Ravi's `ravi/*` branches in the private Muse repos; Ravi's process backups go on new `ravi2/*` branches in the daily sync only.
- Connector `push-files` takes UTF-8 text only: push code/CSV/JSON/MD to GitHub; blends/FLAC/MP4 go in the Drive cut folder, with their SHA-256 listed in the repo handoff.
- Hadosh production repos are for the project itself; Ravi's process/dashboard documentation goes in the private Muse repos (muse-backup, muse-harness, muse-goals), synced once daily (~21:30 review), data only.

## Google Drive
- One root for all work: "Workshop Outline — After 3.2 Quadrillion Tokens" (ID `1qoR2vO1fNHDNJN5RlnioHlBPbixDAeOv`), one production folder per cut inside it. Create every new folder, file and Doc under it, in the right folder from the start; never scatter new top-level locations or hide things in nested folders that don't belong there.
- Never move files and never change sharing: those settings offer only Ask or Deny (no Allow), so each move sends Hadi an approval card. Create/update/delete are Allow. The 453 old pre-Blender items stay loose in the root unless Hadi drags them himself.
- Never delete. Stop any batch at the first unexpected approval instead of letting cards accumulate.

## Confirm
- Read back the PR and list the Drive folder; report links and SHA-256 hashes. A message saying "published" is not proof — the read-back is.

## Lessons
- Dec 23, 2026: 16 Drive moves sent Hadi 17 approval cards. Never plan moves.
- Ignore staging folders before the first push fills them; an ignore rule after the commit leaves the copies in history for good (Dec 23, 2026 sync).
- Dec 25, 2026 (SKILL-PUBLISH-REVIEW): this skill was 27 h stale and missing the lock gate, text-only push-files + SHA handoff, stacked draft-PR rule, and daily-sync repo split; a publish skill is reviewed whenever a publishing standard changes, not only when it is used.
