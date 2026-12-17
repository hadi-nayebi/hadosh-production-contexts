instance: PDF-LEGIBILITY-U14-noema-R13
result: SUBMITTED 10/10 panels pass V43; caption_px 8.06 at render 400 (12pt PatrickHand-Regular on 595.44pt page) normalised 21.76 vs floor 9; sole font PatrickHand-Regular, no banned default sans
aspect: caption contrast and placement at phone width — renders 2 and 4 read cold at width 400: every caption is black PatrickHand on white below its own panel, no caption text sits over the dark panel art, P1-P10 labels clear above each panel, captions stay attached to their panel with no cross-column bleed
evidence: renders render-1..4.png width 400 landed beside checklist; pdftotext -bbox caption word height 16.248pt = 12pt caption font (labels 13pt), Tf operators 12pt captions; pdf sha256 bf53f85ae1bce04df17e06d06b358f457dd4c030ade555b722f57e0a3a7375e2 verified locally = record.txt pin; pdffonts sole PatrickHand-Regular embedded subset
fail_count: 0
verdict: pass
