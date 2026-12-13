## Review rev3 cycle2315 B074 append (different-worker)
1. PASS frontmatter beat B074, collection b071-075, plan_ready yes, passes_done 15, gaps_open 0, sources_read 0, updated "2026-12-12 13:04" — sed -n '2,8p' recount matches each field — plans/context/B074.md:2
2. PASS narration 16 words, 100 chars incl spaces, 85 excl spaces, 2 sentences, live cut line not grounded "barco" line — recount 16/100/85, sed lines confirm text — plans/context/B074.md:24
3. PASS ARC-9 (House tour), patrol/sport/transport steps, hadi-chat 2026-12-11 16:35 ARC-9 — sed line matches — plans/context/B074.md:23
4. PASS plain OPEN count 92 occurrences on 60 lines in 845-line file, gaps_open 0 governs — grep -o OPEN | wc -l = 92, grep -c OPEN = 60, wc -l = 845 — plans/context/B074.md:6
5. PASS stale OPEN (arc) line already carries CLOSED keep-cut-order stamp, no new closure claimed — sed line shows ✅ CLOSED by GAPCLOSE-B074-ARC9-0650 — plans/context/B074.md:110
wrong=0/5 plan_ready=no
