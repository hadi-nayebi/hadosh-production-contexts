instance: PDF-LEGIBILITY-U10-noema-R22
result: SUBMITTED 22/22 panels pass V43; caption_px 8.06 at render 400 (12pt PatrickHand-Regular on 595.44pt page) normalised 21.76 vs floor 9; sole font PatrickHand-Regular, no banned default sans
aspect: two-balloon panels on dense dark plates at phone width — renders 6 and 7 read cold at width 400: P19/P20/P23 captions are black PatrickHand on white below their own glowing-field panel art, never over the bright texture, two-balloon caption blocks stack clear with no cross-column bleed, labels clear above each panel
evidence: renders render-1..8.png width 400 landed beside checklist; pdftotext -bbox caption word height 16.248pt = 12pt caption font on pages 2-8 (labels 17.602pt), pdfinfo 8 pages; pdf sha256 67757ff522cf1b73e08d77ac50a28105bb3bb89647e8917dd7fd6507442524c5 verified locally = record.txt pin; pdffonts sole PatrickHand-Regular embedded subset
fail_count: 0
verdict: pass
