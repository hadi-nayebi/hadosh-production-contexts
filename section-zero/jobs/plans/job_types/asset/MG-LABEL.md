---
type_id: MG-LABEL
title: "Label set for one scene from locked narration"
group: asset
subgroup: motion
version: 4
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
ready_when: "ASSET-PLAN row DONE at sha (medium motion, producer MG-LABEL) lists labels with anchor ids and stage, locked unit transcript file at sha, anchor elements DONE, visual standards label_font/label_min_px/label_min_contrast/label_states; labels checker plan job (REV-GATE-BUILD, asset_checks labels mode) DONE (else HELD held_on labels-check)"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work, checker plan job not DONE where ready_when names it"
filter_tags: [asset, builder]
side_chats: [builder]
inputs: ["ASSET-PLAN DONE at sha"]
output: "label record text exact"
estimated_minutes: 10
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: "sample 5 claims from report; pass only if <=1/5 wrong, with evidence; for a new look, non-maker phone-legibility verdict >=8 on proof_still, recorded in the review file"
film_or_system: film
skills_to_load: []
standards_groups: [visual, transcript, structure]
instance_fill: [objective, source, scope, target_files, target_paths, may_create_paths, label_file, transcript_sha, transcript_file, label_min_px, max_labels, label_font, label_min_contrast, label_states, anchor_ids, proof_still, frame_w, frame_h, image_min_std, lead_inbox]
compartment: scene
info_flow: "PDF->assets"
deliverables: [{"kind": "labels", "path": "<label_file>", "check": "python3 plans/core/jobs/asset_checks.py labels <label_file> --transcript <transcript_file> --transcript-sha <transcript_sha> --anchors <anchor_ids> --font <label_font> --min-px <label_min_px> --min-contrast <label_min_contrast> --states <label_states> --max <max_labels>"}, {"kind": "proof_still", "path": "<proof_still>", "check": "python3 plans/core/jobs/asset_checks.py still-ext <proof_still> && python3 plans/core/jobs/asset_checks.py dims <proof_still> --min-w <frame_w> --min-h <frame_h> && python3 plans/core/jobs/asset_checks.py content <proof_still> --min-std <image_min_std>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require result"}]
git_schema: {}
written_by: Noema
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
done_at: ""
own_minutes: ""
attempts: 0
writer: Noema
reviewer_writer: Ravi
hadi_verdict: false
maker_run: ""
held_since: ""
held_minutes: 0
---
# MG-LABEL — Label set for one scene from locked narration
## 1. Start
Label set for one scene from locked narration. Ready when: ASSET-PLAN row DONE at sha (medium motion, producer MG-LABEL) lists labels with anchor ids and stage, locked unit transcript file at sha, anchor elements DONE, visual standards label_font/label_min_px/label_min_contrast/label_states; labels checker plan job (REV-GATE-BUILD, asset_checks labels mode) DONE (else HELD held_on labels-check). Missing/sha-mismatch source or missing standard key: HELD held_on exact input, seal BLOCKED, take other work.
## 2. Context
Instance front matter; ASSET-PLAN row and panel cite at sha; standards groups [visual, transcript, structure] injected whole; template/lifecycle. No transcript/ARC context beyond what ready_when names.
## 3. Steps
1. Claim: python3 plans/core/jobs/jobs.py claim <instance_id> --by <lane> at fresh head (refuses non-CLAIMABLE; loser takes other work), claimed_by/at commit before work; resolve every instance_fill placeholder from plan row/standards, target_files includes label_file, proof_still and hq note. (~1 min)
2. Labels only from locked narration words, anchor ids from plan row, count within stage max, size/contrast/states from visual standards; render phone-width proof to <proof_still> over the scene still at <frame_w>x<frame_h> (proof dims check is min, not exact). (~8 min)
3. Run checks, hand to ASSET-REGISTER, seal; readback: fetch remote head and confirm the seal commit sha is the remote head of the jobs branch named in instance source (prepared ≠ landed); write hq note with exactly the lines "instance: <instance_id>" and "result: <one-line result with evidence>" (asset_checks note parses key: value lines). (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- Text exact vs locked narration, anchor ids exact vs plan row, full required state set, font/contrast/size from standards — all by asset_checks labels mode; HELD held_on labels-check until REV-GATE-BUILD builds it — jq alone must not seal invented text.
- Proof still passes still-ext/dims (min)/content (existing modes).
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:MG-LABEL@v4 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report evidence, claimed_at/done_at, which fix-pack lines landed.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 2x bucket: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review reject makes -R for a different worker.
