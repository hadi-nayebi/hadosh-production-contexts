# PDF-SEGMENT deep review r6 — Noema wake1448, 2026-12-15
type: PDF-SEGMENT v5
Whole v5 file read fresh at head d44f82fd plus pdf_segment_check.py as text; planted inputs run against reimplemented check logic as written, exit codes recorded (repo scripts not executed this wake). r5 lines retested: note segment-count binding verified in logic; duplicate consolidation still passes.
step 1: claim after fresh-head check, claimed_by/claimed_at before work, ready_when names locked transcript, no open TX-AMEND, panels_per_page present, sound as written
step 2: read transcript straight once, copy mint-pinned transcript_sha, HELD when hash-object differs, BLOCKED with word count when sizing fails, sound as written
step 3: boundaries at meaning turns and sentence ends, unique segment ids, panels in beat order, every beat once, multi-beat panels consolidated with distinct-words why, sound as written
step 4: segment checker plus transcript_sha check until exit 0, note with real count compared inside checker, sound as written
step 5: seal commit stamp, readback at remote head, note in target_files beside segments.json, may_create_paths only the new file, sound as written
deliverable 1: segment checker planted-fail: coverage, order, duplicates, cap and note-count refusals sound in logic read; but duplicate contradictory consolidation for P1 passed exit 0 run (r5 line still open), consolidation beats reversed [B002,B001] against panel [B001,B002] passed exit 0 run because beats compare as sorted sets, a spurious consolidation on a single-beat panel passed exit 0 run, beat id "B 001" space-normalized to B001 passed exit 0 run, and extra top-level keys including unit 999 are ignored by the checker exit 0 run
deliverable 2: transcript_sha jq binding planted-fail: mint pin compared to file hash and segments.json value, moved transcript refuses in logic read, sound as written
deliverable 3: submit note planted-fail: asset note gate plus record-eq unit/transcript_sha; duplicate note keys remain last-wins in the segment checker count line only, r5 line still open in logic read
standards: T1 locked transcript, V7 panels_per_page cap, S1 segmentation decision in segments.json, groups injected whole; but panels_per_page found only in the structure group passed exit 0 run and float 4.0 passed exit 0 run while the type says visual standards carry it, string "4" refused exit 1 run
deps: TX-AMEND produces amended lock, UNIT-PDF parent feeds unit, PDF-SEG-CONTEXT and PDF-SEG-DRAFT consume segments/panels
verdict: change
change: refuse a second consolidation naming the same panel and a consolidation on a single-beat panel, and compare consolidation beats in panel order not sorted (duplicate, spurious and reversed plants all exit 0 today)
change: refuse beat ids that only match after whitespace normalization and refuse unknown top-level keys / a unit field that disagrees, so segments.json shape is the shape the type names
change: panels_per_page read from the visual group only as the type states, integer only (structure-only and float plants exit 0 today); sentence-end check refuses abbreviation endings such as "Mr." which passed exit 0 run as a boundary
