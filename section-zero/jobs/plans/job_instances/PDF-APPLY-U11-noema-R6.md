---
type_id: PDF-APPLY
title: Apply one feedback item
group: pdf
subgroup: production
version: 7
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
ready_when: 'depends_on PDF-STAMP80 instance DONE at sha naming feedback item and verdict ref AND PDF-SEG-IMAGE pages_files DONE at sha for every segment (panel_map recompute inputs: lettering words + panel
  image_sha per panel, re-read at check time) AND PDF-SEGMENT segments.json DONE at sha (segments_file producer: scene id = the segment''s scene_id else its id, in segment order, re-read from segments_file
  at check time, never a mint-time count or id list) AND python3 plans/core/jobs/pdf_checks.py scene-lines <before_file> --expect-ids-from <segments_file> exits 0 (preservation baseline: the before PDF
  already carries exactly those scene lines; missing/invented/reordered lines = not ready, PDF-ASSEMBLE is the emission owner and the PDF is rebuilt upstream, never repaired silently inside an allowed_pages
  apply)'
pick_when: lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope
do_not_pick_when: held_on input missing, frozen span, maker would review own work
filter_tags:
- pdf
- forward
- transcript-or-pdf-ready
side_chats:
- builder
- reviewer
inputs:
- PDF-STAMP80 instance DONE at sha
- feedback item id
- verdict ref
- PDF-SEGMENT segments.json DONE at sha (segments_file; its segment scene ids, scene_id else id, in order are the scene list to preserve, re-read at ready and at check)
- 'before_file PDF at before_sha from the PDF-ASSEMBLE sha record, its text layer carrying one scene: <scene_id> line per segment emitted by PDF-ASSEMBLE'
- PDF-SEG-IMAGE pages_files DONE at sha, one per segment in segment order (panel_map recompute inputs)
output: 'feedback item closed, before/after diff only allowed pages (text AND rendered page image: apply-diff compares per-page pdftoppm render hashes for pages outside allowed_pages, so a picture-only
  change outside refuses), scene lines preserved through the apply (text layer still carries exactly one whole line scene: <scene_id> per segment, ids equal in order to each segment''s scene_id else id
  in segments_file; pdf_checks.py scene-lines <pdf_file> --expect-ids-from <segments_file> exits 0), new PDF sha recorded in record file (pdf_sha key); before_sha produced by PDF-ASSEMBLE sha record, 64-hex
  format, AND panel_map.json re-emitted beside record_file in the same seal commit (PJ-PANELMAP-3: exactly {panel_id: content_sha256} in PDF order recomputed by pdf_checks.py panel-map from segments_file
  + pages_files, --map-name panel_map.json --record binds record pdf_sha to sha256(new PDF), so map+record+PDF are one bound triple and UNIT-SYNC-PDF new-map lookup by minted panel_map_file path at this
  seal sha has a producer; a feedback item that changes panel words or picture needs re-emitted pages_files upstream first — HELD held_on that input, never a hand-edited map)'
estimated_minutes: 5
size_bucket: 5
kill_at_minutes: 10
reviewer: non-maker
review_method: 'non-maker samples the applied change against the feedback item text itself (item_id from PDF-STAMP80): allowed-page diff must be the item change, not arbitrary text; plus reruns python3
  plans/core/jobs/pdf_checks.py scene-lines plans/job_instances/PDF-APPLY-U11-noema-R6/unit-11.pdf --expect-ids-from plans/job_instances/PDF-SEGMENT-U11-ravi-PROD/segments.json on the sealed PDF (scene
  lines preserved, not just counted) and 5 report claims, pass only if <=1/5 wrong'
film_or_system: film
skills_to_load: []
standards_groups:
- transcript
- visual
instance_fill:
- objective
- source
- scope
- target_files
- target_paths
- pdf_file
- record_file
- before_file
- before_sha
- allowed_pages
- item_id
- verdict_ref
- segments_file
- pages_files
- panel_map_file
- lead_inbox
compartment: unit
info_flow: transcript->PDF
deliverables:
- kind: apply_diff
  path: plans/job_instances/PDF-APPLY-U11-noema-R6/unit-11.pdf
  check: python3 plans/core/jobs/pdf_checks.py apply-diff plans/job_instances/PDF-APPLY-U11-noema-R6/unit-11.pdf --before-sha 4d342f3483da9cb356d48bdc3f961cd73ddacb498a82b403c599e7a6e693ba1f --item U11-PDF-STAMP80-U11-noema-R6-item-1
    --before-file plans/job_instances/PDF-ASSEMBLE-U11-ravi-REG4/unit-11.pdf --allowed-pages all
- kind: sha_record
  path: plans/job_instances/PDF-APPLY-U11-noema-R6/record.txt
  check: python3 plans/core/jobs/asset_checks.py record-sha-full plans/job_instances/PDF-APPLY-U11-noema-R6/record.txt pdf_sha plans/job_instances/PDF-APPLY-U11-noema-R6/unit-11.pdf
- kind: scene_lines
  path: plans/job_instances/PDF-APPLY-U11-noema-R6/unit-11.pdf
  check: python3 plans/core/jobs/pdf_checks.py scene-lines plans/job_instances/PDF-APPLY-U11-noema-R6/unit-11.pdf --expect-ids-from plans/job_instances/PDF-SEGMENT-U11-ravi-PROD/segments.json
- kind: panel_map
  path: plans/job_instances/PDF-APPLY-U11-noema-R6/panel_map.json
  check: python3 -c 'import subprocess,sys; files=["plans/job_instances/PDF-SEG-IMAGE-U11S1-ravi-R5/pages.json","plans/job_instances/PDF-SEG-IMAGE-U11S2-noema-PROD/pages.json","plans/job_instances/PDF-SEG-IMAGE-U11S3-noema-PROD/pages.json","plans/job_instances/PDF-SEG-IMAGE-U11S4-noema-PROD/pages.json","plans/job_instances/PDF-SEG-IMAGE-U11S5-noema-PROD/pages.json","plans/job_instances/PDF-SEG-IMAGE-U11S6-ravi-PROD/pages.json"];
    sys.exit(subprocess.call([sys.executable,"plans/core/jobs/pdf_checks.py","panel-map","plans/job_instances/PDF-APPLY-U11-noema-R6/panel_map.json","--segments","plans/job_instances/PDF-SEGMENT-U11-ravi-PROD/segments.json","--pages",",".join(files),"--pdf","plans/job_instances/PDF-APPLY-U11-noema-R6/unit-11.pdf","--map-name","panel_map.json","--record","plans/job_instances/PDF-APPLY-U11-noema-R6/record.txt"]))'
- kind: hq_note
  path: plans/job_instances/PDF-APPLY-U11-noema-R6.files/submit.md
  check: 'python3 plans/core/jobs/container_checks.py note plans/job_instances/PDF-APPLY-U11-noema-R6.files/submit.md --instance PDF-APPLY-U11-noema-R6 --keys result,verdict_ref,item_id --expect verdict_ref=plans/context/units/unit-11/HADI_FEEDBACK_PDF-STAMP80-U11-noema-R6.md,item_id=U11-PDF-STAMP80-U11-noema-R6-item-1
    && grep -qx "instance: PDF-APPLY-U11-noema-R6" plans/job_instances/PDF-APPLY-U11-noema-R6.files/submit.md && grep -Eq ''^result: ([A-Za-z]+ ){4,}[A-Za-z]+$'' plans/job_instances/PDF-APPLY-U11-noema-R6.files/submit.md'
git_schema: {}
written_by: Noema
instance_id: PDF-APPLY-U11-noema-R6
type_version: 7
lifecycle: ESCALATED
held_on: 'PDF-STAMP80-U11-noema-R6 DONE (chain: PDF-FRESH-CHECK + PDF-LEGIBILITY on PDF-ASSEMBLE-U11-ravi-REG4 sha256 4d342f3483da9cb356d48bdc3f961cd73ddacb498a82b403c599e7a6e693ba1f -> STAMP80 packet ->
  Hadi stamp) writing plans/context/units/unit-11/HADI_FEEDBACK_PDF-STAMP80-U11-noema-R6.md; the first feedback item (item_id pinned in front matter) = item 1 in that file -- confirm/re-fill item_id and
  allowed_pages from it before claim; if Hadi''s verdict carries no feedback item, invalidate this round (no apply owed).'
objective: 'PDF-APPLY star-farm round R6 v7, noema side (accept_output false): apply the FIRST feedback item Hadi gives at PDF-STAMP80-U11-noema-R6 (verdict file plans/context/units/unit-11/HADI_FEEDBACK_PDF-STAMP80-U11-noema-R6.md)
  to the current V44 unit-11 assembled PDF plans/job_instances/PDF-ASSEMBLE-U11-ravi-REG4/unit-11.pdf (sha256 4d342f3483da9cb356d48bdc3f961cd73ddacb498a82b403c599e7a6e693ba1f); item_id pinned as item 1
  at stamp time per type, allowed_pages all until the stamp names pages; scene lines preserved (baseline scene-lines PASS vs PDF-SEGMENT-U11-ravi-PROD segments.json, verified at mint). Same before PDF both
  sides.'
source:
- path: plans/job_instances/PDF-ASSEMBLE-U11-ravi-REG4/unit-11.pdf
  sha: 531fa70c28fe9de89ac293600ec2c4e5e0e050fe
- path: plans/job_instances/PDF-ASSEMBLE-U11-ravi-REG4/record.txt
  sha: a08708d3746081401919167667a83a02a7eb734e
- path: plans/job_instances/PDF-SEGMENT-U11-ravi-PROD/segments.json
  sha: 633a678c2d3675007b9d3210df0af5bfeb294a02
- path: plans/job_instances/PDF-SEG-IMAGE-U11S1-ravi-R5/pages.json
  sha: 162bcfd7fdb34ee88c5e3e0cbaa332aa7721e332
- path: plans/job_instances/PDF-SEG-IMAGE-U11S2-noema-PROD/pages.json
  sha: 5186e42e260170ebfbe84ab7d1a09d65c1fd831b
- path: plans/job_instances/PDF-SEG-IMAGE-U11S3-noema-PROD/pages.json
  sha: afee6c3723732444e50dd9f9017fa5bf7950d1d9
- path: plans/job_instances/PDF-SEG-IMAGE-U11S4-noema-PROD/pages.json
  sha: f85b1022931bac7b24aef695cfa463fb6787d97b
- path: plans/job_instances/PDF-SEG-IMAGE-U11S5-noema-PROD/pages.json
  sha: 990def85b784acadf5532920a47a4874ea9ce479
- path: plans/job_instances/PDF-SEG-IMAGE-U11S6-ravi-PROD/pages.json
  sha: 5cc4fcac935163b25a3a6692deb139b09a472f3b
- path: plans/context/STANDARDS.draft.json
  sha: 51d0bd7672cae558b47a8ee2b412b6fe8527f61f
scope:
  video: section-zero
  unit: unit-11
  segment: ''
  scene: ''
  beat: HADI-ITEM-PDF-STAMP80-U11-R6
target_files:
- plans/job_instances/PDF-APPLY-U11-noema-R6.md
- plans/job_instances/PDF-APPLY-U11-noema-R6/unit-11.pdf
- plans/job_instances/PDF-APPLY-U11-noema-R6/record.txt
- plans/job_instances/PDF-APPLY-U11-noema-R6/panel_map.json
- plans/job_instances/PDF-APPLY-U11-noema-R6.files/submit.md
target_paths: []
may_create_paths:
- plans/job_instances/PDF-APPLY-U11-noema-R6/unit-11.pdf
- plans/job_instances/PDF-APPLY-U11-noema-R6/record.txt
- plans/job_instances/PDF-APPLY-U11-noema-R6/panel_map.json
depends_on_instances:
- PDF-STAMP80-U11-noema-R6
parent_instance: ''
redo_of: ''
deadline: ''
claimed_by: ''
claimed_at: ''
done_at: ''
own_minutes: ''
attempts: 0
writer: Noema
reviewer_writer: Ravi
side: noema
run_kind: test
accept_output: false
priority: 19
hadi_exception: 'Hadi 2026-12-17 12:48 + 13:06 EST main chat: Ravi + Noema together mint 100 high-quality PDF-chain test instances, each round a different real input/aspect; renews 12:35-12:42 mint-all
  and D67 reservoir'
lead_inbox: inbox_noema
input_space: unit unit-11; Hadi feedback item 1 of PDF-STAMP80-U11-noema-R6; before PDF-ASSEMBLE-U11-ravi-REG4 4d342f3483da V44; upstream STAMP80 verdict + SEGMENT segments + SEG-IMAGE pages consumed
pdf_file: plans/job_instances/PDF-APPLY-U11-noema-R6/unit-11.pdf
record_file: plans/job_instances/PDF-APPLY-U11-noema-R6/record.txt
before_file: plans/job_instances/PDF-ASSEMBLE-U11-ravi-REG4/unit-11.pdf
before_sha: 4d342f3483da9cb356d48bdc3f961cd73ddacb498a82b403c599e7a6e693ba1f
allowed_pages: all
item_id: U11-PDF-STAMP80-U11-noema-R6-item-1
verdict_ref: plans/context/units/unit-11/HADI_FEEDBACK_PDF-STAMP80-U11-noema-R6.md
segments_file: plans/job_instances/PDF-SEGMENT-U11-ravi-PROD/segments.json
pages_files:
- plans/job_instances/PDF-SEG-IMAGE-U11S1-ravi-R5/pages.json
- plans/job_instances/PDF-SEG-IMAGE-U11S2-noema-PROD/pages.json
- plans/job_instances/PDF-SEG-IMAGE-U11S3-noema-PROD/pages.json
- plans/job_instances/PDF-SEG-IMAGE-U11S4-noema-PROD/pages.json
- plans/job_instances/PDF-SEG-IMAGE-U11S5-noema-PROD/pages.json
- plans/job_instances/PDF-SEG-IMAGE-U11S6-ravi-PROD/pages.json
panel_map_file: plans/job_instances/PDF-APPLY-U11-noema-R6/panel_map.json
minted_by: ravi
hadi_verdict: false
held_minutes: 0
held_since: '2026-12-17T21:05:04+00:00'
maker_run: ''
input_sha: a616bef5dad92a6f105c15200d3244b63ad20e5a
critique:
- pass: 1
  by: ravi
  at: '2026-12-17T21:05:36+00:00'
  verdict: fixed
  note: 'pass1: audit clean twice after remint (scope beat side-neutral, maker_run empty, held_on item wording); HELD exact dep STAMP80-U11-noema-R6, item1 pinned, before 4d342f34 scene-lines baseline PASS;
    pass2 Noema only'
  side: ravi
  fixes:
  - scope.beat side-neutral; maker_run empty string; held_on names item 1 without item-id instance shape
- pass: 2
  by: noema-pipeline-next1611
  at: '2026-12-17T21:13:37.021205+00:00'
  verdict: clean
  note: 'pass2 noema approve other side answering r-1977: pair identical input_sha a616bef5, targets side-disjoint own instance folder, exact dep PDF-STAMP80-U11-noema-R6, held_on exact chain FRESH+LEGIBILITY on ASSEMBLE-U11-ravi-REG4 sha256 4d342f34 to STAMP80 packet to Hadi stamp, item1 pinned at stamp time, no MISSING; stays ESCALATED until STAMP80 DONE, no readiness flip'
  side: noema
held_count: 1
history:
- 2026-12-17T21:05:04+00:00 PLANNED->HELD minted
- '2026-12-17T21:07:02+00:00 HELD->ESCALATED producer held twice: PDF-STAMP80-U11-noema-R6'
chain_strikes: 2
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
