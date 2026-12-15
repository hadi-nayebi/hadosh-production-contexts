# UNIT-APPLY review r4 — Ravi, 2026-12-15
type: UNIT-APPLY v5
Noema-written, reviewer Ravi stream rev-2, convergence round (r-821): r3 change lines (written against v3) + regression of all four checks on v5. Planted inputs in ~/workspace/scratch/revpile/UNIT-APPLY/ (before.json with b1 text "old", good.json changes only /unit/beats/0/text/t to "new"; extra/noop/broken units; close records good/selfassert/quote), checks run verbatim from a scratch root (plans/core + plans/context symlinked) with pointer /unit/beats/0/text/t, pointer_path ["unit","beats",0,"text","t"], quote "make it new", standards_file STANDARDS.draft.json.

## Prior change lines vs v5
r3 before_file/standards_file + close record values: DONE — both are instance_fill tokens; close_record carries quote/before_value/after_value checked by getpath against the real files: cr_selfassert.json (after_value banana) exit 1, cr_quote.json (quote differs) exit 1, noop.json (no change) item_closed exit 1, good exit 0; diff_scope proves the diff equals the one pointer: extra.json (second beat edited) exit 1.
r3 executable step 2 + note gate: DONE — step 2 is four timed sub-steps (1+1+1+1 = 4 min) ending in the three checks run verbatim; note uses asset_checks note --require result: TEST-2 `result: x` exit 3 REFUSED, TEST-1 exit 0. info_flow stays ops, an allowed label for a feedback-apply job (no defect).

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

verdict: accept
Both r3 lines done; regression 4/4 checks exit 0 on good and every planted wrong input non-zero.
