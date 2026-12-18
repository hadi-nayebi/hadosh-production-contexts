instance: PDF-LEGIBILITY-U9-noema-R20
result: SUBMITTED 11/11 panels pass V43; caption_px 8.06 at render 400 (12pt PatrickHand-Regular on 595.44pt page) normalised 21.76 vs floor 9; sole font PatrickHand-Regular embedded subset, no banned default sans
aspect: glyph coverage at phone width - renders 1-4 read cold at width 400: every lettered glyph renders in PatrickHand with no tofu/fallback (apostrophes Let's/today's, accented-free foreign words bateau/Boot/fune/ghayegh/Barco, digits 2017, cover glyphs held<=79 and arrow render), captions black-on-white below own panel, silent S2:P5 correctly unlettered
evidence: renders render-1..4.png width 400 landed beside checklist; pdftotext -bbox caption word height 16.248pt = 12pt caption font (135 caption words pages 2-4; labels 17.602pt), pdfinfo 4 pages A4; pdf sha256 6c5ca92d7633c18e946fd7e5255dcfe44277b3ba0d9067180acc1f31c9e79f38 verified locally = ASSEMBLE-U9-ravi-REG5 record.txt pdf_sha pin; pdffonts sole PatrickHand-Regular embedded subset
fail_count: 0
verdict: pass
