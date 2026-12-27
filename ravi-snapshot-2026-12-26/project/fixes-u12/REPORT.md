# Lane Units 1+2 + fonts — FA-J23, FA-J27, FA-J22 (Dec 24, 2026, worker f55dda60)

Locked files untouched. New scenes only. No renders (hourly session renders).
Proof is code: `fixes-u12/fix_u12.py` measures before/after in the same Blender run and saves only if every assert passes.
Logs: `fixes-u12/run1.json`, `run2.json`, `dry1.json` (raster cell 0.004 u).

## FA-J23 — merged Fraunces, repointed (DONE, Units 1+2; Units 3-4 recipe ready)
- `kit/fonts/Fraunces_700Bold-merged.ttf` (md5 19afd3080c4ac2247e95e9e974da0022), built with fontTools 4.69.1 +
  skia-pathops (`~/workspace/tools/fontenv`), builder `kit/fonts/merge_overlaps.py`.
- Check: glyphs whose even-odd fill differs from nonzero fill: before `#$&*+23456789<>@ABEFHKMNPQRVWXYZ^ab…`,
  after **none** (U+0020–U+2265). Advance widths identical for every glyph; shape XOR ≤0.03% of em².
- `kit/fonts/README.md` = repoint recipe + one-script command for the Units 3-4 lane.
- Repointed and packed in both scenes: `B001 | Words | enamel/sides`, `B003 | First numbers | enamel/sides`.
- Enamel holes in glyph interior: WORDS 308 → 0 cells, `1, 2, 3…` 130 → 0 (identical in Unit 1 and Unit 2 scenes).
- Word bboxes move ≤0.0006 u (outline re-rounding); layout, size, extrude, bevel, materials, keys unchanged.

## FA-J27 — border offset → bevel, ENGLISH + NUMBERS (DONE, Units 1+2)
| Object | offset | bevel | extrude | front plane |
|---|---|---|---|---|
| `B002 \| English \| brass lip` | 0.018→0 | 0.002→0.020 | 0.008→0 (loc z 0.07204→0.06204) | 0.08204 = 0.08204 |
| `B002 \| English \| sides` | 0.0195→0 | 0.005→0.0245 | 0.065→0.0455 | 0.070 = 0.070 |
| `B001 \| Numbers \| brass lip` | 0.024→0 | 0.002→0.026 | 0.008→0 (loc z 0.07625→0.06025) | 0.08625 = 0.08625 |
| `B001 \| Numbers \| sides` | 0.026→0 | 0.005→0.031 | 0.065→0.039 | 0.070 = 0.070 |
- Old values asserted before editing (both scenes identical); no animation on these objects.
- Coverage beyond the allowed ring: ENGLISH brass 619→0 cells, sides 513→0; NUMBERS brass 58→0, sides 31→0.
  Every layer of all four words ends at far_cells 0 and holes 0.
- Ring outer bboxes identical before/after (ring width unchanged); all 10 front planes identical to 1e-5.
- Look change to confirm on the proof frame: cream ring is a rounded bevel slope instead of a flat ring (same width/edge).

## FA-J22 — Unit 2 gold arrow hold (DONE)
- Voice measured from `unit2-ravi-v1/work/audio/u2-v1.wav` minus its music bed: "larger" ends **f1667** (−53 dB, then silence),
  next line "But a galleon…" onset **f1701**. Old exit started f1681 (0.47 s after the word, full size only to 1681).
- Every key at/after f1679 in the `B016 | Right means larger` subtree moved +16 frames (34 f-curve moves, incl. the
  `Clear plate` copies and the two porcelain pins parented to the arrow): full size to **f1697** (phrase end + 1.0 s),
  Unit 1 shrink curve f1697→1711, hidden f1712 — before the galleon subject, exit done by f1725 as the audit required.
- Verified in the saved file: root scale keys 1613/1621/1697/1711; sampled world scale 1.0 at f1660–1697, 0 at f1711.
- Picture only; music and voice untouched. Keys before f1679 and the `Qualitative size` card (to f2442) unchanged.
- No hard-coded B016 frame numbers in `unit2-ravi-v1/work/project/render.py` or `opening/*.py` (checked by grep;
  `opening/maproom.py` FOCUS 1661-1681 is canoe/kayak, untouched).

## Render-ready scenes (new files, compressed, frame 1, fonts packed, `scene['fixes_dec24']` set)
- Unit 1: `unit1-final/Atelier-Ravi-FIX1.blend` (from locked `Atelier-Ravi-FINAL.blend`, md5 unchanged 3cd91206…), 1–1356, Cycles 1280×720.
- Unit 2: `unit2-ravi-v1/work/project/opening/Picture-02-FIX1.blend` (from `Picture-02-FINAL.blend`, md5 unchanged 17cb54fe…), 1–2748.
  Render via `unit2-ravi-v1/work/project/render.py 2 <out> --start A --end B --scene opening/Picture-02-FIX1.blend`
  (the FINAL video's tray shots come from render.py's fast path, not a plain scene render — `cut16-build/logs/sceneA.md`).

## Changed frame ranges (for the hourly render session)
- Unit 1 desk words on screen (bbox > 40 px wide, step 2): WORDS f81–1121, `1, 2, 3…` f361–1121, ENGLISH f249–353, NUMBERS f99–205.
  Union **f81–1121**; proof frames: f~300 (ENGLISH/NUMBERS/WORDS) and f~600 (WORDS + numbers).
- Unit 2: FA-J22 changes **f1682–1711** only (arrow now full to f1697, then shrinking; identical before f1682 and from f1712).
  The desk words are **never on screen in Unit 2** (camera projection check every 2 frames, bbox >4 px wide: no hits in
  f1–2748), so FA-J23/FA-J27 need no Unit 2 frames; they are fixed in the scene for consistency and joins.

## Timing (EST, Dec 24)
Spawn 21:53:53. FA-J23 font + README ≈ 21:58. Dry proof on locked Unit 1 ≈ 22:01 (slot wait included).
Saved scenes 22:04, verified 22:06, compressed re-save 22:08. All three jobs ≈ 15 min wall, most of it slot queue.
