# PDF-LEGIBILITY skill — DRAFT D31 (Ravi worker 2026-12-16 ~13:05 EST; Noema's view settles; not injected)

The type binds the shape of the checklist. This file says what "legible" means for this film and how to judge it,
so two readers on the same PDF reach the same verdict (R2 split: ravi pass 12/12, noema fail 12/12, same sha).

## What good looks like (calibrated on Hadi's approved PDFs)
- The five approved unit PDFs (CALIBRATION_MAP §1) are the reference for "legible enough". Hadi stamped them after
  reading them himself, so a reader who fails a panel of an approved PDF has found either a type fault or something
  Hadi must see. Either way, say which and attach the page render. Never quietly pass it, and never quietly fail it.
- Approved lettering is raster: hand-lettered balloons (Kalam, LETTERING_STANDARD, Hadi 2026-12-12 13:49) drawn by
  code into the panel image. They contain no PDF text, so measure from pixels and never from text operators. On a
  phone render (400 px wide), measure balloon cap height in px on the PNG. The smallest approved cap height is the
  floor Hadi has accepted.
- Typeset captions below the image (Helvetica, DejaVuSans) are not this film's lettering: V5 and the lettering
  standard ask for handwritten balloons inside the art. Fail them on V5 even when they are big enough to read, with
  fix_type at the layer that dropped the balloons (PDF-SEG-IMAGE or PDF-ASSEMBLE).

## How to judge one panel
1. Render the page at the minted phone width; look at the PNG, not the PDF viewer.
2. Can each balloon's words be read at that size without zoom? Measure cap height in px on the render.
3. Is the contrast between letters and balloon fill clearly readable (V23)? Is the balloon kept off props and on-screen
   words (lettering placement rules)?
4. Do the words match the locked transcript for that beat (T2/T3: exact wording, never the 12,000 years line)?
5. Pass only when all four hold. On a fail, name the one rule and the layer that can fix it.

## Disagreement rule
When two readers disagree on the same sha, the verdict comes from the measured number against the minted threshold,
not from opinion. If no threshold has been minted, the round can't produce a star: stop and name the gap (V22 has
no Hadi-sourced phone value today; the anchors are the evidence to propose one).

## Hadi's feedback (highest authority; add as it arrives)
- (none yet)
