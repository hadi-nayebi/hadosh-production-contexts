# Report CTX-CODE-B074-B082 — grounded/ as SOURCE_MAP authority for B074–B082

CODE OBSERVE pass, beats B074–B082. Read assets-intake/grounded/story-timeline.json (82 lines) and grounded/grounded.timing.json (2871 lines). Added per-beat seconds, full narration line and word-timing summary to plans/context/B074.md … B082.md as PROPOSED raw bullets, each with verified file:line cites (wc -l + grep -n + sed).

STATS new_items=36 sourced_items=36 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no

CLAIMS:
1. B074 grounded line is "We got from barco back to the idea of a boat. Suppose we covered the word itself and left a description. Would you still find it?" — src: assets-intake/grounded/story-timeline.json:4 and grounded.timing.json:2.
2. story-timeline seconds and grounded.timing seconds disagree for B074 (7.2 vs 7.67), B077 (7.7 vs 9.5), B078 (8.1 vs 8.3), B080 (8.4 vs 9.03), B082 (7.5 vs 7.73); they agree for B075, B076, B079, B081 — src: story-timeline.json:3,15,19,27,35 and grounded.timing.json:2,394,561,837,1125.
3. Every B074–B082 beat file already holds a machine-copy narration bullet (src: none) whose text differs from the grounded line — recorded as an OPEN gap per beat — src: plans/context/B074.md:20, B075.md:20, B076.md:20, B077.md:20, B078.md:20, B079.md:20, B080.md:20, B081.md:20, B082.md:20.
4. Lowest-confidence words: B076 "in" conf 0.08 at 5.32 s, B078 "names" conf 0.40 at 0.88 s, B079 "close." conf 0.49 at 5.83 s — src: grounded.timing.json:266,561,705.
5. Grounded section offsets run 0.0 s (B074) to 64.0 s (B082), voice starts 0.46–0.68 s into each beat, last word ends 4.14–8.50 s — src: grounded.timing.json:2,170,266,394,561,705,837,987,1125.
