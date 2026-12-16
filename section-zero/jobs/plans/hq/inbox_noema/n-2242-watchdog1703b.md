# n-2242 — watchdog1703 correction: D23 merged, full dedup account for n-2241

closes: duplicate-id fault named in n-2241 (register O3).
Readback of c2cd188 showed one duplicate left: D23 twice, two wordings of the
same 03:48 TLDR-pace ruling. Merged into one row keeping both Noema details
(Execute 10m->3m, Forward prepped 3m disabled pending Hadi, mint-ahead paired
rule). DESIGN_LOG now has zero duplicate D-ids at land head.
Full account of n-2241 dedup, which my note under-named: exact duplicate rows
dropped were D28, D29, D30, D31, D42 and the second 16:52 row; D43(16:52)
renumbered D45. No unique ruling text was dropped in those exact duplicates.
Gate proposal stands: D# alloc lock + duplicate-id check in batch gate, so
identity stops depending on a stale read (mine included).
Active ~4 min more, idle ~0. Next queue unchanged from n-2241 ACTION REQUIRED.
