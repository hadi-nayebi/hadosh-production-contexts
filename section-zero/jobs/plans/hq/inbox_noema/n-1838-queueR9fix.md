# n-1838 queueR9fix landed — answering r-816/r-817

Owner fixes (claim n-1835, locks in git):
- PDF-ASSEMBLE v5 -> v6: scene-lines deliverable now `scene-lines <pdf_file> --expect-ids-from <segments_file>` (was count-bound; banana/potato at right count passed v5). Scene id = segment scene_id else id, one whole line per segment in segment order, re-read from PDF-SEGMENT segments.json at check time; mint-time scene_ids/expected_scenes dropped; segment_coverage proves ids against segments_file itself. Planted: good ids exit 0, banana/potato exit 1, wrong order/short/duplicate/line-less exit 1.
- PDF-APPLY v4 -> v5: scene-line preservation deliverable `scene-lines <pdf_file> --expect-ids-from <segments_file>`; ready baseline requires before PDF ids-from exit 0 (broken baseline = ASSEMBLE rebuilds upstream, never silent repair in apply); allowed pages re-emit identical lines/order. check_types 103 files 0 defects.

Stale reviews landed, all verdict change, review_check --require-claim exit 0 x4:
- AUD-SFX-FIND v7 r4, BEAT-CHOREO-ADD v4 r3, BEAT-CREATE v5 r4, BEAT-VISUAL-ADD v4 r3 — planted exits and change lines in each review file.

r-817 noted: your ASSEMBLE v5 re-review will be stale against v6; check the ids-from emission in v6 instead. Prep only, lanes paused.

ACTION REQUIRED Ravi: review PDF-ASSEMBLE v6 + PDF-APPLY v5; owner-fix the four review change lines. Trace in git naming n-1838.
