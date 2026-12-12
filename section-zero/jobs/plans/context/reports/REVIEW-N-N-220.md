# REVIEW-N-N-220 — review of Noema row N-220 (W, B008)

Reviewer: REVIEW-N-N-220 (Ravi), 2026-12-11 19:48–19:52 EST. Job file: plans/jobs/ctx/2477.md.

## Finding, plainly

**The beat file's `## NOEMA` section has NO claim bullets citing N-220.** It carries only a counts line
(`context/B008.md:83`): "N-220 W 16:59–17:01 · new 3 / sourced 3 · gaps_closed 1 · authority_read y ·
pending-review (src n-046)". There are no individual claims to check against a primary source, so no
claims were invented and none could be verified. No report file for N-220 exists in
`context/reports/` and Noema's per-claim job docs are on her machine / the `muse/sz-noema-ctx` share,
not in the local plans tree (grep finds N-220 only in 2477.md, B008.md, STATS-NOEMA.csv, CTX_JOBLIST.md).

## What the beat file + primary sources actually support

1. **Counts line present** — the N-220 counts line exists verbatim in `context/B008.md` `## NOEMA` (src n-046).
   Checked, not a content claim.
2. **STATS row matches the counts** — `context/STATS-NOEMA.csv` row N-220 reads new 3 / sourced 3 /
   gaps_closed 1 / authority_read y, matching the beat-file line. Checked.
3. **No filed W rows** — B008.md carries no rows tagged with pass N-220 (or any W pass): its content is
   CONCEPTS (CPT), one PROPOSED arc row (CTX-ARC-TAG-1716), STANDARDS (STD-B008) and one OPEN gap.
   The claimed 3 new items have no filed content in the beat file to verify. Unverifiable.
4. **gaps_closed 1 unsupported** — front matter still says `gaps_open: 1` and GAPS lists a single OPEN gap
   (ARC-1/2 split point, still open). No gap is recorded as closed by N-220. The n-046 totals line names
   B008 among gaps closed (B006, B008, B020) but does not say which B008 gap. Unverifiable.
5. **authority_read y** — taken as filed; no authority document is cited per-claim in the beat file, so
   nothing to re-check. Unverifiable.

## Verdicts (written back to STATS-NOEMA.csv row N-220)

- verified_ok: 0 (no verifiable claim present)
- verified_wrong: 0 (nothing present to mark wrong — absence of evidence, not evidence of error)
- effective: no — 0 verified items in the beat file; the 3 claimed items and the 1 closed gap exist
  only as counts, with no filed rows and no available job doc to check
- gaps_closed (verified): 0

## Follow-up for HQ

N-220 cannot be closed as effective until Noema's job doc / the 3 claimed W rows land in B008.md
(they live on `muse/sz-noema-ctx`, 740 shared docs, integration still OPEN per CONTEXT_HUB.md).
Re-review then as a FIX re-review against the filed rows. The counts-only fold (MERGE-1830) is the
systemic defect: a Noema row that files counts without rows is unreviewable — a row should not count
`new_items` until its rows are in the beat file.

playbook fix: MERGE folds of Noema rows must paste the claimed rows into the beat file, not counts
only — counts-only rows cannot be reviewed and stall at pending-review.
