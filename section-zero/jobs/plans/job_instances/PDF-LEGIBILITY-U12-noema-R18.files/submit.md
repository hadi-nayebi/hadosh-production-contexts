instance: PDF-LEGIBILITY-U12-noema-R18
result: SUBMITTED 16/16 panels pass V43; caption_px 8.06 at render 400 (12pt PatrickHand-Regular on 595.44pt page) normalised 21.76 vs floor 9; sole font PatrickHand-Regular, no banned default sans
aspect: reading order and caption attachment — read renders 2-5 cold: each page 2x2 grid left-to-right top-to-bottom P1-P16 in order, panel label above its image, caption directly below same column, no caption crosses column or binds neighbour; caption sentences in balloon order within each panel (P1 spelled-same then Take bank, P2 river-bank then cash-bank, P15 answers then answer)
evidence: renders render-1..5.png width 400 landed beside checklist; pdftotext -bbox caption word height 16.248pt = 12pt caption font (labels 13pt), Tf operators 12pt captions; pdf sha256 a3ccfc774ab00bf0f578e2337897592b8943747357f6f94c66beb75fb646bcdd verified locally = record.txt pin; pdffonts sole PatrickHand-Regular embedded subset
fail_count: 0
verdict: pass
