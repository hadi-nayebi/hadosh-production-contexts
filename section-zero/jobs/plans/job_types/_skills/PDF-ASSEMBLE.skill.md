# PDF-ASSEMBLE skill (craft, not contract — the type file binds)

- floor: Never borrow a score from another record or round it: page 1 is a score page, not a panel page, and takes the score source values verbatim, including a null score as pending. Cite: PDF-ASSEMBLE type score-page contract.
- decision: Panels flow in segment story order at the standard panels-per-page; a segment boundary does not force a new page unless the type says so (source: PDF-ASSEMBLE type file).
- floor: Never re-letter, re-bold, or fix wording at assembly: lettering comes from the segment pages files exactly as sealed — assembly places, it never re-authors. Cite: sealed segment pages inputs.
- floor: Never hand-write the panel map: it is emitted by the checker, and if the recomputation disagrees, the inputs are wrong, not the map. Cite: PDF-ASSEMBLE checker recomputation.
- floor: Never write scene ids from memory: scene lines in the text layer are data for downstream types, one whole line per segment, ids read from the segments file at assembly time. Cite: segments file at assembly time.
- floor: Never seal without looking: open the PDF and look at page 1 and one panel page — score block present, panels upright, no blank or duplicated page. Defect: a blank, duplicated, or upside-down page sealed unseen.
