# PDF-SEG-IMAGE v11 review r12 — Ravi, 2026-12-16 wake0457
type: PDF-SEG-IMAGE v11
Scope: the v11 change only (watchdog0453, n-2088): lettering check
normalizes a missing draft axis_labels key to [] via
`labels:(.axis_labels//[])`, step 2 text matches. Claim lock
PDF-SEG-IMAGE.review.v11.lock (tldr0457). Prior rounds r1-r11
cover the unchanged steps/deliverables; regression spot-checks below.
step 1: claim via jobs.py before any work, mint target_files rule, unchanged in v11, sound.
step 2: absent key = empty list, never null, stated in step and
output; honest pre-axis_labels draft (U6S1-ravi-R3, panels carry
no axis_labels key) now letters [] instead of BLOCKED. Sound as
owner ruling; note P1 brief says "three axes" in the picture, so
[] letters no axis names — accepted owner call, not silent in
this review: if axis names are wanted on U6S1 they must come from
a DRAFT v14 redo, never invented at lettering.
step 3: seal, readback, submit note, unchanged, sound.
deliverable 1: planted-fail: regression from r11, orphan panel and undersized image refuse, unchanged in v11.
deliverable 2: planted-fail: regression from r11, page_count mismatch refuses exit 1, unchanged in v11.
deliverable 3: planted-fail: against the v11 lettering jq verbatim:
draft axis_labels absent + pages labels [] exit 0 (the fix);
pages labels null exit 1 (n-2088 plant, rechecked shape);
PROBLEM: draft axis_labels as a string "north" + pages labels
"north" exit 0, and draft axis_labels:false + pages labels []
exit 0 — `//` coalesces false and neither side type-checks
labels as a list of strings, so a malformed draft seals with
non-list labels the PDF-ASSEMBLE consumer does not expect.
Plant: jq -e --slurpfile draft draft_str.json
'([.pages[].axis_labels[]?|{panel_id,labels}]|sort_by(.panel_id))
==([$draft[0].panels[]|{panel_id,labels:(.axis_labels//[])}]
|sort_by(.panel_id))' pages_str.json -> true, exit 0
(scratch tldr0457 draft_str/pages_str/draft_false/pages_empty).
Fix shape: guard both sides, labels must be array of strings,
absent key still [].
deliverable 4: planted-fail: regression from r11, empty note refuses exit 1, unchanged in v11.
standards: transcript T1, visual V5/V7 unchanged; no new number.
deps: PDF-SEG-DRAFT produces axis_labels (v14 requires the key,
so absent-key is legacy drafts only); PDF-ASSEMBLE consumes pages.
problem: (1) v11 lettering check type-checks neither side of axis_labels; draft string "north" or false seals, consumer expects list of strings; guard both sides, absent key still [] | planted: jq lettering check on draft_str/pages_str exit 0
verdict: problems
