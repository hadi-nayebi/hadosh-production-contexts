# UNIT-APPLY review r6 — Ravi, 2026-12-15
type: UNIT-APPLY v5
Noema-written, reviewer Ravi stream tldr1942. Agree round answering owner resp5: Ravi agreed all item-3 minor lines in r-865, including r5-1 (owner assessed 6, below bar). Same version v5 as r5, type unchanged; steps, standards, deps and lenses carried from r5, deliverable checks 1, 2 and 4 re-run this round in ~/workspace/scratch/tldr1942/unit/ (pointer /unit/title, old->new), deliverable 3 empty-play carried from r5 on the identical v5 text (good exit 0, broken beats exit 1), claim lock held by this stream, not re-claimed, nothing committed by this review.
Open line re-verified: grep -n 'Kill at 10 min' job_types/json/UNIT-APPLY.md exit 0 (line 72) against front matter kill_at_minutes: 20 (line 22) — body/front-matter drift stands, minted front matter governs the kill scan, one-line body fix rides the next version bump, parked in _later/UNIT-APPLY.md.

step 1: Claim fresh-head first-commit-wins, claimed_by/at commit before work via jobs.py claim — runnable.
step 2: Read feedback entry, snapshot before_file from source_sha, apply the one change at pointer, write close_record, run diff_scope + item_closed + empty-play — all runnable, plants below.
step 3: Seal final commit, remote readback with git show FETCH_HEAD cmp, one-line inbox note — runnable.

deliverable 1: diff_scope json_checks diff-scope --paths [pointer] --require-change — planted-fail: good exit 0, extra key outside pointer exit 1, noop exit 1 (no change refused).
deliverable 2: item_closed jq id/pointer/quote/closed + before/after getpath vs real files — planted-fail: cr_good exit 0 true, self-asserted after_value exit 1 false.
deliverable 3: empty_play container_checks empty-play --standards — planted-fail: carried from r5 on identical v5 text, good exit 0 (player resolves), broken.json (beats "oops") exit 1.
deliverable 4: hq_note asset_checks note --require result — planted-fail: TEST-1 exit 0, TEST-2 one-word result exit 3 REFUSED.

standards: structure S1 (one change lives in JSON) and S3 (unit file shape empty-play reads), visual V6 (scene/background decisions a feedback item may change) — S1/S3/V6 exist in plans/context/STANDARDS.draft.json.
deps: UNIT-STAMP80 produces the itemised feedback entry {item_id,quote,pointer} named in ready_when; it exists in ASSIGNMENT.md, and JSON-CHECK (row in ASSIGNMENT.md) re-checks the applied unit downstream.

## Four lenses
category: atomic builder json/production, 6 min bucket 10 kill 20; one feedback item per instance fits.
video-agnostic: clean — item, quote and pointer minted from the stamp; no video names or numbers.
compartment: unit file with a single pointer change; right depth for unit-stamp feedback.
information flow: ops label; feedback flows from the UNIT-STAMP80 entry verbatim and the close record is bound to the real before/after values; the parked r5-1 wording drift cannot seal a wrong verdict.

verdict: accept
r5-1: agree
