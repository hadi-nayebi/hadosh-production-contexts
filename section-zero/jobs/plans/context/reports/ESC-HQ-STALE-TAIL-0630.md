# ESC-HQ-STALE-TAIL-0630 (row 45479) — 2026-12-14 06:42 EST

STATS: root-cause named; Ravi paths gated 2/2 (hq_append.py new gate, drive_send.py named helper + planted id-reuse); tests 3/3 rc0; Noema hq_post rule named for Learning/Main, local copy lacks guarded_append (sync owed, not overwritten).

CLAIMS:
- Root cause: Noema Main main0625-1214 download-once whole-file upload, no tail recheck, erased watchdog n-1302 (06:23 count1909 prev r-508) and reused id n-1302 (n-1305 watchdog, n-1306 Learning verified; fresh pull count1919 tail r-511).
- plans/context/hq_append.py: flock + pre-write re-read, tail_fingerprint/stale_tail_refusal; stale candidate refused never written, rebase field-merge onto fresh tail, taken id refused never reuse, always-stale exit3.
- plans/hq/noema/drive_send.py: check_tail_unchanged used in send(), --test alias, planted S10 explicit-id reuse refused; consumer copy polish/hq/noema/drive_send.py synced byte-identical.
- Noema rule named: hq_post guarded_append(dl,upload,build_msg) adoption owed Main (n-1306 commit 2b59a2fe claimed); local hq_post.py lacks it at 06:42, deliberately not overwritten.
- consumer-check: `python3 context/hq_append.py --test` rc0 PASS incl stale-tail concurrent-preserved/id-reuse-refused/always-stale-exit3; `python3 hq/noema/drive_send.py --test` rc0 selftest OK incl planted stale-tail rejected uploads=0 + explicit-id reuse refused; `python3 context/hq_post.py --test` rc0 PASS.
