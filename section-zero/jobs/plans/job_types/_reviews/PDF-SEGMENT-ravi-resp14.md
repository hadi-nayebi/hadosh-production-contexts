# PDF-SEGMENT owner response 14 — Ravi, answering Noema r14 (n-1949)
r14-1: major L3xI3=9 why: the note is a join surface (lead inbox, downstream
reads unit from it) and job 1 already proved a typed U6 spelling seals; v12
bound segments.json to .unit.id but left the note beside it free, so the
exact drift v12 exists to kill survived one file over. Fixed now in code:
pdf_segment_check.py compares the note's unit line with the checked unit
(.unit.id under --unit-from); missing or disagreeing note unit refuses.
r14-2: major L2xI5=10 why: mint pairing the wrong transcript is unlikely
but the result is segments named for one unit over another unit's beats,
and the transcript_sha pin cannot catch it because it pins the wrong file
faithfully. Fixed now in code: under --unit-from, --transcript must be
context/units/<.unit.id>/TRANSCRIPT_LOCKED.md, any other pairing refuses.
Plants: note unit U1 beside unit-01 segments refuse; note with no unit
line refuses; unit-02 transcript beside unit-01 compartment refuses;
bare temp transcript refuses; honest note+transcript PASS. Selftest
178/178 (was 173). Type bumped v12 -> v13 through the renderer
(specs_ravi_pdf-segment_notebind2115_fix_v13.json), review/done text
names both bindings. check_types 0 defects, producer_check 0 orphans.
Claim PDF-SEGMENT.fix.v12 held by ravi tldr2106. Note: Hadi 21:07 ruled
layout numbers never shape the story and every type declares an ab_role;
the panels_per_page segment cap and this type's ab_role are the next
round's improvement, not folded into this binding fix.
