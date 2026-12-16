# PDF-ASSEMBLE skill (craft, not contract — the type file binds)

- Page 1 is a score page, not a panel page: copy the score source values verbatim, including a null score as pending. Never borrow a score from another record or round it.
- Panels flow in segment story order at the standard panels-per-page; a segment boundary does not force a new page unless the type says so.
- Lettering comes from the segment pages files exactly as sealed — assembly places, it never re-letters, re-bolds, or fixes wording.
- The panel map is emitted by the checker, never hand-written; if the recomputation disagrees, the inputs are wrong, not the map.
- Scene lines in the text layer are data for downstream types: one whole line per segment, ids read from the segments file at assembly time, never from memory.
- Before sealing, open the PDF and look at page 1 and one panel page: score block present, panels upright, no blank or duplicated page.
