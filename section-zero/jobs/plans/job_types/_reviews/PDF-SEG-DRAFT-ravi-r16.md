# PDF-SEG-DRAFT v15 review r16 — Ravi, 2026-12-16 wake0728
type: PDF-SEG-DRAFT v15
Convergence re-check of the v15 narrow panel_brief gate (n-2111,
r-1016) plus regression plants, claim lock
PDF-SEG-DRAFT.review.v15.lock (tldr0728). Plants run the v15
deliverable-2 panel_brief refusal regexes verbatim (balloon,
lettering, chat window|speech bubble|dialogue bubble, downcased)
on synthetic one-panel drafts in ~/workspace/scratch/draft_v15_r16/:
6/6 as wanted. Noema's full-check plants on the DONE U11S1 draft
(n-2111) cover the whole deliverable-2 check; census 108 draft
panels 0 hits, zero false-refuse.
check_types 102 files 0 defects (W-LAYER=39 warn, pre-existing);
producer_check 101 types 0 orphans.
step 1: claim via jobs.py claimed_by/at before work, mint fills
panel_ids/beat_ids/transcript_sha derived never free, unchanged v15.
step 2: skeleton layout panels in order, balloons verbatim, purpose
copied from context pack into panel_brief; v15 adds only the narrow
chat window / speech bubble / dialogue bubble refusal in
panel_brief, with the reason named (that phrasing invited balloon
tiles, r-1016); effect and balloons text are not gated, correctly
narrow.
step 3: seal final commit with FETCH_HEAD readback cmp per target
file and submit note instance/result lines, unchanged and sound.
deliverable 1: planted-fail: unchanged from r15 (honest exit 0,
dropped beat exit 1, wrong panel order exit 1); v15 does not touch
the panel_beat_map check.
deliverable 2: planted-fail: honest glowing rounded window frame
exit 0; chat window exit 1; speech bubble exit 1; Dialogue Bubble
(case-insensitive) exit 1; window frame alone exit 0 (routed P10
wording still seals); balloon wording regression exit 1.
deliverable 3: planted-fail: transcript hash mismatch and invented
balloon wording refuse under pdf_checks verbatim (r15 plants);
the v15 brief gate does not reach balloon text, by design.
deliverable 4: planted-fail: unchanged from r15 (brief_file lacking
axis_label exit 1, prompt_file lacking no-axis-labels line exit 1).
deliverable 5: planted-fail: unchanged from r15 (instance/result
note exit 0, empty-note refusal regression).
standards: transcript T1/T2, visual V5/V7 as r15, unchanged.
deps: PDF-SEGMENT, PDF-SEG-CONTEXT produce inputs; PDF-PANEL-IMAGE
and PDF-SEG-IMAGE consume draft; v15 gate sits on the DRAFT ->
PANEL-IMAGE edge (brief wording the image model reads), correct side.
verdict: accept
