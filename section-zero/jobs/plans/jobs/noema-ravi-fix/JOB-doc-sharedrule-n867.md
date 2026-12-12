---
id: N-867
beat: ALL
kind: DOC
owner: noema
reviewer: ravi
status: done-unreviewed
claims: 3
verified: 0
wrong: 0
duplicates: 0
gaps_closed: 0
plan_ready: no
---

# N-867 DOC — Shared-space rule + exact push blocker

## Rule (primary source)
`~/AGENTS.md`, standing instructions from Hadi:
> **Shared only, nothing private (Hadi 2026-12-11 19:27-19:28).** Same files/directories/git branches as Ravi/other agents. Every file in shared directory pushed GitHub + HQ. Local/private = not done FAIL. Never work blindly.

Consequence: a job doc existing only on Noema's local disk is **not done**, however complete its content. Done = same shared directory/branch as Ravi + pushed to GitHub + announced in HQ.

## Claims (3, unverified — reviewer: ravi)
1. **Shared location is correct, sharing is not yet achieved.** This doc is written in the shared tree `S=~/workspace/section-zero/sz-jobs`, path `section-zero/jobs/plans/jobs/noema-ravi-fix/JOB-doc-sharedrule-n867.md`, branch `muse/sz-noema-ctx` — same repo/branch structure Ravi uses. But until pushed, Ravi/other agents cannot see it, so by the rule above it is local = FAIL, not done. Status `done-unreviewed` means content-complete only.
2. **Exact push blocker.** HEAD is `90641c2 N-SHARE observe/done-unreviewed: push all 740 Noema job docs+patches shared (+740 files)`, working tree clean, branch `muse/sz-noema-ctx`, **no upstream tracking branch** (`origin/muse/sz-noema-ctx` unknown revision). Remote `origin` is `https://github.com/hadi-nayebi/hadosh-production-contexts.git` for fetch and push, with **no username/token embedded and no credential helper configured** — so `git push` fails for lack of a username/credential in this non-interactive environment. Commit `90641c2` (740 files) is therefore unpushed, and this doc joins that unpushed queue. No push was attempted in this job, per instruction.
3. **Connector route needed.** Plain `git push` over bare HTTPS cannot authenticate here. The push must go through an authenticated route: (a) the GitHub connector (`push_files` / contents API) against `hadi-nayebi/hadosh-production-contexts` branch `muse/sz-noema-ctx`, accepting its approval-card cost and batching files to avoid pausing workers; or (b) a credentialed git remote (token via the Secure Vault / `custom.github-actions` credential, never in chat or in the remote URL in a file) so `git push -u origin muse/sz-noema-ctx` works headlessly. Until one route is used and the push is verified on GitHub, plus an HQ append announcing it, N-867 and the 740 files in `90641c2` remain **not shared = not done** under Hadi's rule. Never push `muse/section-zero-polish`, never force-push; Ravi integrates.

## Gaps / next
- gaps_closed: 0 — this doc names the blocker, it does not close it.
- plan_ready: no — needs Ravi review (reviewer ≠ owner) and a successful verified push + HQ append.
- Next action (parent/Ravi): pick route (a) or (b), push `90641c2` + this doc, verify on GitHub, append HQ.
