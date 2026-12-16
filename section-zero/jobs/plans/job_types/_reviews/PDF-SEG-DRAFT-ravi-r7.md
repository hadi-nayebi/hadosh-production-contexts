# PDF-SEG-DRAFT v6 review r7 — Ravi, 2026-12-15 wake2118
Deep review of v6 (purpose per panel, job-3 finding r-889), whole
type read; prior r6/resp5 and n-1951 read. Claim lock
PDF-SEG-DRAFT.review.v6 held by ravi tldr2118-draft. Plants run
wake2118 on scratch fixture ~/workspace/scratch/draft-r7 (unit-06
S1, beats B057/B058, two panels, max_balloons 3, max_panels 12).
step 1: claim via jobs.py, mint rule target_files includes every
deliverable + note + one brief per panel; beat_ids/unit/segment/
transcript_sha mint-derived from segments_file, scope and locked
transcript blob sha, never free fills — unchanged in v6.
step 2: skeleton layout at most max_panels (STOP if missing or
>12), unique panel_id, balloons verbatim {panel_id,text} objects
naming own panel at most max_balloons from injected visual
standard, context_pack read first, effect + purpose (what the
panel serves, from the context pack, carried verbatim in
panel_brief) + panel_brief per panel, brief_file per panel with
panel_id/prompt_file exact tokens for PDF-PANEL-IMAGE.
step 3: seal final commit, FETCH_HEAD readback cmp per target
file, submit note instance/result lines — unchanged in v6.
deliverable 1: planted-fail: honest draft beats == segments_file
S1 beats == beat_ids and context header unit/segment grep exit 0;
wrong-segment draft refused in r6, check text unchanged in v6.
deliverable 2: planted-fail: honest draft exit 0; panel without
purpose exit 1; purpose present but not carried in panel_brief
exit 1; 13 panels at max_panels 13 exit 0, at 12 exit 1.
deliverable 3: planted-fail: transcript hash-object ==
transcript_sha and pdf_checks verbatim PASS exit 0; swapped
transcript bytes refused in r6, check text unchanged in v6.
deliverable 4: planted-fail: honest briefs exit 0, each brief
carries panel_id + prompt_file exact tokens + panel_brief (so
purpose reaches the brief file through panel_brief); missing
brief refused in r6, check text unchanged in v6.
deliverable 5: planted-fail: container_checks note well-formed
exit 0, empty note refuses (r5/r6 regression, text unchanged).
standards: transcript T1/T2, visual V5/V7 — T1 locked wording
verbatim balloons, T2 recall exact wording; V5 dyslexia lettering, V7
panels_per_page flowing panels onto pages, max_balloons read from
injected visual standard at mint STOP if missing; check_types
0 defects and producer_check 0 orphans wake2118, both exit 0.
deps: PDF-SEGMENT produces segments_file, PDF-SEG-CONTEXT
produces context_pack, PDF-SEG-IMAGE letters balloons by
panel_id, PDF-PANEL-IMAGE consumes brief_file/prompt_file.
Lenses: category atomic builder fits; video-agnostic holds except
problem (2)'s bare 12; compartment segment, purpose/panel_brief/
brief at panel depth inside segment, fits; information flow
transcript->PDF, context pack in, briefs out — except problem (1):
purpose is claimed from the pack but never bound to it.
problem: (1) purpose binds only to panel_brief, never to the context pack it claims to come from: a panel whose purpose is an invented claim absent from the pack seals exit 0 as long as panel_brief repeats it, so the image brief can carry an invented purpose the pack never stated (output and step 2 both say purpose is from the context pack; deliverable 1 greps only the pack header, deliverable 2 checks only purpose-in-panel_brief) | planted: jq deliverable-2 check on invented.json (purpose "invented claim xyzzy", panel_brief carrying it) exit 0 while grep -c 'invented claim xyzzy' context.txt exit 1
problem: (2) EDGE deadlock with PDF-SEGMENT v14 (n-1951): v14 seals a segment with as many panels as the scene needs (no cap, Hadi 21:07 layout never shapes story), but step 2 STOPs max_panels >12 "split segment first" and neither type names a re-split path, so a 13-panel segment is un-draftable and un-repairable; the bare 12 is also an arbitrary layout number with no named source (rational-constraints rule) | planted: jq deliverable-2 check on p13.json exit 0 at max_panels 13 and exit 1 at max_panels 12, while step 2 STOPs the mint fill 13 before any draft exists
problem: (3) no ab_role declared (Hadi 21:07: every type declares none|initiator|variant-scoped|resolver and its behaviour under a variant fork; AB_MODEL.md row for this type exists, owner applies): a draft under an A/B fork has no stated rule for which fork path it writes | planted: grep -c ab_role job_types/pdf/PDF-SEG-DRAFT.md exit 1

verdict: problems
