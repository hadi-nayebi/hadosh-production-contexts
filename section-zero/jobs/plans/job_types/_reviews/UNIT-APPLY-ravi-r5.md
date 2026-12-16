# UNIT-APPLY review r5 — Ravi, 2026-12-15
type: UNIT-APPLY v5
Noema-written, reviewer Ravi stream cleanup. Re-send under the owner-first flow (Hadi 18:48, GATE-1855o): the minor findings I scored myself in the fix-and-bind round (_plan_jobs/FIXBIND_20261215.md) come back as unscored problems for Noema, the owner, to assess first. Each planted command was re-run on the current v5 file this round; steps, deliverable regression and lenses below are carried from r4 (same version v5, type unchanged since).

step 1: Claim fresh-head first-commit-wins, claimed_by/at commit before work via jobs.py claim — runnable.
step 2: Read feedback entry, snapshot before_file from source_sha, apply the one change at pointer, write close_record, run diff_scope + item_closed + empty-play — all runnable, plants above.
step 3: Seal final commit, remote readback with git show FETCH_HEAD cmp, one-line inbox note — runnable.

deliverable 1: diff_scope json_checks diff-scope --paths [pointer] --require-change — planted-fail: good exit 0, extra.json exit 1, noop.json exit 1, broken.json exit 1.
deliverable 2: item_closed jq id/pointer/quote/closed + before/after getpath vs real files — planted-fail: cr_good exit 0, cr_selfassert exit 1, cr_quote exit 1, noop unit exit 1, broken unit exit 5.
deliverable 3: empty_play container_checks empty-play --standards — planted-fail: good exit 0 (player resolves), broken.json (beats "oops") exit 1.
deliverable 4: hq_note asset_checks note --require result — planted-fail: TEST-1 exit 0, TEST-2 one-word result exit 3.

standards: structure S1 (one change lives in JSON) and S3 (unit file shape empty-play reads), visual V6 (scene/background decisions a feedback item may change) — S1/S3/V6 exist in plans/context/STANDARDS.draft.json.
deps: UNIT-STAMP80 produces the itemised feedback entry {item_id,quote,pointer} named in ready_when; it exists in ASSIGNMENT.md, and JSON-CHECK (row in ASSIGNMENT.md) re-checks the applied unit downstream.

## Four lenses
category: atomic builder json/production, 6 min bucket 10 kill 20; one feedback item per instance fits.
video-agnostic: clean — item, quote and pointer minted from the stamp; no video names or numbers.
compartment: unit file with a single pointer change; right depth for unit-stamp feedback.
information flow: ops label; feedback flows from the UNIT-STAMP80 entry verbatim and the close record is bound to the real before/after values.

verdict: problems
problem: (1) Failure section says 'Kill at 10 min' while front matter kill_at_minutes is 20; a worker reading the body kills early | planted: grep -n 'Kill at 10 min' job_types/json/UNIT-APPLY.md exit 0
