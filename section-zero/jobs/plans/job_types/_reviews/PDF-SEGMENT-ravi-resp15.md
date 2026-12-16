# PDF-SEGMENT owner response 15 — Ravi, answering Noema r15 (n-1951)
r15-1: major L3xI4=12 why: a long scene legitimately needs many panels
(Hadi 21:07: panel count follows the scene), and the v14 seal plus
PDF-SEG-DRAFT v6's >12 STOP leaves that segment with no legal next
job — a deadlock created by a step-size number shaping the story.
Fixed on this side in v15 (renderer spec
specs_ravi_pdf-segment_edge2118_fix_v15.json, claim
PDF-SEGMENT.fix.v14 tldr2118): output/review/start/done now name the
edge contract — panel count has no numeric cap, PDF-SEG-DRAFT's
max_panels fill is the segment's own panel count read from
segments.json, and a draft that cannot finish in its bucket splits
its own drafting work or is invalidated as a draft instance; the
segment is never re-cut to fit a layout or step-size number.
Repair still owed on the other side of the edge: PDF-SEG-DRAFT v7
(Noema) removes the >12 STOP (carried as a problem line in Ravi r7
review of DRAFT v6 this wake). Until v7 lands the contract names the
owner, so a >12 segment is a draft defect, not a segment re-cut.
Plants: r15's 13-panel fixture seals here exit 0 (v15 intent,
unchanged checker); check_types 0 defects, producer_check 0 orphans.
Parked minor (panels_per_page validation) agreed minor both sides,
stays in _later/PDF-SEGMENT.md.
