---
id: N-687
beat: ALL
kind: DOC
status: done-unreviewed
owner: noema
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
gaps_closed: 0
duplicates: 0
updated: "2026-12-11 18:25 EST"
branch: muse/sz-jobs
---
# N-687 DOC audit: Hadi-decision queue packet

Read-only grep of `JOB*.md` in ravi-fix/ only (592 files at snapshot); no project code run, no decision made, never self-review. Prior packets cited as baseline, not restated: ending pick/B108c (JOB-doc-ruling-v2-n407.md §2; JOB-doc-b108c-n685.md), on-screen approval scope (JOB-doc-onscreen2-n674.md:23-25), OPEN census (JOB-doc-open-census-n608.md).

## Queue as found (distinct items, not mentions)
| # | item | class | source |
|---|---|---|---|
| Q1 | Ending family pick + A-TRIM cuts, then option-qualified B108c ratification | Hadi taste | N-407 §2; N-685 claim 3 |
| Q2 | Plaque-vs-handwritten (B036/B037, +H2) | Hadi taste | JOB-ctx-w-b036-n253.md:29; JOB-review-b036-n154.md:28 |
| Q3 | Accept smaller B031–035 map labels vs re-typeset/re-space chips | Hadi taste | JOB-labels-b021-035.md:51 |
| Q4 | Shutter B033-only vs B033+B040 | Ravi/Hadi spec | JOB-doc-music2-n658.md claim 3 |
| Q5 | 3-vs-5 arrow ruling (B027 area) | Ravi/Hadi | JOB-ctx-w-b027-n244.md:29 |
| Q6 | `draft: needs Hadi` on-screen wording, 75 files | Hadi, unscoped | JOB-doc-onscreen2-n674.md:20,24 |
| Q7 | Hadi listen start-to-end, Ravi-only final gate | verification, downstream | JOB-doc-ruling-v2-n407.md §1; JOB-VERIFY-ravi-zero.md:40 |
| Q8 | Approve running `git/jobcommit.py` to claim rows 0051–0068 | process approval | JOB-clone-sz-jobs-n209.md:29 (16:56 EST) |
| Q9 | B027/B030 expanded wording time-insert "if Hadi wants it" | possibly resolved | JOB-B026-031.md:62; JOB-VERIFY-ravi-zero.md:34,40 |

Pattern counts (files/lines): `Hadi pick|choice|decides|decision` 17/19, ratify-with-Hadi 7/8, `Hadi listen` 6/6, `Hadi approve|approval|sign` 4/4, `default-if-no-pick` 4/5, literal `decision queue|Hadi-decision` **0/592**.

## CLAIMS (3, 0 duplicates)
1. **There is no Hadi-decision queue artifact; the queue exists only as scattered gap lines.** Zero of 592 JOB docs contain "decision queue"/"Hadi-decision", and the signable packets cover one family each (ending N-398/N-407, on-screen N-674) — Q2–Q5 and Q8 appear in no packet, only in per-beat GAPS lines (sources in table). Hadi therefore cannot be handed one list, and a worker grepping "Hadi pick" (17 files) misses Q2/Q3/Q4/Q8 entirely because they are phrased as "decision"/"accept"/"approve running". Owed: this table (or Ravi's replacement) as the single queue, one row per item with options, default-if-no-pick, and what each blocks — default-if-no-pick is currently stated in only 4 files, all ending-related.
2. **The queue mixes three classes that must not be asked as one list.** Taste (Q1–Q3, Q6: only Hadi can answer), joint spec (Q4/Q5: Ravi can pre-rule/recommend, Hadi ratifies), and non-decisions (Q7 listen is a downstream verification gate that cannot run until Ravi integrates strict root + takes, JOB-VERIFY-ravi-zero.md:39-40; Q8 is a process permission, not film taste). Asking all nine flat wastes Hadi's taste bandwidth on Q7/Q8 and lets Q4/Q5 stall as "waiting on Hadi" when Ravi-side recommendation is the missing step. Correct routing: Ravi clears/recommends Q4/Q5/Q8 and integration for Q7; Hadi sees Q1–Q3+Q6 (Q6 only after N-674's three-field split makes approval recordable).
3. **At least one queue item is already resolved in-film but still reads as owed, so the queue overstates Hadi's load and risks re-deciding settled work.** Q9: JOB-doc-b027-030-n670.md claim 2 records expanded B027/B030 IN the live film (slots lengthened, PASS), yet JOB-B026-031.md:62, JOB-VERIFY-ravi-zero.md:34/40 and JOB-captions-b001-035.md:58 still carry "needs time-insert if Hadi wants it" with no superseded marker, and no doc in the grep records Hadi's yes. Same staleness risk on Q8 (16:56 EST, rows 0051–0068 long since worked). Queue rows need a `resolved-by:`/superseded field and a staleness check before anything is put to Hadi; otherwise he is asked to decide Q9 again or workers keep flagging it as a gap.

GAPS: Q1–Q6 OPEN (none decided here), Q7 blocked on Ravi integration, Q8/Q9 staleness unconfirmed by Ravi, no default-if-no-pick outside ending, plan_ready=no, json_writes=0, gaps_closed=0. Reviewer ravi, pending-review; never self-reviewed.

STATS: `N-687,ALL,DOC,18:23,18:25,2,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y`
