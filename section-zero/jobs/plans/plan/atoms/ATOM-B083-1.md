# ATOM-B083-1 — B083 text: single on-screen label "English" on the common→English shaft
- What: add ONE text layer `b083-label-english` ("English", handwritten asset image per
  plans/context/b081-085.style.md lettering) to beat B083 in
  system/scenes/section-zero/b083-086a.json (muse/sz-next); no other text this beat.
- Source: plans/context/B083.md:38 events (checked): family labels fade fraction 0–.16,
  arrows re-root common→English .72–1.0, 'English' label in .72–.95; B083.md:36 objects
  (12 concept arrows + common→English shaft = 13 lines, family titles fade out);
  B083.md:39 label colour (226,222,212); B083.md:37 English tip ends ~(942,326)/1280×720.
- Decided text (CTX-GAP-B083-text, B083.md §5030): single label "English" only, no extra
  text, narration unchanged (locked Unit 9, B083.md:13); JSON `why` src: B083.md:38.
- Timing, beat-local only (compartment form, no absolute film second): label fade-in
  anchored ["@B083", 5.04] → full ["@B083", 6.65] (fractions .72–.95 of the 7.0 s beat),
  holds to beat end / hand-off to B084; family-title fade (0–1.12 beat-local) belongs to
  the picture layer, not this atom — do not duplicate it here.
- Depends: B083 picture nodes (12-arrow map + shaft) landed in b083-086a.json; fragment
  today holds only b083-void + skel-cap-b083 (SKEL-B083 landed, verified) — a label with
  no shaft to sit on is not a substitute, so EXEC waits for the picture layer.
- Verify: tools/validate_compartments.py + validate_scene.py 0 errors; 390 px still at
  ["@B083", 6.65] showing "English" at the shaft tip, family labels gone; identity pair
  (2 renders, framemd5 equal) outside the label window.
