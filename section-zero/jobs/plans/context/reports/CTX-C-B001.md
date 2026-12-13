# CTX-C-B001 row 0249 — producer report

2026-12-13 02:57 EST, owner ravi. Beat file written first; no scene JSON/assets, no direct GitHub.

## STATS
- grep -c 'pass: CTX-C-B001' plans/context/B001.md: before 0, after 8 (7 event rows under ## EVENTS + 1 GAPS line; awk EVENTS..PROPOSED count 8).
- Cut range 0.000-5.267, film-cut offset 0.000 (plans/context/CLOCK.md:6; B001.md ## CLOCK clock_row).
- Grid: 0.5 s ours|cut pairs p00_0.0..p10_5.0 (CTX-P-B001, checked) reused, no new render claimed.
- json_writes 0.

## CLAIMS
- 7 event rows event|cut t|live t|delta|verdict|src under ## EVENTS: static opening CONFIRMED, LLM wipe 1.07-1.70 CONFIRMED bracketed, book/WORDS 1.72-2.33 CONFIRMED bracketed, cut CRT glitch at 2.5 NEW in cut/MISSING in live intentional, NUMBERS 2.47-2.93 CONFIRMED bracketed, settled hold 3.5-5.0 CONFIRMED, beat end 5.267 CONFIRMED vs B002 P3 5.30 neighbour.
- 1 GAPS line OPENED with src: LLM start sources disagree 1.07 vs 1.20/1.27 (>0.1 s), 0.5 s grid only brackets; ±0.1 cut frames at predicted t±0.1 not yet extracted.
- All srcs are existing files/sections (desc_v4.json panels 1-2, CTX-P-B001 pair PNGs, CLOCK.md:6-7, B002.md storyboard).
