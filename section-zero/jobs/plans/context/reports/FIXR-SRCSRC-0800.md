# FIXR-SRCSRC-0800 — producer report (dispatcher worker, 2026-12-13 22:22 EST)

Row 6477: sweep the src-colon-src cite class in plans/context/B*.md and close the producer-gate hole. A different reviewer re-measures.

## STATS
- Before: literal src-colon-src = 1 line (B086.2.md:192); src-colon-space-src variant = 5 lines (B085.md:485; B092.1.md:113-116,118); *.style.md = 0. Total class 6 lines.
- After: both patterns + src-digit-slash over plans/context/B*.md = 0 lines; *.style.md = 0.
- Ambiguous remainder in B*.md: none. Out-of-class legacy bare src-slash: 77 lines B*.md / 94 context/*.md, in citegate_baseline.txt, new ones refused.
- Planted scratch citegate tests: plain, numbered-prefix, and bare planted cites refused exit 5; clean scratch exit 0; citegate on B092.1.md, B085.md, B086.2.md exit 0.
- gaps_closed=0 json_writes=0 plan_ready unchanged.

## CLAIMS
- B092.1.md numbered-prefix B092a cites now point to plans/context/B092.1.md at remapped, sed-verified lines 104, 95, 96, 78, 20, 52, 53, and grep-evidence line 43 (B092a.md is a tombstone to B092.1.md).
- B085.md:485 now cites plans/context/B084.md:159 as an outside-source cite; B086.2.md:192 meta label now reads src-prefix defect L-199.
- plans/context/citegate.py SRCSRC extended to numbered src-digit-slash prefixes and the bare src-colon-src-cite form (meta class mentions exempt); jobcommit.py already runs citegate before queueing, so new rows cannot reintroduce the class.
