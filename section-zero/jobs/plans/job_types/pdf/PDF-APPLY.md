---
type_id: PDF-APPLY
title: "Apply one feedback item"
group: pdf
subgroup: production
version: 7
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
ready_when: "depends_on PDF-STAMP80 instance DONE at sha naming feedback item and verdict ref AND PDF-SEG-IMAGE pages_files DONE at sha for every segment (panel_map recompute inputs: lettering words + panel image_sha per panel, re-read at check time) AND PDF-SEGMENT segments.json DONE at sha (segments_file producer: scene id = the segment's scene_id else its id, in segment order, re-read from segments_file at check time, never a mint-time count or id list) AND python3 plans/core/jobs/pdf_checks.py scene-lines <before_file> --expect-ids-from <segments_file> exits 0 (preservation baseline: the before PDF already carries exactly those scene lines; missing/invented/reordered lines = not ready, PDF-ASSEMBLE is the emission owner and the PDF is rebuilt upstream, never repaired silently inside an allowed_pages apply)"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work"
filter_tags: [pdf, forward, transcript-or-pdf-ready]
side_chats: [builder, reviewer]
inputs: ["PDF-STAMP80 instance DONE at sha", "feedback item id", "verdict ref", "PDF-SEGMENT segments.json DONE at sha (segments_file; its segment scene ids, scene_id else id, in order are the scene list to preserve, re-read at ready and at check)", "before_file PDF at before_sha from the PDF-ASSEMBLE sha record, its text layer carrying one scene: <scene_id> line per segment emitted by PDF-ASSEMBLE", "PDF-SEG-IMAGE pages_files DONE at sha, one per segment in segment order (panel_map recompute inputs)"]
output: "feedback item closed, before/after diff only allowed pages (text AND rendered page image: apply-diff compares per-page pdftoppm render hashes for pages outside allowed_pages, so a picture-only change outside refuses), scene lines preserved through the apply (text layer still carries exactly one whole line scene: <scene_id> per segment, ids equal in order to each segment's scene_id else id in segments_file; pdf_checks.py scene-lines <pdf_file> --expect-ids-from <segments_file> exits 0), new PDF sha recorded in record file (pdf_sha key); before_sha produced by PDF-ASSEMBLE sha record, 64-hex format, AND panel_map.json re-emitted beside record_file in the same seal commit (PJ-PANELMAP-3: exactly {panel_id: content_sha256} in PDF order recomputed by pdf_checks.py panel-map from segments_file + pages_files, --map-name panel_map.json --record binds record pdf_sha to sha256(new PDF), so map+record+PDF are one bound triple and UNIT-SYNC-PDF new-map lookup by minted panel_map_file path at this seal sha has a producer; a feedback item that changes panel words or picture needs re-emitted pages_files upstream first — HELD held_on that input, never a hand-edited map)"
estimated_minutes: 5
size_bucket: 5
kill_at_minutes: 10
reviewer: non-maker
review_method: "non-maker samples the applied change against the feedback item text itself (item_id from PDF-STAMP80): allowed-page diff must be the item change, not arbitrary text; plus reruns python3 plans/core/jobs/pdf_checks.py scene-lines <pdf_file> --expect-ids-from <segments_file> on the sealed PDF (scene lines preserved, not just counted) and 5 report claims, pass only if <=1/5 wrong"
film_or_system: film
skills_to_load: []
standards_groups: [transcript, visual]
instance_fill: [objective, source, scope, target_files, target_paths, pdf_file, record_file, before_file, before_sha, allowed_pages, item_id, verdict_ref, segments_file, pages_files, panel_map_file, lead_inbox]
compartment: unit
info_flow: "transcript->PDF"
deliverables: [{"kind": "apply_diff", "path": "<pdf_file>", "check": "python3 plans/core/jobs/pdf_checks.py apply-diff <pdf_file> --before-sha <before_sha> --item <item_id> --before-file <before_file> --allowed-pages <allowed_pages>"}, {"kind": "sha_record", "path": "<record_file>", "check": "python3 plans/core/jobs/asset_checks.py record-sha-full <record_file> pdf_sha <pdf_file>"}, {"kind": "scene_lines", "path": "<pdf_file>", "check": "python3 plans/core/jobs/pdf_checks.py scene-lines <pdf_file> --expect-ids-from <segments_file>"}, {"kind": "panel_map", "path": "<panel_map_file>", "check": "python3 -c 'import subprocess,sys; files=<pages_files>; sys.exit(subprocess.call([sys.executable,\"plans/core/jobs/pdf_checks.py\",\"panel-map\",\"<panel_map_file>\",\"--segments\",\"<segments_file>\",\"--pages\",\",\".join(files),\"--pdf\",\"<pdf_file>\",\"--map-name\",\"panel_map.json\",\"--record\",\"<record_file>\"]))'"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/container_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --keys result,verdict_ref,item_id --expect verdict_ref=<verdict_ref>,item_id=<item_id> && grep -qx \"instance: <instance_id>\" plans/hq/<lead_inbox>/<instance_id>-submit.md && grep -Eq '^result: ([A-Za-z]+ ){4,}[A-Za-z]+$' plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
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
---
# PDF-APPLY — Apply one feedback item
## 1. Start
Apply one feedback item. Ready when: PDF-STAMP80 AND PDF-SEGMENT segments_file AND the before PDF passes scene-lines --expect-ids-from <segments_file> (preservation baseline). Missing/sha-mismatch source, or a before PDF whose scene lines are missing/invented/reordered: HELD held_on exact input (naming PDF-ASSEMBLE as emission owner for a broken baseline), seal BLOCKED, take other work.
## 2. Context
Instance front matter; producer outputs for depends_on; locked transcript + injected standards; template/lifecycle. Nothing else needed.
## 3. Steps
1. Claim: `python3 plans/core/jobs/jobs.py claim <instance_id> --by <worker>` (non-zero = stop, race loser); claimed_by/at commit before work. Mint rule: target_files must include every deliverable path + note path, mint refuses otherwise; panel_map_file is the concrete path <record_file dir>/panel_map.json (never a <pdf_sha> template), pre-created at mint as {panel_id: null} for every panel in segments_file PDF order with target_paths exactly ['/<panel_id>', ...] in that order and may_create_paths [] (filling null values seals inside target_paths, any key add/remove refuses — same mint shape as PDF-ASSEMBLE v10). (~1 min)
2. Apply one item; re-render only allowed_pages and preserve the scene lines through the re-render: exactly one whole line `scene: <scene_id>` per segment, ids and order unchanged (each segment's scene_id else id in segments_file, PDF-SEGMENT producer, re-read at check time, never invented, renamed, dropped, duplicated or reordered by the worker); an allowed page that carried scene line(s) is re-emitted with the identical line(s) in the identical order, so `pdf_checks.py scene-lines <pdf_file> --expect-ids-from <segments_file>` passes on the after PDF; write record file with pdf_sha: full sha256 of new PDF; submit note carries exact lines instance:/item_id:/verdict_ref: bound by container note --expect plus grep -qx, and result: with five or more words; before_sha and before_file come from the same PDF-ASSEMBLE producer record (apply-diff recomputes sha256(before_file) == before_sha, a copied-after before file with fake sha refuses); re-emit panel_map_file in the same seal commit via pdf_checks.py panel-map <panel_map_file> --segments <segments_file> --pages <pages_files csv> --pdf <pdf_file> --map-name panel_map.json --record <record_file> --emit (producer and checker one code path, never hand-written; content hash over beat_ids + lettering words + panel image_sha — words AND picture; if the feedback item changes panel words or picture, pages_files must be re-emitted upstream first, HELD held_on that input). (~3 min)
3. Seal final commit; readback `git show FETCH_HEAD:<path> | cmp - <path>` per target file; submit note carries `instance: <instance_id>` and `result: <...>` lines. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- Deliverable checks pass; planted diff outside allowed_pages (text or picture-only/render change), unchanged sha, before-file copy-of-after with fake before_sha, sha record mismatch, verdict_ref/item_id mismatch, prose-only instance mention, result: x, empty note, scene lines dropped, renamed (scene: banana at the right count), reordered, duplicated or short against segments_file, hand-written/stale/reordered/empty panel_map, panel_map key add/remove outside the mint target_paths, and record pdf_sha not equal sha256(new PDF) refuse, even when apply-diff passes.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:PDF-APPLY@v7 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report readiness stage, evidence, claimed_at/done_at.
## 6. Failure
Checker refusal fix once, second FAILED cause; a scene-lines refusal on the after PDF is fixed once by restoring the identical scene lines inside the allowed_pages re-render, never by editing segments_file or inventing ids — a broken before baseline or segments_file missing/sha-mismatched or carrying missing/duplicate scene ids is HELD held_on that input, naming the PDF-ASSEMBLE emission owner / PDF-SEGMENT producer for the upstream rebuild. Kill at 10 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.
