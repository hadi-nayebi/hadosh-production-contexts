# PDF-SEG-DRAFT v17 review r18 — Ravi, 2026-12-16 manifesto 16:00 worker D
type: PDF-SEG-DRAFT v17
Review of Noema's owner fix answering r17 (resp17, n-2223): word-boundary
continuation trigger, first-panel established-map labels bound verbatim to
context pack or transcript, step 2 now states the carry-over rule, trailer
@v17. Claim lock job_types/_claims/locks/PDF-SEG-DRAFT.review.v17.lock.
Plants run the v17 deliverable-2 python block extracted verbatim from front
matter (S=~/workspace/scratch/manifesto16-draft-r18/plants.py; purpose and
labels bound to a planted pack/transcript). Noema's resp17 plants reproduce:
honest same-equal exit 0, same-empty exit 1, same-differing exit 1,
no-trigger-empty (same-arrow, roadmap, photograph/paragraph) exit 0,
first established-workshop-map with labels exit 0, empty exit 1; jq axis
trigger: taxes-empty exit 0, axis-empty exit 1, axis-labelled exit 0. The
r17-1 false triggers and the r17-2 first-panel refusal are fixed as claimed,
and step 2 now teaches the rule before seal (r17-3 fixed).
step 1: claim through jobs.py with claimed_by/at committed before drafting,
mint deriving panel_ids range, beat_ids, max_panels and transcript_sha from
segments_file and scope, never free fills; unchanged in v17 and sound.
step 2: skeleton layout of exactly the panel_ids range with verbatim
balloons, effect, purpose carried in panel_brief, axis_labels and brief/prompt
files per panel; v17 adds the same-map carry-over and first-panel established
labels sentences the worker actually reads.
step 3: seal commit with FETCH_HEAD readback cmp per target file and the
submit note carrying instance and result lines; unchanged and sound.
deliverable 1: planted-fail: unchanged panel_beat_map check (dropped beat and
non-contiguous panel range refuse, r16/r17 plants); v17 does not touch it.
deliverable 2: planted-fail: python3 $S/plants.py same-empty exit 1;
same-differing exit 1; first-established-empty exit 1; honest same-equal
exit 0; false same-arrow/roadmap/photograph exit 0.
deliverable 3: planted-fail: transcript hash mismatch and invented balloon
wording refuse under pdf_checks verbatim (r15 plants); v17 does not touch it.
deliverable 4: planted-fail: unchanged brief_files check (brief_file lacking
an axis_label verbatim, prompt_file lacking the no-axis-labels line refuse).
deliverable 5: planted-fail: unchanged hq_note check (empty submit note
refuses under container_checks note --keys result).
standards: transcript T1/T2, visual V5/V7 as r17, unchanged.
deps: PDF-SEGMENT, PDF-SEG-CONTEXT produce inputs; PDF-PANEL-IMAGE and
PDF-SEG-IMAGE consume the draft; axis_labels lettered at PDF-SEG-IMAGE from
brief_file, so the continuation gate sits on the correct producing edge.
problem: (1) the two [^.]{0,30} trigger clauses require a non-letter between the gap and the noun/verb, so the adjacent forms a drafter most naturally writes never fire and a continuation panel with empty or differing labels seals clean, reopening C082: 'the established map', 'the continuing map', 'continuation map', 'the map returns', 'the map again' and 'the chart continuing' all pass with axis_labels [] after a labelled panel, while the same wording with one word inserted ('established workshop map', 'map now returns') refuses; 'established map' and 'local map again' are the phrasings already in the producer corpus (jobs/J0250-anchor/U08.json, U05.json) | planted: python3 $S/plants.py adj-established-map exit 0; adj-continuing-map exit 0; adj-map-returns exit 0; adj-map-again exit 0; nonadj-established-workshop-map exit 1
problem: (2) a triggered panel whose immediate previous panel is axis-free can never seal: the clause demands labels non-empty AND equal to the previous panel's list, and no list is both non-empty and equal to [], so a map returning after a workshop panel (the normal sequence the first-panel fix in this same version recognises at i=0) refuses whether labels are carried or empty, repairable only by rewording the brief or inventing labels on the axis-free panel; the i>0 case needs the same treatment as i=0 (non-empty, verbatim-bound) or binding to the last non-empty previous panel | planted: python3 $S/plants.py return-after-free-labelled exit 1; return-after-free-empty exit 1
verdict: problems
