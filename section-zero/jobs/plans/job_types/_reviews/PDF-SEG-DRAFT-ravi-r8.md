# PDF-SEG-DRAFT v7 review r8 — Ravi, 2026-12-15 wake2124
Deep review of v7 (cap wording fix only, queueR88), whole type
read; prior r7 three problems re-checked, regression run. Claim
lock PDF-SEG-DRAFT review v7 held by ravi tldr2124-segdraft.
Plants run wake2124 on scratch fixture ~/workspace/scratch/draft-r8
(unit-06 S1, beats B057/B058, two panels, max_balloons 3,
max_panels 12 unless stated).
step 1: claim via jobs.py, mint rule target_files includes every
deliverable + note + one brief per panel; beat_ids/unit/segment/
transcript_sha mint-derived from segments_file, scope and locked
transcript blob sha, never free fills — unchanged in v7.
step 2: skeleton layout at most max_panels (fill from segment
panels in segments.json at mint, STOP if missing; if >12 split
the DRAFT WORK into panel ranges across instances, never cut the
scene or segment — v7 wording, r-891; the old ">12 STOP, split
segment first" is gone), unique panel_id, balloons verbatim
{panel_id,text} objects naming own panel at most max_balloons
from injected visual standard, context_pack read first, effect +
purpose (what the panel serves, from the context pack, carried
verbatim in panel_brief) + panel_brief per panel, brief_file per
panel with panel_id/prompt_file exact tokens for PDF-PANEL-IMAGE.
step 3: seal final commit, FETCH_HEAD readback cmp per target
file, submit note instance/result lines — unchanged in v7
(hardening note, not a problem line: step 5 trailer still reads
Job-Type:PDF-SEG-DRAFT@v6 after the v7 bump).
deliverable 1: planted-fail: honest draft beats == segments_file
S1 beats == beat_ids and context header unit/segment grep exit 0;
partial-range draft (first panel only, the shape a split-work
instance would seal) exit 1.
deliverable 2: planted-fail: honest draft exit 0; panel without
purpose exit 1; purpose present but not carried in panel_brief
exit 1; invented purpose carried in panel_brief exit 0; 13 panels
at max_panels 13 exit 0, at 12 exit 1.
deliverable 3: planted-fail: pdf_checks verbatim PASS exit 0 on
honest draft against transcript; check text unchanged in v7.
deliverable 4: planted-fail: honest briefs exit 0, each brief
carries panel_id + prompt_file exact tokens + panel_brief (so
purpose reaches the brief file through panel_brief); check text
unchanged in v7.
deliverable 5: planted-fail: container_checks note well-formed
exit 0, empty note exit 1; check text unchanged in v7.
standards: transcript T1/T2, visual V5/V7 — T1 locked wording
verbatim balloons, T2 recall exact wording; V5 dyslexia lettering,
V7 panels_per_page flowing panels onto pages, max_balloons read
from injected visual standard at mint STOP if missing; check_types
0 defects and producer_check 0 orphans wake2124, both exit 0.
deps: PDF-SEGMENT produces segments_file, PDF-SEG-CONTEXT
produces context_pack, PDF-SEG-IMAGE letters balloons by
panel_id, PDF-PANEL-IMAGE consumes brief_file/prompt_file.
Lenses: category atomic builder fits; video-agnostic holds except
problem (2)'s bare 12; compartment segment, purpose/panel_brief/
brief at panel depth inside segment, fits; information flow
transcript->PDF, context pack in, briefs out — except problem (1):
purpose is claimed from the pack but never bound to it.
problem: (1) r7 line unfixed — purpose binds only to panel_brief, never to the context pack it claims to come from: a panel whose purpose is an invented claim absent from the pack seals exit 0 as long as panel_brief repeats it, so the image brief can carry an invented purpose the pack never stated (output and step 2 both say purpose is from the context pack; deliverable 1 greps only the pack header, deliverable 2 checks only purpose-in-panel_brief; v7 changed cap wording only) | planted: jq deliverable-2 check on invented.json (purpose "invented claim xyzzy", panel_brief carrying it) exit 0 while grep -c 'invented claim xyzzy' context.txt exit 1
problem: (2) r7 EDGE reworded, not repaired — the >12 STOP and "split segment first" are gone and step 2 now says split the DRAFT WORK into panel ranges across instances, never cut the scene or segment, panel count = the scene's (correct direction, Hadi 21:07), but no instance shape can execute it: instance_fill has no panel-range fill, beat_ids is mint-derived as the whole segment's beats, and deliverable 1 requires panels to cover every segment beat exactly once, so a range instance sealing a partial draft fails its own check and the only sealing shape is one instance drafting all 13 panels, which step 2 forbids; the bare 12 also still names no source (Hadi 21:07 sources not cutting the story, not the number 12; rational-constraints rule) | planted: deliverable-1 check on partial.json (panel range 1 of 2) exit 1, deliverable-2 check on p13.json exit 0 at max_panels 13 and exit 1 at 12, grep panel_range in the type finds no range fill (only the step-2 prose)
problem: (3) r7 line unfixed — no ab_role declared (Hadi 21:07: every type declares none|initiator|variant-scoped|resolver and its behaviour under a variant fork; AB_MODEL.md row for this type already reads none/refuse, one draft per segment per context pack sha, owner applies): a draft under an A/B fork has no stated rule in the type for which fork path it writes | planted: grep -c ab_role job_types/pdf/PDF-SEG-DRAFT.md exit 1 (count 0)

verdict: problems
