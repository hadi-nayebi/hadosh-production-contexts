# REV-SYS-FINISHED-AT-ON-DONE — verdict: right way

No must-fix. Critical list covered (register/check job type):

- Derived re-runs under cpulock identical to builder: from OPS
  `python3 test_finished_at_on_done.py` ALL PASS, diff vs builder
  probe.log only the live count (253 legacy of 946 -> 948 done; the
  two new dones are stamped, legacy count unchanged — the aim working
  live). Census re-run: done 948, without valid finished_at 253;
  window 03:39-05:39 recount 53 started in-window, 23 no field
  (grew since builder census as more closes landed). From OPS
  `python3 jobsdb.py check` rc 0, names exactly the 253 legacy rows.
  From PROJ `python3 kit/test_ci_tiers.py` ALL PASS; new test
  classified report-tier in kit/ci.py CHECKS+TIERS+CI-TIERS.md.
- Fail closed by name: builder enumeration prev-status x
  {present,missing,garbage,future} + 25 value shapes + catalogue
  assert_all_fail re-run green; my plants (plants.py/plants.log,
  scratch registers via jobsdb.update path=): legacy done adding
  garbage refused by name (future-timestamp gate), future boundary
  +300s passes / +301s refuses by name, batch write with one garbage
  new done refuses atomically (nothing persisted, no partial stamp).
- Auto-stamp provenance: absent on transition stamps write instant
  America/New_York ISO + finished_at_source marker; closed_at-only
  (incl. new done) stamps at the closed_at instant with its marker;
  legacy `finished`-only entering done ends with finished_at set to
  that instant. Live: 3 finished_at_source rows already
  (U3-CARD-CLEARANCE-C6, U4-RETIME-FRAME-MAP, REV-U4-RETIME-FRAME-MAP).
- New-done refusal: registering straight into done with no finish
  refuses by name (builder enumeration + narrowing evidence:
  verdict-per-job back to 2 pre-existing failures).
- Weakening monotonic: done may not lose valid finished_at;
  auto-stamp may not hand-move under its marker; hand-stamp move
  (correction) and marker-update move accepted by design.
- Legacy named not rewritten: unrelated edit on legacy done passes;
  check names 253, rc 0; scheduled/code-done registration open.
- Consumer precedence finished_at|finished|closed_at first-truthy
  matches throughput.t_finish reading in _finish_state; garbage in
  either finished spelling / disagreeing spellings refuse entering
  done; huge-int _finish_time returns None, no crash.
- Boundary/freeze: jobsdb.py gate + new test + CI classification
  only; report-tier, nothing in front of Blender/draft/delivery;
  pins/manifests/delivery untouched; heavy steps under cpulock.

Archive (2 rows appended, archive_report.py --check rc 0, both
dropped with reasons): reopen-reclose keeps first finish instant;
done->superseded shed then re-close auto-stamps now. Neither is a
sanctioned transition (redo = new job; superseded is terminal), the
stamp is named in finished_at_source, and hand correction stays
open. Live census: 1 done job with finish >60s before started_at
(REV-U3-CHUNK-STILLS-2, pre-existing).

Named limits stand (builder's): hand-written source marker is
provenance naming not proof; 5-min future skew passes; valid
finished_at beside garbage closed_at passes; deleting a done job
outright not judged here; 253 legacy rows stay unstamped, named by
check, historical windows still miss them.
