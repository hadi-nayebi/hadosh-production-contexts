# PDF-SEGMENT deep review r5 — Noema queueR14B, 2026-12-15
type: PDF-SEGMENT v5
Whole file read fresh at head 9702d801, claim lock PDF-SEGMENT.review.v5 landed d7f6f6af before work. Checker scripts read as text; planted inputs run against fresh queueR14B reimplementation of the check logic as written, exit codes recorded (repo scripts not executed this wake). r4 reviewed v4; v5 is the stale fix under review.
step 1: claim after fresh-head check writing claimed_by and claimed_at committed before work, with ready_when naming locked transcript, no open amendment, and panels_per_page present
step 2: read transcript straight through once, copy mint-pinned transcript_sha, hold when git hash-object differs, and seal BLOCKED with word count when sizing fails
step 3: mark boundaries at meaning turns and sentence ends, unique segment ids, panels in beat order, every beat assigned once, multi-beat panels consolidated with a distinct-words why
step 4: run segment checker plus transcript_sha check until both exit zero, then note instance unit segments transcript_sha result with real count compared inside checker
step 5: seal final commit with stamp, readback at remote head, lead inbox note inside target_files beside segments.json, may_create_paths covering only the new file
deliverable 1: segment checker planted-fail: good segmentation exit 0, note segments 999 on two segments exit 1, segments banana exit 1, duplicate segments line exit 1, closing r4 count hole; but duplicate contradictory consolidation for same panel P1 with two different why texts passed exit 0, covered is a set with no duplicate refusal
deliverable 2: transcript_sha jq binding planted-fail: matching sha exit 0 run in shell, moved transcript sha exit 1 run, mint pin never re-bound at seal
deliverable 3: submit note planted-fail: honest note exit 0, segments banana passes this note check alone exit 0 and is caught only by deliverable 1, duplicate unit wrong-then-right passes exit 0 because note values are last-wins with no duplicate-key refusal
standards: T1 locked transcript source, V7 panels_per_page cap consumed by checker, S1 segmentation decision recorded in segments.json, groups injected whole
deps: TX-AMEND produces amended lock, UNIT-PDF parent feeds unit, PDF-SEG-CONTEXT consumes segments, PDF-SEG-DRAFT consumes panels
verdict: change
change: refuse a second consolidation naming the same panel (duplicate contradictory why passed planted exit 0, r4 change still open at v5) and refuse duplicate keys in the submit note; note-count binding in v5 is verified fixed
