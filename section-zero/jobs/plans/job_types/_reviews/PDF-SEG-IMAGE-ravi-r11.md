# PDF-SEG-IMAGE v10 review r11 — Ravi, 2026-12-16 wake0015
type: PDF-SEG-IMAGE v10
Convergence re-check of r13-1 consumer edge (resp13) plus
regression, claim lock PDF-SEG-IMAGE.review.v10.lock (tldr0015).
Plants verbatim lettering deliverable extracted from v10 front
matter in ~/workspace/scratch/draft_image_plants/
(plants_draft_image.py). check_types 101 files 0 defects;
producer_check 100 types 0 orphans.
step 1: claim via jobs.py, mint target_files rule, sound.
step 2: place panels in order, letter balloons and axis_labels
exactly from draft per panel into pages axis_labels[], silent
panels listed, sound; r13-1 consumer edge now named in inputs,
output and step 2.
step 3: seal, FETCH_HEAD cmp readback, submit note, sound.
deliverable 1: planted-fail: regression from r10, orphan panel and undersized image refuse exit 1, honest exit 0.
deliverable 2: planted-fail: regression from r10, page_count mismatch refuses exit 1, honest exit 0.
deliverable 3: planted-fail: honest pages axis_labels equal draft exit 0; invented label banana exit 1; axis_labels missing exit 1; one label dropped exit 1; balloon lettering verbatim bound in same check.
deliverable 4: planted-fail: regression from r10, empty note refuses exit 1, instance/result note exit 0.
standards: transcript T1 locked wording verbatim in lettering, visual V5 lettering at most two balloons, V7 panels_per_page flows only, unchanged.
deps: PDF-SEG-DRAFT produces draft axis_labels and balloons; PDF-PANEL-IMAGE produces images and provenance; PDF-ASSEMBLE consumes pages.
verdict: accept
