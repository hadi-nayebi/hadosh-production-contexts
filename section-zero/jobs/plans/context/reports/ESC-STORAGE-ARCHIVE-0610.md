# ESC-STORAGE-ARCHIVE-0610 report (row 44971, worker 2026-12-14 07:04 EST)

STATS: manifest-first 1133 files / 1308182635 bytes; tar 1308989440 bytes sha256 43457984cdc1911ae3e40e97f0005b8a5c8cd28a12afd8def40b40667101c822; Drive parts 4/4 uploaded+size/md5-verified; df used 48504942592 (06:34 EST) -> 47289204736 (07:04 EST), freed 1215737856 bytes.

CLAIMS:
- Manifest written before any move/delete: hidden_files/storage/MANIFEST-44971.tsv (src path, bytes, mtime, batch rel per file). Batch = hidden_files/layered/verify (untouched since 2026-12-12) + hidden_files/voice mp3s >48h + your_files/voice delivered mp3s >48h, origin subdirs preserved.
- archive_dir.py EXIT:0 to Drive polish-scratch 1ZP95RLfY7M9GbEcRiESelWjEV4JbkeUB, part ids 1qecqSQ899pCtcRW6yEH334serPTp2Rl8 1NtpFO9aphEWQbQv0J6dlah40RNaB34o0 1b9Oi0wupMJorkhUCIurl-Pr2fpeSYntu 1WNyBQjK5BBTgbPbgdl6Q8TH9YdkmHS1d; MANIFEST.csv row deleted_local=yes; stub archive-batch-44971.ARCHIVED.txt; log archive_batch44971_run0634.log; PENDING.md clear.
- consumer-check: grep archive-batch-44971 hidden_files/storage/MANIFEST.csv -> row present deleted_local=yes with 4 drive ids; df -B1 used 47289204736 vs before 48504942592 (>=1G freed; job's own verified deleted mass 1308182635 bytes, concurrent writes noted in row).
- Deadline 06:40 EST missed on upload time (~7 min/part + load-dip wait); no verification step dropped.
