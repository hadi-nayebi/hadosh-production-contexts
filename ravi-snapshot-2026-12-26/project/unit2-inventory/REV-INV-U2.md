# REV-INV-U2 — review of INV-U2 (inventory confirmed against FIX1 dump)

2026-12-25 ~05:30–05:33 EST. No Blender, no ffmpeg, no full CI. Probe ran alone under
cpu.lock nice 15 (recomputed from dump-FIX1.json + INVENTORY-DRAFT.json + INV-U2-CONFIRM.json).

## Verdict: INV-U2 = shortcut (narrow: corrections right, completeness proof overstated)

### What holds (independently recomputed)
- Counts exact: 1,591 objects (1294 mesh / 155 empty / 89 FONT / 51 curve / 1 camera / 1 light);
  curves 1,821 object + 64 material-node + 1 compositor = 1,886; paths colour 594, hide_render 594,
  hide_viewport 297, scale 243, location 84, rotation 9.
- Alpha: 268 flat at 1.0, 29 varying, all span f1453–1468 (walnut). Scale bottoms: 156×1e-5,
  45×0, 31×1e-4 of 243.
- Verdict counts consistent with standards: items 25 shortcut / 1 right (I25 audio, kit proof);
  rows 99 shortcut / 6 right, the 6 right being exactly the 6 timing holds (no construction).
  No unsure. Construction faults named (scale-hide absence, per-frame linear flights, dead
  Clear plates/flat curves, duplicate materials) match section_zero_standards.
- U2-105 is real: Line | Datum present, scale 1, pos (−1.8,−0.66,0.098) f1509–1511 →
  scale 1e-5, pos (0.10,−0.58,0.084) f1512; 16 number-row children jump. Spec fix
  (hide_render Constant f1512, scale stays 1) is the right way. Flag: the row's `right_way`
  cell still carries the generic pop text ("sparse scale keys 0.03->1…"); the correct fix is
  only in notes — fix the cell in the redo.
- P8 focus ring: parent Era | compass, alpha flat 1.0, hide_render span f1750–1751,
  present from f1751 (+38 f after "galleon" f1713) — no fade-in, spec pulse is right.
- Pacing numbers as stored: 83 onsets, 9.06/10 s, emphasis 31/14/1, longest ≥3-motion 0.93 s.
  The "emphasis already active" rule (B016 "larger." −34 f, Growing head active) is a fair
  reading of the missing-animation standard (named thing acknowledged on screen), and it is
  now stated, not hidden.

### Why shortcut: the presence/completeness proof does not prove its claim
`confirm_dump.py` claims 26/26 items, 105/105 rows present, 0 uncovered intervals, and the
inventory scores "every animated curve read / every interval maps to a row" 10/10. Probe:
1. **Empty proof passes.** I24 (render route) and I25 (audio) have `proof=[]`;
   `all([])` is True, so both count "present in dump data" — I25's own note admits audio is
   not in the dump. 26/26 includes 2 items the dump never checked.
2. **Timing rows pass unconditionally.** The 6 timing rows are overwritten
   `present=True, drivers=[]` with no check against the pixel-still spans; any frames pass.
3. **Row presence is any-path overlap ±3 f.** Shifting every non-timing row's frames by
   +30 f still leaves 42/99 "present"; +100 f leaves 15/99; +300 f leaves 6/99. Overlap with
   some interval of some driver object does not prove the row's frames or channel.
4. **Reverse check is time-only.** An interval is "covered" if ANY row overlaps it in time
   (±2 f), regardless of object. Row time-union already covers 2,646/2,748 frames (96.3%),
   so a fake interval for an object in no row (probe: origin empties, f100–110) is "covered".
   Identity-aware coverage (interval's object listed as a driver of an overlapping row)
   leaves 415/848 non-Clear object intervals unmatched — mostly group children the driver
   lists never expand, which is exactly the mapping the check was supposed to prove.
   "0 uncovered" therefore cannot support completeness criterion 2 at 10/10, nor 87/100
   as scored (arithmetic 87 is right; two 10/10 criteria rest on this proof).

Method: completeness of a list against source data is bidirectional traceability — every
row traces to identified source objects/channels AND every source interval traces back to a
row by identity, not by shared time (forward finds missing rows, backward finds orphans;
a link's existence is not its quality). Sources: ISTQB traceability as summarised at
https://qa-interview.com/en/kb/manual/mq-3/4/ ; DO-178C bidirectional trace summary
https://www.aero-coder.com/do178c-handbook/topic/traceability . Same shape as our own
claim-scope-equals-proven-scope lessons (REV-U2-DUMP-ACCEPT-2).

### Redo (registered INV-U2-2 + REV-INV-U2-2, no Blender)
1. Identity-aware both ways: expand each row's drivers to the actual objects (descendants of
   group roots, materials) and channels the row claims; forward = each row has ≥1 interval
   of a claimed channel overlapping its frames; backward = every non-Clear interval maps to
   a row naming its object (or an explicit construction/dead-data row), leftovers listed.
2. Timing rows verified against the pixel-still spans on disk (frames asserted), not set True.
3. I24/I25 carry explicit evidence fields (scene settings / U2-AUDIO proof) or are excluded
   from the dump-present count with the boundary stated; empty proof never passes.
4. Known-bads in the self-test: row frames shifted +30 f must fail for named rows; a fake
   interval on an unlisted object must be reported uncovered; a shifted timing row must fail.
5. Fix U2-105 `right_way` cell; rescore completeness from the identity proof, honestly.
Corrections already in the inventory (counts, fades superseded-by, U2-102 tail, P8, pacing,
U2-105) stand and need no rework.
