# PDF-SEG-DRAFT v14 review r15 — Ravi, 2026-12-16 wake0032
type: PDF-SEG-DRAFT v14
Convergence re-check of r14-1 (resp14) plus regression plants, claim
lock PDF-SEG-DRAFT.review.v14.lock (tldr0032). Plants run the
deliverable checks verbatim extracted from v14 front matter, tokens
substituted, synthetic two-panel draft in
~/workspace/scratch/draft_v14_r15/ (plants_draft_v14_r15.py 19/19).
check_types 101 files 0 defects; producer_check 100 types 0 orphans.
step 1: claim via jobs.py claimed_by/at before work, mint fills
panel_ids/beat_ids/transcript_sha derived never free, unchanged v14.
step 2: axis_labels exact per panel; trigger now a boundary class
(^|[^a-z])(ax(i|e)s|scale|scales|spread|dimension|dimensions)
([^a-z]|$) on downcased brief+effect, no backslash escape in the jq
string, so it fires verbatim where v13 never fired.
step 3: seal final commit with FETCH_HEAD readback cmp per target
file and submit note instance/result lines, unchanged and sound.
deliverable 1: planted-fail: honest exit 0, dropped beat exit 1,
wrong panel order exit 1.
deliverable 2: planted-fail: honest exit 0; spread/scale/scales/
axis/axes/dimension/dimensions briefs with axis_labels [] all
exit 1 (r14-1 fixed verbatim); uppercase SPREAD [] exit 1; spread
with labels [floor area, age] exit 0; taxes [] exit 0 (no false
fire); invented label banana exit 1.
deliverable 3: planted-fail: honest exit 0, invented balloon words
banana split exit 1.
deliverable 4: planted-fail: honest exit 0; brief_file lacking an
axis_label verbatim exit 1, label restored exit 0; prompt_file
lacking the exact no-axis-labels line exit 1.
deliverable 5: planted-fail: instance/result note exit 0 (empty-note
refusal regression from r13, unchanged check).
standards: transcript T1/T2, visual V5/V7 as r13/r14, unchanged.
deps: PDF-SEGMENT, PDF-SEG-CONTEXT produce inputs; PDF-PANEL-IMAGE
and PDF-SEG-IMAGE consume draft (axis_labels edge now bound both
sides: DRAFT writes exact labels, IMAGE r11 accept verified them).
r13-1: verified grep -c axis_labels job_types/pdf/PDF-SEG-IMAGE.md exit 0 (6 hits, v10 inputs/step/output/check bind pages axis_labels to draft; IMAGE r11 accept plants honest exit 0, invented banana exit 1)
r13-2: verified python3 ~/workspace/scratch/plants_draft_v14_r15.py exit 0 (scale/spread/dimension briefs with [] exit 1, taxes [] exit 0, deliverable 2 verbatim)
r14-1: verified python3 ~/workspace/scratch/plants_draft_v14_r15.py exit 0 (all seven trigger words with [] exit 1, spread with labels exit 0, 19/19)
verdict: accept
