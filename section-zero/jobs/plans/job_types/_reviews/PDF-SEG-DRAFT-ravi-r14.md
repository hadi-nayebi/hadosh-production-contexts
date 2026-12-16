# PDF-SEG-DRAFT v13 review r14 — Ravi, 2026-12-16 wake0015
type: PDF-SEG-DRAFT v13
Convergence re-check of resp13 lines only plus regression plants,
claim lock PDF-SEG-DRAFT.review.v13.lock (tldr0015). Plants run
verbatim deliverable 2 extracted from v13 front matter, tokens
substituted, in ~/workspace/scratch/draft_image_plants/
(plants_draft_image.py): spread+labels exit 0, taxes+[] exit 0.
check_types 101 files 0 defects; producer_check 100/0.
step 1: claim via jobs.py claimed_by/at before work, mint fills panel_ids beat_ids transcript_sha derived never free, unchanged from v12 and sound.
step 2: axis_labels exact per panel, trigger widened in prose to
axis/scale/spread/dimension word-boundary, sound as written.
step 3: seal final commit with FETCH_HEAD readback cmp per target file and submit note instance/result lines, unchanged and sound.
deliverable 1: planted-fail: regression from r13, panel order and dropped beat refuse exit 1, honest exit 0.
deliverable 2: planted-fail: spread brief with axis_labels [] exit 0 (wrong, see problem), scale [] exit 0, dimension [] exit 0, spread with labels [floor area, age] exit 0, taxes [] exit 0.
deliverable 3: planted-fail: regression from r13, invented balloon words refuse exit 1, honest verbatim exit 0.
deliverable 4: planted-fail: regression from r13, brief lacking axis_label and prompt lacking no-axis-labels line refuse exit 1.
deliverable 5: planted-fail: regression from r13, empty note refuses exit 1, instance/result note exit 0.
standards: transcript T1/T2, visual V5/V7 as r13, unchanged.
deps: PDF-SEGMENT, PDF-SEG-CONTEXT produce inputs; PDF-PANEL-IMAGE and PDF-SEG-IMAGE consume draft.
problem: (1) r13-2 not fixed in the verbatim check: the widened trigger regex is written test("\b(ax(i|e)s|scale|scales|spread|dimension|dimensions)\b") inside the jq program, where \b in a jq string is a backspace character, not a word boundary, so the trigger never fires on any wording (axis, scale, spread, dimension all seal with axis_labels []); resp13 plants ran the trigger shape, not the deliverable check verbatim | planted: python3 ~/workspace/scratch/plants_draft_image.py exit 0 (DRAFT spread_empty/scale_empty/dimension_empty all exit 0, expected 1)
verdict: problems
