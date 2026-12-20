# Arrow factory — diagnosis (evidence first; bench numbers land here when the proof ticket runs)

Status 2026-12-20 ~06:11 EST: factory built and already accepting specs; proof ticket `arrowfactory-proof`
(asset) queued #8 behind 7 beat-fix tickets; `factory-beat-fix` runner ticket #4 with 7 specs / 925 frames pending.
No speedup is claimed until `proof/` renders and pixel-compares. Default profile stays `persist`
(existing render settings) until parity passes; `fast` is opt-in only.

## Where the time actually goes (3 real jobs, from their own logs)

### 1. U8 library tiles (cp1v2, 640×360, 12 spp) — per-sample cost scales with emissive object count
- 55 tiles: assemble (Python) 74.8 s total vs blender 10,789 s total → Python build ≈ 0.7%.
- t13: 15,724 dots + 78 arrows, assemble 2.52 s, blender 600.4 s. t15 (13,853 dots) 1,231.6 s in the earlier run.
- Small tiles (13–54 arrows) render in 14–55 s at the same res/samples.
- Reading: cost is inside Cycles sampling, scaling with the number of emissive primitives
  (dots/arrows are emission materials → Cycles light-tree / emission sampling), not startup, not Python build.

### 2. U8 B082.5 reveal arrow layer (1280×720, 10 spp, 13 arrows)
- Scene sync/BVH ≈ 0.18–0.28 s; Cycles ≈ 43.8 s; save ≈ 1.1–1.7 s; frame total ≈ 44–49 s.
- Even a near-empty frame (grow13≈0) costs ~43 s of Cycles → fixed per-sample cost dominates
  (emission sampling + denoise + fog-glow compositor are the suspects the bench separates).

### 3. U9 ride r6 (960×540, 4 spp, 84 renders)
- Render sum 1,695 s; inter-frame gaps 386.9 s over 81 gaps (median 1.0 s — per-frame scene rebuild);
  one unexplained 757 s silence before frame BS.
- Render ≈ 58% of wall; rebuild-per-frame is the second term here (unlike U8 tiles).

### Machine / queue
- Cell ≈ 1.5 shared CPUs; two concurrent Blenders together got ≈ 0.83 core in a 20 s window;
  CPU pressure `some avg10 ≈ 95%`. Wall time ≈ CPU-seconds ÷ small share → cut CPU-seconds per frame,
  and stop paying Blender startup + scene rebuild + lock wait per beat.
- 05:13: 2 slots, 15 queued, waits to 115 min. Each job = fresh Blender + Python scene rebuild.

## Levers built into the factory (each measured by proof/bench_u8.py before adoption)
1. Persistent worker: one Blender per priority drains many specs/frames (kills startup + rebuild + per-beat tickets);
   yields between frames to higher-priority tickets (min hold 2 min, same-prio patience 20 min).
2. `emission_sampling='NONE'` on emissive materials (arrows/dots on the void light nothing visible).
3. Render border cropped to projected geometry bbox (+6 px); compositor still full-frame.
4. Bounce trim (max 4 / diffuse 1 / glossy 2 / transmission 0 / volume 0, transparent 8 kept for alpha fades).
5. `use_persistent_data` (BVH/shaders kept between frames); orphan purge; no motion blur; ≤64 spp; denoise on.
6. Content-hash frame cache (code + render + objects + camera + per-object state): held/repeated frames are copies.
7. Per-object alpha/halo/reveal as custom properties read by shared materials → per-frame change = property write,
   no shader rebuild. Halo = per-pixel View-Distance opacity ramp (no fog volume cost).

## Proof plan (queued, asset prio, does not preempt)
`proof/run_proof.sh` in ONE ticket: bare-Blender startup timing; old path (render_reveal_snap) on real U8 frames
b825-f005/f009/f013; factory `persist` + `fast` on the same frames via converted spec; cache re-run;
lever matrix (old/emisnone/border/bounces/fast + nodenoise/noglare diagnostics); 05:14 ride demo
(long line, halo, distance reveal, punch-through, held camera); U8 tile t12 old/emisnone/fast; U9 ride F01 unmodified.
Then: pixel-compare vs old output, CPU-second speedup, adopt `fast` as default only if parity ≤ small diff.

## Proof results (2026-12-20 08:37–08:51 EST, slot 2, one asset ticket, aged in)
Real U8 B082.5 frames b825-f005/f009/f013 (1280×720, 10 spp, transparent), CPU-seconds for 3 frames incl. startup:
- old path (render_reveal, fresh process): wall 109.1 s, cpu 50.78
- factory `persist`: wall 91.5 s, cpu 48.54 (1.05× cpu — persistence alone is NOT the win)
- factory `fast`: wall 22.5 s, cpu 8.97 (**5.7× cpu, 4.9× wall**)
- factory cache re-run: wall 2.21 s, cpu 0.46
- bare Blender startup: wall 5.82 s, cpu 0.61
Lever matrix (same frames, bench cpu totals): old 48.09 · emisnone 47.62 (no gain) · bounces 49.09 (no gain) ·
border 12.12 · fast 11.25. Diagnostics on f009: nodenoise cpu 3.24 vs old 16.75 → **OIDN denoise ≈ 80% of
per-frame CPU**; noglare 16.05 (glare negligible). Border crop wins because denoise+sampling only run on the
projected geometry region (f005 border ≈ 15% of frame).
Pixel parity vs old output: bench `fast` (same scene + border) mean|d| 0.007/0.050/0.089, p99 ≤2, pixels >8 ≤0.32%.
Factory-converted spec `persist` mean|d| 0.045/0.182/0.439, p99 ≤9 (geometry/material re-creation + denoise noise);
`fast` adds ≤0.03 mean over persist. U8 tile t12 (640×360, 12 spp, full-frame): old cpu 14.07, fast 15.45 — no gain
when geometry fills frame; there build_cpu ≈9–10 s dominates render_cpu ≈5 s.
Ride demo (05:14 primitives): 16 frames rendered incl. held-camera cache frames, 80.1 s wall.
Decision: `fast` is now the factory default profile; `persist` remains available per-spec.
Builder guidance: sparse transparent layers gain ~5×; full-frame tiles gain nothing — cut denoise or res there.
