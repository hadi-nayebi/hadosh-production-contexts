# EXEC-B038-PARITY — B038 to cut parity (PLN-B037-039-r2 J5a, J5b, J6-B038, J7 ray colour)
Base `1810eb1` (B037 parity); committed on `fa19b6f` (skeleton B040–B109 landed mid-job; fragment + player at fa19b6f verified byte-identical to 1810eb1 before committing, so the edit applied cleanly; B040 untouched). ONE direct git-data commit **`b03b1e11c2ad754268acdd8da6ea634d56982e4b`** on `muse/sz-next`, parent `fa19b6f831b8ad049585bb9f6d91e8c2a007d4fe`, non-force, ref re-read confirmed. NOT live. Scripts: `plans/jobs/EXEC-B038-PARITY/apply_b038.py`, `checks_b038.py`.

## Clock
Visual film = cut + 12.25 (kept from B037); cues on live voice onsets. T0 NOT applied (would double-shift: point/camera keys already film-timed, prim tracks node = film − 2.1333). Picture still runs ~1.9 s ahead of narration (plan P1, pre-existing).

## Changes (2 files)
- `system/scenes/section-zero/b036-040.json`: J5a speedboat/sbChip/tipSB +0.30 rise film 263.43–264.61 (spatial.py extra=E(q,.58,1.76)) to z 3.28977 = tip-speedboat. J5b orange foot ring (rgb 169,80,26, width 6, r 0.16 world at pinSB) + dashed foot line pin→tip on film 263.10–263.40, ring off 267.00–267.65 (cut foot window), teal dashed pin line + pin dots persist to boat exit 272.32–273.82. Right-angle brackets re-pointed tray originBase → lifted `origin` (scene.py:118,168 center at lifted grid; cut bracket sits up by the axis). J6 cues retimed: speedboat 264.86, mark 266.10 (ring+dot), Speed 267.80 (SPEED label, off the gone chip), axis 269.94 (speed-axis width), perpendicular 270.72 (brackets), directions 271.66 (tray axis arrows, off houseboat); amount 0.2. J7/D7 B039 ray-speedboat #b8611f → #6d3c0d. Chip: already gone film 262.52 (J4b), no B038 chip, pulse target removed. No boat tags (Hadi 10:15), camera untouched.
- `system/compiler/v2/player.js`: generic `tracks.width` for space3d stroked prims (px, signal adds = stroke pulse), 2-line change.

## Checks (goal hidden_files/exec/B038/sheet_b038.jpg, checks.json via plans/jobs/EXEC-B038-PARITY/checks_raw.json, phone_390w_film265.7/270.7.png)
- 0.5 s pairs film 262.7–271.2 vs cut (film−12.25), grey mean-abs: improves on every pair from 264.7 (15.72→15.46 … 271.2: 17.41→17.04); first 4 pairs +0.01…+0.37 worse (ring/dash/rise entering vs cut's fainter marks). Baseline ~15.4 is tags/lattice-strength/grade differences already decided.
- Identity: warm-vs-warm pre-bracket-fix 18/18 max diff 0; final warm-vs-cold max diff ≤8 except 24/60 on two pulse frames (codec/queue render path difference, not scene nondeterminism — same JSON).
- B036 unchanged film 251.2–255.2 max diff 0; from 255.7 the bracket rides the lifted origin instead of the tray (intended parity fix, max diff 141 at the bracket pixels through B037) — B037 otherwise unchanged.
- Validator: 0 errors, 21 warnings (base 24; pulse amounts now in band). Phone 390 px frames written; ring/dashes/bracket visible at 390 wide.

## B039 follow-ups
J7a boat/tag/lattice fades (houseboat sprite still has no fade-out), J7b ray weight 8/12 + no double-fade 273.2–275.0, map pulse 274.15, B040 held work replaces skeleton blank B040 from 278.907 (not this job). Voice-vs-picture 1.88 s offset = plan P1.
