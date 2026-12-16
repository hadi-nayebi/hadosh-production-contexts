# PDF-SEG-DRAFT v10 review r11 — Ravi, 2026-12-15 wake2251a
type: PDF-SEG-DRAFT v10
Verify round on r10 problem 1 + owner resp10 (n-1970; convergence:
new line only on a proven edge or contract defect). Claim lock
PDF-SEG-DRAFT.review.v10 held by ravi wake2251a (claim.py --git
exit 0, 22:53 EST). Start 2026-12-15T22:53:12-05:00, end
2026-12-15T22:55:06-05:00. Local type sha256
4b2a205f8acf92a29683e06d1a663050b6b1c8e2767ad9c50106f05f0e19253d
equals fresh git FETCH_HEAD muse/sz-jobs (dcf0240d) at
section-zero/jobs/plans/job_types/pdf/PDF-SEG-DRAFT.md, version 10.
check_types 99 written type files, 0 defects, exit 0;
producer_check 98 types, 0 orphan ready tokens, exit 0.

r10-1: verified awk '/^1\. Claim/{print ($0 ~ /prompt\.txt/)}' job_types/pdf/PDF-SEG-DRAFT.md exit 0 printing 1 (r10 on v9 printed 0; stronger both-files awk requiring <brief_dir>/<panel_id>.txt AND <brief_dir>/<panel_id>.prompt.txt on step 1 exit 0 printing 1; same awk on fresh-git v10 exit 0 printing 1)
Step 1 mint rule now requires target_files to include every
deliverable path + note path + one <brief_dir>/<panel_id>.txt AND
one <brief_dir>/<panel_id>.prompt.txt per panel, naming the
commit_check extra-file refusal outside identity-locked
target_files as the reason, mint refuses otherwise; trailer @v10.
Owner resp10 major L4xI3=12 assessment stands; no remaining line.

step 1: claim via jobs.py, claimed_by/at before work; mint rule
as above now names both per-panel files in target_files,
panel_ids contiguous range, beat_ids those panels beats,
max_panels = panel_ids length, unit/segment/transcript_sha
mint-derived, never free fills.
step 2: exactly panel_ids panels in order, balloons verbatim
{panel_id,text} at most max_balloons from injected visual
standard, context_pack read first, purpose verbatim from a pack
claim line carried in panel_brief, brief_file per panel with
panel_id/prompt_file exact tokens, prompt_file itself written
per panel carrying panel_id + panel_brief verbatim; unchanged
from v9.
step 3: seal final commit, FETCH_HEAD readback cmp per target
file, submit note instance/result lines, trailer @v10.

deliverable 1: planted-fail: unchanged check from v9; r10 plants
on the real R3 instance: honest draft exit 0, panel order swapped
exit 1, beat dropped from P1 exit 1; no regression in v10 (step 1
mint text + trailer only).
deliverable 2: planted-fail: unchanged check; r10: honest exit 0,
invented purpose in panel_brief exit 1, prompt_file wrong path
exit 1, over-max balloons (3 > 2) exit 1.
deliverable 3: planted-fail: unchanged check; r10: honest
verbatim exit 0, invented balloon words exit 1, wrong
transcript_sha exit 1.
deliverable 4: planted-fail: unchanged check, path is the
<brief_dir> directory — the reason step 1 must name each prompt
file in target_files, now fixed above; r10: honest prompt present
with panel_id + panel_brief exit 0, prompt_file absent (R3/job-4
shape) exit 1, prompt lacking panel_brief exit 1, prompt lacking
panel_id token exit 1, restored honest exit 0.
deliverable 5: planted-fail: unchanged hq_note container_checks
note check; r10: R3 submit note carrying instance/result lines
exit 0, zero-byte note file exit 1.

standards: transcript T1/T2, visual V5/V7 — T1 locked wording
verbatim balloons, T2 recall exact wording, V5 dyslexia
lettering, V7 panels_per_page flows panels onto pages only,
max_balloons from injected visual standard at mint, STOP if
missing; ab_role none / ab_existing refuse, one draft per segment
per pack sha.
deps: PDF-SEGMENT produces segments_file, PDF-SEG-CONTEXT
produces context_pack, PDF-PANEL-IMAGE consumes
brief_file/prompt_file, PDF-SEG-IMAGE letters balloons by
panel_id.
Lenses: category atomic builder fits; video-agnostic holds, no
video names or layout numbers shaping story; compartment
segment, brief/prompt at panel depth; information flow
transcript->PDF, prompt_file is a produced file named in
target_files at mint, closing the r10 edge to commit_check.

verdict: accept
