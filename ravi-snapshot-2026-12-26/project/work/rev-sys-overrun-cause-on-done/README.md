# REV-SYS-OVERRUN-CAUSE-ON-DONE verdict: right way

No must-fix. Critical list covered:
- Probe re-run diff-empty (probe.log): overrun entering done from every
  prior status refuses naming job/excess, absent/short/non-string cause
  refuses, in-estimate and overrun-with-cause pass, boundary exact-est
  pass / 1s over refuse, unmeasurable est/start/finish refuses by name,
  legacy/epoch spellings judged, auto-stamped finish judged, est raised
  in done edit bound to previous est, legacy unrelated edit passes,
  cause removal and finish-into-overrun refuse, non-done stays open.
- Census re-run (census.log): task window reproduced exactly
  window_overrun 16, excess 89.8, with_cause 0; live legacy
  done_overrun_without_cause 135. Only live-register counts moved
  (source 1474->1479) from sibling jobs.
- Diff vs pre/jobsdb.py confined to overrun_cause_problems/issues,
  update() wiring after finished-at gate, check count print; register
  write edge only, nothing in front of Blender/delivery.
- Permanent test re-run under cpulock (test.log): FAILURES 0, live
  states in_estimate 675 / overrun_no_cause 135 / with_cause 22 /
  unmeasurable 325. Consumers log rc=0 x6, overrun_gate_fails=0.
  jobsdb check prints legacy 135 counted not rewritten.
- Unseen census/plants (plants.py/log): live statuses all in claimed
  7, count_outside 0; est types int/None, open est unreadable 0;
  cause keys overrun_cause 44 all str. Plants builder did not contain:
  overrun-cause spelling REFUSE, est string REFUSE, garbage-first
  start/finish REFUSE (started/finished-at gates), est lowered in
  done edit REFUSE, duplicate done REFUSE, status Done REFUSE;
  two-step est->unreadable on running/code-done REFUSE (long-job gate).

Archive: 3 rows dropped with live-census reasons, archive_report
--check rc 0: zero-width cause padding (free-form floor, named limit);
prev est unreadable close (two-step refused, live open 0); done legacy
est-raise/start-move correction path (history rule + gate message).
Named limits accepted on builder evidence (cause free-form, stamps
trusted, finish==start zero, overrun_fix not required).
