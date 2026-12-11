# REVIEW-CTX-W-B095 — review of CTX-W-B095 (B095, W pass, ARC-15) — 18:20–18:24, reviewer ravi
Provisional block written + committed before verification (7164219). Verification: 5/5 ok, 0 wrong.
1. OK — final_script.json (1240 lines) :1136 id B095, :1138 text "The boat crossed the lake. Now the boat has done something…"; Grounded-Narration.txt (115 lines) :93 identical wording.
2. OK — review/spec.json (563 lines) :473 key "95", :474 start 10:35.800, :475 end 10:43.533, :476 same line.
3. OK — conceptual_scenes.py (421 lines) :222 carry_arrow(im,"lake crossing",…,SENTENCE_TIP,…) inside beat82 (return self.join(82…) :223).
4. OK — conceptual_scenes.py :196 def crossing, :197 comment "same five words keep their positions. The new clause joins below them", :198 layout(SENTENCE…) (cited line is the layout call; comment one line above).
5. OK — continuity/rel/story.py (531 lines) :408 aphrase='The small boat'; bphrase='crossed the lake.' (k==80 block, slabs merge at :410-412).
Amendment: duplicates 0→1 — B095.md lines 36/37 are the same NEIGHBOURS row (only the cited line 207 vs 209 differs); line 36 marked DUPLICATE.
Flips: B095.md rows narration_src, timing, picture, continuity_hint, alternate → checked; gaps[0] "W pass: ChatGPT intake sources not read" marked CLOSED.
Effective: yes (8 sourced rows, 5/5 verified, 1 gap closed).
playbook fix: W workers must check B<beat>.md for an existing NEIGHBOURS row before appending (append-retry wrote it twice).
