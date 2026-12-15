---
type_id: JSON-REVIEW
title: "Independent review of one unit's JSON against its final PDF"
group: json
subgroup: review
version: 7
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: reviewer
side_chats: ["reviewer"]
filter_tags: ["json", "review", "unit"]
ready_when: "unit JSON changed since the last JSON-REVIEW at a new sha AND the unit final PDF exists at that sha; sha is the 40-hex commit sha pinned on the unit file in source (the commit whose tree holds the reviewed unit file, final PDF, video_config and standards_file; the verdict check byte-compares all four inputs against that sha tree via --repo <repo_root>), never the fresh head; video_config lists scope.unit pointing at exactly unit_file (same basename elsewhere refuses); chain_makers non-empty covering every registry maker type that writes the unit file (incl. UNIT-AUDIO-FEEL, UNIT-AUDIO-PASS, UNIT-FINAL100), registry front matter parsed strict-YAML (duplicate keys at any level in any spelling, .markdown instances and non-canonical maker identity in any form (padding, zero-width/format characters, homoglyphs, case variants, non-string type_id, non-mapping scope) refuses), and the claim check below exits 0 for the claiming worker"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "reviewer is in chain_makers (made any part of this unit JSON, registry-verified by json_review_check claim); sha already reviewed with no change since; video_config does not list this unit"
inputs: ["unit file @sha (UNIT-JSON and its JSON-maker children, incl. UNIT-AUDIO-FEEL/UNIT-AUDIO-PASS/UNIT-FINAL100)", "the unit final PDF @sha (PDF-FINAL100)", "video + unit standards{} in standards_file @sha", "video_config for check_all @sha, listing unit_id at exactly unit_file", "chain_makers (maker_run of every JSON-maker instance for scope.unit, registry-verified; duplicate registry front-matter keys or an anonymous maker refuse)"]
output: "one verdict file bound to sha with full scene/beat coverage: pass with zero defects, or change/reject with each defect as scene/beat + JSON path + PDF page citation + one catalog fixing type"
estimated_minutes: 10
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "every deliverable exits 0 (json_review_check verdict/note/claim: key-lines-only files, sole sha/verdict/coverage/standards lines, standards naming an id from each injected group incl. S2, coverage recomputed from the strict-JSON unit file (non-empty: at least one scene and one beat, internal unit id equal to unit_id, string scene/beat ids unique and canonical (no padding or format characters), no ghost beat.scene_id), inputs byte-bound to the sha tree, defect scene/beat/path bound to the scene/beat it names (a path into another scene/beat, a unit-level path naming a scene/beat, a leading-zero pointer index or a duplicate defect line refuses; a unit-level defect names scene=none beat=none)/page-tree-page/fix-type validated, standards ids unique inside each group and each in exactly one injected group with S2 from structure, note keys sole, verdict exactly equal and result neither FAILED nor negated (a negation anywhere before the reviewing verb, incl. hardly/barely/did-not-happen, refuses; no-defects-found stays honest), reviewer outside registry-verified chain_makers (strict-YAML registry, non-canonical identity in any form refuses)); then a second non-maker spot-checks one cited defect or the pass against the PDF"
film_or_system: film
skills_to_load: []
standards_groups: ["transcript", "audio", "visual", "structure"]
instance_fill: ["scope.unit", "source=[<unit_file> @<sha> (UNIT-JSON), <final_pdf> @<sha> (PDF-FINAL100)]", "chain_makers=[maker_run of every non-dead JSON-maker instance for scope.unit in plans/job_instances, incl. UNIT-AUDIO-FEEL/UNIT-AUDIO-PASS/UNIT-FINAL100; omission, duplicate registry keys in any YAML spelling/level, .markdown makers, non-canonical maker identity in any form (padding, zero-width/format, homoglyph, case, non-string type_id, non-mapping scope) or an anonymous maker refuse in json_review_check claim]", "target_files=[<unit_dir>/json_review_<sha>.md, plans/hq/<lead_inbox>/<instance_id>-review.md, <instance_file>]", "resolve={unit_dir, unit_id, unit_file, final_pdf, sha = the 40-hex commit sha pinned on unit_file in source, video_config, standards_file, repo_root = the git repo root holding plans/ and the sha tree, worker, instance_file = plans/job_instances/<instance_id>.md, lead_inbox, chain_makers}"]
info_flow: "review"
compartment: unit
deliverables: [{"kind": "file", "path": "<unit_dir>/json_review_<sha>.md", "check": "python3 plans/core/jobs/json_review_check.py verdict <unit_dir>/json_review_<sha>.md --sha <sha> --unit-file <unit_file> --unit-id <unit_id> --config <video_config> --pdf <final_pdf> --standards-file <standards_file> --catalog plans/job_types --repo <repo_root>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-review.md", "check": "python3 plans/core/jobs/note_check.py plans/hq/<lead_inbox>/<instance_id>-review.md --instance <instance_id> --require sha,verdict,result --equal 'sha=<sha>' --words result:3 && python3 plans/core/jobs/json_review_check.py note plans/hq/<lead_inbox>/<instance_id>-review.md --review <unit_dir>/json_review_<sha>.md --instance <instance_id> --sha <sha>"}, {"kind": "file", "path": "<instance_file>", "check": "python3 plans/core/jobs/json_review_check.py claim <instance_file> --worker <worker> --instances-dir plans/job_instances"}]
hadi_verdict: false
git_schema: {}  # overrides only; TEMPLATE + groups/<group>.md default
written_by: Ravi
reviewed_by: ""
# ----- instance fields (empty in the type) -----
instance_id: ""
type_version: ""
lifecycle: ""
held_on: ""
objective: ""
source: []
scope: {video: "", unit: "", segment: "", scene: "", beat: ""}
target_files: []
target_paths: []
may_create_paths: []
depends_on_instances: []
parent_instance: ""
redo_of: ""
deadline: ""
claimed_by: ""
claimed_at: ""
maker_run: ""
held_since: ""
held_minutes: 0
done_at: ""
own_minutes: ""
attempts: 0
---

# JSON-REVIEW — Independent review of one unit's JSON against its final PDF

## 1. Start
Blind to previous scores and maker notes: final PDF + standards + the unit JSON at sha only; read both at sha (git show <sha>:<unit_file> and git show <sha>:<final_pdf>), never the fresh head or working tree. This review judges correctness against the PDF; UNIT-SCORE judges how good it looks. Before claiming, run python3 plans/core/jobs/json_review_check.py claim <instance_file> --worker <worker> --instances-dir plans/job_instances; non-zero = do not claim (reviewer made part of this JSON, or chain_makers omits a registry maker).

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. the unit JSON at sha: git show <sha>:<unit_file> (every scene and beat; coverage counts come from this file; strict JSON, non-empty unit with internal id equal to unit_id, unique canonical string scene/beat ids (no padding or format characters), every beat.scene_id a real scene)
2. the final PDF at sha: git show <sha>:<final_pdf> (what each scene and beat should do, page by page; page count from the PDF page tree)
3. standards groups transcript, audio, visual, structure from standards_file, naming at least one id from each group including S2: audio is the only stored time, every visual time is an anchor plus named offset
4. video_config entry for unit_id pointing at exactly unit_file, proven by the verdict check; all four inputs byte-bound to the sha tree

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Run exactly python3 plans/core/compartments/check_all.py --config <video_config> --summary (1 min; the script exists at that exact path with exit 0 clean / 1 findings / 2 config-usage / 3 missing-or-legacy-unit): exit 0 clean; exit 1 findings naming unit_id are the first defects, findings only in other units are noted and do not change this verdict; exit 2 config/usage or exit 3 missing/legacy unit = stop, HELD on the named config or unit, never seal a verdict.
3. Walk every scene and every beat of the unit JSON at sha against the final PDF, no sampling: background/void, beat.scene_id (a ghost scene_id or duplicate scene/beat id is a defect, never a pass), contiguous ranges, anchors with S2 (no stored visual time), one scene per beat (5 min). An empty unit or an internal id differing from unit_id is never a pass. Coverage is all scenes and all beats; a unit too large to walk whole in the step is split by OPS-INSTANCE-CREATE before claim, never sampled.
4. Write the review file as key lines only (no prose, no indented or capitalised keys) with exactly one line each sha: <sha>, verdict: pass|change|reject, coverage: scenes A/A beats B/B with A and B recomputed from the unit file, standards: comma ids from standards_file with at least one id from each injected group including S2; pass has zero defect lines, change/reject has one defect line per defect in the exact form defect: scene=ID-or-none beat=ID-or-none path=/unit/pointer-below-unit bound to the named scene/beat (a scenes/beats pointer pinpoints that element, never another scene/beat; a unit-level path names scene=none beat=none; pointer indexes carry no leading zero; no duplicate defect lines) cite: pPAGE three-plus-words fix: JSON-WRITER-TYPE-or-PDF-RAISE10. Write the submit note with header # <instance_id>-review and exactly one line each instance: <instance_id>, sha: <sha>, verdict: same as review file, result: three-plus distinct words, no failed or negated result in any case (a negation anywhere before the reviewing verb refuses: not done, nothing reviewed, hardly/barely reviewed, did not happen; no defects found stays honest) (note_check.py plus json_review_check note proof; duplicate or extra lines refuse). This submit note IS the seal note: the seal step writes no second note, so the commit touches exactly target_files (2 min).
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; no JSON file is written by this review, so no `target_paths` apply and no key is added or removed.
- json_review_check verdict exits 0: key-lines-only file, sole exact sha and verdict lines, coverage equals every scene and beat in the strict-JSON unit file (non-empty unit, internal id equal to unit_id, unique canonical string ids, no ghost scene_id), standards ids real, unique inside each group, each in exactly one injected group, with one from each group including S2 from structure, config lists unit_id at exactly unit_file, unit/PDF/config/standards bytes equal the sha tree; pass has zero defects, change/reject every defect scene/beat/path bound to the named scene/beat (unit-level defect scene=none beat=none, no leading-zero pointer index, no duplicate defect lines)/page/fix-type validated against unit file, final PDF page tree and catalog
- submit note proven by note_check.py and json_review_check note: header plus sole instance/sha/verdict/result key lines only, sha exact, verdict exactly equal to the review file sole verdict, result 3+ distinct words, no failed or negated result in any case (negation anywhere before the reviewing verb refuses); this note is the seal note, no second note
- reviewer-not-maker proven by json_review_check claim at claim and seal: worker outside chain_makers and chain_makers covers every registry JSON maker for scope.unit incl. UNIT-AUDIO-FEEL/UNIT-AUDIO-PASS/UNIT-FINAL100; duplicate registry front-matter keys at any level in any YAML spelling (quoted, space-before-colon, nested, flow-mapping), .markdown maker instances, non-canonical maker identity in any form (padding, zero-width/format characters, homoglyphs, lowercase type_id, case-variant worker, non-string type_id, non-mapping scope) or an anonymous maker refuse

## 5. Report + git stamp
Subject: `<instance_id> json reviewed`
Trailers: `Job-Type: JSON-REVIEW@v7` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- check_all exit 2 or 3, config not listing this unit at exactly unit_file, inputs not byte-equal to the sha tree, or standards_file naming no ids: HELD on the named input, never a guessed verdict.
- PDF itself ambiguous on a point: defect cites it as a PDF gap for PDF-RAISE10, never guessed in JSON.
