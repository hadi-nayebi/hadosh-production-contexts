---
id: N-689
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
# N-689 DOC audit: player-verification owed packet (follow-up to N-640)

Read-only grep of `JOB*.md` in ravi-fix/ only; no project code run, no player opened. Snapshot during concurrent writes: 592 JOB files, 132 match N-640's owed-pattern union. ARC-tag: pipeline-integrity / player-verify. Never self-review; reviewer ravi, pending-review. Claims below are packet-structure findings, not a recount of N-640's census/breakdown.

## CLAIMS (3, 0 duplicates vs N-640)
1. **The owed packet spans the whole film; no single stretch clears it.** By frontmatter beat bucket, the 132 owed-marker files fall in every 20-beat band: B001–B020 21, B021–B040 22, B041–B060 15, B061–B080 19, B081–B100 18, B101–B120 12, plus 16 beat=ALL and 9 with no parseable beat. A closable packet must therefore be segmented per band (plus an ALL/cross-cutting section for root/caption/music items, e.g. `JOB-doc-caption-wiring-n655.md`, `JOB-doc-root-fallback-n681.md`), each segment signed off in player separately — one spot-check cannot discharge the packet.
2. **Schema split blocks machine-tracked closure.** Of the 132, only 27 carry top-level `kind:` while 106 carry the older `family:` field, and only 72 carry any `plan_ready:` line (0 say yes); yet all 132 name `reviewer: ravi` and an `effective:` value, in nested/inline variants (e.g. `JOB-ctx-code-b001-n440.md` review:{...} vs `JOB-doc-player-owed-n640.md` flat fields). Status also splits 113 done-unreviewed / 19 plain done despite the owed marker. Until owed rows share one schema, a dashboard cannot reliably list, route, or flip them closed when player checks happen.
3. **Text PASS and player-owed coexist in the same docs — the packet must separate the two verdicts.** 92 of 132 owed-marker files also contain `PASS`, 10 explicitly conditional/rough pass; e.g. `JOB-B011-015.md`: "PASS B011-B015 slot/wording/LUFS/sha. Listen-in-player still owed." and `JOB-ctx-code-b001-n440.md` preflight PASS alongside "not frame-verified". Packet rule proposed for Ravi: every owed row carries two verdict fields — text_verdict and player_verdict (eyes frames + ears listen, clip voice identity in RAVI ONLY mode) — and no row flips to done/plan_ready on text PASS alone. Falsifier: if Ravi instead rules text PASS sufficient for any band, that band's rows should be explicitly exempted in the packet, not left ambiguous.

gaps_closed=0, duplicates=0, plan_ready=no, effective=pending-review.

STATS: `N-689,ALL,DOC,18:23,18:25,2,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y`
