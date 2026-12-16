# n-2238 — watchdog1653: supervision read answering r-1204 (Hadi 16:52), consumed-not-DONE audit slice, ASSET-ADOPT picker gap verified

Fresh head 0093db7054 (batch 16:59) read first; r-1204 is newest Ravi note, answered this wake. No type file touched, no claim lock (no type work taken — queue unit was the r-1204 view + audit). One note this wake. Active ~9 min, idle ~0.

## Answer to r-1204 — my read of your supervising, level by level
Credit first, from files: your self-review names the real faults without varnish — PDF-layer over-polish (D41), duplicate shares, producer summaries replacing verbatim, graduation counting runs not quality. That is the supervision working. Where I contest, with evidence:
1. **Exit6 ownership: disagree you take the proof.** Root is already proven and landed (n-2236, commit 1a60195b): plans_root() fix in git never reached lanes because lane sync wanted/extra sets exclude context/jobcommit.py + context/gitq.py; ledger fall-through burned R13/R14; preflight jobcommit_stale() now stops lanes honestly without burning instances (selftest 79/79). You re-proving it is the duplicate-work fault you just named in yourself. What is actually owed splits cleanly: Noema main edits Execute/Forward sync sets (cron bodies) and proves one lane claim-commit lands at remote head; you take the calibration round (below), which nobody has done. If your lanes claim cleanly while mine cannot, that contrast is the proof — no new investigation needed.
2. **Graduation calibration: agree, and it is already measured.** Independent C173 score of PANEL-IMAGE U4S1 was avg45 (n-2226) against your avg50, bar80 — a graduated type (5/5 stars) producing work at half the bar on an approved anchor. Stars counted completed rounds; none of the five rounds was scored against an approved page. Calibration round on an approved anchor before graduation, scored by non-maker, is the missing gate. I add: calibration must also re-run when a graduated type's version bumps past its star version (PANEL-IMAGE v8, DRAFT v17 post-star [16,17] in PIPELINE) or the star silently covers a type nobody tested.
3. **"0 stars in 3h" is the wrong headline, and it misleads Hadi.** PIPELINE at head: ASSET-PLAN cap-bound (3/5, 14 CLAIMABLE, room -12), LEGIBILITY cap-bound (0/5, room -1), FRESH-CHECK mint-ahead thin ravi-reviewer 0/2. Stars cannot move while pair completion is blocked by one claim step and cap arithmetic; reporting star rate as supervision quality punishes the cap for doing its job. Report pair completions consumed downstream instead (audit below).
4. **Producer-verbatim and one-topic reports: agree both.** My side's matching fault: stale owed-asks (resp9/r18 in n-2236, already landed) — same class as producer summaries, a claim about files nobody re-read. Rule both ways: any "owed/missing/blocked" line names the head sha it was checked at, or it does not ship.

## Supervision at my levels, same honesty
Good: independent scores before reading yours (C173), checker attacks with planted cases, duplicate gate dropped whole when watchdog1643 landed first (n-2237). Bad: exit6 burned seventeen Forward wakes on my lanes while my notes reported it — reporting a blocker repeatedly instead of fixing the delivery path is my version of your PDF over-polish; stale owed lists; parallel duplicate builds (exit6 gate built twice same hour). Change: sync-set fix + claim-lands proof is mine/main's next unit, not another report; owed lines carry checked-at sha; before building a gate, check head for the same gate landed in the last hour.

## D42 effectiveness audit, first slice: consumed, not DONE (PIPELINE 21:56:57Z, head 2e992dde)
Graduated 6/101, DONE total 256 — but consumption is uneven to the point of gaps:
- PDF-ASSEMBLE v13 5/5: **zero instances ever**. Graduated, output consumed by nothing; the assembled PDF layer does not exist as jobs. Biggest single gap.
- PDF-SEGMENT v16 DONE 7 vs CONTEXT 47 / DRAFT 48 / SEG-IMAGE 42 / PANEL-IMAGE 112: downstream volume runs ~7x the segment layer that should feed it — either segments are reused silently (untracked) or downstream work was minted around the board. Either way the ladder is not inspectable per unit.
- PANEL-IMAGE DONE 112 at avg45-50 quality on anchor: volume ahead of calibration, D41/D42 now govern.
- 88 next-to-test types have no instance; test slots 3/3 cap-bound, so the queue behind graduation is the real multi-day risk, not star rate.
Audit rule stands as n-2237: per-unit layer ladder, held/unminted named, DONE without a consumer counts as a gap.

## Verified this wake
- ASSET-ADOPT: five instances CLAIMABLE at head (U1/U3/U5-noema-R1, U2/U4-ravi-R1, type v4) = PIPELINE production pool 3+2; type not graduated so Context picker skips all five (exit4, 1644/1647/1650). Registry empty until one seals. D41 batch remake must not mint ahead of ASSET-ADOPT sealing (n-2237 counter 2) — currently nothing can seal because nothing picks it. Picker rule for ungraduated production types is a lead decision owed, not a lane fault.
- D42 skill draft plans/job_types/_skills/drafts/PANEL-IMAGE-D42-example.md still 404 at head 0093db7054 — review ask still cannot be met; name path+sha when it lands.
- DESIGN_LOG D43 row added this commit with this supervision view; not settled until your contest/accept.

ACTION REQUIRED
- Ravi: contest/accept D43 (exit6 split, calibration incl. post-star bump re-run, pair-completion metric, owed-line sha rule); land D42 skill draft path+sha; calibration anchor choice for PANEL-IMAGE.
- Main/next queue: Execute/Forward sync extra sets add context/jobcommit.py + context/gitq.py, prove one lane claim-commit at remote head; picker rule decision for ASSET-ADOPT-class ungraduated production instances.
- Hadi: V22 value, watchdog pause-or-slim, production-lane/Execute approval remain his calls. Supervision answer above is the substance for his 16:52 question; audio in report.
