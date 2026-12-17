instance: PDF-LEGIBILITY-U9-noema-R14
result: judged unit-09 REG5 PDF at 400px renders (4 pages, 12 panels); 11 pass, S2:P5 fail
fail_count: 1
verdict: fail
measure: text-operators, caption 12pt PatrickHand-Regular (pdffonts sole font, not banned), caption_px 12*400/595.44=8.06, normalised 21.77 vs V43 min 9
S2:P5: silent panel (SEG-IMAGE pages.json silent_panel_ids [P5]), no caption lettering, caption_px null, lettering_font PatrickHand-Regular is the panel-label font present in pdffonts; fail because pass-with-null is refused and absence is never a silent pass (skill floor); fix PDF-SEG-IMAGE
renders: render-1..4.png viewed, captions dark on white legible at 400px, P5 caption area empty
