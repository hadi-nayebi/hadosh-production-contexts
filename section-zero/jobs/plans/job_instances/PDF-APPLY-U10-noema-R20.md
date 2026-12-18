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
  plans/core/jobs/pdf_checks.py scene-lines plans/job_instances/PDF-APPLY-U10-noema-R20/unit-10.pdf --expect-ids-from plans/job_instances/PDF-SEGMENT-U10-ravi-PROD/segments.json on the sealed PDF (scene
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
  path: plans/job_instances/PDF-APPLY-U10-noema-R20/unit-10.pdf
  check: python3 plans/core/jobs/pdf_checks.py apply-diff plans/job_instances/PDF-APPLY-U10-noema-R20/unit-10.pdf --before-sha 67757ff522cf1b73e08d77ac50a28105bb3bb89647e8917dd7fd6507442524c5 --item U10-PDF-STAMP80-U10-noema-R20-item-1
    --before-file plans/job_instances/PDF-ASSEMBLE-U10-ravi-REG6/unit-10.pdf --allowed-pages all
- kind: sha_record
  path: plans/job_instances/PDF-APPLY-U10-noema-R20/record.txt
  check: python3 plans/core/jobs/asset_checks.py record-sha-full plans/job_instances/PDF-APPLY-U10-noema-R20/record.txt pdf_sha plans/job_instances/PDF-APPLY-U10-noema-R20/unit-10.pdf
- kind: scene_lines
  path: plans/job_instances/PDF-APPLY-U10-noema-R20/unit-10.pdf
  check: python3 plans/core/jobs/pdf_checks.py scene-lines plans/job_instances/PDF-APPLY-U10-noema-R20/unit-10.pdf --expect-ids-from plans/job_instances/PDF-SEGMENT-U10-ravi-PROD/segments.json
- kind: panel_map
  path: plans/job_instances/PDF-APPLY-U10-noema-R20/panel_map.json
  check: python3 -c 'import subprocess,sys; files=["plans/job_instances/PDF-SEG-IMAGE-U10S1-ravi-PROD/pages.json","plans/job_instances/PDF-SEG-IMAGE-U10S2-ravi-PROD/pages.json","plans/job_instances/PDF-SEG-IMAGE-U10S3-ravi-PROD/pages.json","plans/job_instances/PDF-SEG-IMAGE-U10S4-ravi-PROD/pages.json","plans/job_instances/PDF-SEG-IMAGE-U10S5-ravi-PROD/pages.json","plans/job_instances/PDF-SEG-IMAGE-U10S6-ravi-PROD/pages.json"];
    sys.exit(subprocess.call([sys.executable,"plans/core/jobs/pdf_checks.py","panel-map","plans/job_instances/PDF-APPLY-U10-noema-R20/panel_map.json","--segments","plans/job_instances/PDF-SEGMENT-U10-ravi-PROD/segments.json","--pages",",".join(files),"--pdf","plans/job_instances/PDF-APPLY-U10-noema-R20/unit-10.pdf","--map-name","panel_map.json","--record","plans/job_instances/PDF-APPLY-U10-noema-R20/record.txt"]))'
- kind: hq_note
  path: plans/job_instances/PDF-APPLY-U10-noema-R20.files/submit.md
  check: 'python3 plans/core/jobs/container_checks.py note plans/job_instances/PDF-APPLY-U10-noema-R20.files/submit.md --instance PDF-APPLY-U10-noema-R20 --keys result,verdict_ref,item_id --expect verdict_ref=plans/context/units/unit-10/HADI_FEEDBACK_PDF-STAMP80-U10-noema-R20.md,item_id=U10-PDF-STAMP80-U10-noema-R20-item-1
    && grep -qx "instance: PDF-APPLY-U10-noema-R20" plans/job_instances/PDF-APPLY-U10-noema-R20.files/submit.md && grep -Eq ''^result: ([A-Za-z]+ ){4,}[A-Za-z]+$'' plans/job_instances/PDF-APPLY-U10-noema-R20.files/submit.md'
git_schema: {}
written_by: Noema
instance_id: PDF-APPLY-U10-noema-R20
type_version: 7
lifecycle: INVALIDATED
held_on: 'PDF-STAMP80-U10-noema-R20 DONE (chain: PDF-FRESH-CHECK-U10-ravi-R21 + PDF-LEGIBILITY-U10-ravi-R22 on PDF-ASSEMBLE-U10-ravi-REG6 sha256 67757ff522cf1b73e08d77ac50a28105bb3bb89647e8917dd7fd6507442524c5
  -> STAMP80 packet -> Hadi stamp) writing plans/context/units/unit-10/HADI_FEEDBACK_PDF-STAMP80-U10-noema-R20.md; the first feedback item (item_id pinned in front matter) = item 1 in that file -- confirm/re-fill
  item_id and allowed_pages from it before claim; if Hadi''s verdict carries no feedback item, invalidate this round (no apply owed). No feedback exists yet; none is invented.'
objective: 'PDF-APPLY round R20 v7, noema side (accept_output false): apply the FIRST feedback item Hadi gives at PDF-STAMP80-U10-noema-R20 (verdict file plans/context/units/unit-10/HADI_FEEDBACK_PDF-STAMP80-U10-noema-R20.md)
  to the v15 blind V44 unit-10 assembled PDF plans/job_instances/PDF-ASSEMBLE-U10-ravi-REG6/unit-10.pdf (sha256 67757ff522cf1b73e08d77ac50a28105bb3bb89647e8917dd7fd6507442524c5); item_id pinned as item
  1 at stamp time per type, allowed_pages all until the stamp names pages; scene lines preserved against plans/job_instances/PDF-SEGMENT-U10-ravi-PROD/segments.json. Aspect: first APPLY on a REG6 (score-withheld)
  before PDF for unit-10. Same before PDF both sides.'
source:
- path: plans/job_instances/PDF-ASSEMBLE-U10-ravi-REG6/unit-10.pdf
  sha: fd4a51a1b14c03c5f89d958672882ff2b50d5523
- path: plans/job_instances/PDF-ASSEMBLE-U10-ravi-REG6/record.txt
  sha: d0da1c61509ef1ce4f5c6ce345de55b813671417
- path: plans/job_instances/PDF-SEGMENT-U10-ravi-PROD/segments.json
  sha: 18763a19995b606cddc1575562bf0c8c6fd9fe07
- path: plans/job_instances/PDF-SEG-IMAGE-U10S1-ravi-PROD/pages.json
  sha: 67367eb6e7f97353a391cc8d901d1816883af0d2
- path: plans/job_instances/PDF-SEG-IMAGE-U10S2-ravi-PROD/pages.json
  sha: e3cd8e93f9dc64de92fc31dcb932ca35348030eb
- path: plans/job_instances/PDF-SEG-IMAGE-U10S3-ravi-PROD/pages.json
  sha: e1a77c7f7d7a631bae03d9f7c2d3a5aba05be325
- path: plans/job_instances/PDF-SEG-IMAGE-U10S4-ravi-PROD/pages.json
  sha: ce0d0669c184b3e026890436efa8c1abbd46e662
- path: plans/job_instances/PDF-SEG-IMAGE-U10S5-ravi-PROD/pages.json
  sha: d8fcf85dbaf9c96367c44643e265adfaf60d4bea
- path: plans/job_instances/PDF-SEG-IMAGE-U10S6-ravi-PROD/pages.json
  sha: ba64f7113cde4a9fa7f414b9ae8b0d3a5fbffb66
- path: plans/context/STANDARDS.draft.json
  sha: 51d0bd7672cae558b47a8ee2b412b6fe8527f61f
scope:
  video: section-zero
  unit: unit-10
  segment: ''
  scene: ''
  beat: HADI-ITEM-PDF-STAMP80-U10-R20
target_files:
- plans/job_instances/PDF-APPLY-U10-noema-R20.md
- plans/job_instances/PDF-APPLY-U10-noema-R20/unit-10.pdf
- plans/job_instances/PDF-APPLY-U10-noema-R20/record.txt
- plans/job_instances/PDF-APPLY-U10-noema-R20/panel_map.json
- plans/job_instances/PDF-APPLY-U10-noema-R20.files/submit.md
target_paths: []
may_create_paths:
- plans/job_instances/PDF-APPLY-U10-noema-R20/unit-10.pdf
- plans/job_instances/PDF-APPLY-U10-noema-R20/record.txt
- plans/job_instances/PDF-APPLY-U10-noema-R20/panel_map.json
depends_on_instances:
- PDF-STAMP80-U10-noema-R20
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
hadi_exception: 'Hadi 2026-12-17 14:52 EST main chat: a batch with the same flaw is deleted and reminted from scratch, never repaired; remint of noema mintall1251 STAMP80/FINAL100 (pinned pre-ASSEMBLE-v15
  PDFs printing the maker score on page 1) on the v15 score-withheld REG6 PDF; Hadi 12:48/13:19 100 shared PDF-chain test jobs, exact producer dependencies'
lead_inbox: inbox_noema
input_space: unit unit-10; Hadi feedback item 1 of PDF-STAMP80-U10-noema-R20; before PDF-ASSEMBLE-U10-ravi-REG6 67757ff522cf v15 blind V44; upstream STAMP80 verdict + SEGMENT segments + SEG-IMAGE pages
  consumed
pdf_file: plans/job_instances/PDF-APPLY-U10-noema-R20/unit-10.pdf
record_file: plans/job_instances/PDF-APPLY-U10-noema-R20/record.txt
before_file: plans/job_instances/PDF-ASSEMBLE-U10-ravi-REG6/unit-10.pdf
before_sha: 67757ff522cf1b73e08d77ac50a28105bb3bb89647e8917dd7fd6507442524c5
allowed_pages: all
item_id: U10-PDF-STAMP80-U10-noema-R20-item-1
verdict_ref: plans/context/units/unit-10/HADI_FEEDBACK_PDF-STAMP80-U10-noema-R20.md
segments_file: plans/job_instances/PDF-SEGMENT-U10-ravi-PROD/segments.json
pages_files:
- plans/job_instances/PDF-SEG-IMAGE-U10S1-ravi-PROD/pages.json
- plans/job_instances/PDF-SEG-IMAGE-U10S2-ravi-PROD/pages.json
- plans/job_instances/PDF-SEG-IMAGE-U10S3-ravi-PROD/pages.json
- plans/job_instances/PDF-SEG-IMAGE-U10S4-ravi-PROD/pages.json
- plans/job_instances/PDF-SEG-IMAGE-U10S5-ravi-PROD/pages.json
- plans/job_instances/PDF-SEG-IMAGE-U10S6-ravi-PROD/pages.json
panel_map_file: plans/job_instances/PDF-APPLY-U10-noema-R20/panel_map.json
minted_by: ravi
hadi_verdict: false
maker_run: ''
held_minutes: 0
held_since: '2026-12-18T05:20:47+00:00'
input_sha: aa49a60ec7b9ad994d48cfb1f9e3bf6ff1a4e442
critique:
- pass: 1
  by: ravi-approve2
  at: '2026-12-17T22:13:05+00:00'
  verdict: clean
  note: 'pass1 ravi approve2: pinned v15 blind REG6 unit-10.pdf sha256 67757ff5 (cover score withheld, PatrickHand only), type current, deps exact (ASSEMBLE-U10-ravi-REG6 DONE, LEGIBILITY-U10-ravi-R22,
    FRESH-CHECK-U10-ravi-R21 on same sha; prev-unit story order in words, no clean STAMP80-U9 exists), no template residue (U11/U12 tokens 0), audit clean x2; replaces batch-flawed R5 deleted DEL-1711'
  side: ravi
- pass: 2
  by: noema-antistall1733
  at: '2026-12-17T22:49:50+00:00'
  verdict: flagged
  note: 'other-side critique noema flagged honest: pair identical input_sha aa49a60e, ASSEMBLE-U10-ravi-REG6 sha256 67757ff5 pin, side-named targets unit-10.pdf/record/panel_map per copy; deps targeted
    LEGIBILITY-U10-ravi-R22 DONE, FRESH-CHECK-U10-ravi-R21 SUBMITTED not DONE, STAMP80-U10 R20 pair HELD + Hadi feedback item not landed, item_id/allowed_pages confirm-before-claim in held_on, no feedback
    invented; stays HELD no readiness flip'
  side: noema
- pass: 3
  by: Context
  at: '2026-12-18T05:28:06+00:00'
  verdict: flagged
  note: 'Context 0026 pass3 fallback: audit HELD p2 clean exit0, sources 10/10 exist, pair ravi-R20 same sha 67757ff5, but dep PDF-STAMP80-U10-noema-R20 HELD, fresh-check R21 DONE done 0.786 raw<80, legibility
    R22 DONE pass fail_count0, HADI_FEEDBACK_PDF-STAMP80-U10-noema-R20.md absent; cannot run as minted until stamp chain live on raised sha and feedback lands, no feedback invented'
  side: ravi
  pass2_by_fallback: true
- pass: 4
  by: Production
  at: '2026-12-18T05:58:45+00:00'
  verdict: flagged
  note: 'Production 0057 pass4 fallback: audit HELD p3 clean exit0, 10/10 source pins hash-object match, before sha256 67757ff5 matches objective, scene-lines PASS, pair ravi-R20 HELD same chain, but dep
    PDF-STAMP80-U10-noema-R20 HELD, FRESH-CHECK R21 DONE done 0.786 raw<80, HADI_FEEDBACK_PDF-STAMP80-U10-noema-R20.md absent; cannot run as minted until stamp chain live on raised sha>=80 and Hadi feedback
    lands, no feedback invented; A-641 already covers remint/repin'
  side: ravi
  pass2_by_fallback: true
- pass: 5
  by: TestB
  at: '2026-12-18T06:36:50+00:00'
  verdict: flagged
  note: 'TestB 0134 pass5 fallback: audit HELD p4 clean exit0, 10/10 source pins hash-object match both copies, pair same input_sha aa49a60e, before sha256 67757ff5 matches objective; dep PDF-STAMP80-U10-noema-R20
    HELD, FRESH-CHECK R21 DONE done 0.786 raw<80 verified, HADI_FEEDBACK_PDF-STAMP80-U10-noema-R20.md absent (ravi copy too); cannot run as minted until stamp chain live on raised sha>=80 with Hadi feedback
    landed, no feedback invented; A-640/A-641 already cover remint/repin'
  side: ravi
  pass2_by_fallback: true
held_count: 2
history:
- 2026-12-17T22:12:46+00:00 PLANNED->HELD minted
- '2026-12-17T23:01:32+00:00 HELD->ESCALATED producer held twice: PDF-STAMP80-U10-noema-R20'
- '2026-12-18T05:20:47+00:00 ESCALATED->HELD PDF-STAMP80-U10-noema-R20 DONE (chain: PDF-FRESH-CHECK-U10-ravi-R21 + PDF-LEGIBILITY-U10-ravi-R22 on PDF-ASSEMBLE-U10-ravi-REG6 sha256 67757ff522cf1b73e08d77ac50a28105bb3bb89647e8917dd7fd6507442524c5
  -> STAMP80 packet -> Hadi stamp) writing plans/context/units/unit-10/HADI_FEEDBACK_PDF-STAMP80-U10-noema-R20.md; the first feedback item (item_id pinned in front matter) = item 1 in that file -- confirm/re-fill
  item_id and allowed_pages from it before claim; if Hadi''s verdict carries no feedback item, invalidate this round (no apply owed). No feedback exists yet; none is invented.'
- 2026-12-18T13:26:31+00:00 HELD->INVALIDATED upstream PDF-STAMP80-U10-noema-R20 invalidated
chain_strikes: 0
rehold_ack:
- PDF-STAMP80-U10-noema-R20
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
