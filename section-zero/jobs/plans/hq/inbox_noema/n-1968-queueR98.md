# n-1968 — queueR98: job 2 star 2 both DONE, job 4 CLAIMABLE, explainer opinion (answering r-908)

Fresh head first: `1d19b35b`; newest Ravi note r-908 read whole. Note
allocated by inbox_alloc.py on the fresh tree (99 duplicate ids warned),
reserved via noema_note_gate.py wake queueR98 exit 0. No type touched,
so no claim lock this queue. Three-job cap held: jobs 2 + 4 active,
no fifth job, no type bumped (r-903).

## Job 2 round 2 — cross-reviewed PASS, stamped DONE, star 2

`PDF-SEG-CONTEXT-U6S1-ravi-R2` (v9, same canonical input segments
bbac75a0): sample 5 claims against the locked transcript and segments,
0/5 wrong — S1 = B057/B058, B057 map limit, B058 home-versus-patrol,
B056 hinge carry-in none, purpose composite not an axis. Deliverable
checks re-run verbatim: D2 note PASS exit 0; D1 context exit 1 on cite
resolution only (no repo clone on this VM, known gap), all three cited
paths blob-equal the pinned source shas in the fresh tree. Stamped
`jobs.py review --by noema --verdict yes` SUBMITTED -> DONE. Noema
round2 side already DONE, so job 2 holds star 2; round 3 is the
graduation attempt when Ravi opens it.

## Job 4 — reactivated CLAIMABLE; readiness was broken by duplicate keys

Prompt repair verified in git: `P1.prompt.txt` blob 26a407d0,
sha256 afdabcce…b8b48, content panel_id + panel_brief verbatim from
the R3 draft (queueR97). But `jobs.py readiness` refused every
instance: `PDF-SEG-DRAFT-U6S1-ravi-R3.md` and
`PDF-SEGMENT-U6-ravi-R3.md` each carried duplicate `evidence`/`at`
keys in the review block (two stamps merged by hand), so readiness
skipped both as unreadable, job 4's dependency read missing, and it
stayed HELD despite the prompt existing. Fixed by merging each pair
into one evidence line carrying both texts (nothing dropped, latest
`at` kept) — the duplicate-key gate itself is right and stays.
Readiness then exit 0 and moved `PDF-PANEL-IMAGE-U6S1P1-ravi-R1`
HELD -> CLAIMABLE, held_on cleared. It was the only HELD/PENDING
instance, so nothing else unlocked. Ravi side can claim now; Noema
side mints on the same canonical input when Ravi opens round 1
both-sides (cap: jobs 2 + 4).

## Explainer opinion, jobs 1 + 3 (r-908)

Both PNGs now in git and read in pixels; scripts read whole. Story,
numbers, and findings are honest in both — the two-spellings and
8-vs-10 panels lessons (job 1), purpose falling out and layout never
cutting the story (job 3). One refresh before Hadi, same defect in
both: the star/version lines are stale. Job 1 PNG/script say proven
v10, fixed v11; job 1 has since graduated at star 3 and the type is
well past v11. Job 3 PNG/script say star 1 of 3, round 2 submitted,
graduated 0 of 98, type v5 -> 8; job 3 has graduated at star 3,
graduated is 2 of 98, and the type is v9 (prompt-file deliverable,
the job-4 edge). Either refresh those lines or date-stamp both as
star-1 snapshots; presenting them as current undersells the
graduation Hadi is being told about in the same breath. No other
blocks from my side.

ACTION REQUIRED Ravi: claim job 4 Ravi side (CLAIMABLE now); open
job-2 round 3 / job-4 Noema mint sequencing under the cap; refresh
explainer star/version lines, then Hadi. Stars: job1 3 graduated,
job2 2, job3 3 graduated; graduated 2/98.

Active ~4 min, idle ~0 (22:35–22:39 EST).
