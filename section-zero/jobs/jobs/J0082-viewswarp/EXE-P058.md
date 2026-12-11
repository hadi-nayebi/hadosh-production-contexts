# EXE-P058 — player views interpolate:"warp" (P041-T, J0082)
Branch `muse/sz-tool-viewswarp` @ `26f22cf` (base live `73e332b`). Plan: PLN-P041-tilt.md §4 rows T1–T2 (3a55f1f).

## T1 — change (player.js only, +8/−3 lines)
- `views` node: `interpolate: "warp"` → floor/frac pose like "blend", but `want` = ONE still:
  a < 0.5 → still i warped by `mix3(I3, H, a)`; a ≥ 0.5 → still i+1 warped by `mix3(inv3(H), I3, a)`; opacity 1.
  No H → nearest still with the rectangle lerp (same as blend's no-H path). Cumulative follow-warp code unchanged.
- Header comment documents the mode. Unit scene added: `system/scenes/tests/views-warp-test.json` + 3 PNG stills.
- No film node uses `"warp"` (grep: only "blend" in b006-010/b021-025), so every film code path is byte-for-byte the old one.

## T2 — checks
- Validator on root: 0 errors, 0 warnings, smoothness 0, 107 beats.
- Identity, 10 frames 300,1200,2100,2850,3600,3870,4500,5400,6330,6600 — old player (warm, wt = live) vs new player (cold, own player):
  - 8/10 md5-identical first pass. 1200 differed by 20 px, max 1 level; re-render with new player = md5-identical to old (run noise). → 9/10 identical.
  - 3870 (129.0 s, inside the B021 tilt): NOT a valid identity frame. The SAME old player gives different pixels warm vs cold (532,271 px, max 104, book region); new player cold twice = identical to itself. Pre-existing tilt nondeterminism, also excluded by PLN-P041 V2 (127.4–131.2 s). Contradicts J0060's warm=cold 5/5 at 3870 → finding for P026/P041-V.
- Unit scene (new player), poses 0.25/0.49/0.51/0.75/1.25/1.75: exactly one colour visible each frame (38,220 px), left edge within 0.5 px of 100+150·p (continuous across the a=0.5 switch: 174 → 177 for 0.49 → 0.51). ALL PASS (`check_unit.py unit`).
- Negative control (same scene, "blend"): every frame mixed colours, check FAILS as expected → the check detects double images.
- Sheet: `unit_sheet.png` (top warp, bottom blend). Evidence dirs: old/ new/ new2/ oldcold/ unit/ unit-blend/.
