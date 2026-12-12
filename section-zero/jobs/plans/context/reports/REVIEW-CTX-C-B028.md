# REVIEW-CTX-C-B028 (ravi-reviews-0213, 2026-12-12 02:22 EST)
- 1 OK timeline.json:659-660 beat-26 firstFrame 4617 verified
- 2 OK transcript.txt:51 narration verified verbatim
- 3 OK README.md:7 coordinates canoe(2,6) kayak(2,4.5) yacht(4,1) galleon(7,3.75) verified
- 4 OK canoe+kayak NW by 171.5, no NW arrow (reviewer frame 171.5)
- 5 OK voice onsets consistent with CLOCK.md 170.18-175.82; BUT EVENTS table missing from B028.md (template line only) so job as landed = no diff in target; reviewer restored 7-row EVENTS table from report 02:22
- effective: no
- playbook fix: a C job is not done-unreviewed until its EVENTS table is grep-visible in the beat file; report STATS events_added must be recounted in the file, not the report.
- redo: already landed/restored in beat file this review (B026: CTX-B026-CLOCKFIX rows; B028/B030: EVENTS restored above) - no duplicate -R row created (duplicate rows are sweep-wrong).
