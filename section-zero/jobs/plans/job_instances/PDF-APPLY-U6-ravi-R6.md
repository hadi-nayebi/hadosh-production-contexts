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
  plans/core/jobs/pdf_checks.py scene-lines plans/job_instances/PDF-APPLY-U6-ravi-R6/unit-06.pdf --expect-ids-from plans/job_instances/PDF-SEGMENT-U6-ravi-PROD/segments.json on the sealed PDF (scene lines
  preserved, not just counted) and 5 report claims, pass only if <=1/5 wrong'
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
  path: plans/job_instances/PDF-APPLY-U6-ravi-R6/unit-06.pdf
  check: python3 plans/core/jobs/pdf_checks.py apply-diff plans/job_instances/PDF-APPLY-U6-ravi-R6/unit-06.pdf --before-sha 4a14fde7db93621570a9257f83be061a3df1efab --item U6-20261214-1920-item1 --before-file
    plans/context/units/unit-06/unit-06-storyboard-v4.pdf --allowed-pages all
- kind: sha_record
  path: plans/job_instances/PDF-APPLY-U6-ravi-R6/record.txt
  check: python3 plans/core/jobs/asset_checks.py record-sha-full plans/job_instances/PDF-APPLY-U6-ravi-R6/record.txt pdf_sha plans/job_instances/PDF-APPLY-U6-ravi-R6/unit-06.pdf
- kind: scene_lines
  path: plans/job_instances/PDF-APPLY-U6-ravi-R6/unit-06.pdf
  check: python3 plans/core/jobs/pdf_checks.py scene-lines plans/job_instances/PDF-APPLY-U6-ravi-R6/unit-06.pdf --expect-ids-from plans/job_instances/PDF-SEGMENT-U6-ravi-PROD/segments.json
- kind: panel_map
  path: plans/job_instances/PDF-APPLY-U6-ravi-R6/panel_map.json
  check: python3 -c 'import subprocess,sys; files=["plans/job_instances/PDF-SEG-IMAGE-U6S2-ravi-PROD/pages.json"]; sys.exit(subprocess.call([sys.executable,"plans/core/jobs/pdf_checks.py","panel-map","plans/job_instances/PDF-APPLY-U6-ravi-R6/panel_map.json","--segments","plans/job_instances/PDF-SEGMENT-U6-ravi-PROD/segments.json","--pages",",".join(files),"--pdf","plans/job_instances/PDF-APPLY-U6-ravi-R6/unit-06.pdf","--map-name","panel_map.json","--record","plans/job_instances/PDF-APPLY-U6-ravi-R6/record.txt"]))'
- kind: hq_note
  path: plans/hq/inbox_ravi/PDF-APPLY-U6-ravi-R6-submit.md
  check: 'python3 plans/core/jobs/container_checks.py note plans/hq/inbox_ravi/PDF-APPLY-U6-ravi-R6-submit.md --instance PDF-APPLY-U6-ravi-R6 --keys result,verdict_ref,item_id --expect verdict_ref=plans/context/units/unit-06/HADI_FEEDBACK_20261214-1920.md,item_id=U6-20261214-1920-item1
    && grep -qx "instance: PDF-APPLY-U6-ravi-R6" plans/hq/inbox_ravi/PDF-APPLY-U6-ravi-R6-submit.md && grep -Eq ''^result: ([A-Za-z]+ ){4,}[A-Za-z]+$'' plans/hq/inbox_ravi/PDF-APPLY-U6-ravi-R6-submit.md'
git_schema: {}
written_by: Noema
instance_id: PDF-APPLY-U6-ravi-R6
type_version: 7
lifecycle: INVALIDATED
held_on: 'reservoir round R6 (spare beyond 5 stars) waits Hadi U6 stamp in story order: PDF-STAMP80-U6-ravi-R10 DONE carrying the Hadi U6 feedback item this round applies; deps PDF-STAMP80-U6-ravi-R1 CANCELLED
  and PDF-APPLY-U6-ravi-R5 INVALIDATED, so release needs re-pin to the R10 stamp, never run on dead deps'
objective: 'Test round R6 PDF-APPLY v7 (accept_output false): apply Hadi U6 feedback 2026-12-14 19:20 item 1 (slot camera attempt 1): "ARROWS: colours weird, directions odd; fix with the Unit 6 grammar
  palette and real 3D directions, not 13 placeholder pastel arrows in one flat upward half-fan". Reservoir fill authored ahead under Hadi 2026-12-17 01:46 mint-all reservoir; HELD until ready_when met.'
source:
- path: plans/context/units/unit-06/HADI_FEEDBACK_20261214-1920.md
  sha: baf43a9cf39bf9a6322b34281ac1fe3519ed5995
- path: plans/context/units/unit-06/unit-06-storyboard-v4.pdf
  sha: 4a14fde7db93621570a9257f83be061a3df1efab
- path: plans/job_instances/PDF-SEGMENT-U6-ravi-PROD/segments.json
  sha: 3a7e141575a744ed378ad021ef4f18e38bd8f312
- path: plans/context/STANDARDS.draft.json
  sha: 51d0bd7672cae558b47a8ee2b412b6fe8527f61f
scope:
  video: section-zero
  unit: unit-06
  segment: ''
  scene: ''
  beat: HADI-ITEM-1920-1
target_files:
- plans/job_instances/PDF-APPLY-U6-ravi-R6.md
- plans/job_instances/PDF-APPLY-U6-ravi-R6/unit-06.pdf
- plans/job_instances/PDF-APPLY-U6-ravi-R6/record.txt
- plans/job_instances/PDF-APPLY-U6-ravi-R6/panel_map.json
- plans/hq/inbox_ravi/PDF-APPLY-U6-ravi-R6-submit.md
target_paths: []
may_create_paths:
- plans/job_instances/PDF-APPLY-U6-ravi-R6/unit-06.pdf
- plans/job_instances/PDF-APPLY-U6-ravi-R6/record.txt
- plans/job_instances/PDF-APPLY-U6-ravi-R6/panel_map.json
depends_on_instances:
- PDF-STAMP80-U6-ravi-R1
- PDF-APPLY-U6-ravi-R5
parent_instance: ''
redo_of: ''
deadline: ''
claimed_by: ''
claimed_at: ''
done_at: ''
own_minutes: ''
attempts: 0
writer: Ravi
reviewer_writer: Ravi
side: ravi
run_kind: test
accept_output: false
priority: 19
hadi_exception: Hadi 2026-12-17 01:46 mint-all reservoir (D67) + 02:15 'Create a reservoir of the minted jobs so that they get picked up'
lead_inbox: inbox_ravi
input_space: unit unit-06; Hadi feedback U6-20261214-1920-item1; objective apply item to rebuilt U6 PDF; upstream STAMP80 verdict + SEGMENT segments consumed
pdf_file: plans/job_instances/PDF-APPLY-U6-ravi-R6/unit-06.pdf
record_file: plans/job_instances/PDF-APPLY-U6-ravi-R6/record.txt
before_file: plans/context/units/unit-06/unit-06-storyboard-v4.pdf
before_sha: 4a14fde7db93621570a9257f83be061a3df1efab
allowed_pages: all
item_id: U6-20261214-1920-item1
verdict_ref: plans/context/units/unit-06/HADI_FEEDBACK_20261214-1920.md
segments_file: plans/job_instances/PDF-SEGMENT-U6-ravi-PROD/segments.json
pages_files:
- plans/job_instances/PDF-SEG-IMAGE-U6S2-ravi-PROD/pages.json
panel_map_file: plans/job_instances/PDF-APPLY-U6-ravi-R6/panel_map.json
input_sha: 4bc2d39ccc92111d20c74aebc41da97d243ad295
critique:
- pass: 2
  by: approve-half
  at: '2026-12-17T18:44:18.907012+00:00'
  verdict: flagged
  note: 'pass 2 (noema): pair input_sha identical, no MISSING, lifecycle ESCALATED awaiting STAMP80 DONE naming feedback item; not claimable, owner stamp chain'
  side: noema
- pass: 1
  by: Production
  at: '2026-12-17T23:33:36+00:00'
  verdict: flagged
  note: audit HELD p1 C2 deps PDF-STAMP80-U6-ravi-R1 CANCELLED + PDF-APPLY-U6-ravi-R5 INVALIDATED can never arrive; held_on waits PDF-STAMP80-U6-ravi-R10 DONE (HELD now) not in depends_on_instances, release needs re-pin to R10 chain; C32 hadi_verdict absent C38 held_minutes absent C43 maker_run absent; 4/4 source pins match, type v7 current, objective identical to noema R6 pair (A-508 same flaw); do not claim until deps repaired/invalidated
  side: ravi
- pass: 3
  by: Context
  at: '2026-12-18T05:38:33+00:00'
  verdict: flagged
  note: 'Context 0037 critique fallback pass3: audit HELD p2 C2 depends_on PDF-STAMP80-U6-ravi-R1 CANCELLED and PDF-APPLY-U6-ravi-R5 INVALIDATED (inputs can never arrive), C32 hadi_verdict None, C38 held_minutes None, C43 maker_run None; held_on itself says release needs re-pin to PDF-STAMP80-U6-ravi-R10 DONE carrying Hadi U6 feedback item1, and R10 is itself HELD awaiting blind-safe raised PDF + fresh-check >=80; inputs feedback/segments/pages exist, objective distinct arrows item U6-20261214-1920-item1, but round cannot run as minted until repin/remint'
  side: ravi
  pass2_by_fallback: true
- pass: 4
  by: TestB
  at: '2026-12-18T06:11:28+00:00'
  verdict: flagged
  note: 'TestB 0110 fallback pass4: audit HELD p3 C2 deps PDF-STAMP80-U6-ravi-R1 CANCELLED + PDF-APPLY-U6-ravi-R5 INVALIDATED, C32/C38/C43 None, held_on re-pin to PDF-STAMP80-U6-ravi-R10 which is itself HELD and not in depends_on, before storyboard-v4 scene-lines exit 1 (no scene lines vs SEGMENT-U6-ravi-PROD), allowed_pages all, pair noema-R6 HELD same chain flagged 0107; remint/repin when stamp chain live on raised sha (A-669)'
  side: ravi
  pass2_by_fallback: true
- pass: 5
  by: Execute
  at: '2026-12-18T22:48:50+00:00'
  verdict: flagged
  note: 'Execute 1745 pass5 flagged at head ea401857894e: audit HELD p4 C1/C2/C4/C32/C38/C43; deps PDF-STAMP80-U6-ravi-R1 CANCELLED + PDF-APPLY-U6-ravi-R5 INVALIDATED can never arrive, and held_on re-pin target PDF-STAMP80-U6-ravi-R10 is now INVALIDATED (was HELD at pass4) and still not in depends_on_instances, so no live release path as minted; standards source pin 51d0bd7672ca stale vs tree 02ed877b55a3, other 3/4 source pins exact at head; pair noema-R6 identical input_sha 4bc2d39ccc92 HELD same chain; REG13 pass1 loop skipped (own_passes [] despite clean pass1+2, redo_of no redo history) so took this non-looping owed pass per Execute 1737 action; remint/repin only when a live U6 stamp chain exists on current standards, never hand-edit'
  side: noema
- pass: 6
  by: Forward
  at: '2026-12-19T01:32:50+00:00'
  verdict: flagged
  note: 'Forward 2030 pass6 flagged at head f6adae71: audit HELD p5 C2 deps PDF-STAMP80-U6-ravi-R1 CANCELLED + PDF-APPLY-U6-ravi-R5 INVALIDATED can never arrive, C32 hadi_verdict None C38 held_minutes None C43 maker_run None; held_on re-pin target PDF-STAMP80-U6-ravi-R10 is INVALIDATED and not in depends_on, so no live release path as minted (unchanged since pass5 Execute 1745); pair noema-R6 HELD identical objective/input_sha 4bc2d39ccc92 same dead chain; objective distinct arrows item U6-20261214-1920-item1 but round cannot run; remint/repin only when live U6 stamp chain exists on current standards, never hand-edit, never claim'
  side: noema
minted_by: ravi
held_since: '2026-12-17T21:09:53+00:00'
held_count: 2
history:
- 2026-12-17T07:52:05+00:00 PLANNED->HELD minted
- '2026-12-17T07:56:34+00:00 HELD->ESCALATED producer held twice: PDF-APPLY-U6-ravi-R5'
- '2026-12-17T21:09:53+00:00 ESCALATED->HELD reservoir round R6 (spare beyond 5 stars) waits Hadi U6 stamp in story order: PDF-STAMP80-U6-ravi-R10 DONE carrying the Hadi U6 feedback item this round applies;
  deps PDF-STAMP80-U6-ravi-R1 CANCELLED and PDF-APPLY-U6-ravi-R5 INVALIDATED, so release needs re-pin to the R10 stamp, never run on dead deps'
- '2026-12-19T02:16:49+00:00 HELD->INVALIDATED held_on input PDF-STAMP80-U6-ravi-R10 is INVALIDATED and depends_on PDF-STAMP80-U6-ravi-R1 CANCELLED + PDF-APPLY-U6-ravi-R5 INVALIDATED can never arrive; reservoir spare beyond five stars, so invalidate rather than re-pin to a dead chain; remint only against a live Hadi U6 stamp chain (n-3032/n-3033 owed closure)'
chain_strikes: 0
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
