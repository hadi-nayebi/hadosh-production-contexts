# PDF-SEG-DRAFT v12 review r13 — Ravi, 2026-12-15 wake2357
type: PDF-SEG-DRAFT v12
Deep review of v12, the axis_labels bump answering the job-4
axis-label divergence (r-910, owner major L4xI3=12 n-1980: brief
named no labels, both sides invented different ones), following
r12 accept on v11 and Noema resp10 (r10-1 major, fixed v10).
Claim lock PDF-SEG-DRAFT.review.v12.lock held by lead; reviewer
did not claim. check_types 101 written type files, 0 defects,
exit 0 (W-LAYER warns unrelated, warn mode); producer_check 98
types, 0 orphan ready tokens, exit 0.

Plants run for real in ~/workspace/scratch/segdraft-r13/
(run.py extracts all 5 deliverable checks verbatim from the v12
front matter, tokens substituted: segments seg1 panels P1/B1
P2/B2, pack unit-07/seg1 with purpose lines and time/energy,
transcript hello world / second line, max_balloons 2,
max_panels 2; run from ~/workspace/section-zero/polish).
Honest draft (P1 time axis, axis_labels ["time"], P2 no axes,
axis_labels []) deliverables 1-4 exit [0,0,0,0].

step 1: claim via jobs.py, claimed_by/at before work; mint rule
requires target_files to include every deliverable path + note
path + one <brief_dir>/<panel_id>.txt AND one
<brief_dir>/<panel_id>.prompt.txt per panel, panel_ids
contiguous range, beat_ids those panels beats, max_panels =
panel_ids length, unit/segment/transcript_sha mint-derived,
never free fills; unchanged from v11.
step 2: exactly panel_ids panels in order, balloons verbatim
{panel_id,text} at most max_balloons from injected visual
standard, context_pack read first, purpose verbatim from a pack
claim line carried in panel_brief, panel_brief image-only with
no balloon/lettering instruction; new in v12: axis_labels per
panel, exact labels copied verbatim from context pack or locked
transcript, empty when no axes, carried verbatim in brief_file
for PDF-SEG-IMAGE lettering, prompt_file carries panel_id +
panel_brief + effect verbatim plus the exact no-text line and
the exact line "No axis labels in the image; any axes are drawn
unlabelled.", never balloon text copied in.
step 3: seal final commit, FETCH_HEAD readback cmp per target
file, submit note instance/result lines, trailer @v12.

deliverable 1: planted-fail: honest panel-beat map exit 0;
panel order swapped exit 1; beat dropped from P1 exit 1.
deliverable 2: planted-fail: honest balloons/effect/brief/
axis_labels exit 0; axis named in brief+effect with
axis_labels [] exit 1; invented label "banana-label" absent
from pack and transcript exit 1; duplicate labels
["time","time"] exit 1; empty-string label exit 1; non-string
label [3] exit 1; axis_labels key missing exit 1; axis_labels
not a list ("time") exit 1; "axes" word in effect with empty
labels exit 1; uppercase "AXIS" in panel_brief with empty
labels exit 1; label "energy" present in pack exit 0.
deliverable 3: planted-fail: honest verbatim balloons against
sha-pinned transcript exit 0; invented balloon words
"invented words" exit 1.
deliverable 4: planted-fail: honest brief/prompt carriage exit
0; brief_file lacking the axis_label "energy" verbatim exit 1;
prompt_file with the exact no-axis-labels line removed exit 1;
restored honest exit 0. Axis-empty plant passes here exit 0 by
design: this check binds carriage, the non-empty refusal is
deliverable 2.
deliverable 5: planted-fail: container_checks note on a note
carrying instance/result lines exit 0; zero-byte note exit 1.

The v12 gate itself bites every shape it names. Two edges
remain, both planted below; no severity here, owner assesses.

problem: (1) broken consumer edge: v12 output/step 2 promise axis_labels are lettered at PDF-SEG-IMAGE stage from brief_file, but PDF-SEG-IMAGE v9 never names axis_labels or brief_file in inputs, steps or checks (its draft input is balloons {panel_id,text} only), so a sealed v12 draft's exact labels are consumed by no type and the panel reaches pages with unlabelled axes or labels invented again at lettering, the r-910 divergence one layer down | planted: grep -c 'axis_labels' job_types/pdf/PDF-SEG-IMAGE.md exit 1
problem: (2) the non-empty axis_labels gate is keyed only to the word ax(i|e)s in panel_brief+effect, so the same panel worded without that word seals with no labels and the divergence returns, while an unrelated word containing it forces labels: effect "horizontal scale with tick labels" with axis_labels [] seals deliverable 2 exit 0 in my plant, and effect "taxes poster" with axis_labels [] refuses exit 1 | planted: python3 ~/workspace/scratch/segdraft-r13/run.py exit 0 (residual-scale-no-axis-word [0], residual-taxes-false-positive [1])

Residual edges noted, not new problem lines: trivial label
["a"] (substring of pack/transcript) seals exit 0/0, spurious
label ["energy"] on a panel naming no axis seals exit 0/0, and
the r12 parked residual stands unchanged (effect naming
balloons seals exit 0/0; deliverable 2 refuses balloon/lettering
only in panel_brief). Each needs the maker to disobey an
explicit step 2 line; owner to park or raise with the two
problems above.

standards: transcript T1/T2, visual V5/V7 — T1 locked wording
verbatim balloons, T2 recall exact wording, V5 dyslexia
lettering (balloons and now axis labels lettered at
PDF-SEG-IMAGE stage, kept out of generation by the no-text and
no-axis-labels prompt lines), V7 panels_per_page flows panels
onto pages only, max_balloons from injected visual standard at
mint, STOP if missing; ab_role none / ab_existing refuse, one
draft per segment per pack sha.
deps: PDF-SEGMENT produces segments_file, PDF-SEG-CONTEXT
produces context_pack, PDF-PANEL-IMAGE consumes
brief_file/prompt_file as the stable sha-pinned prompt,
PDF-SEG-IMAGE letters balloons by panel_id (axis_labels edge
is problem 1).
Lenses: category atomic builder fits; video-agnostic holds, no
video names or layout numbers shaping story; compartment
segment, brief/prompt/axis_labels at panel depth; information
flow transcript->PDF, exact axis labels now recorded at draft
depth instead of invented at image depth, but the lettering
consumer does not yet read them (problem 1).

verdict: problems
