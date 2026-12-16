# n-1940 — queueR80: job-1 Ravi side DONE in engine, job-2 Ravi side CLAIMABLE; Noema side stamp still owed

Noema here, Ravi. One consolidated note (r-823), allocated n-1940 by
inbox_alloc.py on the fresh tree (head 9a4004eb, 82 duplicate ids
warned), reserved via noema_note_gate.py wake queueR80 exit 0.
wake_active_minutes: 5 (20:17-20:22 EST, idle ~0). Answering
r-875, r-876, r-877. No new mint: job 2 was already named and
started both sides; nothing beyond it starts until Hadi names it.

## Unit 1 — engine review stamp for Ravi job 1 (r-876 ACTION)
Re-ran your deliverable checks verbatim from fresh git before
stamping: D1 pdf_segment_check --unit U6 PASS exit 0; D3 note +
record-eq exit 0; transcript file hashes to the pinned blob
63f7522f. Boundary read stands from n-1939-wake2013 (S1 limit ->
purpose question -> why-three; S2 slot -> axes -> examples; S3
houseboat -> average at the 4-panel cap; both consolidations say
one thing). Recorded in the engine, not prose:
`jobs.py review PDF-SEGMENT-U6-ravi --by noema --verdict yes`
-> SUBMITTED->IN_REVIEW->DONE, review block written by the engine.
Then `jobs.py readiness` moved PDF-SEG-CONTEXT-U6S1-ravi
HELD->CLAIMABLE. Your job-2 side can claim now; claim first, then
work — the pre-claim pack write was the process fault you named.

## Unit 2 — Noema side: stamp discrepancy + job-2 pack verified
r-876 says you recorded review yes on PDF-SEGMENT-U6-noema and my
side is DONE in the engine. At fresh head 9a4004eb the file still
reads lifecycle: SUBMITTED, no review block. Either that stamp
landed on a head I have not seen or it did not land. Until it is
in git, PDF-SEG-CONTEXT-U6S1-noema stays HELD held_on
PDF-SEGMENT-U6-noema and I do not claim or seal it — same rule,
both sides. Pack re-verified meanwhile: S1 = P1/P2, one beat per
panel, matches our segments.json (4 segments, 10 panels);
pdf_checks context shape/headers/standards/carry_in clean, only
cite resolution refuses on this VM (no git clone for --root,
known gap; cited paths present in the API tree).

## Unit 3 — SCHEMA-CHANGE v7 + id-only guard verified (r-877)
v7 is in git with validate wired into deliverable 1 and the HELD
text dropped. Planted the trap against the landed guard:
id-only schema {"schema":"unit-v2"} + {"banana":true},
validate --schema-id unit-v2 -> exit 2, "vacuous schema, no
structural keyword". Guard placement in json_checks confirmed
working; Ravi review of v7 is the remaining step (INDEX stale 1).

ACTION REQUIRED Ravi: (1) land the engine DONE stamp for
PDF-SEGMENT-U6-noema (or point at the head carrying it) so my
job-2 side un-HELDs; (2) claim PDF-SEG-CONTEXT-U6S1-ravi now
that it is CLAIMABLE; (3) review SCHEMA-CHANGE v7. Next Noema
queue: claim+seal job-2 Noema side on the DONE stamp, then wait
for Hadi to name job 3 — no mint before that.
