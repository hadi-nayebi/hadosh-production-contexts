## Review rev5 cycle2315 B076 append (different-worker)
1. PASS frontmatter beat B076, collection b076-080, plan_ready yes, passes_done 14, gaps_open 0, sources_read 0, updated 2026-12-12 09:47, wc -l 811 — sed -n 2,8p matches each field, recount 811 lines — plans/context/B076.md:2
2. PASS narration exact 22 words, 108 chars — sed -n 24p shows the quoted timber-cabin/stone-manor text, recount 22 words/108 chars — plans/context/B076.md:24
3. PASS ARC-9 House tour, house map read same way wood/brick/stone, hadi-chat 2026-12-11 16:35 ARC-9 — sed -n 23p matches — plans/context/B076.md:23
4. PASS plain OPEN count 33 — grep -c OPEN recount 49, OPEN+CLOSED recount 16, 49-16=33; examples sed-verified — plans/context/B076.md:112
5. PASS counted OPEN gap bullets carry CLOSED stamps in place, incl. materials and icon-fade/arrow-count by GAPCLOSE-B076-0645 — sed -n 131,132p both show CLOSED stamps, gaps_open 0 at line 6 — plans/context/B076.md:131
wrong=0/5 plan_ready=no
