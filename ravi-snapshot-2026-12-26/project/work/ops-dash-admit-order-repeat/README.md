# OPS-DASH-ADMIT-ORDER-REPEAT

Cause, measured: `constraint_panel.diag` ordered "admit the next proven
Blender session" on idle-plus-working alone. While LOCK-U3 sat held
waiting on Hadi's watch and no proven session existed, every dashboard
re-issued the binding order and Ravi declined it each run (dashboard
orders through the morning of Dec 26, 2026; live-register probe scenario
E ordered admit on the old code, `before.log`).

Fix at source (`focus.py` + `constraint_panel.py` only; no dashboard
structure change, no cron/hook bodies): `focus.blender_admit_state(reg,
now)` is the one predicate — `waiting_hadi` only when a held job carries
a well-formed structured `waiting_on` blocker (the STALEHOLD predicate)
and no proven Blender session waits (`blender_waiting` minus
policy-held finals, the drift r_constraint population). The panel then
shows a severity-one no-action note naming the held job and since time. A
proven session beside the wait, a prose/malformed/future/ghost-delivered
blocker, no wait, or a hostile register shape keeps the severity-three DO NOW
admit order, wording unchanged. Drift r_constraint and r_admit were
already proven-gated and are untouched.

Known-bad first (`probe.py`, scenarios A–G through the real
metrics+diag consumer): before the fix, held-waiting and live-register
scenarios ordered DO NOW admit (`before.log` PROBE FAIL); after, PROBE
PASS (`probe.log`), rerun diff-empty (`rerun.log`). Permanent table in
`test_constraint.py` (27/27 ALL PASS, `test.log`, with test_focus,
test_drift 22 rules 44 cases, and test_dash_panels_agree green).

Census (`census.py`/`census.log`): every live admit-order emitter in
ops modules — source 7 judged 7 named_unjudged 12 difference 0; the
named-unjudged hits are tests and a backup panel, not live emitters.

Named limits: the note covers the dashboard constraint diagnosis only;
the wrangler slot-idle wake and render-policy final-queue order keep
their own proven/released gates (census above, a/b/c absent — neither
repeats while waiting on Hadi with nothing proven). A proven session
that is ready but outside focus units does not flip the state, matching
r_constraint's in-focus population. known_bad_shapes catalogue not
applicable: the input is the whole register dict, hostile shapes are
probed directly (probe C/G) and refuse silence by keeping the order.

Lesson appended to ops `lessons.md`. Proposed worker_ops skill wording
(not landed here, so no unjudged skill line): "An idle-constraint order
names its proven session or stays a note: held waiting-on-Hadi plus no
proven Blender session is a no-action note (focus.blender_admit_state);
a proven session, prose wait or hostile register keeps the DO NOW
order."
