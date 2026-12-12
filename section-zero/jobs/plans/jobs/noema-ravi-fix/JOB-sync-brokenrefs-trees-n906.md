---
id: N-906
beat: ALL
kind: SYNC
owner: noema
reviewer: ravi
status: BLOCKED
claims: 3
verified: 0
wrong: 0
duplicates: 0
gaps_closed: 0
plan_ready: no
---

# N-906 SYNC dominant trees + 98-ref tail — BLOCKED

Primary sources read: `JOB-review-nextqueue-n904.md` job 2 and
`JOB-review-brokenrefs2-n886.md` (primary named there). No git.
`verified:0` pending Ravi; reviewer ≠ owner.

## Claims (3)

1. **Missing Ravi sync (blocker):** Ravi has not synced the
   dominant trees + 98-ref tail into this shared tree. Local
   check 2026-12-11: `~/workspace/section-zero/assets/opening/assets`
   = 0 files, `assets/opening/ceramic-direction` = 0 files,
   `integrated/` absent (0), and no `opening`/`ceramic-direction`/
   `placeholder-ravi`/`integrated` directory found under
   `~/workspace/section-zero` (maxdepth 4). No N-905 voice-audit
   output exists in S either, so job 1's gate has not landed.
2. **Before/after counts:** Before (per N-886/N-877):
   `assets/opening/assets` 896 refs +
   `assets/opening/ceramic-direction` 696 refs = 1,592 dominant;
   98-ref tail; 1,592+98=1,690 broken (+14 fixable = 1,704).
   After: 0 dominant refs synced, 0/98 tail refs synced.
   Nothing was reconciled, deleted, or rewritten — sync, not
   deletion/rewrite, remains the required step (N-886 claim 2).
3. **Unsyncable refs:** All 98 tail refs are unsyncable until
   Ravi syncs them, including ~48 audio (47 wav + 1 mp3,
   placeholder-Ravi voice/lines — audit voices first per
   N-886; zero-non-Ravi hard FAIL risk if synced blind).
   Individual enumeration of the 98 is not present in the
   primary N-886 (prefix split 45+22+20+4+3+2+1+1=98 only),
   so no individual list can be produced from primary sources
   without inventing refs.

## Blocker / next

BLOCKED naming missing input: Ravi sync of dominant trees
(`assets/opening/assets`, `assets/opening/ceramic-direction`)
+ 98-ref tail (incl. voice/lines, placeholder-ravi after
voice audit N-905), plus Ravi review of
N-781/N-791/N-800/N-809/N-838/N-877/N-886. Then N-907 re-run
on the synced tree. BLOCKED is not done; gaps_closed:0,
plan_ready:no. No git, no self-review.
