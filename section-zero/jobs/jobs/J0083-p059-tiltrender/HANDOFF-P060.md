# J0083 / P059 → P060 handoff (PLN-P041 R1–R5)

Status is appended at the bottom as work lands. Recipe = J0041 unchanged (Cycles 24 spp, no denoise, threads 2; boat
shadow pass 16 spp denoised, as in boat_bl.py). Scripts here: `run_p059.py` (driver, one render_slot hold per chunk,
adaptive chunk ≤~100 s, resumable), `tray_bl.py`/`boat_bl.py` (J0041 copies + `P059_PCT` env for proxies),
`crop_p059.py` (crop, rect, webp q92), `check_p059.py` (neighbour luma steps, one-object check).

## Where things are
- `out/rects.json` — `{set: {name: [x, y, w, h]}}` in 1280×720 frame px. Sets: `tray` (finals), `tray-px` (50 % proxies,
  rects already ×2 so they swap 1:1), `book`, `book-shadow` (J0041 make_book16b recipe, rects /1.45 like J0041), `boats`.
- `out/tray/tray-NN.webp` finals (00–11 from J0041 raw, 12–40 from this job as they land).
- `out/tray-px/tray-NN-px.webp` proxies 12–40 (READY 03:50 EST). Use these for E2–E5 now; E6 swaps to `out/tray/`.
- `out/book/book-NN.webp`, `book-shadow-NN.webp` 00–40.
- `out/boats/<boat>-NN.webp` + `<boat>-NN-sh.webp`, poses 14–40 (40 copied from J0041 raw, same recipe).
  Yacht = J0014 ceramic MOTOR yacht (`pipeline/jobs/exe-c-1d172343/out/yacht_view.blend`, made from
  `assets-intake/spatial/yacht.blend`, EXE-J0014 step 2); canoe/galleon = atlas `canoe.blend`/`galleon.blend`.
  Placement = J0041 `work/boats/place-*.json` (end pose matches the approved sprites' boxes).
- Boat proxies were dropped: a final boat pass costs ~7 s, cheaper than a proxy round in this queue.

## Pose ↔ grid
Grid index i ↔ p = PS[i] (J0041 `poses.json`, 41 poses, step 0.0249). Flip swap at 128.633 s = p 0.4446 ≈ grid 17.86,
so the first post-flip nearest still is 18; boats rendered from 14 for margin.

## Status log
- 03:50 tray proxies 12–40 ready (out/tray-px, rects in out/rects.json). Book 37–40 rendered (hold 106 s); book luma 41 stills max neighbour step 0.385 PASS, one object each.
- 04:05 PAUSED by Ravi (priority change). Proxies + book done; tray finals 0/29, boats 0/78. Resume: see plans/jobs/pending/P059.md.
