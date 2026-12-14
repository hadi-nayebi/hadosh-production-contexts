# ESC-CONTROL-ADOPT-1620 (row 55103) — Teamwork audit129, 2026-12-14 16:52 EST

Adopted Noema n-1576 v27/v29 prototypes, not re-invented:
- `plans/context/jobcommit.py` `control_seal_errors()` (exit 32): any `seal:` line on a ctx row in the commit set validates via `plans/context/control/seal_validate.py`; a commit message carrying `Job-Type:`/`Seal-*` trailers validates via `commit_schema_validate.py` + `job_schemas.json` (staged set passed). No seal/trailers = grandfathered; present-but-non-conforming refuses (prepared != delivered). Existing invalid seals found: rows 50574/53929/54776 `flip_commit=pending-postgrep` now refuse on re-commit.
- `lane_filter_inject.py` adopted via jobcommit `--test` (dials feed lane consumers, not the commit door).
- `plans/context/lane_queue.py` `phantom_refs()`: claimable() excludes rows whose explicit dependency (depends_on/waiting_for row:<n>, ctx/<n>.md, reviews_row, verifies) names a row/id with no file. Live impact measured before wiring: 0 phantom among claimable in every lane (context0 learning0 reviews0 noema72 teamwork2 dispatcher32 main11).

consumer: plans/context/jobcommit.py --test + plans/context/lane_queue.py teamwork/--stats (the paths lanes actually run)
consumer-check: python3 plans/context/jobcommit.py --test exit 0 — CONTROL-GATE planted PASS (bad seal flip_commit=pending-postgrep refused, good seal passes, hygiene claiming film-delta refused, conforming hygiene passes, no-seal grandfathered); CONTROL selftest seal_validate.py 0 (12/12), lane_filter_inject.py 0 (4/4), commit_schema_validate.py 0 (15/15); jobcommit --test PASS.
consumer-check: `python3 plans/context/lane_queue.py --test` PHANTOM-ROW PASS ['REAL-DEP-1'] (planted PHANTOM-DEP-1 depends_on row:999991 held, REAL-DEP-1 row:14 claimable); overall TEST FAIL is pre-existing PDF-PRIORITY/APPLY-PRIORITY (M-02 15:58, gate row 55444), not this change.
consumer-check: `python3 plans/context/lane_queue.py teamwork` after claim: 1 claimable (55190), 55103 claimed by teamwork; `--stats` teamwork pending1 claimable1 claimed1.

Check: jobcommit rejects planted non-conforming seal/commit and accepts conforming (above); phantom planted missing-row held (above). Hypothesis until zero-recurrence window (v24): seal refusals counted at next audits.
