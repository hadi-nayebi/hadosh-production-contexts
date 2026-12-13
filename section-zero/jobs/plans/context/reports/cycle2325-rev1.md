## Review rev1 cycle2325 B084 append (different-worker)
1. PASS frontmatter: beat B084, collection b081-085, plan_ready yes, passes_done 14, gaps_open 0, sources_read 0, updated "2026-12-12 22:43" match audit — plans/context/B084.md:2
2. PASS narration: "In English, it’s boat. In Spanish, it’s barco. See where the Spanish example lands." recounts 14 words, 83 chars incl. spaces/punctuation — plans/context/B084.md:24
3. PASS arc/concept: ARC-12 (Language space), concept C081-085-8, TEACHES C081-085-8, RELIES ON C081-085-7 and C051-055-5, SETS UP B085 name changes, meaning stays — plans/context/B084.md:23
4. PASS plain OPEN count: grep -c '^- OPEN' = 2 at lines 58-59, both CLOSED-stamped, 0 unstamped; wc -l = 641 now = 632 pre-append + 9 append lines — plans/context/B084.md:58
5. PASS stale-gap/gaps_closed honesty: no unstamped plain OPEN line to close, both already CLOSED-stamped in place, gaps_closed=0 with no closure claimed — plans/context/B084.md:59
wrong=0/5 plan_ready=no
