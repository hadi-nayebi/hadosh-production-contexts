# REVIEW-CTX-S-B037-R — review of CTX-S-B037-R (row 4005)
- Reviewer row 5640, 2026-12-12 00:25 EST. Review block written into 4005.md first (00:24).
- Claims re-checked against sources: 5 ok / 0 wrong.
  1. grid = reference speed, above faster/below slower — B037.md narration (:77/:151) + scene.py:158 tip z +0.78/-1.14 ✓ (cite :145 now points at boat-tags row; shifted +6 by own paste).
  2. visual sequence times — B037.md EVENTS + FRM frames exist (cut_245.54/248.04/249.54) ✓.
  3. wave not pop — doc_comments.json 2026-12-07T04:03:26.621Z "the grid appears without any effect like a wave or ripple" ✓ (cite :148 → now :154).
  4. brown (153,77,31) speedboat / teal (29,87,76) houseboat origin→tip — scene.py:157,160 + cut_249.54.jpg (brown up, teal down to houseboat, separate dashed SPEED axis) ✓.
  5. completes in B038 — checkpoint.json end_beat 37; CLOCK.md B037 244.31 / B038 250.81 CLOCKFIX 2648 ✓.
- NOVELTY GATE: new_facts 0, duplicates 5. Rows 67-71 restate CTX-S-B037 rows 54-57/60; extra details already in file before 21:07 (RGB :146 ASSETS, tip offsets :126 PICTURE, 244.31 :227/:235 AUDIO). 1 new item = PROPOSED idea.signed_tip_glyphs (idea, not a fact).
- Gaps closed: 0 — open_questions[2] was closed 14:04; the re-tick still says "teal arrow = SPEED arrow", contradicting the job's own row 70 and the frame.
- effective: no → redo row 5646 CTX-S-B037-R2 (targets open_questions[1] from cut_249.04/249.54 + fix open_questions[2] wording).
- playbook_defects 1: redo objective ("paste verified rows, grep ≥3") rewards re-checks of already-pasted rows; a redo objective should name an OPEN gap.
- json_writes 0; GitHub calls 0.
