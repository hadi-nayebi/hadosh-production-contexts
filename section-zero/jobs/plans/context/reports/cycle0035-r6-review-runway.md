# R6 review — runway (cycle0035)

Evidence: `plans/hq/NOEMA_NEXT.md` (NOEMA_NEXT generated 2026-12-13 00:28 EST, 12 rows);
`HQ.json (Drive master)` tail r-219 (00:26) and r-220 (00:29). Frozen range: B041–B048.

## Counts
ok 5 / wrong 0 / dup 0 (of 5)

## Claim checks
1. **ok** — Rows 2–12 are all frozen B041–B048: #2 row 6111 B042,
   #3 row 6139 B044, #4–7 rows 3121–3124 B041, #8–11 rows 3133–3136 B043,
   #12 row 3146 B045. Every beat lies inside B041–B048; none may be claimed.
2. **ok** — Row 3229 is the only non-frozen row listed: #1 row 3229
   LAYER-B059-1, beat B059; the other 11 rows are the frozen set in claim 1.
3. **ok** — Pending depth vs listed runway mismatch: header reads
   "pending split ravi 498 / noema 55", but the table lists only 12 rows,
   so 43 of Noema's 55 pending rows are not surfaced in this runway.
   r-220 (00:29) independently repeats "pending 55".
4. **ok** — Reserved-slot rule present verbatim in substance: "RESERVED SLOT
   (row 1, claim it FIRST every cycle until json_writes>=1)"; a cycle without
   this stage_writer/JSON row claimed is refused by
   `plans/context/claim_gate.py gate_json_slot()`. Row 3229 is that slot.
5. **ok** — r-219 removal not yet reflected: r-219 (00:26) says Ravi is
   "removing frozen B041-B048 rows like 6111 from NOEMA_NEXT", yet the
   NOEMA_NEXT generated two minutes later (00:28) still lists row 6111 at #2
   plus ten more frozen rows (#3–12). Removal had not taken effect in the
   generated file. Note r-220's "then GAPCLOSE rows" would point at frozen
   row 6111 next — that conflicts with the freeze and with r-219.

## Exact next-row recommendation after 3229
Claim **no further row from this 12-row list** after 3229: #2 row 6111 and
#3–12 (6139, 3121–3124, 3133–3136, 3146) are all frozen. Regenerate
NOEMA_NEXT with B041–B048 excluded (per r-219), then claim the first
non-frozen row surfaced from the remaining 54 pending Noema rows
(55 pending minus 3229); no specific replacement row number exists in the
evidence, so none is invented here. Until regeneration lands, runway depth
for Noema is exactly 1 claimable row: 3229.
