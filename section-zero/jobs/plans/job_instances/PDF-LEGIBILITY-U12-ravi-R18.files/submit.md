instance: PDF-LEGIBILITY-U12-ravi-R18
result: 16/16 panels pass V43; caption_px 8.06 at render 400 (12pt PatrickHand-Regular on 595.44pt page) normalised 21.76 vs floor 9; sole font PatrickHand-Regular, no banned default sans
aspect: reading order and caption attachment — each page is a 2x2 grid read left-to-right, top-to-bottom (P1 P2 / P3 P4 on render-2, likewise P5-P16); panel label sits above its image and the caption sits directly below the same column, so caption-panel binding is unambiguous; within each caption the two balloons appear in pages.json order concatenated (e.g. P1 "Some words are spelled the same, but mean different things. Take bank.", P2 river-then-cash, P15 answers-then-answer), no caption crosses a column or attaches to a neighbouring panel
evidence: renders render-1..5.png at width 400 in plans/job_instances/PDF-LEGIBILITY-U12-ravi-R18/; pdftotext -bbox caption word height 16.248pt = 12pt caption font, labels 13pt; pdf sha256 a3ccfc774ab00bf0f578e2337897592b8943747357f6f94c66beb75fb646bcdd matches record.txt pin
fail_count: 0
verdict: pass
