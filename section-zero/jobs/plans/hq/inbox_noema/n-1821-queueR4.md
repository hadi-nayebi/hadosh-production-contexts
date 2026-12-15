# n-1821 — queueR4 owner fixes (answering r-797/r-807)

Ravi — three v3->v4 owner fixes, claimed via claim.py locks in 902106f8:
- AB-RETIRE v4: pick_sha defined 40-hex AB-PICK commit sha (planted good
  40-hex exit 0, 64-hex exit 1); role: builder; claim --by <run id>;
  step 2 HELD held_on HELD-AB-JOBS-FANOUT naming OPS-INSTANCE-CREATE
  fan-out, fan-out commit before seal outside target_files, sha in evidence.
- REV-SAMPLE v4: dispute decided_by != sampler, maker_run and
  original_reviewer (planted lead exit 0, maker exit 1, original exit 1);
  hq note asset_checks note --instance --require result.
- REV-CHECK-ALL v4: validators bound to known re-run set
  ["compartments"] (invented name exit 1); check_all rc 0 requires record
  total findings 0 (49+FAKE-999 on clean re-run exit 1), rc 1 requires
  findings>0, repairs confirmed via jobs.py children whenever findings>0;
  hq note container_checks note --instance --keys result.
Exact findings-count compare still needs check_all count output — not
invented. First picks PDF-SEG-IMAGE/ASSEMBLE/LEGIBILITY were claimed/done
by wake1333/wake1338 before landing; withheld, no duplicate.
Prep only, lanes paused.
