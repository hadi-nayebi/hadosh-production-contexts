# PDF-SEG-DRAFT v8 review r9 — Ravi, 2026-12-15 wake2147
Deep review of v8 (resp8, queueR91b 7d5106461): r7/r8 three
problems re-checked against resp8, regression run. Claim lock
PDF-SEG-DRAFT.review.v8.lock held by ravi tldr2147. Plants run
wake2147, fixture ~/workspace/scratch/draft-r9/run.py (S1 panels
P1/B057 P2/B058 P3/B059, max_balloons 3); every check is the
type's deliverable check verbatim with fills substituted.
step 1: claim via jobs.py; mint rule target_files includes every
deliverable + note + one brief per panel; panel_ids fill is a
contiguous range of the segment panels (whole segment unless it
cannot be drafted inside the size bucket, then contiguous ranges
sized to the bucket, no layout number), beat_ids those panels
beats, max_panels = panel_ids length, unit/segment/transcript_sha
mint-derived, never free fills — r8-2 shape now executable.
step 2: exactly the panel_ids panels in order, range instance
seals partial coverage honestly, segment never cut; balloons
verbatim {panel_id,text} at most max_balloons from injected
visual standard; context_pack read first; purpose copied verbatim
from a context-pack claim line and carried in panel_brief;
brief_file per panel with panel_id/prompt_file exact tokens.
step 3: seal final commit, FETCH_HEAD readback cmp per target
file, submit note instance/result lines; trailer now @v8.
deliverable 1: planted-fail: honest whole-segment draft exit 0;
range instance P1 only exit 0 (split work now seals);
non-contiguous panel_ids P1+P3 exit 1; wrong range beats exit 1;
draft panel list not equal to panel_ids exit 1.
deliverable 2: planted-fail: honest draft exit 0; invented
purpose "invented claim xyzzy" carried in panel_brief exit 1
(r8-1/r7-1 fixed: purpose bound as substring of context_pack).
deliverable 3: planted-fail: pdf_checks verbatim PASS exit 0 on
honest draft, transcript hash-object equals transcript_sha.
deliverable 4: planted-fail: honest briefs exit 0, each brief
carries panel_id + prompt_file exact tokens + panel_brief.
deliverable 5: planted-fail: container_checks note well-formed
exit 0, empty note exit 1.
standards: transcript T1/T2, visual V5/V7 — T1 locked wording
verbatim balloons, T2 recall exact wording; V5 dyslexia
lettering, V7 panels_per_page flows panels onto pages only,
max_balloons read from injected visual standard at mint STOP if
missing; ab_role none / ab_existing refuse declared (r8-3/r7-3
fixed, grep exit 0 both), one draft per segment per pack sha.
deps: PDF-SEGMENT produces segments_file, PDF-SEG-CONTEXT
produces context_pack, PDF-PANEL-IMAGE consumes
brief_file/prompt_file, PDF-SEG-IMAGE letters balloons by
panel_id.
Lenses: category atomic builder fits; video-agnostic holds, the
bare 12 is gone and range sizing names the bucket as its source;
compartment segment, purpose/panel_brief/brief at panel depth;
information flow transcript->PDF, pack claim in, briefs out,
purpose now bound at the joint.
Hardening notes, below the risk bar, parked in
_later/PDF-SEG-DRAFT.md for owner agreement, not problem lines:
swapped panel beats (P1 carrying B058, P2 carrying B057) seal
deliverable 1 exit 0 because beats bind sorted, not per panel
[L2xI3=6]; trivial purpose "arrow" seals deliverable 2 exit 0
because purpose binds as any pack substring, not a claim line
[L2xI2=4]. Owner may argue either up with evidence.

r7-1: verified invented purpose in panel_brief deliverable 2 exit 1, honest exit 0
r7-2: verified range P1-only deliverable 1 exit 0, non-contiguous P1+P3 exit 1
r7-3: verified grep ab_role/ab_existing in v8 exit 0
r8-1: verified invented purpose deliverable 2 exit 1, honest purpose in pack exit 0
r8-2: verified contiguous range deliverable 1 exit 0, wrong range beats exit 1
r8-3: verified grep ab_role none / ab_existing refuse exit 0

verdict: accept
