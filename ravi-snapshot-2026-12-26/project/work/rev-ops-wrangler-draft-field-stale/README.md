# REV-OPS-WRANGLER-DRAFT-FIELD-STALE (Dec 26, 2026)

Verdict: **right way** — no must-fix. Evidence: `census.py`/`census.log`
beside this file, builder evidence `work/ops-wrangler-draft-field-stale/`.

## Critical list covered

- Real product judged: live `draft_activity()` on the live draft tree —
  activity u3/c05 complete 172/172 (newest manifest, wake subject
  unchanged), latest u3/c06 finished 209/209. The payload now names the
  newest drafted chunk; the stale c05-only line is gone.
- Builder probe re-run diff-empty against `probe.log`; before.log is a
  real known-bad first (8 FAILs on the old code, same probe).
- Census re-derived: manifest folders u3/c01..c06, source_count 6
  judged_count 6 named_unjudged_count 0 difference 0.
- Diff read against `render_wrangler.py.before`: activity/wake logic
  untouched; `draft.latest` added by numeric story order, judged by the
  same per-chunk reader; routine line names latest first, activity
  beside it when they differ; no cron/hook body edited.
- Old c04 checks-FAIL raises no standing wake (builder probe PASS);
  wake conditions still judge the activity subject only.
- Own unseen plants (census.py, all PASS): uppercase C07 folder named
  latest (outside numbered shape, never skipped); latest drawing 1/3
  beside activity complete; latest complete with checks file missing
  named checks_failed, not finished; padded u04/c01 after u3/c06.
- `roles/test_wrangler_draft.py` re-run: FAILURES none.
- Method: SRE monitor-health — a stale alert field is a fault of the
  monitor, fixed at the selection key, not by filling the field
  (worker_ops right way; Google SRE monitoring).

## Archive

2 rows appended, `archive_report.py --check` rc 0, both dropped —
(1) latest state checks_failed conflates checks-missing with
checks-failed (fail-closed direction; live c06 checks pass; activity
subject uses the same vocabulary); (2) an unnumbered folder with a
manifest sorts after every numbered chunk and would read latest
(named, never skipped; live folders all numbered). Named limits in
the builder README accepted on its evidence, not archived again.
