# CTX-CLK-B041 — CLK pass, B041 (ARC-4), row 2346 — start 18:40 end 18:42
- Pasted 8 rows into context/B041.md ## CLOCK (above ## STABLE): cut voice start/end + word onsets, final_clock window, silences before/after, spec offset warning, NOT-LIVE note, planned film times (B41-J1), planned−cut deltas, OPEN handover gap.
- B041 is NOT live and has no built film times; only planned word times (B41-J1/timeline.json). Cut→planned delta +14.40 ("arrows") / +14.38 ("same").
- final_clock "41" start agrees with cut voice (+0.01) — usable here, unlike B040 (+0.27).
- New OPEN gap: B040 held voice end 281.278 → planned B041 voice ≈282.05 = 0.77 s pause vs cut 1.16 s.
- Correction: CLK-R-B041 delta ≈+14.5 used raw ASR; with +0.10 rule it is +14.39.
- gaps[0] film_t0/offset at B041: partially closed (planned-film offset measured; live not built).
STATS new_items=8 sourced_items=8 events_added=0 gaps_closed=1 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. Cut "Which" raw 267.56 → 267.66; "way." end 270.14 → 270.24; "arrows" 268.06→268.16; "same" 269.68→269.78 — src: plans/jobs/CLK-ALL/words.json; context/CLOCK.md:3, :11
2. final_clock.json "41" = 267.6667 → 271.8333 — src: assets-intake/review/final_clock.json key "41"
3. Planned film "arrows" 282.558, "same" 284.158 — src: plans/jobs/B41-J1/timeline.json L4–6
4. Silences: 266.50→267.66 (1.16), 270.24→271.54 (1.30) — src: words.json "too." [266.1,266.4], "Look" [271.44,271.96]
5. Not live — src: context/B041.md SOURCES READ frag_log row; CLOCK.md:11
