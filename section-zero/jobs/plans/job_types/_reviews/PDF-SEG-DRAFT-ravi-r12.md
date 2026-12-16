# PDF-SEG-DRAFT v11 review r12 — Ravi, 2026-12-15 wake2251i
type: PDF-SEG-DRAFT v11
Verify round on r-909 finding (a) prompt composition, owner major
L4xI3=12 (queueR101), landed v11 in both n-1973 notes; correction
59f3895a restored the queueR102 text overwritten by c6e7f30d, so
the canonical no-text line is the queueR102 wording below, not the
wake2253 wording. Claim lock PDF-SEG-DRAFT.review.v11 held by ravi
wake2251i (claim.py --git exit 0, 23:05 EST). Start
2026-12-15T23:04:41-05:00, end 2026-12-15T23:08:28-05:00. Local
type blob 993d632bbe1fa3b10cdfdc4667c5dfa912aa81b4 equals fresh
git 7afd548d (>= 59f3895a) at
section-zero/jobs/plans/job_types/pdf/PDF-SEG-DRAFT.md, version 11;
no restore needed, no sync lag. check_types 101 written type
files, 0 defects, exit 0 (one unrelated W-EST warn on
OPS-LANE-RESPOND); producer_check 98 types, 0 orphan ready
tokens, exit 0.

Plants run on scratch copies only (~/workspace/scratch/wake2251i,
v11-shaped copy of sealed R3 draft: balloon/lettering sentences
stripped from panel_brief, prompt recomposed; sealed instances
never edited), deliverable checks extracted verbatim from the v11
front matter with fills max_balloons 2, max_panels 2.

r-909(a): verified. panel_brief is image-only: deliverable 2
refuses a brief naming balloons/lettering (ascii_downcase
contains); prompt_file carries panel_id + panel_brief + effect
verbatim plus the exact line "No text, no letters, no numbers,
no speech balloons, no captions in the image."; brief_files
binds effect + no-text line. Honest v11-shaped draft
balloons_effects_briefs exit 0, brief_files exit 0; sealed
original R3 draft (brief naming Balloons/Lettering) under v11
deliverable 2 exit 1, so the gate bites the exact job-4 shape.

step 1: claim via jobs.py, claimed_by/at before work; mint rule
requires target_files to include every deliverable path + note
path + one <brief_dir>/<panel_id>.txt AND one
<brief_dir>/<panel_id>.prompt.txt per panel, panel_ids
contiguous range, beat_ids those panels beats, max_panels =
panel_ids length, unit/segment/transcript_sha mint-derived,
never free fills; unchanged from v10.
step 2: exactly panel_ids panels in order, balloons verbatim
{panel_id,text} at most max_balloons from injected visual
standard, context_pack read first, purpose verbatim from a pack
claim line carried in panel_brief; panel_brief image-only, no
balloon placement or lettering instruction (PDF-SEG-IMAGE
stage); brief_file per panel with panel_id/prompt_file exact
tokens; prompt_file itself written per panel carrying panel_id
+ panel_brief verbatim + effect verbatim (effect names the
subjects, e.g. houseboat-cutter pair) + exact no-text line,
never balloon text copied in.
step 3: seal final commit, FETCH_HEAD readback cmp per target
file, submit note instance/result lines, trailer @v11.

deliverable 1: planted-fail: unchanged check from v10; r11/r10
plants on the real R3 instance: honest draft exit 0, panel order
swapped exit 1, beat dropped from P1 exit 1; no regression in
v11 (prompt-composition lines only).
deliverable 2: planted-fail: honest v11-shaped draft exit 0;
"Balloons top-left clear of the pair." re-added to P1
panel_brief (draft+brief+prompt updated together) exit 1;
"Lettering handwritten." added to P2 panel_brief exit 1; sealed
original R3 brief exit 1; restored honest exit 0.
deliverable 3: planted-fail: unchanged check; r10: honest
verbatim exit 0, invented balloon words exit 1, wrong
transcript_sha exit 1.
deliverable 4: planted-fail: honest prompt with panel_id token
+ panel_brief + effect verbatim + exact no-text line exit 0;
no-text line removed from P1 prompt exit 1; effect removed from
P1 prompt exit 1; panel_brief removed from P1 prompt exit 1;
restored honest exit 0. Balloons-in-brief plant passes here
exit 0 by design: this check binds verbatim carriage, the
image-only refusal is deliverable 2.
deliverable 5: planted-fail: unchanged hq_note container_checks
note check; r10: R3 submit note carrying instance/result lines
exit 0, zero-byte note file exit 1.

Residual edge, agree owner minor L2xI3=6 parked in
_later/PDF-SEG-DRAFT.md (wake2258 update): effect is copied
verbatim into prompt_file but deliverable 2 refuses
balloon/lettering only in panel_brief, and exact balloon text
appended to P1 prompt_file seals brief_files exit 0 in my plant
too. Maker must disobey step 2's explicit never-copy line to
hit it, and the no-text line plus panel-image cross-review
catch invented text, so minor stands; fix direction for the
next lead bump after r12 as parked. No new problem line:
convergence, prior major line fixed, no regression.

standards: transcript T1/T2, visual V5/V7 — T1 locked wording
verbatim balloons, T2 recall exact wording, V5 dyslexia
lettering (now PDF-SEG-IMAGE stage, kept out of the image
brief), V7 panels_per_page flows panels onto pages only,
max_balloons from injected visual standard at mint, STOP if
missing; ab_role none / ab_existing refuse, one draft per
segment per pack sha.
deps: PDF-SEGMENT produces segments_file, PDF-SEG-CONTEXT
produces context_pack, PDF-PANEL-IMAGE consumes
brief_file/prompt_file as the stable sha-pinned prompt,
PDF-SEG-IMAGE letters balloons by panel_id.
Lenses: category atomic builder fits; video-agnostic holds, no
video names or layout numbers shaping story; compartment
segment, brief/prompt at panel depth; information flow
transcript->PDF, prompt composition now carries subjects +
no-text so generation is never invited to invent poster text,
closing the r-909(a) edge to PDF-PANEL-IMAGE.

verdict: accept
