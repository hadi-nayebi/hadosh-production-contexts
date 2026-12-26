# RENDER-SPEED — why full Cycles looked 10× slower than Unit 1, and the fastest professional film-wide method
Job RENDER-SPEED (H119), research, Dec 25 2026 00:02–00:25 EST. Read-only so far; the one Blender test is written and **waiting for Ravi to admit it to the slot** (`render-speed/run.sh`).

## 1. The premise was wrong: Unit 1 is not 1–2 s/frame for a full frame
Measured from Unit 1's own render logs (Blender `Time:` lines, same preset, 2 threads):

| Log | What it rendered | renders | mean s/render |
|---|---|---|---|
| `unit1-ravi-v4/logs/render.log` | **full 1280×720 frames** | 238 | **5.56** (median 5.54) |
| `work/bench/u1_600.log`, `work/dryrun/out-u1/render.log` | full frames | 10 + 10 | 5.38 / 5.58 |
| `render-s1-u1/logs/render-fix.log` (crop2.py) | **render region only**, mean 21% of frame | 248 | 1.78 |
| `render-s1-u1/logs/render-final.log` (crop2.py) | render region, mean 30% of frame | 144 | 2.06 |

The "1–2 s/frame" figure came from `crop2.py`, which renders **only a rectangle around the desk words** (Render Region, crop off) and **copies identical frames** (293 of 1041 reused in the fix pass). A full Unit 1 frame costs **≈5.5 s**. So the real gap to Units 3/4/6 is ~2×, not ~10×.

## 2. Why Units 3, 4 and 6 cost ~2× Unit 1 (per-phase timing from `cycles-u56/lean/run.log`)
| Unit/frame | BVH+sync | sampling (3 spp) | other | total |
|---|---|---|---|---|
| U1 full frame (v4 log) | 0.02–0.07 s | ~5.3 s | — | 5.5 |
| U3 f1021 | 0.26 s ×2 | **5.25 s (Paper profile) + 5.28 s (Solid hull)** | composite 0.01 | 11.9 |
| U4 f981 | ~0.2 s ×2 | two full passes | — | 13.7 |
| U6 f1500 | 0.09 s | 5.2 s | **3.1 s "Updating Lights / Importance map"** | 9.97 |

Causes, each measured:
1. **Units 3 and 4 render every frame twice.** `opening/keel.py` creates two view layers ("Paper profile", "Solid hull") and a compositor Mix to cross-dissolve them — needed only for Unit 3 frames **126–146** (B021 paper→hull). Every other frame renders both layers and throws one away (mix factor 0 or 1). Unit 4 inherited the same layers. → **2× cost for no picture.**
2. **Unit 6 (and Unit 5) rebuild the world importance map every frame** (3.1 s at f1500). `kit/light_to_cycles.py` makes a camera-driven world shader, so the map changes each frame; with max_bounces 0 and emission-only shading the world lights nothing, so the map is pure waste. Manual (World Settings > Surface > Sampling): *Auto/Manual enable Multiple Importance Sampling, None disables it* — the importance map exists only to sample the background as a light.
3. Not the cause: BVH (≤0.3 s with persistent data), compositor glow (≤0.05 s), object count (U3 1626 objects syncs in <0.3 s).
4. Per pass, every unit costs ~5–7 s at 3 samples on 2 threads — that is the honest floor of full-frame Cycles on this VM.

CPU check (00:20, while a Blender apply session was running): 1/2/4 parallel busy processes took 0.65/0.72/1.17 s wall → roughly 2+ usable cores even under load; `-t 4` may give ~1.5× but is **unmeasured for Blender** (in the test).

## 3. Options evaluated
| Option | Source | Effect | Look | Verdict |
|---|---|---|---|---|
| One view layer except the dissolve frames | Manual: Render > Layers > View Layers (layers are for passes you composite) | U3/U4 ≈ ½ → ~6–7 s/f | identical (factor 0/1 frames) | **do** |
| World Sampling = None (emission scenes) | Manual: Cycles World Settings > Sampling | U5/U6 −3.1 s/f → ~7 s | no change expected (world lights nothing at 0 bounces) — test checks pixels | **do** |
| Hide objects at alpha 0 for their whole span | light renderer skips them; Cycles stacks them → black (CYCLES-LEAN stray at f300) | small speed, **fixes a look bug** | matches light | **do** |
| Reuse identical frames by evaluated state | `kit/eval_state.frame_signature` (Blender API Depsgraph/`frame_set`), already in crop2/film.py | measured distinct frames: U1 72%, U2 62% (sum of film.py runs 1717/2748), U3 49–51% (2004–2068/4084) | identical | **do** |
| Render Region for still-camera spans (render only the changing rectangle, crop off, paste on the previous frame/plate) | Manual: Output > Format > Render Region; standard patch-render/compositing practice | U1 measured 1.8–2.1 s vs 5.5 (0.36×) | identical when camera/lights still and pad ≥ glow radius (U5/U6 bloom kernel up to ~84 px) | **do for still spans** |
| Fewer samples (3→1) | Manual Sampling | ~3× faster | aliased/noisy edges → visible change | no |
| `-t 4` | — | maybe ~1.5× | identical | test |
| EEVEE Next headless | needs OpenGL 4.3; VM has **no GPU, no libEGL**; has Xvfb + Mesa llvmpipe/swrast (software GL) | unknown, software raster on ~2 cores + shader compile; not tested | different engine/lighting than Unit 1's Cycles workshop → breaks one look | not recommended |
| Workbench | Manual | fast | no emission/transparency/glow match | no |
| Keep homemade fast/light renderers | PIPE-UNIFY | 0.1–0.4 s/f | can't draw linked grid, constraints | rejected (one method) |

## 4. Recommended single film-wide method
**Cycles, Unit 1 preset, for every unit, plus:** one view layer (second layer only on dissolve frames), world MIS off where the world does not light the scene, alpha-0 objects hidden, evaluated-state frame reuse, Render Region on still-camera spans, `-t` per test result. All are documented Blender settings, not custom renderers.

## 5. Total hours, Units 1–6 (15,732 frames) — estimates from measured rates; U2 per-frame, U4–U6 reuse ratios and t4 gain are assumptions until tested
| | U1 1356 | U2 2748 | U3 4084 | U4 1962 | U5 3236 | U6 2346 | total |
|---|---|---|---|---|---|---|---|
| s/frame full, after fixes 1–2 | 5.5 | ~5.5* | ~6.1 | ~6.9 | ~7.0* | ~7.0 | |
| no reuse | 2.1 h | 4.2 | 6.9 | 3.8 | 6.3 | 4.6 | **27.9 h** |
| + frame reuse (U4 60%*, U5/U6 90%*) | 1.5 | 2.6 | 3.5 | 2.3 | 5.7 | 4.1 | **19.7 h** |
| + Render Region on U1–U4 still spans (×0.36, U1-measured) | 0.5 | 0.9 | 1.3 | 0.8 | 5.7 | 4.1 | **≈13.4 h** |
| + `-t 4` if ~1.5× | | | | | | | **≈9 h** |
*assumed/estimated, not measured.

**Bottom line:** even done the professional way, a complete full-Cycles re-render of all six units is ~9–13 h of single-slot time on this VM. It is not "a few hours". The remaining lever is scope: Units 1–4 already have approved frames; if a unit's renderer change is proven pixel-equivalent (kit `look_match` limits) on still spans, only changed windows need rendering. That is a decision for Ravi/Hadi, flagged, not taken here.

## 6. Pending test (one admitted session, cap 15 min) — `render-speed/run.sh` → `speed_test.py`
U3 v9 f2042: A two layers t2 · B one layer t2 · C one layer t4 · D 30% region t4. U6 v6 f1500 (converted): A lean t2 · B world MIS off t2 · C + alpha-0 hidden, t4. Each rendered twice (cold + warm persistent data). Output `render-speed/out/speed-test.json` + PNGs for look-match. Real files untouched (/tmp copies). Not queued on the lock — waiting for Ravi's admission.
