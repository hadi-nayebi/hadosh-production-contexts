# BEAT-ID-RENAME — APPLY row 10204, 2026-12-13 02:57-03:24 EST
Prior enqueue 1797147307653-BEAT-ID-RENAME verified LANDED, not re-enqueued: stage ledger plans/jobs/ledger/stage-20261213-023750.json, muse/sz-next commit b9aef9a0e78b5fce1d14e16247243eff86eb0b44, 23 files (9 fragments + 13 alt + root section-zero-b001-035.final.json); stage queue empty, spool cleaned.
Verify (this run): quoted old letter ids >=B075 in the 23 files 78 pristine -> 0 renamed, 78 quoted point ids; reverting point ids + alt keys + 4 structured refs in the renamed copy reproduces pristine byte-for-byte in all 23 files (ids only; fragment file names kept). Identity render x2, one beat per touched fragment, all 9 pairs pixel-identical (max changed% 0.0, maxdiff 0, md5 a==b): B075.1 B079.1 B082.2 B086.1 B086.3 B092.1 B094.2 B094.7 B097.1 (work/10204/ident/*.mp4). Validator after: 9 errors/37 warnings, all pre-existing B051/B056 contiguity + alt fork/rejoin, none in renamed beats.
STATS new_items=91 sourced_items=91 events_added=0 gaps_closed=0 gaps_opened=0 duplicates=0 playbook_defects=0 json_writes=23 plan_ready=no
CLAIMS:
1. Rename landed on staging, 23 files, commit b9aef9a — src: plans/jobs/ledger/stage-20261213-023750.json
2. 0 quoted old letter ids >=B075 remain, 78 point ids — src: grep count pristine vs renamed copies, work/10204/pristine vs work/10204/root (this run)
3. Change is ids-only, byte-exact revert — src: revert-and-compare script output, all 23 files True (this run)
4. Identity x2 pixel-identical on 9 beats, one per touched fragment — src: work/10204/ident/*.mp4 md5 pairs + cmp.py max changed% 0.0 (this run)
