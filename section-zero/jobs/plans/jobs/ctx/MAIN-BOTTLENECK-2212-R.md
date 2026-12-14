---
id: MAIN-BOTTLENECK-2212-R
family: MAIN
beat: ALL
owner: ravi
lane: dispatcher
status: done
claimed_by: dispatcher
target_file: "plans/context/jobguard.py + plans/context/tests/test_stamp_loss.py"
check: "test_stamp_loss.py exits 0; postgrep evidence 0 stamp/status-flip losses after merge_fm fix; ESC rows claimed before deadline in dispatcher LOG for a fresh window"
redo_of: MAIN-BOTTLENECK-2212
updated: "2026-12-14 03:14 EST"
attempts: 0
cause: "Review 2026-12-14 00:16 EST effective:no ok4/wrong2: ESC 30392-30592 missed dl22:45-50 (3 missed twice); 8 status flips reverted after 22:20 fix (L-694), merge_fm+case E landed later unverified by this row."
review_claimed_by: "reviews"
review_claimed_at: "2026-12-14 03:13 EST"
effective: "yes"
---

done 4 EST MAIN-BOTTLENECK-2212-R


Verify, from artifacts only, that both failed check clauses of MAIN-BOTTLENECK-2212 now hold: (1) no stamp/status-flip loss after the jobguard.merge_fm fix (cite postgrep/lesson evidence with timestamps, run test_stamp_loss.py); (2) ESC/deadline rows are claimed by dispatcher before deadline in a fresh measured window (dispatcher LOG / row claimed stamps). If either fails, fix the mechanism or mint the exact follow-up row; never restate the original missed deadlines as met. Flip done-unreviewed with evidence; one jobcommit; no GitHub.

## REPORT (dispatcher worker, 2026-12-14 02:38 EST) — clause 1 PASS, clause 2 FAIL → follow-up minted

Original missed deadlines are NOT restated as met: ESC 30392–30592 missed dl22:45–22:50 (and 30512/30552/30592 again dl23:20) per MAIN-BOTTLENECK-2212 review 00:16 EST.

### Clause 1 — stamp/status-flip loss after merge_fm: PASS (job rows)
- `python3 plans/context/tests/test_stamp_loss.py` run 02:35 EST: exit 0, `RESULT ALL PASS 5/5`, incl. case E (rev2218 remote status flip vs local updated-bump → status done, both body lines survive). jobguard.merge_fm field-by-field vs base, status by rank (context/jobguard.py:106, wired merge_row:144).
- Postgrep evidence: hq/LESSONS.md:2361 rev2248 postgrep lost=0 at 23:02 EST (after L-694 merge_fm fix 22:52 EST, LESSONS.md:2321). No later lesson through L-717 (02:24 EST) records a job-row stamp/status-flip revert from the merge path; L-700 (23:52) is flip-claims not landed (producer side, stamps restored), L-717 (02:24) is HQ.json append loss, a different file/mechanism with its own grep gate — neither is merge_fm regressing.
- Scope honesty: this is test + recorded postgrep + absence of a recorded recurrence, not a fresh Noema postgrep (she was silent 23:10–01:43, L-713).

### Clause 2 — ESC/deadline claimed before dl, fresh window: FAIL
Window: dispatcher LOG esc-preempt claims 2026-12-14 00:03–02:34 EST, 10 claims, measured against body/waiting_for dl:
- Before dl (8): 10398 dl01:13 claimed 00:03; 10512 dl01:30 claimed 00:03; 10618 dl01:55 claimed 00:06; 31990 dl01:15 claimed 01:00; 34065 dl02:40 done 02:12; 34272 dl02:50 claimed 02:25; 34312 dl03:00 claimed 02:34; 34352 dl03:00 claimed 02:34.
- Past dl (2): 12314 dl2026-12-13 23:30 claimed 00:08; 31722 ESC-LIVE-PROMO-DIVERGE lane:main dl01:40 claimed 01:48 (row body: "dl 01:40 past due, unclaimed").
- Worse by machine deadline: 10398/10512/10618 fm `deadline:` still 2026-12-13 19:30/19:45/20:00 EST at claim — body re-owns (dl01:13/01:30/01:55) never moved fm, and strategy.unclaimed_deadlines prefers fm deadline over waiting_for dl (context/strategy.py:122-131).
- Mechanism: lane_queue.overflow() leads only with id ESC-* rows from claimable('dispatcher') (context/lane_queue.py:338-345); non-ESC deadline rows and ESC rows laned main/noema never lead the listing the dispatcher claims from (NUMBERS.json 02:32 esc_unclaimed: 19273 main dl02:45, 30712/30752 noema, 33985 ESC-B099-INTEGRATE-0200 main dl03:00).

### Follow-up minted (exact, per job instruction)
- Row 34392 ESC-CLAIM-BEFORE-DL-0235, lane dispatcher, dl2026-12-14 03:10 EST, target plans/context/lane_queue.py + plans/context/strategy.py, consumer `python3 plans/context/lane_queue.py overflow`, planted tests for stale-fm re-own + lane:main ESC through the consumer listing. Verified claimable: overflow head at 02:35 EST shows 34392 first of 5.
- consumer-check: `python3 plans/context/lane_queue.py overflow` → head `34392 ESC-CLAIM-BEFORE-DL-0235 → plans/context/lane_queue.py + plans/context/strategy.py` (5 claimable); test_stamp_loss.py exit 0, 5/5.

Flip: done-unreviewed. Files changed: this row + jobs/ctx/34392.md (minted). No GitHub calls; live untouched.

## REVIEW reviews REV-0313-1214 2026-12-14 03:14 EST: effective yes
Re-measured independently (L-714/L-723): Reviewer re-ran test_stamp_loss.py: RESULT ALL PASS 5/5 exit0 (case E). Clause2 FAIL honestly measured, follow-up 34392 minted and itself reviewed eff-yes this run; original missed dls not restated met. ok4/wrong0.
