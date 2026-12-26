# Unit 6 · Ravi v2 — rollout changes (Hadi "all yes" 16:30 EST, Dec 23 2026)

Scene: `work/project/unit-06/Direction-06-Ravi-v2.blend` (copy of v1 RETIMED; music Option B clean/no chimes
already in v1, untouched). Length unchanged: 2,346 frames, 30 fps, 1280×720. Words/narration never moved.
READY TO RENDER — no full render done, one-frame `-t 1` proofs only (`frames/final/`).

## Changes and times (edit / check, render excluded)

| # | Change | Edit | Check |
|---|---|---|---|
| 33 | Frozen boat turn after "axes?" smoothed: 8 boat parts' rotation re-sampled over F325–422 with the pause hold spread through it. 0 frozen frames, step 1.29–1.56e-4/frame. `scripts/c33_boat_turn.py` | ~10 s run (0.4 s edit) | log `logs/c33_boat_turn.json`; final min step 6.9e-4 rad |
| 32 | Camera swing to houseboat slowed: starts F1322 (was 1354, ~1.1 s earlier), ends F1474 as before; peak 1.59 → 1.30 °/frame. Camera + all 34 camera-tracked objects time-warped together so nothing detaches. `scripts/c32_swing.py` | ~5 s | `logs/c32_swing.json`, others-unchanged signature true |
| 16 | One warm glow on all three dashed axes peaking on "dimensions" F560 (alpha 0.36→0.90 + amber), fade now starts on "once." F578 (was F622), same fade shape, gone by F627. `scripts/c16_axes.py` | 3.0 s | `logs/c16_axes.json`; proof f0560 |
| 17 | **Option B failed its one-frame test → Option C applied** (see below). Both steps flare together on "same way." peak F1830: original step peak 3.0 (W32 measure), gold copy 0.6. `scripts/c17_flare.py` | test ~2 min, edit 2.8 s | `logs/c17_flare.json`; proof f1830 |
| 6/8/9/18 | Labels (below). `scripts/c_labels.py` + `c_labels_fix2.py` | 95 s + 3 s | `logs/labels_final.json`, pixel check |
| 1 | Arrows: `arrows-and-gaps/tools/apply_arrows.py baked` on the copy — 28 arrow groups upgraded, 0 skipped (glow cap on camera-facing heads, overlap separation in the tool). | 90 s | `logs/c_arrows.log`, `*.arrows.json`; proofs f0300/f1310/f1950/f2190 |
| 31 | Drum pause kept — no change. | — | — |

## Item 17: why B became C
Test frames at F1816/F1834 with the camera held at F1717–1795 (`frames/test17/`): the gold copy grows so long
that any framing where the original step reads pushes the copy out of frame left; by the time the copy fits,
the original is again a ~15 px tick. Both cannot read together, so per the brief's fallback both steps flare
on "same way." instead. The original step is still small at phone size — the flare is the marker.

## Labels
- Boat names (houseboat/cutter ×2, cruise ship) and group labels (transport/sport/patrol/staying aboard):
  lowercase, **ascender exactly 20.0 px** measured from glyph bbox heights at the frames they are read
  together (F300/F1100/F1310), pixel-verified on renders (houseboat bright-row span 20 px).
- Axis names: drum engraved words now CAPITALS; front word SIZE cap = 16.0 px measured (17 px bright span
  with bloom). AGE/SPEED read 14/12 px — inherited drum tilt/depth, same factor for all 33 words.
- Item 8: all four group labels grow from a 3 % dot with the kit U1 three bounces (W04 `label_grow`, imported),
  landing on their words: transport F1087 "goods.", sport F1149, patrol F1170, staying aboard F1305 "aboard."
  (was fading in at 0:40.7). All four exactly 20.0 px together at F1310.
- Item 18: "common origin" grows from a dot landing F1828 as the copy arrives, at boatness size
  (both 33.4 px measured at F1830).
- Item 9: houseboat/cutter/boatness/common origin inside title-safe (64,36)–(1216,684) at every checked
  frame; boatness shifted −23 px, common origin anchored top-left then +10 px, staying aboard −8 px,
  leaders re-solved so they stay attached.

## Judgments to flag
- "Dark ink on cream card" cannot apply in Unit 6's dark computer space (no cards; luminous coloured text).
  Kept the existing label colours/fonts (Workshop Serif Bold / Caveat), changed case and sizes only.
- Role script labels ("a home" 36 px, "patrol" 27 px) and concept labels (boatness 33 px, house 40 px)
  left at their sizes — not boat/axis names.
- Destination "houseboat" apparent size varies by segment (inherited design); 20.0 px at F1500 and F1830.
- Sizing trap found and fixed: finite-difference projection under/over-sized labels by up to 20 %; final
  sizes are from measured glyph heights and verified on rendered pixels.
- Bigger arrowheads do not hide a house while narration is about it (f1950/f2190 checked); end-on arrows
  read at 640 px in proofs.

## Proofs
`frames/final/` f0300 f0560 f1087 f1310 f1400 f1500 f1830 f1950 f2190. Logs in `logs/`
(c33/c32/c16/c17/c_labels/c_labels_fix2/verify_final/labels_final).

## Drum axis words to 16 px (pre-render review fix, 17:14–17:25 EST Dec 23)
Backup first: `work/project/unit-06/Direction-06-Ravi-v2-predrum.blend` (sha256 17cd1f79…a48b = the reviewed v2).
- Cause: in v1 the drum words had the same font size but a different baked object scale per word, so the read words
  measured SIZE 16.0 / AGE 14.0 / SPEED 12.0 px at the stops, and PRICE 12.2 / CAPACITY 12.2 / TIME ABOARD 13.1 px.
- Fix: only the six words read at the brass stops were scaled (text `size` only; every curve key identical — whole-scene
  key signature unchanged, 501 objects, 5 text sizes changed): AGE ×1.151, SPEED ×1.344, PRICE ×1.335, CAPACITY ×1.324,
  TIME ABOARD ×1.249, SIZE unchanged. The 27 words that only flick past during the roll (2–5 frames each, already
  10–24 px) were left alone.
- Measured every frame from the word being spoken to the drums leaving: SIZE 16.0, AGE 16.1, SPEED 16.1, PRICE 16.0–16.5,
  CAPACITY 16.1–16.3, TIME ABOARD 16.1–17.0 px cap (min / settled). Pixel check on renders: f300 AGE ink 14→16 rows,
  SPEED 11→16 rows; f900 PRICE/CAPACITY/TIME ABOARD 17–18 rows with bloom. Widest word TIME ABOARD 180 px inside a 254 px
  drum window, centred. During the drums' fly-out (f1344–1356, fading below 0.65 opacity) the words drift past the window
  edge from inherited depth parallax — they did so before the fix too.
- SPEED colour: the reserved deep violet #5B2A86 was NOT applied. Unit 6 drum words are luminous cream on a dark glaze
  (≈7:1); the violet is darker than the glaze (≈0.8:1) and would be unreadable. All drum words stay one cream colour
  (SIZE is not teal either), as in v1.
- Times: probe/scan 3 min, edit < 1 s (two passes: second +1.5–1.8 % on PRICE/TIME ABOARD so they reach 16 px on their
  spoken frame mid-roll), verify scans 4.5 min, proof frames 41 s. Every Blender run held the absolute render-slot lock.
- Proofs: `frames/drum/drum-band-before-after.png` (f300 before, f300 after, f900 after), `frames/drum/phone-400.png`,
  `frames/drum/f0300.png`, `frames/drum/f0900.png`; log `logs/c_drumwords.json`, `logs/drumwords_verify.json`;
  scripts `scripts/drum/`.
READY TO RENDER.

## Full render + deliver (17:38–17:47 EST Dec 23)
- Whole-unit render 1–2346 via `work/project/unit-06/export.py` (same route as v1; SLOTS="1 2346"),
  Blender -t 2 holding flock on the absolute render-slot lock; picture `work/unit6-v2-picture.mp4`,
  log `logs/render-full-v2.log`. Render 271 s (CPU shared with other workers).
- Encode: kit preset CRF 15 preset medium yuv420p + AAC 256k 48 kHz, faststart, audio
  `work/audio/u6-v2-mix.wav` (clean music, no chimes) → `deliver/Unit-06-Ravi-v2.mp4`
  (12,389,241 bytes, sha256 227834cd…d75af6). Encode 183 s.
- Verified: 2346 frames counted, 1280×720, 30 fps, 78.20 s; loudnorm input −14.76 LUFS,
  true peak −1.94 dBTP. Music present to the authored fade at the end (mean −75.7 dB over
  77.7 s→end, fading to silence on the last sample per plan).
- Phone strip (400 px frames): `deliver/strips/Unit-06-v2-changed-moments-phone.png`
  (f300/f900 drum words, f560 axes glow, f1310 group labels, f1400 swing, f1828 common origin,
  f1830 step flare, f2346 end).

## v3 — arrowhead flicker fix (Hadi 19:14 EST, Dec 23 2026: houseboat/cutter heads "keep growing small and big")
Scene `work/project/unit-06/Direction-06-Ravi-v3.blend` (sha256 32a84f78…); v2 untouched (002c603c…). NOT RENDERED:
held so the new origin grid renders in the same pass (Ravi 19:20). Restart: `flicker/render_v3_full.sh [scene] [out]`.

| Step | What | Time |
|---|---|---|
| Diagnose | Cause: `kit/arrows.py separate_baked_heads` decides overlaps PER FRAME and the "smaller gives way" test (`ci[2] <= cj[2]`) is a tie between equal heads (houseboat/cutter both 43.7×30 px) — float noise picks the loser each frame, so the shrunk head swaps (403, 407, 409…: 43.7 ↔ 16.0 px). v2: houseboat 68, cutter 74 jumps >8 %/frame; every boat head flickers somewhere (canoe 45, kayak 70, speedboat 55 …). Replay (base + items 33/32 + arrow standard without separation) proven exact: v2 = k(f) × replay on all 38,468 head-frames, tips 0 px apart. | 19:15–19:24 (incl. a service restart) |
| Fix | `flicker/fix_factors.py`: triangle overlap test (3.3 px gap, 11 px base floor); near-equal heads (≤1.25×) shrink TOGETHER by one factor; per head ONE constant factor per overlap episode (episodes <45 frames apart merged), eased in/out over 20 frames. `flicker/apply_v3.py` rewrites only location/scale key VALUES of 25 heads (dense keys, 3,612–12,846 each); key-time signature identical before/after (5,528 curves, sha 9d3115d4…). Tip unchanged (0 px), scale error 4e-5. | 19:24–19:26 |
| Proof | Max per-frame size step 0.56–0.63 → 0.013–0.047 (boats); houseboat/cutter now both 27.0 px, equal, separate, steady (f425). Remaining >8 % steps are the scene's own growth (coracle 1356–66, galleon 773–77, House mean exit, Step growth), identical in the unshrunk replay — not overlap. Proof frames 395–455, 826, 1310, 1395, 1900, 2150 (`flicker/proof-v3/`). | 19:26–19:28 |

## v3b — kit overlap factors applied (Dec 23, 2026, 19:42–19:44 EST; estimate 15 min, took ~2)
- Why: make Unit 6 match the kit rule exactly (`kit/arrows.py` stable_overlap_factors, ramps capped at 6%/frame); removes v3's one smooth 8.005% ramp step (galleon f895).
- How: `flicker/v3b/apply_v3b.py` (apply_v3.py method) on `Direction-06-Ravi-v3.blend` → `Direction-06-Ravi-v3b.blend`. Head scale = unshrunk (heads-nosep) × `flicker/kitfix/factors-v3-kit.json`; location = tip − ray × new length. Head location/scale key VALUES only, 24 heads. One slot hold via `flicker/v3b/run_v3b.sh` (flock -w 60, absolute lock): apply + head dump + proof frames, 26 s.
- Proof: key-time signature identical before/after (5,528 curves, 1,173,339 keys). Kit `size_jumps` at 8%: v3 = 1 (galleon f895, 0.080), **v3b = 0**. Galleon f890–899 steps now ≤5.9%. Achieved factor vs kit ≤0.004% relative. Tips moved 0 px. Houseboat/cutter 26.98 px long × 18.54 px wide, equal, max frame step 0.05% over f380–470.
- Files: proof `flicker/v3b/proof/f0403.png` + `f0403-phone400.png`, `f0895.png`; dump `flicker/v3b/heads-v3b.json`; log `flicker/v3b/apply_v3b.json`. v3 untouched (sha256 unchanged, `flicker/v3b/v3-sha-before.txt`).
- Not rendered: origin grid goes into v3b next, then `flicker/render_v3_full.sh <grid scene> <out.mp4>`.
