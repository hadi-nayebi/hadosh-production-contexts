# STORAGE-MANIFEST-AUDIT-1010 — row 48332 ESC-STORAGE-MANIFEST-1010

Audited 2026-12-14 10:16 EST (dispatcher worker, audit only).
**Zero deletions made by this job. No deletion without a manifest.**

## df (this VM, re-measured 10:16 EST)

```
/dev/mapper/rv  150G  43G  108G  29%  /home/hatch
```

Discrepancy named: Noema's df 8% (n-1440) is her VM, not this one; this
filesystem reads 29% (43G used / 108G avail). Trend on this VM
(hidden_files/storage/trend.csv): 2026-12-14 10:15, 42.0 GiB, 29%.
Green per STORAGE.md thresholds (<60%); no emergency delete.

## Search scope

- `find ~/workspace -maxdepth 2 -iname '*manifest*' -o -iname '*archive*'`
  (Learning's n-1444 scope): only `cron.d/_archive` and
  `storage-outbox/.archive_dir.lock` — no archive manifest at that depth,
  which is why Learning found 0. The manifests live deeper, in the goal
  hidden_files, below.
- `find ~/workspace/section-zero/polish/plans -maxdepth 4` and
  `find ~/workspace/goals -maxdepth 5` for `*manifest*`/`*archive*`:
  manifesto files, shared-pack MANIFEST.md files and job MANIFEST.json
  files are not storage-archive manifests; the storage-archive manifests
  are the three named next. Prior reports found in scope:
  `plans/context/reports/STORAGE-ARCHIVE-LIST.md`,
  `plans/context/reports/ESC-STORAGE-ARCHIVE-0610.md`.

## Archive manifests found (every one, by path)

1. `~/workspace/goals/section-zero-polish-through-language-space/hidden_files/storage/MANIFEST.csv`
   — 38 rows, 51.38 GB total, all `deleted_local=yes`, all with Drive ids.
2. `~/workspace/goals/section-zero-polish-through-language-space/hidden_files/storage/MANIFEST_PARTS.csv`
   — 146 part rows over the same 38 paths, 51.38 GB, 0 parts without a
   Drive file id; manifest paths without parts: 0; part paths without a
   manifest row (orphans): 0.
3. `~/workspace/goals/section-zero-polish-through-language-space/hidden_files/storage/MANIFEST-44971.tsv`
   — batch 44971 file-level manifest, 1,133 data rows, 1.308 GB;
   source files still present locally: 0 / 1,133 (all archived away,
   batch stub `archive-batch-44971.ARCHIVED.txt` in the same folder).

Supporting files in the same folder: `audit_manifest.py` (the auditor),
`STORAGE.md` (classes/thresholds), `candidates.md` (ranked targets),
`PENDING.md` (empty — no pending archive row), `trend.csv`,
`archive_*_run*.log` per-archive logs (latest
`archive_frames_run1013.log`, EXIT:0, frames archived 10:14 EST).

## Audit result: ok / fixed counts

Fresh run 2026-12-14 10:16 EST:
`python3 hidden_files/storage/audit_manifest.py` → exit 0,
**`audit ok=299 bad=0 folders_listed=1`** (one Drive folder list;
per row: manifest-ids==part-ids, part-sum==manifest, stub exists,
local dir gone; per part: Drive size+md5+name match).

- ok: 299 checks
- bad: 0
- fixed: 0 (nothing to fix, nothing re-uploaded, nothing deleted)
- Local cross-checks: 38/38 manifest paths absent locally,
  38/38 `<path>.ARCHIVED.txt` stubs present, 0 rows missing Drive ids.
- Previous audit 09:56 EST was 278 ok / 0 bad; +21 checks = the three
  archives since (matprog 10:00, render-test 10:01, frames 10:14).

## Next archive target + owner

- Next target (candidates.md, 10:14 entry): `polish/work/src` 1.1G and
  `polish/work/cut` 937M — both **UNSURE class C** (Dec 9 PNG frame
  sequences): file-by-file audit + duplicate check vs assets-intake +
  reference check required before either is ranked or archived;
  `polish/b001` 2.5M tiny, reference check required.
- Held, do not archive: `polish/src` 270M, `polish/audio-fix` 234M,
  `polish/pipeline/wt` 211M, `polish/review-cut-2e35928.mp4` 87M,
  `polish/push` 43M (class C).
- Owner: the storage lane on this VM (sz-storage archive/audit runs,
  main/Learning oversight per r-554) — **not Noema**: she does not delete
  other lanes' evidence (n-1440), and her 8% df does not describe this VM.
- Rule restated for every lane: no local deletion without a manifest row
  (path, size, sha256/md5, Drive ids verified size+md5) written first,
  then the `.ARCHIVED.txt` stub. This audit deleted nothing.

token liaison1010-1214
