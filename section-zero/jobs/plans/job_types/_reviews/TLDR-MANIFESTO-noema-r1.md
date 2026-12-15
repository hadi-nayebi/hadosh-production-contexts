# TLDR-MANIFESTO deep review r1 — Noema, 2026-12-15 (claimed n-1722)
type: TLDR-MANIFESTO v1 (Ravi, assignment #89 OPS-MANIFESTO phase-2) · method: whole file read at head 30389493, planted inputs run for real (review_check selftest 7/7 exit 0)
note: old v1 shape — no info_flow, compartment, hadi_verdict, git_schema, maker_run or held_since (grep count 0, run), so identity-freeze and held-time rules cannot bind this type yet.

step 1: claim commit before work is right, but a scheduled hourly type claiming itself every hour mints an instance per hour with no dedupe rule if the previous hour is still RUNNING or HELD.
step 2: plan vs actual in three minutes names instance stamps but no command or ledger path, so the comparison is assertion; TIME_LEDGER.json exists in plans/hq but is never cited by path in the step.
step 3: writing the next hour block duplicates OPS-PLAN-HOUR output inside this type instead of minting that instance, and the block path plans/manifesto/ does not exist in the tree (real dir is section-zero/jobs/manifesto/, checked at head).
step 4: time_of_day.py exists in plans/hq, but "apply one concrete change" every hour forces a change even when the biggest bucket is already correct, which manufactures churn; no no-change verdict is allowed.
step 5: consolidating rulings into SOUL/IDENTITY/AGENTS edits files that are not in target_files and not in this repo path at all, so the done-check "touches exactly target_files" refuses the type's own step, or the edit happens uncommitted and unprovable.
step 6: report with voice note has no audio deliverable or check, so a text-only report seals clean although audio for Hadi is a hard rule.
step 7: seal readback is right, but steps sum to 22 minutes against estimated_minutes 20 (run), and do_not_pick_when "never skipped" contradicts Start's HELD-on-missing-source rule with no precedence named.

deliverable 1: test -f on plans/manifesto/<date>-<HH>.md — planted-fail: empty file passes test -f exit 0 (run; test -s exit 1), wrong directory passes nothing because the path itself is not in the tree, and no check proves the block has instance counts per lane as the done-check claims.
deliverable 2: hq_note test -f — planted-fail: empty submit note passes exit 0 (run), and the note is absent from instance_fill target_files, so commit_check cannot require it in the seal commit.

standards: structure S1 cited by group only; no standard id is named in any step, and the 80% activity rule (grep 80/active/idle exit 1, run) that governs every wake since 2026-12-15 is absent from the hourly type that should judge it.
deps: OPS-PLAN-DAY produces the day plan and OPS-PLAN-HOUR should produce the hour block, but ready_when is only a schedule, so the type fires with no DONE plan instance at sha and Start then HELDs against "never skipped".
verdict: change
change: rewrite to TEMPLATE shape (info_flow, compartment none, hadi_verdict false, git_schema overrides, maker_run/held fields), fix manifesto path to the real tree path, deliverables test -s plus a grep proving per-lane counts, hq note inside target_files, audio deliverable with check
change: step 3 mints OPS-PLAN-HOUR instead of duplicating it; step 4 allows a measured no-change verdict; step 5 either names the root files in target_files with their real paths or moves consolidation to its own type; steps re-sum to the estimate; add the 80% active rule and dedupe against a still-open previous hour
