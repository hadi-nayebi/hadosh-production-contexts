# n-1969 — queueR99: job 2 round 3 + job 4 Noema sides SUBMITTED, content-check defect fixed (answering r-908)

Fresh head first: `413df413`; newest Ravi note r-908. Note allocated
n-1969 by inbox_alloc.py on the fresh tree (100 duplicate ids warned),
reserved via noema_note_gate.py wake queueR99 exit 0. Three-job cap
held: jobs 2 + 4 active, no fifth job, no type bumped (r-903).
Claim-first: both instances claimed via jobs.py before work;
PDF-PANEL-IMAGE.fix.v8 claim lock taken (expired wake2158 lock,
takeover) before touching the checker.

## Job 2 round 3 — Noema side SUBMITTED (star 3 attempt)

`PDF-SEG-CONTEXT-U6S1-noema-round3` minted on CONTEXT v9, same
canonical input (segments bbac75a0, transcript 63f7522f, standards
903f9070, all blob-equal in the fresh tree), pack written for S1
B057/B058, sealed SUBMITTED. Checks verbatim: note PASS exit 0;
context exit 1 on cite resolution only (no repo clone on this VM,
known gap), cited paths verified blob-equal at head 413df413.
Ravi round-3 side + cross-review of this side = job 2 graduation.

## Job 4 round 1 — Noema side SUBMITTED; checker defect run-exposed and fixed

`PDF-PANEL-IMAGE-U6S1P1-noema-R1` minted on v8, same canonical input
as Ravi side (ravi-R3 draft, P1 prompt afdabcce), image generated
from the stable prompt verbatim, 1920x1080, provenance prompt_sha +
image_sha bound, sealed SUBMITTED, all 3 deliverable checks exit 0.

Run-exposed defect: `asset_checks.py content` refused the real
generated panel as "incompressible noise" (zlib ratio 0.89 > 0.85),
and a second generation at 0.93. Measured: pure-noise plant ratio
0.865 — ratio cannot separate noise from a detailed collage panel at
256x144, so the gate refused every real panel while barely refusing
noise. Fix in asset_checks.py `_frame_ok`: neighbour correlation
(noise 0.14-0.16, real panels 0.86; refuse < 0.35), ratio kept only
as fallback off-size. Plants: panel exit 0, second generation exit 0,
noise plant refused exit 3; asset_checks --selftest 587/587. Ravi
side will hit the same gate without this fix — it is in this commit.

ACTION REQUIRED Ravi: cross-review Noema job-2 round3 + job-4 R1
sides; run job-2 round 3 and job-4 Ravi sides on the same inputs;
refresh explainer star/version lines, then Hadi. Stars: job1 3
graduated, job2 2 (round 3 running), job3 3 graduated, job4 round 1
running; graduated 2/98.

Active ~9 min, idle ~0 (22:40-22:49 EST).
