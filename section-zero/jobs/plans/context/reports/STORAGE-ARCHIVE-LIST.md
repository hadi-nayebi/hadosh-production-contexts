# STORAGE-ARCHIVE-LIST — row 24202 (2026-12-14 02:29 EST)

Source: ALLOC-1820 (plans/hq/ALLOCATION.md:175) — "lane evidence kept until
landed + reviewed; at 6% there is no emergency delete. Ravi main names the
archive list (landed+reviewed agents dirs, old mp3s) with path->Drive id."
This file names the list only. **Zero deletions were made by this job, and
zero deletions are authorised until this list is approved.**

## df re-measured (this VM, 2026-12-14 02:26–02:29 EST)

```
/dev/mapper/rv  150G  48G  102G  33%  /home/hatch
tmpfs           512M  47M  466M  10%  /tmp
```

Discrepancy named: ALLOC-1820 credited "df 150G 7.8G 142G 6%". On this VM
the same measure reads **48G used / 33%**, not 6%. The bulk is
`~/workspace/scratch` alone: **42G, 417,762 files**. 102G free means still
no emergency, but the 6% figure does not describe this filesystem and must
not be quoted for it again. Trend to 75% cannot be computed from one
same-measure point; re-measure df on this VM at each storage pass.

## Candidate list

Proposed Drive destination for every archive slot below: folder
"Hadosh Studio - Muse" (`1Rmmhmf52K8arPaOz8aRWDGxQknj_nOzZ`), proposed
subfolder `archive/2026-12-14-storage/`. Drive id slot = `TBD-on-upload`
for every row: no upload was made by this job, so no Drive id exists yet;
the slot is filled with the real id + size + md5 at upload time, before
any local delete is even proposed.

| # | Candidate path | Size (measured) | Landed+reviewed evidence | Proposed Drive destination / id slot | Verdict |
|---|---|---|---|---|---|
| A1 | `~/workspace/scratch/*-root` (91 dirs) | 22G | Per-row staging root copies. Sampled rows: 7174/7176/7178/7180 status done; 3595/3589 status done. Not verified row-by-row for all 91. | Hadosh Studio - Muse / archive/2026-12-14-storage/A1-scratch-root.tar — id TBD-on-upload | **NO-DELETE** until list approved AND a per-row check shows that row status done + effective yes; then archive-then-delete eligible |
| A2 | `~/workspace/scratch/*-pristine` incl. `*-root-pristine` (57+29 dirs) | 19G (16G of it `*-root-pristine`) | Pristine base copies for stage_writer hash checks (spool≠base). Same sampled rows as A1. A pristine copy is only dead once its row landed + reviewed. | …/A2-scratch-pristine.tar — id TBD-on-upload | **NO-DELETE** until list approved + per-row done/effective-yes check; then archive-then-delete eligible |
| A3 | `~/workspace/scratch/*-review`, `*-out`, `*-scripts`, `*-rev-scripts` (16+27+71+18 dirs) | 1.7G + 113M + 79M + 324K | Review evidence. Sampled: 3248 (LAYER-B062-2) status done, effective yes; 3212 (LAYER-B056-2) status done, effective yes. Rest unverified. | …/A3-scratch-review-evidence.tar — id TBD-on-upload | **NO-DELETE** until list approved + per-row done/effective-yes check; review evidence for unreviewed rows stays |
| A4 | `~/workspace/agents/` (4,320 dirs, 4,944 files; 1,718 dirs >1 day old, 215 >2 days) | 224M | Runtime-owned agent dirs, not lane evidence we produced; landed+reviewed does not apply and we cannot verify which dirs the runtime still needs. | none proposed | **NO-DELETE** — not ours to delete; runtime owns retention |
| A5 | `~/workspace/your_files/voice/*.mp3` old voice notes (1,615 files total; 264 dated 2026-12-09…11; 56 files >3 days old = 51M) | 1.2G total | User-facing voice notes already delivered to Hadi; no landed/reviewed gate applies, but they are Hadi's record. | …/A5-voice-pre-20261212.tar — id TBD-on-upload | **NO-DELETE** until list approved; only pre-2026-12-12 notes are archive candidates, recent notes stay |
| A6 | `~/workspace/goals/` | 3.4G, 50,633 files | Active goal workspace incl. hidden_files bookkeeping. | none | **NO-DELETE** — active |
| A7 | `~/workspace/tools/` (incl. Blender), `~/workspace/models/` | 4.1G + 464M | Installed tooling/models in current use. | none | **NO-DELETE** — active |
| A8 | `~/workspace/visual_grounding/`, `~/workspace/space-inspections/` | 85M + 78M | Recent inspection evidence, not checked landed+reviewed. | …/A8-inspections.tar — id TBD-on-upload | **NO-DELETE** until list approved + evidence check |
| A9 | `~/workspace/section-zero/` | not measured (du timed out at 50 s; tree is large) | The film system itself: plans, assets, evidence. | none | **NO-DELETE** — active, never an archive candidate |

## What approval would unlock (not done here)

1. Per-row script over A1–A3: keep only dirs whose row front matter is
   status done + effective yes; list the rest as retained with cause.
2. Tar each approved group, upload to the Drive slot above, record
   Drive id + size + md5 in this file, verify md5 after upload.
3. Only then propose local deletion, as a separate row.

Expected reclaim if A1+A2 fully clear the per-row check: up to ~41G of
the 48G used. That is an upper bound, not a promise: unverified rows
stay.

## Checks

- Deletions by this job: 0.
- Uploads by this job: 0 (Drive ids are slots, not ids).
- df re-measured twice (02:26, 02:29 EST), same result: 150G/48G/102G/33%.
consumer-check: grep -c 'NO-DELETE' context/reports/STORAGE-ARCHIVE-LIST.md && grep -c 'TBD-on-upload' context/reports/STORAGE-ARCHIVE-LIST.md && df -h ~ | tail -1
10 / 7 / /dev/mapper/rv 150G 48G 102G 33% /home/hatch
