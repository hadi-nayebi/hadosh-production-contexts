# R4 — Unit 4 taste items rewrite + C1 shrink to kit 14 (BUILD worker)

Nothing published; `deliver/` untouched. Work only in `items/R4-docs/` plus
scene copy `work/project/opening/Picture-04-R4.blend` (copied from
`Picture-04-Ravi-v1.blend`). No render; Blender `-t 1` only.

## (a) TASTE-ITEMS rewrite — `items/R4-docs/TASTE-ITEMS.md` (coordinator installs)

Item 1 kept verbatim, with "go?" 0:55.3 / "There's" 0:56.3 added. Items 2–4
rewritten to the full-context standard (Unit 5 HADI-QUESTIONS format): unit,
timestamp in the v1 out-video, exact words, what's on screen now, what each
option looks like, recommendation with reason, no shorthand.

All times/words verified by me, not taken from the review: word frames from
`work/cut16/opening/sound/u4.json`, mapped through the pause list in
`items/C8/pauses.json` / `scripts/assemble_u4v1.py` (holds after rendered
318/760/1160/1506/1777, drops 656–682 and 1264–1272, key pull −8 from orig
1279). Confirmed: tag grow out 574–633 (groups 574/589/604/619, full +14)
during "…if we gave every vessel a number for speed?"; "too." out 736
(0:24.5), "Which" out 772 (0:25.7), silence 0.90 s; "up?" out 1264 (0:42.1),
speech ends ~out 1270.5, "Move" out 1320 (0:44.0), pause 1.58 s.

- Item 2 (label size/style): states what 16 px capitals (current, below the
  24 px phone minimum in `kit/style.py`), 24 px capitals (half as tall
  again, wider, crowding risk at arrow tips) and Unit 2 lowercase Lora
  plaques would each look like on Unit 4's tags; that applying B or C
  touches every tag frame film-wide (effectively re-rendering all tag
  stretches once, together). Recommendation: C (Lora lowercase) at the
  larger phone-readable size — one style per label role (consistency audit
  F6: Oswald capitals = axis titles), and 16 px fails the phone minimum.
- Item 3 ("too." pause): real recommendation B (+6 f hold, 0.90 → 1.10 s):
  idea shift (photo beat closes, new comparison task opens), researched
  range 1.10–1.50 s, held frame proven still, unit +6 f.
- Item 4 (cutter exit vs "up?"): first visible shrink out 1264 = "up?"
  start, ~7 f before speech ends (C8 flag 4, re-derived: Function tags
  orig 1279–1293 → out 1262–1276 after widened pull; patrol course orig
  1287–1301 → out 1270–1284; first visible orig 1281 → out 1264).
  Recommendation A (keep): overlap is near-invisible shrink start; option
  B (give back 8 f) pushes the question pause 1.58 → 1.85 s, above the
  1.50–1.70 researched range.

## (b) C1 shrink 13 f key-to-key → kit 14: APPLIED in Picture-04-R4.blend

Convention check: `kit/exits.exit_shrink(obj, start, frames=14)` keys full
at `start`, zero at `start + frames` — key-to-key difference 14. C1's grow
(start → start+14) and all C3 assigned exits are difference 14. C1's shrink
F3 → F16 was difference 13 ("14 frames inclusive" in the C1 report), the
odd one out. Fix is a code-only key change, so applied:

- `items/R4-docs/apply.py` (idempotent): moves the F16 scale end key to F17
  (handles shifted +1 f) on the 10 tray `Word | <vessel>` tags +
  `Leader | carrack`. Parking key F21 (scale 1e-5 + location jump) untouched
  and still invisible; leader has no F21 key (never returns) and stays
  hidden. No hide keys exist on these objects early, so nothing truncates
  the longer shrink.
- F-curve diff proof over all 1,619 curves: exactly **33 curves changed**
  (11 objects × 3 scale axes), zero outside the declared targets; curve set
  unchanged. Second run: 0 changed (idempotent).
- Sampled canoe scale F3–F21: 1.0, 0.985, 0.945, 0.882, 0.802, 0.708, 0.606,
  0.500, 0.394, 0.292, 0.198, 0.118, 0.055, 0.015, 1e-5 @F17, then 1e-5
  through F21 — monotonic, no overshoot above 1.0. Location asserted still
  F3–F20 on every target (no exit drift; parking jump at F21 while hidden).
- Scans (`unit4-inventory/scripts/curve_scans.py`, F1–40, `-t 1`):
  before and after both **0 blinks, 0 effective blinks, 0 overshoot,
  0 exit drift** (1,619 scanned). Files: `scan-before-early.json`,
  `scan-after-early.json`.
- **Re-render range declared: rendered 1–25** (shrink now ends F17; frames
  1–3 and 18–25 unchanged in value but inside the declared range for a
  clean splice, matching C1's original F1–25 declaration). No other frames
  affected; grow-back F564–623 untouched.

## Times (estimate 12 min, within 2×)

- (a) reading + time verification + rewrite: ~7 min.
- (b) kit/C3 convention check, apply script, diff/idempotence/scans: ~5 min
  (Blender runs ~4 s each). Total ~12 min.
