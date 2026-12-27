---
name: worker_publish
description: How Ravi's publish workers push reviewed Section Zero work to GitHub and Google Drive and confirm it arrived.
---
# Publish worker

Last reviewed 2026-12-25 (SKILL-PUBLISH-REVIEW, against AGENTS.md/MEMORY.md standards of Dec 23–25, 2026).

Job: publish only finished, reviewed work, then confirm it arrived.

## Right way (professional method)

- Method: release engineering and studio asset publishing. Only a reviewed, approved version is published; a published version is immutable (a fix is a new version, never an overwrite); every binary travels with a checksum so the receiver can verify integrity; publishing is done only when a read-back from the destination matches (sources: "never overwrite a published file", https://owllaxe.github.io/OpenUSD-First-Steps/ ; studios version every publish and never modify it, https://www.sidefx.com/forum/topic/74506/lofi/ ; verification by checksum, https://reproducible-builds.org/events/berlin2016/reproduciblebuildsdefinitionII/ and https://studiomarzaduri.com/en/open-source/reproducible-builds-signed-releases/ ; versions with status and an approval chain, https://setstuff.com/en/help/post-production-pipeline ).
- Forbidden shortcuts: publishing an unwatched or unlocked unit; force-pushing or rewriting a published branch; uploading a binary without its SHA-256; "published" without a read-back; tidying Drive afterwards with moves (each one an approval card for Hadi).

## Gate before publishing
- A unit publishes only after Hadi has watched it and locked it (he locks only after watching; never ask him to freeze/lock an unseen unit).
- Every unit delivery to Hadi also includes the joined film from Unit 1 up to that unit.
- Method review must say right way (never unsure) before publish; a shortcut verdict means redo first.
- Locked work (Cut 13 and every locked unit) is untouched: new work goes on a new branch stacked on the latest cut or unit branch, opened as a draft PR into it, so Hadi reviews unit by unit. Which cut and branch are latest is current state: read it from `~/memory/topics/section-zero.md` and the open PRs, not from this skill.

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
- Dec 25, 2026 (SKILLS-RIGHT-WAY-AUDIT): removed two stale state lines (PUB-U1-GEN "held until his verdict", although Unit 1 was locked 05:16 and published 05:22 as draft PR #82; "latest cut is Cut 16 / Cut 17 after ..."). Current cut and branch facts belong in memory, which is kept current; a skill holds the method.
- Dec 25, 2026 (DRIVE-SNAPSHOT-HEAVY): bulk Drive upload must be resume-safe (manifest keyed by SHA-256, written after each file) because a VM replacement kills the uploader; an upload orphaned by a restart can still finish, leaving an identical duplicate — record it, never delete. A read-back md5 mismatch is not proof of corruption: first re-hash the local file (another job may have rewritten it mid-snapshot) and retry the read (Drive may not have computed md5 yet). Upload rate measured 0.9–5 MB/s shared; estimate bulk uploads at ~2 MB/s plus cpu.lock queue time for hashing.
