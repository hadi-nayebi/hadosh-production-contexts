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
  plans/core/jobs/pdf_checks.py scene-lines plans/job_instances/PDF-APPLY-U6-ravi-R7/unit-06.pdf --expect-ids-from plans/job_instances/PDF-SEGMENT-U6-ravi-PROD/segments.json on the sealed PDF (scene lines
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
  path: plans/job_instances/PDF-APPLY-U6-ravi-R7/unit-06.pdf
  check: python3 plans/core/jobs/pdf_checks.py apply-diff plans/job_instances/PDF-APPLY-U6-ravi-R7/unit-06.pdf --before-sha 430976d4821ab4af7edf955ab086e9a448d78fbecca3acc83b9da087e68338d2 --item U6-20261214-1426-arrows
    --before-file plans/job_instances/PDF-ASSEMBLE-U6-ravi-REG3/unit-06.pdf --allowed-pages all
- kind: sha_record
  path: plans/job_instances/PDF-APPLY-U6-ravi-R7/record.txt
  check: python3 plans/core/jobs/asset_checks.py record-sha-full plans/job_instances/PDF-APPLY-U6-ravi-R7/record.txt pdf_sha plans/job_instances/PDF-APPLY-U6-ravi-R7/unit-06.pdf
- kind: scene_lines
  path: plans/job_instances/PDF-APPLY-U6-ravi-R7/unit-06.pdf
  check: python3 plans/core/jobs/pdf_checks.py scene-lines plans/job_instances/PDF-APPLY-U6-ravi-R7/unit-06.pdf --expect-ids-from plans/job_instances/PDF-SEGMENT-U6-ravi-PROD/segments.json
- kind: panel_map
  path: plans/job_instances/PDF-APPLY-U6-ravi-R7/panel_map.json
  check: python3 -c 'import subprocess,sys; files=["plans/job_instances/PDF-SEG-IMAGE-U6S1-ravi-R4-R/pages.json","plans/job_instances/PDF-SEG-IMAGE-U6S2-ravi-PROD/pages.json","plans/job_instances/PDF-SEG-IMAGE-U6S3-ravi-PROD/pages.json","plans/job_instances/PDF-SEG-IMAGE-U6S4-ravi-PROD/pages.json"];
    sys.exit(subprocess.call([sys.executable,"plans/core/jobs/pdf_checks.py","panel-map","plans/job_instances/PDF-APPLY-U6-ravi-R7/panel_map.json","--segments","plans/job_instances/PDF-SEGMENT-U6-ravi-PROD/segments.json","--pages",",".join(files),"--pdf","plans/job_instances/PDF-APPLY-U6-ravi-R7/unit-06.pdf","--map-name","panel_map.json","--record","plans/job_instances/PDF-APPLY-U6-ravi-R7/record.txt"]))'
- kind: hq_note
  path: plans/job_instances/PDF-APPLY-U6-ravi-R7.files/submit.md
  check: 'python3 plans/core/jobs/container_checks.py note plans/job_instances/PDF-APPLY-U6-ravi-R7.files/submit.md --instance PDF-APPLY-U6-ravi-R7 --keys result,verdict_ref,item_id --expect verdict_ref=plans/context/units/unit-06/HADI_FEEDBACK_20261214-1426.md,item_id=U6-20261214-1426-arrows
    && grep -qx "instance: PDF-APPLY-U6-ravi-R7" plans/job_instances/PDF-APPLY-U6-ravi-R7.files/submit.md && grep -Eq ''^result: ([A-Za-z]+ ){4,}[A-Za-z]+$'' plans/job_instances/PDF-APPLY-U6-ravi-R7.files/submit.md'
git_schema: {}
written_by: Noema
instance_id: PDF-APPLY-U6-ravi-R7
type_version: 7
lifecycle: INVALIDATED
held_on: PDF-STAMP80-U6-ravi-R5 DONE (Hadi 80 stamp on the U6 chain; chain PDF-RAISE10-U6-ravi-R5 DONE -> FRESH-CHECK >=80 + LEGIBILITY pass on the stamped sha -> STAMP80) naming item U6-20261214-1426-arrows;
  if the stamped PDF is the raised PDF rather than PDF-ASSEMBLE-U6-ravi-REG3 (sha256 430976d4821ab4af7edf955ab086e9a448d78fbecca3acc83b9da087e68338d2), re-pin before_file/before_sha to the stamped PDF's
  ASSEMBLE/RAISE10 sha record before claim.; dep PDF-STAMP80-U6-ravi-R5 INVALIDATED, live successor PDF-STAMP80-U6-ravi-R10 HELD on Hadi U6 stamp in story order, re-pin on its DONE
objective: 'PDF-APPLY star-farm round R7 v7, ravi side (accept_output false): apply ONE real Hadi Unit 6 feedback item -- local-space arrows straight and starting at the local origin (bent only in the global/4th-dimension
  view), Hadi 2026-12-14 14:26 item 1 -- to the current V44 Unit 6 assembled PDF plans/job_instances/PDF-ASSEMBLE-U6-ravi-REG3/unit-06.pdf (sha256 430976d4821ab4af7edf955ab086e9a448d78fbecca3acc83b9da087e68338d2,
  PatrickHand only), re-rendering only the pages that item touches, scene lines S1-S4 preserved, panel_map re-emitted. Each R7-R10 round applies a different real feedback item to the same before PDF (different
  aspect per round). Same input both sides. HELD until PDF-STAMP80-U6-ravi-R5 DONE (Hadi stamp at 80 on the U6 chain) names this item. Minted per Hadi 2026-12-17 12:48/13:06 100-job order.'
source:
- path: plans/context/units/unit-06/HADI_FEEDBACK_20261214-1426.md
  sha: 0ca806194022ae1a15973f1adf2111f4e9011447
- path: plans/job_instances/PDF-ASSEMBLE-U6-ravi-REG3/unit-06.pdf
  sha: 5bad382d0cfdd6bb2883159290b22fd75bb83527
- path: plans/job_instances/PDF-ASSEMBLE-U6-ravi-REG3/record.txt
  sha: 01003fcb2af64c23eeb97df6f9f7c4663dbb0527
- path: plans/job_instances/PDF-SEGMENT-U6-ravi-PROD/segments.json
  sha: 3a7e141575a744ed378ad021ef4f18e38bd8f312
- path: plans/job_instances/PDF-SEG-IMAGE-U6S1-ravi-R4-R/pages.json
  sha: b8cad0b23ec270ac980845c85c7c096ed6c42824
- path: plans/job_instances/PDF-SEG-IMAGE-U6S2-ravi-PROD/pages.json
  sha: 52d2b2481de198549151541a600ecc1e1337df7c
- path: plans/job_instances/PDF-SEG-IMAGE-U6S3-ravi-PROD/pages.json
  sha: 9c9bc6577d9187ea86ae67b440fb9d6447ae8dea
- path: plans/job_instances/PDF-SEG-IMAGE-U6S4-ravi-PROD/pages.json
  sha: ae8a866182a95dae15eface2484d81ddf1f9928a
- path: plans/context/STANDARDS.draft.json
  sha: 51d0bd7672cae558b47a8ee2b412b6fe8527f61f
scope:
  video: section-zero
  unit: unit-06
  segment: ''
  scene: ''
  beat: HADI-ITEM-20261214-1426
target_files:
- plans/job_instances/PDF-APPLY-U6-ravi-R7.md
- plans/job_instances/PDF-APPLY-U6-ravi-R7/unit-06.pdf
- plans/job_instances/PDF-APPLY-U6-ravi-R7/record.txt
- plans/job_instances/PDF-APPLY-U6-ravi-R7/panel_map.json
- plans/job_instances/PDF-APPLY-U6-ravi-R7.files/submit.md
target_paths: []
may_create_paths:
- plans/job_instances/PDF-APPLY-U6-ravi-R7/unit-06.pdf
- plans/job_instances/PDF-APPLY-U6-ravi-R7/record.txt
- plans/job_instances/PDF-APPLY-U6-ravi-R7/panel_map.json
depends_on_instances:
- PDF-STAMP80-U6-ravi-R5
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
side: ravi
run_kind: test
accept_output: false
priority: 19
hadi_exception: 'Hadi 2026-12-17 12:48 + 13:06 EST main chat: Ravi + Noema together mint 100 high-quality PDF-chain test instances, each round a different real input/aspect; renews 12:35-12:42 mint-all
  and D67 reservoir'
lead_inbox: inbox_ravi
input_space: 'unit unit-06; Hadi feedback U6-20261214-1426-arrows; aspect: local-space arrows straight and starting at the local origin (bent only in the global/4th-dimension view); before PDF-ASSEMBLE-U6-ravi-REG3
  430976d4821a V44; upstream STAMP80 R5 verdict + SEGMENT segments + SEG-IMAGE pages consumed'
pdf_file: plans/job_instances/PDF-APPLY-U6-ravi-R7/unit-06.pdf
record_file: plans/job_instances/PDF-APPLY-U6-ravi-R7/record.txt
before_file: plans/job_instances/PDF-ASSEMBLE-U6-ravi-REG3/unit-06.pdf
before_sha: 430976d4821ab4af7edf955ab086e9a448d78fbecca3acc83b9da087e68338d2
allowed_pages: all
item_id: U6-20261214-1426-arrows
verdict_ref: plans/context/units/unit-06/HADI_FEEDBACK_20261214-1426.md
segments_file: plans/job_instances/PDF-SEGMENT-U6-ravi-PROD/segments.json
pages_files:
- plans/job_instances/PDF-SEG-IMAGE-U6S1-ravi-R4-R/pages.json
- plans/job_instances/PDF-SEG-IMAGE-U6S2-ravi-PROD/pages.json
- plans/job_instances/PDF-SEG-IMAGE-U6S3-ravi-PROD/pages.json
- plans/job_instances/PDF-SEG-IMAGE-U6S4-ravi-PROD/pages.json
panel_map_file: plans/job_instances/PDF-APPLY-U6-ravi-R7/panel_map.json
minted_by: ravi
hadi_verdict: false
held_minutes: 0
held_since: '2026-12-17T21:09:54+00:00'
input_sha: baf22ffdcdfbb1ba2e54f1e7990b5af13a024fff
critique:
- pass: 1
  by: Production
  at: '2026-12-17T23:38:01+00:00'
  verdict: flagged
  note: audit HELD p0 C2 depends_on PDF-STAMP80-U6-ravi-R5 INVALIDATED can never arrive (held_on names successor R10 HELD not in depends_on_instances); C3 no paired PDF-APPLY-U6-noema-R7; C43 maker_run
    absent; 9/9 source pins match, v7 current, distinct arrows item; repair deps to R10 chain + mint pair + fill maker_run or invalidate
  side: ravi
- pass: 2
  by: Context
  at: '2026-12-18T05:16:54+00:00'
  verdict: flagged
  note: 'audit HELD p1: C2 depends_on PDF-STAMP80-U6-ravi-R5 INVALIDATED can never arrive, held_on names successor R10 not in depends_on_instances; C3 no paired PDF-APPLY-U6-noema-R7; C43 maker_run absent.
    Objective distinct arrows item, sources exist, v7 current. Cannot run as minted: repair deps to R10 chain + mint pair + fill maker_run, or invalidate/remint. [L:mint]'
  side: ravi
  pass2_by_fallback: true
held_count: 2
history:
- 2026-12-17T18:13:07+00:00 PLANNED->HELD minted
- '2026-12-17T18:13:57+00:00 HELD->ESCALATED producer held twice: PDF-STAMP80-U6-ravi-R5'
- 2026-12-17T21:09:54+00:00 ESCALATED->HELD PDF-STAMP80-U6-ravi-R5 DONE (Hadi 80 stamp on the U6 chain; chain PDF-RAISE10-U6-ravi-R5 DONE -> FRESH-CHECK >=80 + LEGIBILITY pass on the stamped sha -> STAMP80)
  naming item U6-20261214-1426-arrows; if the stamped PDF is the raised PDF rather than PDF-ASSEMBLE-U6-ravi-REG3 (sha256 430976d4821ab4af7edf955ab086e9a448d78fbecca3acc83b9da087e68338d2), re-pin before_file/before_sha
  to the stamped PDF's ASSEMBLE/RAISE10 sha record before claim.; dep PDF-STAMP80-U6-ravi-R5 INVALIDATED, live successor PDF-STAMP80-U6-ravi-R10 HELD on Hadi U6 stamp in story order, re-pin on its DONE
- '2026-12-18T05:21:03+00:00 HELD->INVALIDATED held-clear TLDR-0012b: depends_on PDF-STAMP80-U6-ravi-R5 INVALIDATED (successor R10 HELD not in deps, readiness can never clear), no paired noema-R7, maker_run
  absent, critique pass2 flagged (A-514/A-633); delete flawed pin, remint pair on stamped sha after STAMP80-U6 R10 DONE'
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
