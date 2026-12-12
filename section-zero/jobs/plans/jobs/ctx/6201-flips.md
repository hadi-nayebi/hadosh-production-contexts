# FIX-COMPLETENESS-CLOSED-WORD-R row 6201 — every gap line that flips vs the 6184 version

Measured 2026-12-12 06:03 EST, both versions imported as modules over the same tree (pre = /tmp/completeness.pre6201.py, the 6184 version as committed; new = context/completeness.py):
beats 125 · gaps_open 601 → 594 · plan_ready 21 → 22
(pre-6184 version on the same tree: gaps_open 451, plan_ready 41). The tree moved since 6184 measured 610/12 (other jobs re-closed B039/B048/B063/B072/B078), so both versions were re-run together.

## Closed by 6201 (open in 6184 version → closed now): 7
- B036:316 — rule 2: sheet-R3.jpg = plans/jobs/CTX-C-B036-R2/sheet-R3.jpg — `- ✅ CLOSED by CTX-C-B036-R3 (13:10–13:13): exact 0.5 s frames 238.0–243.5 (sheet-R3.jpg) — map fade, grid appear, chip flip and camera settle all tightened to ±`
- B036:317 — rule 1b: 'src: hadi-chat 2026-12-11' + 02:27/10:14/10:15/11:04 — `- ✅ CLOSED by CTX-H-B036-R: Hadi chat wording re-read verbatim (02:27/10:14/10:15/11:04, ## HADI) — src: hadi-chat 2026-12-11 — pass: CTX-H-B036-R.`
- B037:261 — rule 2: o_06.jpg = plans/jobs/CTX-P-B037/ours/o_06.jpg — `- OPEN: B035 word-map groups draw order vs b036-world (needs a rendered frame). ✅ CLOSED by GAPCLOSE-B037: duplicate of the STABLE word-map line, same measureme`
- B065:165 — rule 1a: 'per Hadi 2026-12-11 16:47' — `- 12-vs-13 arrow count: PLAN decides: 13 shafts, per Hadi 2026-12-11 16:47 thirteen-arrow rule (HADI section above); the cut's ~12 is a defect not to copy, so i`
- B082a:126 — rule 1a: 'Hadi 2026-12-11 16:47' — `- CLOSED gaps[2] (H pass memory-only, main-chat not re-read): main-chat Hadi 2026-12-11 16:47 ARC-13ARROW + Doc-comments search (33, 0 hits) + walkthrough 13:52`
- B093:83 — rule 1a/1c: 'Hadi Doc … 2026-12-10 23:07' / '2026-12-11 16:35 ARC-12' — `- CLOSED gaps[2] H: Hadi Doc comments + main-chat/ARC words re-read by RECIPE-HADI-B093 (## HADI below: 2026-12-07 Doc vessel confusion, 2026-12-10 23:07 NOT-fi`
- B094a:28 — rule 1c: '2026-12-11 16:35 ARC-13' (same form as B093:83; not in the REVIEW sample) — `- **gaps[2]**: H pass used memory only; main-chat transcripts not re-read (time cap) — src: none — pass: ? — maturity: raw — ✅ CLOSED by TLDR-0512 (HADI section`

## Reopened by 6201 (closed in 6184 version → open now): 0
- none. B013:100 ('gaps_closed 0 … (src n-073)') no longer passes closure_stamp (checked: closure_stamp → False; 'gaps_closed=0' → False; 'gap closed by x' still True), but it sits in ## NOEMA as an indented log bullet, so it was never counted as a gap line in either version — gaps_open unchanged by it.

## Beats whose numbers changed
- B036 gaps 4->2 plan_ready False->False
- B037 gaps 4->3 plan_ready False->False
- B065 gaps 4->3 plan_ready False->False
- B082a gaps 10->9 plan_ready False->False
- B093 gaps 4->3 plan_ready False->False
- B094a gaps 1->0 plan_ready False->True

## Checks
- REVIEW-6184 false reopens: B036:316, B036:317, B093:83, B065:165 closed; outside-sample B082a:126, B037:261 closed.
- 8 rightly-reopened lines: B045:232, B050:96, B093:28, B073:132, B050:122, B057:28 still open. B047:103 and B063:73 are closed in BOTH versions on the current tree — other jobs re-closed them since 6184 with new sources (B047:103 TLDR-0602 cites plans/context/b046-050.style.md:10; B063:73 MANIFESTO-0600); 6201 rules not involved.
- Lines closed in the pre-6184 version but open now: 144 (123 stamped). Audited by hand: none names an openable outside source the 6201 rules target (own file/src snapshot, own job id, 'src: none', EVENTS/## HADI pointers, job stamps). Borderline for the reviewer: B037:259 (main-chat 10:14–10:21/11:04, no date) and B082a:127 ('decided by Hadi 16:47', no date) stay open because the rule needs date+time.
- Not accepted on purpose: job's own closing stamp as Hadi date-time ('CLOSED 2026-12-12 00:54 by RECIPE-HADI-B066', 'CTX-H-B032-R 2026-12-11 23:36'), the all-caps '## HADI' pointer as the name (first draft closed B032:27, B066:31, B079a:31, B093:29 that way; removed).
