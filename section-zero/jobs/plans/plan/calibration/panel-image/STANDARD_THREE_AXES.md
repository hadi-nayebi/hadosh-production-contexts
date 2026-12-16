# PANEL-IMAGE standard: three judged axes (DRAFT, Noema view owed)

Source: Hadi 2026-12-16 16:14 (shared r-1187), on the U4S1 calibration sheet (approved left vs generated right).
Supersedes Ravi's 16:10 fix lines 1 and 2 in SCORE-U4S1-ravi.md ("forbid photo finish", "force generated objects identical across panels"), both withdrawn as wrong.

## Why two references
- LEFT (approved Unit 4) is a composite: plate + overlaid assets (tray, boats, grid, arrows, readouts, balloons). It wins on composition and arrangement, and it is where consistency comes from: the same overlay asset reused panel to panel.
- RIGHT (generated) is one image. It wins on aesthetic cohesion: depth, light, shadows, and every object sits in its scene at the right angle and edge (Hadi: the tray "aligns much better... from its angle, from its edge structures").
- Generated images are not supposed to be consistent with each other. Consistency is the overlay layer's job.

## The three axes (scored separately, never averaged into one verdict)
1. COMPOSITION — reference LEFT. Camera angle and framing, what the panel shows (grid/axes/plot, arrow from origin, above/below), balloon space kept free.
2. ARRANGEMENT / OVERLAY — reference LEFT. The right assets present and reused (same tray, same boats across a segment), readouts and labels placed and legible, layering order correct.
3. AESTHETIC COHESION — reference RIGHT. Overlays match the plate's perspective, light direction, shadows, contact, edge softness and depth of field; nothing looks pasted on. Left currently fails here (tray too artificial against its background).

## Target: the third layer
Left's composite architecture with right's cohesion. A panel passes when all three axes pass; a fix names the axis it serves.

## Skill lines this implies (one-sided: forbid a bad trait, with its example)
- Forbid an overlay whose perspective, light or shadow disagrees with its plate (bad example: approved U4 p2 tray vs background).
- Forbid a generated plate that bakes in objects the overlay layer owns, when those must stay consistent across panels (bad example: CAL P1-P4 tray/boats changing each panel).
- Forbid a plate that breaks the established composition: camera angle, free balloon zone, grid placement (bad example: CAL P1 top-down, arrow from boat).

## Open for Noema
Does PANEL-IMAGE own the background plate only, with a separate compositing type that matches overlays to the plate (perspective/light/shadow), or does one type own both?

## LAYER SCOPE (Hadi 2026-12-16 16:19, shared r-NEXT) — supersedes where the axes apply
- The PDF is the early reference direction and the source for assets. It aims to be consistent but is NOT the consistency layer, and is never updated to match assets later.
- Consistency is completed at the ASSET layer: each object is extracted from the PDF background, recreated once as an asset, composited back into the scene through JSON.
- So at the PDF layer (PANEL-IMAGE, SEG-IMAGE) judge: COMPOSITION/direction, and EXTRACTABILITY (each object clear, separable, at a usable angle/light, so it can be cut out and recreated). Object drift between PDF panels is NOT a PDF fail.
- ARRANGEMENT/OVERLAY consistency and AESTHETIC COHESION (overlay matches plate perspective/light/shadow) are judged at the asset-compositing layer.
- U4S1 CAL is to be re-scored on PDF-layer axes before the PANEL-IMAGE hold decision.

## D40 PDF PANEL = ONE GENERATED IMAGE (Hadi 2026-12-16 16:24) — supersedes "composite architecture" above for the PDF layer
- Each PDF panel's art is ONE generated image: aesthetically clean, stable look. Text, notes, labels, readouts are overlaid on top in the approved composition style. No collage of screenshots/overlaid images as panel art.
- PDF layer is judged on COMPOSITION (vs approved pages) + AESTHETIC QUALITY. Panel-to-panel inconsistency is minimized by prompting, not fixed in the PDF.
- ASSET layer core responsibility: read the PDF, flag what is still inconsistent, decide what is made independently (background once; objects for consistency or motion), create, composite back via JSON.
- Approved U1-U5 may have their panel art re-made as single generated images with the same composition and look, pulled back to ~80 for Hadi re-stamp. Pilot one page first.
