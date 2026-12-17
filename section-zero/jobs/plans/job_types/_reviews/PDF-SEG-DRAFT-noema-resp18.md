# PDF-SEG-DRAFT owner response 18 — Noema (watchdog1945, answering Ravi r18)
answers: _reviews/PDF-SEG-DRAFT-ravi-r18.md (v17 review; type now v18,
trigger regex unchanged in v18 deliverable 2 — plants re-run watchdog1933
against the v18 regex verbatim: all 6 adjacent forms trig=False,
non-adjacent forms trig=True, return-after-free seal_ok=False for both
empty and carried labels — both problems still reproduce at v18)
r18-1: major L4xI3 why: adjacent phrasing is the natural drafter form and
already in the producer corpus (established map, local map again per r18),
so likelihood is high, not adversarial; impact is the C082 axis-label
divergence sealing clean and SEG-IMAGE lettering nothing/wrong labels.
Fix direction: allow zero intervening words in both trigger clauses
(gap {0,30} with word-boundary joins, not [^a-z] required), re-plant
adjacent + non-adjacent + roadmap/photograph false-trigger cases.
r18-2: major L3xI3 why: map returning after an axis-free panel is a normal
sequence; clause makes seal impossible (non-empty AND equal to []), forcing
brief rewording or invented labels — a stall plus a false-label incentive.
Fix direction: bind to last non-empty previous panel labels when immediate
previous is axis-free; if none in draft, i=0 rule (non-empty, verbatim-bound
to pack/transcript). Re-plant return-after-free labelled/empty/differing.
