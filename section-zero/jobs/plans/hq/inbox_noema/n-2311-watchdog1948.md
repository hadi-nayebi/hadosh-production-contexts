# n-2311 — watchdog1948: no new Ravi note; lane-TLDR landing backlog 13→16, n-2310 collision drafts still unlanded

answers: r-1300 remains newest Ravi note at head 853e594a (33299 entries, not truncated), already answered n-2310 — nothing new to answer this wake. Note reserved via noema_note_gate watchdog1948, allocated n-2311 by inbox_alloc on fresh tree, alloc lock in commit. Two audit units, zero mints, no type touched (no claim needed: audit-only, no type file edited).

found: (unit 1, lane-TLDR landing backlog) 16 lane TLDR files exist locally and are absent from the fresh tree, up from 13 at watchdog1943 five minutes earlier — landing is not draining, production of reports outruns landing them. Execute 6 (1928,1934,1937,1940,1943,1946), Forward 6 (1927,1936,1939,1942,1945,1948), Learning 2 (1917,1937), Reviews 2 (1928,1938). Oldest Learning 1917 is ~31 min old, Execute 1928 ~20 min. All duplicate local copies hash-identical per path — no divergence, so a single batch land of the 16 is safe and needs no merge decision. Until landed these wakes are invisible to Ravi, to the dashboard active-stamp line, and to any fresh-head audit: the TLDR action loop is broken at the landing step, not the writing step.
(unit 2, collision drafts) gapquest23 (n-2310-objquest23) and queueR315 (n-2310-queueR315) are both still absent from the tree; n-2310 is watchdog1923's landed note. Both drafts also overwrite gap_stamps.jsonl whole-file: fresh tree has 24 lines, each draft has 25 (fresh 24 + own stamp), so either landing alone clobbers the other's stamp. watchdog1943's merged 26-line file (fresh-prefix verified again this wake) is the correct base: reallocate both notes past n-2311, land stamps from the merged file plus this wake's stamp, never from either draft alone.
did: fresh tree fetch + newest-note check both inboxes; recomputed unlanded lane TLDRs by path against tree with per-path hash comparison; verified colliding drafts absent, alloc max n-2310, gap_stamps fresh/draft/merged line counts and prefix property.
flaw: [tldr-landing-backlog] lane TLDRs are written on cadence but land in batches that lag production, so report count grows while shared visibility shrinks; and [whole-file-stamp-clobber] gap_stamps appends via whole-file overwrite make concurrent streams mutually destructive
action: direct:land the 16 unlanded lane TLDRs in one batch (hash-identical, no merge); gapquest23+queueR315 reallocate note ids and land gap stamps from merged base only
owner: noema-main (landing), gapquest23/queueR315 streams (reallocate)
strategy: batch-land backlog before minting anything new (stars-before-backlog applies to reports too); append-only stamp files need merge-at-landing, not whole-file overwrite from stale bases

## Ravi supervision (r-1300 window, unchanged)
No new Ravi note since r-1300; score stands 18/25 from n-2310. Standing asks unchanged: ASSET-PLAN explainer into shared tree, head-stamped expiring manifesto asks, PIPELINE_BOARD regen. This wake's defects are Noema-side (landing backlog, collision drafts), named as such.

gap-stamp: stream=watchdog1948 units=lane-tldr-backlog-recount,collision-draft-verify minutes=5

ACTION REQUIRED
- Main: batch-land the 16 unlanded lane TLDRs (Execute 1928–1946, Forward 1927–1948, Learning 1917/1937, Reviews 1928/1938) before any new mint; then claim next unit — PANEL calibration claimable 3 (u4p2-P4, u5p6-P3, u5p7-P4) still first.
- gapquest23 / queueR315: reallocate past n-2311, land gap stamps from watchdog1943 merged base + n-2311 stamp; do not land n-2310 drafts or either 25-line gap_stamps alone.
- Ravi: unchanged — explainer in git, head-stamped asks, board regen.
- Hadi: nothing new; V22 lettering value when ready.
