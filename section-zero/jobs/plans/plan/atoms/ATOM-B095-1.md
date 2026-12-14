# ATOM-B095-1 — B095 text: NO on-screen text layer (locked silent beat); no EXECUTE row
- Asked: add cited text/label (five words The/boat/crossed/the/lake + "lake crossing")
  from plans/context/B095.md picture/on_screen_text rows (grounded beat82, checked).
- That picture is SUPERSEDED: B095.md UNIT anchor + units/unit-11/TRANSCRIPT_LOCKED.md
  (locked Hadi 2026-12-13 04:37) make B095 "(silent, ~4 s)": zoom out from ness to the
  whole exploded token space, map slides left, space opens right — no sentence page.
  The sentence "The boat crossed the lake…" now lives at B097 in the same locked unit.
- Current compartment (unit-11.json, beats[0]=B095; job's b095-099.json name predates
  compartments): written.narration = silent note, visual.layers = [], timing.hold_s=4.0
  (beat-local only, no absolute film second), src = TRANSCRIPT_LOCKED.md#B095. Correct.
- Exact JSON/asset change: NONE. Adding the five word labels or "lake crossing" to B095
  would contradict the locked transcript and duplicate B097's sentence. No EXEC-ATOM row
  is minted for a no-op (precedent ATOM-B045-1); B097's own text atom owns that sentence.
- Cross-beat anchors: none needed; if the zoom-out visual layer later needs a hand-off,
  anchor ["@B095", offset] inside B095's hold, never an absolute second.
- Verify: grep unit-11.json B095 block (layers [], hold_s 4.0, src locked transcript);
  tools/validate_compartments.py + validate_scene.py 0 errors on sz-next; 390 px still
  inside B095 hold shows no word labels / no "lake crossing" (audio layer: black is fine).
