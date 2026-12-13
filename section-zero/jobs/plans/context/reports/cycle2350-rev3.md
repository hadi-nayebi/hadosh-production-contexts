# Reviewer R3 cycle2350 — B107 append verification
wrong 1/5

1. OK — front_matter.plan_ready: B107.txt:4 reads "plan_ready: yes" and B107.txt:3 reads "collection: b106-110"; claim matches.
2. OK — front_matter.gaps_open: B107.txt:6 reads "gaps_open: 0"; unstamped OPEN mentions exist in body (e.g. B107.txt:63 pre-gap OPEN, no CLOSED on that line); claim matches.
3. OK — front_matter.sources_read: B107.txt:7 reads "sources_read: 0" while B107.txt:5 reads "passes_done: 15" and body records passes; undercount characterization matches.
4. WRONG — open_count: claim says 39 lines contain OPEN and 26 of those carry no CLOSED stamp. Exact count in B107.txt (313 lines) is 41 lines containing OPEN, 27 of those with no CLOSED on same line. B107.txt:63 is indeed a substantive unstamped pre-gap example, but both counts are off by the stated totals, so claim as written is wrong.
5. OK — arc: B107.txt:23 reads "ARC-16 (Same word, different direction · bank)" with bank-by-river context; beat serves ARC-16, not an ARC gap; claim matches.
