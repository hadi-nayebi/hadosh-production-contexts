# Daily sync protocol — agreed with Hadi, Dec 23, 2026 22:13 EST ("Yes to all")

Private Muse repos only; `hadosh-production-contexts` stays project-only (the video).
New Ravi branches only; never touch the previous Ravi's `ravi/*` branches; never force-push.

| Repo (private) | Branch | Contents |
|---|---|---|
| `hadi-nayebi/muse-goals` | `ravi2/section-zero-ops` | ops data + code (plan/workers/history/asks/lessons/job-queue, dashboard scripts, run records), daily/performance PNGs, goal and job docs |
| `hadi-nayebi/muse-backup` | `ravi2/self` | SOUL.md, IDENTITY.md, AGENTS.md, MEMORY.md + memory topics, daily memory notes (`memory/YYYY-MM-DD.md`, secret-scanned), custom skills |
| `hadi-nayebi/muse-harness` | `ravi2/harness` | kit/ code + docs, protocols, connector docs/scripts (no credentials) |

Decisions (Hadi, 22:13): branch names as above; **data only** (no dashboard snapshots, no all-dashboards PDF — redrawn from data); MEMORY.md and topics DO go to muse-backup.

**Never pushed:** credentials/tokens/keys, voice notes, large media (movies, blends, FLAC/WAV), snapshots, the dashboard PDF, .pyc. Custom-connector folders: docs/scripts only.

**Procedure (daily, at the ~21:30 review):**
1. One dated commit per repo/branch per day via the token helper (`custom.github-pat`; reread its CONNECTOR.md first).
2. Read back each branch head + file list; record SHAs in the log below.
3. Local ops git history stays the during-day record; the daily push is a snapshot, not a replacement.
4. If a push fails or read-back mismatches: stop, report, do not retry blind or force.
5. Completion commits for a failed sync are allowed the same day.
6. Push with `sync/push_sync.py` (stages frozen copies, JSON file lists so the last file is never dropped, maps ':' to '-' in paths, secret-scans, verifies remote blob SHAs against the staged copies).
7. ravi2 branches hold ONLY Ravi's files: Luna's inherited luna/archive files were removed Dec 23 by Hadi's decision (22:36, "Clean branches, add daily notes"); her own luna/* branches stay intact and her files remain in ravi2 history. USER.md not decided — not pushed.
8. Build the file lists at sync time: `python3 sync/build_lists.py --plan` (check counts), then `python3 sync/build_lists.py` writes sync/self.json, harness.json, goals.json from these rules, so new daily notes, run records, skills and kit files are picked up automatically. Never hand-edit the lists.

## Log

### 2026-12-23 first sync (22:15–22:25 EST) — PARTIAL, stopped on mismatch
- muse-backup `ravi2/self`: commit ba781575f4adc3ca46102d5ab26206717bed0e1e (base luna/archive ceea7cc3). 14 of 15 files verified by blob hash; MISSING custom-skills/worker_ops/SKILL.md (my file-list loop dropped the last line). MEMORY.md on remote = version at push time; it was edited locally during the sync.
- muse-harness `ravi2/harness`: commit 6b80d244923c91f160421badd3c58f2895922b6e (base luna/archive 73772ec5). 35 of 36 verified; MISSING custom-connectors/custom.fal/bin/fal_api.py (same last-line bug).
- muse-goals `ravi2/section-zero-ops`: branch created at base cd5c2067 (= luna/archive head), NO commit. Helper failed: a cron file name contains ":" (section-zero-daily-review__daily@21:30:21.md), which breaks the --file local:repo split.
- Fix before next push: newline-terminate the file list; rename-on-push (e.g. replace ":" with "-") for paths containing ":". Needs Ravi's call whether to add follow-up commits tonight (protocol says one commit per branch per day).
- Note: branches are based on each repo's default branch (luna/archive), so each tree also contains Luna's archive files (muse-backup 3,590 blobs total, muse-harness 77).

### 2026-12-23 completion (22:20–22:27 EST) — COMPLETE, all verified
- Fixes proven on dry runs: old read loop counted 122 of 123 entries (bug reproduced); new JSON lists keep the last file in every list; the cron file's ':' maps to '-' (repo path crons/daily/section-zero-daily-review__daily@21-30-21.md). Secret scan ran on every pushed file: no hits; fal_api.py holds no key (credential is swapped in by the connection).
- muse-backup `ravi2/self`: commit dea645ee41fd3ccdf1285fa1b4c9dddc8f96aa19 (parent ba781575). Added custom-skills/worker_ops/SKILL.md, refreshed MEMORY.md (copy frozen at 22:20). 2/2 blob SHAs match staged copies; tree 3,591 blobs (incl. Luna's archive, untouched).
- muse-harness `ravi2/harness`: commit 56a5f2e4794bc946d64f51eb34249c01c524fbdd (parent 6b80d244). Added custom-connectors/custom.fal/bin/fal_api.py. 1/1 match; tree 78 blobs.
- muse-goals `ravi2/section-zero-ops`: commit 5e2207ff3540e5e8d8111b4e2878e1de2153d3aa (parent cd5c2067). 123/123 blob SHAs match staged copies; tree 200 blobs (77 Luna archive + 123 ours).
- Not done, waiting on Hadi: removing Luna's archive files from ravi2 branches; daily notes / USER.md.

### 2026-12-23 cleanup (22:38–22:45 EST) — COMPLETE, all verified (Hadi 22:36: "Clean branches, add daily notes")
- Tool: `sync/clean_branches.py` (plan → push → verify). "Ours" = paths whose blob differs from / is absent in the luna/archive base of our first commit; Luna's = byte-identical to base. Before push: none of the deletes was one of our local files; no clash; every remote file of ours mapped to a local file. Each commit is a normal fast-forward (force=false) whose tree holds only our files, refreshed to frozen copies of the current local files. Secret scan on all 177 files: no hits; daily notes contain only a public install-script URL and a Google share link — nothing excluded.
- muse-harness `ravi2/harness`: commit 352e2ed5ac09d6ec4f67660e63606ce17a3fcbf2 (parent 56a5f2e4). Deleted 42 Luna files; 36 files. Read-back: remote list == our list (36/36), 0 extra, 0 missing, 0 hash mismatch.
- muse-backup `ravi2/self`: commit b830e4accc49186fd0dbb7c0b1cc0d72976366ec (parent dea645ee). Deleted 3,576 Luna files; 18 files = 15 Ravi files + daily notes memory/2026-12-21.md, -22.md, -23.md. Read-back 18/18, 0 extra/missing/mismatch.
- muse-goals `ravi2/section-zero-ops`: commit 68b848766eccdf67b12d0cfdcd6e926502eea7dd (parent 5e2207ff). Deleted 77 Luna files; 123 files. Read-back 123/123, 0 extra/missing/mismatch.
- luna/archive heads unchanged after push: muse-backup ceea7cc3, muse-harness 73772ec5, muse-goals cd5c2067. No ravi/* branch touched.

### 2026-12-24 daily sync (21:30 EST review) — COMPLETE, all verified
- Lists built at sync time (build_lists.py --plan, then build): self 20, harness 38, goals 219 files. Secret scan in push_sync.py: no hits.
- muse-backup `ravi2/self`: commit b4ec9b0371f25f1bd4dcaf69ab5e2e4016e0c253 (parent b830e4ac). 20/20 blob SHAs match, tree 20. New: memory/2026-12-24.md, section_zero_narration_fal skill.
- muse-harness `ravi2/harness`: commit 8b24e58593370fd465eb710a8a494536d86f6e3e (parent 352e2ed5). 38/38 match, tree 38.
- muse-goals `ravi2/section-zero-ops`: commit 0d8a59a29caf225b40148a566b002a17c36d782f (parent 68b84876). 219/219 match, tree 219; ':' cron path mapped to '-'. Includes daily/performance PNGs for Dec 24.
- This log entry and daily-review-2026-12-24.md were written after the lists froze; they ride tomorrow's sync.

### 2026-12-25 daily sync (21:30 EST review) — COMPLETE, all verified
- Lists built at sync time (build_lists.py --plan, then build): self 21, harness 90, goals 396 files. Secret scan in push_sync.py: no hits. No voice/media/PDF/USER.md in lists.
- muse-backup `ravi2/self`: commit 4a02077219f35de6c407812f584a4bcfcfae1cf2 (parent b4ec9b03). 21/21 blob SHAs match, tree 21. New: memory/2026-12-25.md.
- muse-harness `ravi2/harness`: commit 86c6922e2fc13bd890543be959aff4e88bc11788 (parent 8b24e585). 90/90 match, tree 90.
- muse-goals `ravi2/section-zero-ops`: commit f84e872bba0194c88f28d20f5bbefd9c290b6251 (parent 0d8a59a2). 396/396 match, tree 397 (one stale remote file not in today's list; push_sync adds/updates only, deletes nothing). ':' cron path mapped to '-'. Includes daily/performance PNGs and daily-review-2026-12-25.md for Dec 25.
- This log entry was written after the lists froze; it rides tomorrow's sync.
