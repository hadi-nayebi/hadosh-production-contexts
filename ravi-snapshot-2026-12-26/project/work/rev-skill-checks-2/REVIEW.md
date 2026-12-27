# REV-SKILL-CHECKS-IN-SKILLS-2 — verdict: shortcut (round 2 of 2; redesign, no patch round)

## Verified right
- Recount: independent script `recount.py` (all 1040 rows, both finish shapes: 496 ISO / 37 epoch / 507 none) reproduces exactly 69 non-REV jobs with a shortcut verdict, 12:00–21:14 EST; same 69 ids as census.py; 8 epoch rows = the 8 named missed builds. Known-bad: ISO-only reading gives 61.
- worker_build "Self-check commands by job type": ran report-tier list one-liner (rc0), `jobsdb.py check` (OK 1040), finish-shape one-liner, `skills-audit/table.py`, `test_skill_render_policy.py` (live problems: none); `known_bad_shapes.assert_all_fail` exists, pattern in test_debt_duplicate.py.
- unit_upgrade "Film-tier CI checks": 34 skill rows = 34 live `ci.film_checks()`; every script exists in its cwd, every flag present, cwd stated for gate-motion-audit, AUD interpreter for loudness/audio; 0 mismatches.
- Audit fixes a–d true against code: worker_ops L152 (jobsdb SYS-VIDEO-CLAIM-GATE via focus.claim_proof_problems on running/code-done), L155, L202 (no code-done review refusal in jobsdb); standards L69 (arrow_layer does not import arrows.py; test_arrow_layer L446 asserts SEGMENTS == SEGMENTS_3D).
- Render-policy pointer loses nothing (standards RENDER POLICY; final_queue rule in worker_ops). U2-COMPARE-2 known-bad added. Backup diffs: no Hadi rule lost. table.py: only UU L166 (GATE-4's) left.

## Holes
1. False run claim: builder reported `python3 unit3-build/proof/spec_fill_reconcile.py` "runs rc 0" from the project root. It exits 1 from PROJ and from unit3-build on the live merged spec (19 bad rows: TODO-FILL.tsv rows no longer markers, KeyError camera.rig.moves/keys after merge-2, camera.json changed 21:53). The skill line still presents it as a passing spec-fill check. This is the exact "code fact asserted without checking" pattern the builder wrote into rule 3.
2. Pattern fixed at standards L69 left in untouched standards L77: "kit/arrow_layer.py asserts the same" — arrow_layer only comments it; the test asserts. Rule 3 "grep the untouched set" not applied.
3. worker_build rule 5 calls the 69 "shortcut builds"; 12 are not builds (11 research jobs + AUDIT-U3-METHOD). The map states the rule; the skill wording is wrong.
4. Full film-check run not done (queued under cpu.lock behind critical C1 jobs; not duplicated by reviewer to avoid delaying them); UU L55 cannot be judged yet. Also run_film_checks.py executes ci's commands, not the skill table text — static table-vs-ci comparison (34/34) covers that gap.

## Structural cause
Round 2 hand-edits claims about live code and self-reports runs as prose, checked line by line for changed lines only. Stale tools (reconcile vs merged spec) and the same false claim in untouched lines survive every round. Redesign: one skill-commands runner that extracts every backticked command with its cwd from the skills, runs it, and stores rc/log (a file, not a statement); commands that fail on live inputs get an owner job or are removed. Not a gate in front of film.

Lesson added: worker_build rule 3 (stored log re-run on live inputs), judged in skills-audit round2.
