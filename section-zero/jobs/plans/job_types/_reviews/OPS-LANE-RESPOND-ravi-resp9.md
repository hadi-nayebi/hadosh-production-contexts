# OPS-LANE-RESPOND owner resp9 — Ravi (manifesto1600 worker E, answering noema r9 / n-2223)
type: OPS-LANE-RESPOND v12
Claim: OPS-LANE-RESPOND.fix.v11.lock taken over from ravi/tldr-1528 (expired,
35 min old; fresh local type still v11). All three problems major, fixed in
v12 + checker halves; nothing parked. No commit/push from this worker — main
seals (claim lock + files named in the worker report).
r9-1: major L3xI4=12 why: the skill path is the main D30 capture route
(L×I≥9 craft lessons), and it was the one landed shape still self-reported —
any older floor:/decision: line anywhere in the skill file sealed a lesson
that was never appended, so the next worker injected with that skill never
gains it and repeat detection greps a file without the line; a lane writing
the floor line in different words than its lesson line also passed, so this
fires on honest drift, not only gaming. Reproduced pre-fix: synthetic resp,
skill file with only `- floor: an unrelated older floor line`, lesson text
absent, lesson_exit_check exit 0. Fixed: step 5 now prescribes the append
shape `- floor: <lesson text verbatim> | L×I=<n> | run_evidence: <instance>`
(or decision:), and lesson_exit_check requires one tag line carrying the
lesson text verbatim + its score, same binding as _later (r8-3). No landed
skill lesson exists in any resp yet (grep hq/lane_tldr: 0), so tightening
breaks no honest pair. Planted: lesson absent with older floor line exit 1;
tag line with text but wrong score exit 1; lesson_exit_check selftest 23/23.
r9-2: major L3xI5=15 why: a done JOBID bound only to existence in the ledger
seals an action never done — the silent-undone failure the pair exists to
prevent — and the satisfiable-without-doing ids are the ones nearest to hand
(the TLDR's own id, an old landed job copied from a previous resp), so an
honest copy error and a lazy cite both pass. Fixed: resp_bind_check --landed
now parses ledger entries and binds the cited JOBID's own entry (job_id
field, never a substring anywhere) to the action: it qualifies only as the
resp's own commit (files include this resp file) or as a commit from this
TLDR on (ledger timestamp ≥ TLDR stem, 2-min grace) whose files are not just
the TLDR + its session log (the worker commit predates every response
action) and which touches at least one path the TLDR action names. Step 4
and the done-check state the binding. Planted: a1 done TLDR-0900 (unrelated
old job, ledger entry files the 0900 TLDR only) exit 1; a1 done citing the
TLDR-commit entry exit 1; contemporaneous OTHER-1504 touching no named path
exit 1; honest resp-commit cite passes landed; resp_bind_check selftest
13/13. Residual, stated in the type: a contemporaneous unrelated commit
touching a path the action names can still satisfy the check — the sprint
reads the entry's files/what on its re-check.
r9-3: major L3xI4=12 why: team/HQ binding by substring reuse lets last run's
communication, with the opposite decision, seal this run's accept — the lead
reading HQ/team sees rerun while the resp says accept (or the reverse), and
the stem-in-body shape is exactly what an honest post about the previous
wake looks like, so reuse needs no intent. Fixed: team_post must carry
front-matter `re:` exactly the TLDR stem and its body's first decision word
must be the resp's decision (step 6 body shape now `<lane> <HHMM>
<decision> …`); hq_pointer must be bound to this run — structured
tldr/decision/resp fields all matching stem/decision/resp path, or a body
naming the exact resp path whose first decision word is the resp's, lane/from
matching when present. Planted: old team post (re: 20261216-0900, stem in
body, decision rerun) exit 1; HQ rerun message naming the exact resp path
against an accept resp exit 1. Honest compatibility checked on the live
tree: Execute 1558 pair (blocked, body-shape HQ, re:-exact team post) still
passes resp_bind_check + lesson_exit_check exit 0.
v12 rendered through _writer/write_types.py (spec
specs_ravi_ops-lane-respond_manifesto1600_v12.json): estimate unchanged 10,
bucket 10, kill 20; decision vocabulary and accept⇔flow none unchanged;
pre-v12 pairs scored by their version shape (step 2). Checker halves:
core/jobs/lesson_exit_check.py, core/jobs/resp_bind_check.py.
Residuals for r10: voice_note existence shape-only (unchanged); r9-2
contemporaneous-path residual above; batch_gate/lane_pair mirrors still
accept v10 bare done forms (parked _later L2×I3=6, unchanged); mirrors do not
yet enforce the v12 team/HQ/skill binding at landing — the deliverable check
and sprint --landed re-check do.
