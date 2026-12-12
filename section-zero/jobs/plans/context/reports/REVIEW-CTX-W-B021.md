# REVIEW-CTX-W-B021 — review of CTX-W-B021 (W, B021, row 0021)
Verdict: effective no — verified_ok 4, verified_wrong 1, new_items 9, sourced 9, duplicates 0, gaps_closed 0, events 0, json_writes 0. FIX-2155: 9 new sourced facts but none closed a named gap (2 gaps opened instead); W family requires closing ≥2 gaps. Redo CTX-W-B021-R row 5465 (redo_of + cause).

1. OK — beat-21 firstFrame 3614 frameCount 246 (timeline.json:624-626) = 2:00.47–2:08.67 @30fps; README.md:9 2D starts 2:00.47; PDF p1 header matches.
2. OK — PDF p1 L6-8: hold galleon size mark/date through "You guessed it right.", camera moves on "add".
3. OK — timeline.json:278-290 b21-pose 0 @120.467 and @122.107, linear to 81 @124.807.
4. WRONG (cite) — substance true (PDF L13-15 prints→ceramic vessels; ARC-3 line HADI_ARC:26 objects lift), but end-frame cite L19-21 misses "over its own mark" on L22; fixed in context/B021.md to pdftotext L20-22 in this job.
5. OK — lines.json:2-3 ChatGPT beat-21 question + beat-22 plane sentence vs final_script.json:205 our B021 plane sentence.

Maturity: verified CTX-W-B021 bullets in B021.md raw→checked (clock, camera, camera track, lift, end frame, narration boundary).
playbook fix: W reports must name the ≥2 gaps they will close before pasting rows — a W pass with gaps_closed=0 is effective no however many sourced rows it adds (FIX-2155); dispatcher should reject W claims whose objective names no gap.
