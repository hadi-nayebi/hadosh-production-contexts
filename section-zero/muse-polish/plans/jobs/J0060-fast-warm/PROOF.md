# J0060 / P045 — fast-lane PNG checks through the warm review server

**Result:** a 5-frame full-size PNG check now holds the fast lock **8–10 s** (scene unchanged since the last check) or
**~21–31 s** after a JSON/asset edit, vs **57–69 s** cold. Output is **md5-identical to cold capture2**, incl. the B021 tilt.

## How
- `system/capture/review.py`: new `Renderer.png()` + server dispatch on `kind: "png"` (diff: `review.py.diff`). Same warm page
  as review MP4 jobs (no second browser): viewport → scene size (dpr 1), stage unscaled, review overlay hidden,
  `museFilm.renderFrame(f)`, clipped PNG screenshot (= capture2 `--only`); page restored to review size afterwards. If the
  scene file, its fragments and every asset file have the same mtimes as the film already on the page, the film is reused
  (no reload); any review MP4 job invalidates that.
- `tools/warm_png.py`: client with capture2's `--only/--png-dir` arguments; falls back to cold capture2 (same args) when no
  server / pre-P045 server / job player code ≠ wt player / `RENDER_COLD=1`.
- `render_slot.sh` FIFO (cf36679) unchanged; checks still go through `RENDER_LANE=fast`.

## Proof (02:16–02:25 EST, pipeline/wt = live head, player.js md5 in player_at_proof.txt)
Frames 300 (B002), 2850 (B016), 3600 (B019), **3870 (B021 tilt, 129.0 s)**, 6330 (B033).

| run | path | hold (render_slot.log) | md5 vs coldA |
|---|---|---|---|
| coldA | cold capture2 | 57 s | — |
| warmA | warm, first job (page load) | 59 s | 5/5 equal |
| warmB / warmC | warm, scene reload each job (pre-reuse code) | 37 s / 29 s | 5/5 equal |
| warmD | warm, new server, first job | 51 s | 5/5 equal |
| warmE | warm, film reused | **10 s** | 5/5 equal |
| warmF | warm, film reused, frames in reverse order | **8 s** | 5/5 equal |
| warmG | warm after touching a fragment (reload) | 31 s | 3/3 checked equal |
| fallback | client vs old shared server → cold | 49 s | equal |

**B021 tilt nondeterminism:** in the first attempt (02:09–02:11) frames 3870 and 6330 differed between cold and warm (max
channel diff 205 and 133, 8,020 and 809 px). Cause found: J0058 refreshed `pipeline/wt` to 912edf6 (new player.js) at 02:10,
between the cold and warm runs, so they drew with different players — not warm-vs-cold. Rerun on one player: all equal,
across 7 warm runs incl. reverse order. The known tilt nondeterminism (P009/P026) did not show in these runs; it may still
appear on other tilt frames — compare cold-vs-cold before blaming the warm path.

## Not done here (needs the integrator)
The shared warm server still runs the pre-P045 `review.py` (so checks fall back to cold today, safely). Activation:
integrate `system/capture/review.py` into muse/section-zero-polish (tooling only, no picture change), refresh wt (§9.0), and
restart the shared `review.py serve` when no review job holds it.
