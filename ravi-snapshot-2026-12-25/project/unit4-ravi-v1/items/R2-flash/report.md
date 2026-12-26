# R2 · Unit 4 flash fix (review Fail 2) — photo block +7 more, peak on "keep"

Scene: `work/project/opening/Picture-04-R2.blend` (copy of Ravi-v1; Ravi-v1
untouched, sha256 `8d8ebe24…b5ce7b` before and after; R2 `fe3e3a13…a47d3c8c`).
Rendered numbering throughout. No render (coordinator renders merged ranges).
Nothing published. Edit+verify ≈3 min (estimate 10).

## Collision check first (explicit)
Photo exit **781→795 kept unchanged**; hold shortens 729–781 → **736–781**
(still 45 f at full size, exit still kit 14 f). No collision: there are
**no non-photo keys at all in rendered 680–900** (all owners incl.
materials/camera/compositor); the next keys after the exit are at **901**
(Length tags). Photograph ON-full 736 < exit-start 781 with 45 f to spare.

## What changed (+7, total +14 from Cut 16)
- B040 viewfinder (+ tag/corners via parent): 691/706/711/712 → **698/713/718/719**
  (full 713–718, off 719)
- Flash: 705/706/717/718 → **712/713/724/725** (plateau 713–724, snap off 725)
- Shutter blades (both): 707/711/716 → **714/718/723** — **blades fully closed
  rendered 718 = "keep"** (out 701), so the visible flash peak (was rendered
  711 / out 694) now lands on the word, as in Unit 3 v2
- B040 | Photograph ON: 717/729 → **724/736**; exit 781→795 unchanged (above)
- Material `B040 | Photograph`: `capture_frame` 707 → **714** only; packed
  texture untouched (sha256 `6814e372…ada57`, 1280×720, = `capture_sha256`)

## Code verification (`-t 1`, no render; `verify.py` → `verify.log`, PASS)
- Before/after fcurve dump (`dump.py`): 1,619 curves both sides, **15 changed,
  all on the 5 keyed photo objects**, none added/removed, no non-photo curve touched.
- Key level: every shifted key exact +7 (frame + both handles), values and
  interpolation identical — except the 2 auto handles spanning the shortened
  hold, recalculated by Blender (photo ON-full right handle 746.333→751,
  exit-start left handle 763.667→766; both at value 1.0). Exit keys 781/795
  unmoved; 795 fully identical including handles.
- Sampled values 680–810: exact +7 copies (max error **0.0**); photograph
  ≥781 identical to before; hold exactly 1.0 at 736–781; exit monotonic
  781→795 to 1e-5 and stays; touched scales within [1e-5, 1.0].
- Packed photo still the last clear frame: relative state at capture 714 =
  original Cut 16 capture 700 (blades at open key y=∓2.21, viewfinder and
  flash full), and **0 non-photo channels differ between 700 and 714, with
  0 keys in (700, 714]** (all 1,619 curves) — extends C4's (700,707] proof.
- `unit3-inventory/scripts/curve_scans.py` 680–810, before (Ravi-v1) and
  after (R2): 1,619 scanned, **0 blinks, 0 effective blinks, 0 overshoot,
  0 exit drift** both sides.
- `apply.py` idempotent (2nd run delta 0), asserts exact C4-state or
  already-shifted state, fails loudly otherwise. Never run it on Ravi-v1.
- `exposure.py`/`verify_print.py` hardcodes are now stale again: peak 718,
  capture 714 (= peak−4), photo on 724 (= peak+6), exit start 781. Do not
  re-run exposure.py as-is (it would re-pack at its hardcoded frame).

## For the coordinator
- **Re-render exactly rendered 692–735** (44 f; = out 675–718, offset −17
  there, no hold/drop inside). Tight and provable: touched channels differ
  only on 692–735 (identical at 691 and 736, sampled 680–810) and all other
  1,604 curves are unchanged, so pixels outside 692–735 cannot change.
  (Wider than the review's ~688–712 flash-only guess because the viewfinder
  grow and photograph ON moved too.) Expect visible flash brightening
  out ~698–704, peak out 701 = "keep", normal by out 705.
- **Shutter sound +7 f**: onset out **693.7 → 700.7** (0.3 f before the new
  peak out 701; 5.7 f after flash start rendered 712 = out 695), gain
  **0.346** unchanged. Rebuild the effects track with the shutter at the new
  onset (it must stay out of the music bed; bed/voice untouched).
