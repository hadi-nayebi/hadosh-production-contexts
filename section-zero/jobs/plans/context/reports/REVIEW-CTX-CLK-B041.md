# REVIEW-CTX-CLK-B041 — review of CTX-CLK-B041 (B041, CLK, row 2346) — 18:43–18:46 EST
Verdicts (5/5 ok, 0 wrong):
1. OK — cut voice 267.66→270.24: words.json raw "Which" [267.56,267.8], "way." [269.9,270.14], "arrows" 268.06, "same" 269.68; +0.10 rule at CLOCK.md:2 (Method line), B041 row CLOCK.md:11 = 267.66/270.24.
2. OK — final_clock "41" = {start 267.6667, end 271.8333} (read from polish/scratch-b2/frs/final_clock.json; same key/values the report cites as assets-intake/review/final_clock.json). Δ vs cut +0.01 matches CLOCK.md:11.
3. OK — spec.json beats.41 start "4:24.300" (=264.300), end 4:28.467 → 3.36 s early vs cut, matches CLOCK.md:11 (−3.36).
4. OK — B41-J1/timeline.json word_times_film arrows 282.558, same 284.158 (L4–6); deltas +14.398/+14.378 recomputed.
5. OK — pause before: "too." end 266.40+0.10 = 266.50 → 267.66 = 1.16 s; after: 270.24 → "Look" 271.44+0.10 = 271.54 = 1.30 s.
Not checked independently: live-absence (relies on CLOCK.md film "—" + frag_log row; no GitHub in queue mode) — accepted.
playbook fix: worker should cite the actual local path of final_clock.json (found only at polish/scratch-b2/frs/final_clock.json, not assets-intake/review/) so reviewers don't hunt.
STATS verified_ok=5 verified_wrong=0 effective=yes json_writes=0
