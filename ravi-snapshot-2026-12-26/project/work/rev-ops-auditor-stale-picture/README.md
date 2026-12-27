# REV-OPS-AUDITOR-STALE-PICTURE verdict: right way

No must-fix. Critical list covered:

- Real product judged: diff of drift_check.py.before vs live is exactly
  r_wip reading _live_reg plus run() report-time lane recheck
  (LANE_RULES = r_wip, r_mix, bounded 3 rechecks, unreadable live
  register named RULE-ERROR beside earlier findings, hermetic ctx
  without reg_path unchanged). No cron/hook body touched.
- Probe re-run from OPS under cpulock: PROBE PASS, diff-empty against
  builder probe.log (scenarios A-F: refill before/during run silent,
  real short lane reports WIP+MIN3+MIX, emptied during run reports,
  unreadable named, hermetic snapshot judged).
- test_drift.py re-run: 22 rules, 44 cases, ALL PASS.
- Own census (census.py/census.log): source 22 judged 2
  named_unjudged 20 difference 0 count_outside 0; lane rules are
  r_wip + r_mix, both in RULES.
- Unseen plants (mine): partial refill during run (2 video + 2 system)
  still reports MIX; live register wrong shape (JSON list) at report
  time named RULE-ERROR; register flipping on every live read
  terminates bounded (3 live reads), no hang.

Named limits accepted on builder evidence (not re-archived): non-lane
rules keep the snapshot (subjects do not move minute to minute, no live
false alarm recorded); a change after the last bounded recheck can
stale until next run.

Archive: 1 row — proposed worker_ops skill wording not landed by the
builder (avoids an unjudged skill line); dropped with reason, Ravi owns
landing it with its judgment.
