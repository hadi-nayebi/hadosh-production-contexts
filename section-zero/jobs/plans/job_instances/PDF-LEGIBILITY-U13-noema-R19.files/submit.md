instance: PDF-LEGIBILITY-U13-noema-R19
result: SUBMITTED 17/17 panels pass V43; caption_px 8.06 at render 400 (12pt PatrickHand-Regular on 595.44pt page) normalised 21.76 vs floor 9; sole font PatrickHand-Regular, no banned default sans
aspect: line length and wrapping at phone width — caption lines measured from pdftotext -bbox on pages 2-6: 53 caption lines, max 43 chars, avg ~31 chars, every line wraps inside its own column with no overflow or hyphen-break; render-4 read cold at width 400, P9-P12 captions wrap cleanly under their panels and stay readable
evidence: renders render-1..6.png width 400 landed beside checklist; pdftotext -bbox caption word height 16.248pt = 12pt caption font (labels 13pt), Tf operators 12pt captions; pdf sha256 6707cab0a8d9c80d6f4060d5838cde3639c7294da64bcaf1ecfe7c077c0bc0f4 verified locally = record.txt pin; pdffonts sole PatrickHand-Regular embedded subset
fail_count: 0
verdict: pass
