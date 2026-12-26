# R3 — HISTORY highlight peaks on "history." (Unit 4, review Fail 3)

Scene: copy `work/project/opening/Picture-04-R3.blend` (from `Picture-04-Ravi-v1.blend`,
sha256 `8d8ebe24…b5ce7b`, unchanged — never saved over). Rendered numbering
(keys ≥1279 pulled −8): HISTORY peak was rendered **1418** (orig 1426 = "its"),
"history." is rendered **1423** (orig 1431).

## Change (`apply.py`, idempotent, loud asserts, refuses non-R3 filename)
Shifted ONLY the two rise keys (start + peak, handles included) **+5f** on the
three coupled HISTORY envelopes; rise duration/shape preserved:
- Indicator underline `B045 | HISTORY` scale: 1410→1418 ⇒ **1415→1423** (hold 1435, fall 1442, reappear 1737/1751 untouched)
- Highlight `B045 | history` scale: 1401→1418 ⇒ **1406→1423** (hold 1429, fall 1442 untouched)
- Glow colour `Speed grid | history` Glow RGBA: 1407→1418 ⇒ **1412→1423** (hold 1431, fall 1442 untouched)

Plateau-end/fall/exit keys untouched; SIZE (peak rendered 1366), SPEED (1472)
and lift (starts rendered 1446) untouched. Before each delayed rise, CONSTANT
extrapolation holds hidden scale (1e-5) / base glow — no stale glow.

## Verify (code only, Blender `-t 1`, no render)
- `verify.py`: **27/27 PASS** — each envelope <100% at word−1 (indicator 0.957,
  highlight 0.990, glow 0.7856 vs peak 0.7991 at rendered 1422) and exactly
  plateau at rendered 1423; hidden/base before rise (incl. old glow start 1407);
  exact key-frame lists; SIZE/SPEED peaks and lift start/end values unchanged.
- Before/after F-curve diff (`dump.py` + `diff.py`, 1,617 curves): exactly the
  **10 intended curves** changed (3+3 scale, 4 glow), no curves added/removed;
  first two key frames +5, every other key frame and every key/handle **value**
  unchanged (plateau auto-handles recomputed by `fc.update()`, plateau constant).
- `curve_scans.py` rendered 1300–1550: 1,619 channels, **0 blinks, 0 effective
  blinks, 0 overshoot, 0 exit drift**.
- Idempotent: second `apply.py` run on the R3 copy = "already applied; nothing changed".

## Re-render range for coordinator (rendered numbering)
**Rendered 1402–1423** (22 frames). Evaluated values differ only 1402–1422
(1401 and earlier hidden in both; at 1423 both versions are at plateau and
identical thereafter), so 1423 is included only as the word-frame proof.

## Times
Edit ~60 s (incl. copy + dump + apply + idempotence re-run; apply itself 5.7 s),
verify ~60 s (verify 4.8 s, scan 4.4 s, diff). Total ~2.5 min vs 8 min estimate.
Nothing published, nothing rendered.
