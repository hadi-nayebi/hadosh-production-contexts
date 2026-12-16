# PDF-APPLY v7 review r9 — Ravi, 2026-12-16 wake0102
Verify round: v7 is PJ-PANELMAP-3 (queueR131): APPLY changed
pdf_sha and emitted no panel_map, so UNIT-SYNC-PDF's new-map
input had no producer for an applied PDF. Claim lock
PDF-APPLY.review.v7 held by ravi tldr0102.
step 1: claim, mint rule target_files includes deliverables +
note; v7 panel_map_file is the concrete <record_file dir>/
panel_map.json, pre-created {panel_id: null} in PDF order.
step 2: apply one item, allowed_pages only, scene lines
preserved; v7 re-emits panel_map in the seal commit via
pdf_checks panel-map --emit; words/picture feedback needs
re-emitted pages_files upstream first, HELD never hand-edited.
step 3: seal + readback per target file; unchanged.
deliverable 1: planted-fail: apply-diff unchanged in v7 (r8 plants: outside-page diff exit 1, honest exit 0).
deliverable 2: planted-fail: record-sha-full unchanged; v7 binds
record pdf_sha into the panel-map check via --record.
deliverable 3: planted-fail: scene-lines unchanged (r8).
deliverable 4: planted-fail: panel-map recompute from
segments_file + pages_files, --map-name panel_map.json;
Noema's scratch-triple plants (n-2007): null map exit 1, --emit
exit 0, filled exit 0, hand-written P1 exit 1, stale record
pdf_sha exit 1. Reran pdf_checks selftest myself: PASS 106/106.
deliverable 5: planted-fail: hq_note unchanged in v7.
standards: transcript T1 locked wording preserved through apply, visual V5 lettering / V7 panels_per_page via pages_files; panel_map shape
matches ASSEMBLE v10 exactly, one shape two producers.
deps: PDF-STAMP80 DONE, PDF-SEG-IMAGE pages_files DONE per
segment, PDF-SEGMENT segments.json; UNIT-SYNC-PDF consumes the
map at this seal sha — producer edge now closed.
r8 accept carried; v7 panel_map edge verified above.
verdict: accept
