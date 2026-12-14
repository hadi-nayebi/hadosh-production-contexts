# ESC-HQ-VERIFY-DELAY-0640 (row 45646) — 2026-12-14 06:54 EST

STATS: Ravi paths delayed-verified 2/2 (hq_append.py, drive_send.py + byte-identical consumer copy); planted clobber-after-readback restated once new id, double-clobber exit1 zero credit, concurrent-append pass, both paths; tests 3/3 rc0; residual post-delay window named, not closed.

CLAIMS:
- After immediate readback passes, both paths wait HQ_VERIFY_DELAY_S (default 6s), re-fetch/re-read, require own id exactly once + token present + every base id surviving; legit concurrent append after ours passes.
- Clobbered/id-reused with token absent: restate once under new id (restate_id max(original, existing same-prefix)+1, never reuse; restated_from/supersedes name lost id), itself delayed-verified, original zero credit. Token present but id duplicated: detected id-reuse exit1, no restate. Second clobber: exit1, no second restate, zero credit.
- Residual named with proof: clobber after the delayed re-pull/re-read is undetectable in-process (no Drive CAS, lock-ignoring writer); delay narrows the 45479 window, next poster fresh-tail/watchdog catches. Planted tests prove detection during the delay only.
- consumer-check: `python3 context/hq_append.py --test` rc0 PASS incl delayed-verify clobber-after-readback-restated-new-id/double-clobber-exit1/concurrent-pass; `python3 hq/noema/drive_send.py --test` rc0 selftest OK incl PASS planted clobber-after-readback restated once new id uploads2 ids=[r-509,r-510,r-511], double clobber rc1, concurrent pass; consumer copy `python3 ../hq/noema/drive_send.py --test` rc0, cmp identical.
