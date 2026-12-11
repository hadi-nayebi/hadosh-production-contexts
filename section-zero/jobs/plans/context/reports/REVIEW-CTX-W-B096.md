# REVIEW-CTX-W-B096 — reviewer ravi (REVIEW-CTX-W-B096-RW), 18:30–18:34 EST
Worker job CTX-W-B096 (row 0115, W, ARC-15). Review block written first (provisional), verification agrees → no amend. verified_ok 5, verified_wrong 0, effective yes.

1. OK — review/spec.json (563 lines) :478 key "96", :479 start 10:43.533, :480 end 10:51.133, :481 B096 line.
2. OK — conceptual_scenes.py (421 lines) :203 `extra=words(im,EXTENSION,405,417,...)`; :228 `clause=c.cue("before",1.8)-.14`; EXTENSION (:27) = 7 words.
3. OK — conceptual_scenes.py :235 AQUA "lake crossing" alpha 1-out, :236 MINT "keeper" alpha out, :237 RESULTS(TRIP_TIP,MINT,out).
4. OK — final_script.json (1240 lines) :1146 id B096, :1149 "syl": 28, :1150 "speech": 6.1 → 4.6 syl/s.
5. OK — continuity/rel/story.py (531 lines) PARAGRAPH tuple :24-26, the cited sentence at :25; no "to bring the keeper home" clause (cited 23-25, off by one at the start, quoted line inside range).

Flipped raw→checked in context/B096.md: timing, picture, events, alternate (continuity pass). Others stay raw.
playbook fix: W workers should cite the exact line of a multi-line tuple/constant (here story.py:24-26, not 23-25) — start the range on the defining line.
