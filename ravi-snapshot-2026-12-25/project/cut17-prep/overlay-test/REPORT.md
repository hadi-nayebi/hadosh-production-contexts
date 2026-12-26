# Cut 17 renderer overlay — end-to-end test (Dec 23, 2026, ~06:57–07:12 EST)

Review/test worker. Nothing published, no source scene or movie touched, no cut17-prep script changed.
**Result: PASS** on all four checks.

## 1. Package + production steps — PASS
- Inputs: `inputs-overlaytest.json` = final template with Unit 3 = `Picture-03-Ravi-v2d-RETIMED.blend`, Unit 5 = `Direction-05-Ravi-v1-RETIMED.blend` (real: 3,085 frames, `Unit-05-Ravi-v1.mp4`, `u5-v1-mix.wav`, `u5-v1-voice.wav`), Unit 4 = Cut 16 placeholder, Unit 6 option B.
- `assemble_cut17.py` (no `--qa`): 90 s, 15,521 frames (517.367 s). `cut17_steps.py ... package production`: 11 s, rc 0.
- package: 221 files, overlay laid (`opening/retime.py`, `opening/film.py`, `render.py`).
- production: Units 3 and 5 copied in, old `opening/Picture-03.blend` and `unit-05/Direction-05.blend` dropped. Both scenes load; frame ranges 1–4084 / 1–3085 with 17 / 11 markers match production.json; stored `scene['retime']` equals production.json `retime` for both (the step asserts it); 0 external dependencies, none missing or outside the package.
- Practical proof that the renderers' own files resolve inside the package: Unit 3 (tabletop route, Atelier.blend backdrops) and Unit 5 (export route) both rendered from the package (below).

## 2. Positive test, WITH overlay — PASS
Rendered from the packaged scene via the package `render.py` (thread count set to 1 in this scratch copy only). Unit 3 camera moves are orig 84–169 and 1315–1385; the second move sits 10 frames earlier in the re-timed numbering (new ~1305–1375), so it is the one that tests the mapping. Compared each frame with delivered `Unit-03-Ravi-v2.mp4` frame g and every offset −10…+10 (mean abs RGB difference):

| Range (new frames) | right frame | best offset | −10 | +10 |
|---|---|---|---|---|
| posA 1318–1321 (mid second move) | 2.43–2.69 | 0 every frame | 21.2–24.9 | 30.6–32.2 |
| posB 1356–1359 (late second move) | 2.42–2.53 | 0 every frame | 24.0–25.6 | 14.9–18.1 |
| posC 120–121 (first move, identity) | 2.29–2.30 | 0 | 20.0–20.2 | 23.8–24.0 |

The right frame wins by 6× or more in every case.
(The J6c cam2 proof at 1372–1377 was ambiguous, +10 slightly better, because it sat at the end of the move where frames are near-identical; mid-move frames settle it.)

## 3. Negative test, WITHOUT overlay (Cut 16 `film.py` + `render.py`) — lands wrong, as required
| Range | right frame | best offset |
|---|---|---|
| posA 1318–1321 | 15.7–17.7 | −10 (7.9–9.9) |
| posB 1356–1359 | 16.1–16.7 | −10 (10.6–11.2) |

Without the overlay the workshop backdrop is drawn at the wrong pose (10 frames off, exactly the net pause shift before that move) while the re-timed actors are right, so nothing matches well. The overlay is what makes the re-timed Unit 3 render correctly.

Unit 5 (scene-only renderer, no overlay needed): package render of 1500–1502 (after both holds) vs `Unit-05-Ravi-v1.mp4`: 0.32–0.37 at the right frame, 0.69–0.77 at ±10, signed bias ≤0.02.

## 4. The ~1.5–2.7-level baseline difference — encode noise, not a render difference; harmless for Cut 17
- Signed mean (render − movie) per channel: −0.16 / −0.05 / −0.13 levels, so there is no brightness or colour bias. The difference is spread evenly over the frame (4×4 tiles 1.8–3.1), and detail is the same (horizontal gradient energy 4.85 movie vs 4.80 render).
- Re-encoding the delivered movie's own frame once at the renderer's settings (x264 CRF 14 veryfast, yuv420p) changes it by **2.21** mean, the same size as the render-vs-movie difference (2.43). At CRF 18: 2.94; CRF 23: 3.90. The grainy cream paper and wood make every lossy encode differ by ~2 levels per pixel, randomly.
- Mid-move frames show slightly more (2.4–2.7) than static ones (J6c 1.6–2.2) because motion costs the encoder more.
- **For Cut 17:** assembly concatenates unit movies without re-encoding (framemd5 check), so nothing changes. If a stretch is re-rendered and spliced, the seam sees only this noise (random, unbiased), not a step: J7c/J7d/J4b seam tests measured edge steps ≤0.15 levels. This is a different case from Unit 5's 31–101-level mismatch against Cut 16 decoded frames (a different render path), which did justify a whole re-render there.
- **Recommendation:** seam and match checks should use the signed mean (bias) plus a ±N-frame discrimination test, not absolute mean against zero. ~2 levels absolute is the codec floor on this material.

## Notes / not done
- Unit 4: not tested (still being fixed after R4). PLAN.md §13 still applies: re-time after the fix, map its hard-coded renderer frames (`f<97`, portal 1788–1908/1859, `focus.py`, `chamber.py`) through `retime`, prove frames incl. 1800–1928.
- The package `render.py` keeps Cut 16's `-t 4` for Blender. That is fine for publishing; for local renders beside other jobs use a 1-thread copy, as done here.
- One posA render was memory-killed while another worker was busy (Atelier backdrop at -t 1), and passed on rerun. Expect ~600 MB per Blender and keep to ≤2 alongside renders.
- Files: `inputs-overlaytest.json`, `assemble.log`, `steps.log`, `steps-report.json`, `package/` (scratch package, 130 MB, delete after Cut 17), `pos/`, `neg/`, `u5/` (clips + logs + ranges), `compare_ovt.py`, `compare.json`, `run_renders.sh`. The without-overlay package copy was deleted after the test.
