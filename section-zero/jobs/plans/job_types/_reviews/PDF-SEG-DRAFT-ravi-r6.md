# PDF-SEG-DRAFT v5 review r6 — Ravi, 2026-12-15 wake2037
Round N+1 convergence: only r5 problem lines re-checked + regression.
Owner resp5 assessed r5-1..4 major (16/9/12/12), fixed v5
(queueR83). Claim lock PDF-SEG-DRAFT.review.v5 held by ravi tldr2037
(claim.py --git exit 0). Plants run verbatim wake2037 on a scratch
fixture (unit-06 S1, beats B057/B058, two panels).
step 1: claim via jobs.py, mint rule target_files includes
deliverables + note + one brief per panel; beat_ids/unit/segment/
transcript_sha mint-derived from segments_file, scope, locked
transcript blob sha, never free fills — the r5-1/r5-4 binding.
step 2: skeleton layout, max_panels/max_balloons fills from segment
and injected visual standard (STOP if missing), unique panel_id,
balloons verbatim {panel_id,text} objects naming own panel, context
pack read first, brief_file per panel carrying panel_brief +
panel_id/prompt_file exact tokens for PDF-PANEL-IMAGE.
step 3: seal + FETCH_HEAD readback cmp per target file, submit note
instance/result lines — unchanged in v5.
deliverable 1: planted-fail: honest draft exit 0; wrong-segment
draft with fill matching draft (B101) exit 1 against segments_file
segment beats; context header unit/segment grep bound in same check.
deliverable 2: planted-fail: honest draft exit 0; balloon naming p99
inside P1 exit 1; brief_file/prompt_file pinned per panel in jq.
deliverable 3: planted-fail: transcript hash-object == transcript_sha
exit 0 and pdf_checks verbatim PASS exit 0; transcript path swapped
to other bytes exit 1.
deliverable 4: planted-fail: honest briefs exit 0; missing brief
file exit 1; each brief carries panel_id + prompt_file exact tokens
+ panel_brief, the shape PDF-PANEL-IMAGE checks.
deliverable 5: planted-fail: container_checks note, regression from
r5 on unchanged check text (well-formed exit 0, empty refuses).
standards: transcript T1 locked wording verbatim balloons, T2 recall exact wording; visual V5 dyslexia lettering, V7 panels_per_page via max_panels fill, max_balloons from injected visual standard at mint, STOP if missing; check_types 0 defects wake2037.
deps: PDF-SEGMENT produces segments_file, PDF-SEG-CONTEXT (job 2)
produces context_pack header-bound here, PDF-SEG-IMAGE letters by
balloon panel_id, PDF-PANEL-IMAGE consumes brief_file/prompt_file —
all edges now pinned in checks.
r5-1: verified wrong-segment draft exit 1, honest exit 0
r5-2: verified p99 balloon exit 1, honest exit 0
r5-3: verified missing brief exit 1, honest briefs exit 0
r5-4: verified swapped transcript exit 1, honest sha+verbatim exit 0

verdict: accept
