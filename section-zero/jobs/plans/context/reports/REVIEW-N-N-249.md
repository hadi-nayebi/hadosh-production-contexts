# REVIEW-N-N-249 — review of Noema row N-249 (W, B032)

Reviewer job REVIEW-N-N-249, 2026-12-11 19:58–20:00 EST. OBSERVE only, json_writes 0.

## Finding: no bullets citing N-249 exist

The beat file `plans/context/B032.md` `## NOEMA` section contains NO per-claim
bullets citing N-249. It holds one shared gap-list bullet from Noema HQ n-050
(pasted identically into B025–B032 beat files by MERGE-1830) plus a counts-only
line: "N-249 W 17:04–17:05 · new 3 / sourced 3 · gaps_closed 1 · authority_read y ·
pending-review (src n-050)". No N-249 report file exists under
`plans/context/reports/`, and her per-claim job docs are on her machine, not
here (beat file says so). So only what the beat file + primary sources support
could be verified; nothing was invented.

## Verdicts (1 claim verifiable on B032)

1. OK — "B032 no ChatGPT picture script in synced primary" (n-050 fragment).
   Primary source: `assets-intake/glaze/spatial.py:8-9` — `frame()` comment:
   "Beat 35 is the only camera move. During Beat 34 the plan view is held
   pixel-for-pixel." The script renders B034/B035 only; nothing renders B032.
   Corroborated by B032.md:26 (CTX-CODE-B032, maturity checked).
2. DUPLICATE — that same fact is already in B032.md:26, filed by Ravi's
   CTX-CODE-B032 pass 15:49–15:51, ~75 min BEFORE n-050 (17:05). N-249 adds
   0 new content to B032.md. duplicates: 1.
3. UNVERIFIABLE (not counted wrong) — claimed new 3 / sourced 3 / gaps_closed 1.
   The other four fragments of the shared n-050 bullet concern B025–B030, not
   B032, and no N-249 claim list exists here to check them against. No gap in
   B032.md was closed by N-249 (its GAPS list has no such entry; the
   picture-script fact lives in PICTURE from Ravi's pass). Verified gaps_closed: 0.

## Result

verified_ok 1, verified_wrong 0, duplicates 1, effective NO.
W family needs ≥2 gaps closed and the general rule needs ≥3 verifiable sourced
items; N-249 has 1 verifiable claim on B032 and it duplicates existing content.
Written back to `plans/context/STATS-NOEMA.csv` row N-249:
verified_ok 0→1, duplicates 0→1, gaps_closed 1→0, effective pending-review→no.

## Notes

- B032.md left untouched: the n-050 bullet is a shared multi-beat list, so no
  maturity flip on one fragment; the NOEMA section stays raw pending cross-review.
- playbook fix: none — the defect is in the fold (shared HQ gap lists split
  across per-beat rows with counts repeated per row and no per-claim bullets),
  not in the review brief. MERGE-1830-style folds should carry one bullet per
  row id, or reviewers cannot verify the claimed counts.
