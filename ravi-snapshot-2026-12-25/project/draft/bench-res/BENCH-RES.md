# Draft size/samples benchmark (DRAFT-BENCH-RES, Dec 25, 2026 ~17:04 EST)

Hadi (16:46, H149): drafts may be smaller and grainier than 640x360 if they stay watchable on a phone and
not blocky; timing and animation are what he judges. This measures the choice on real frames instead of guessing.

## Method

- Locked Unit 2 GEN (`unit2-build/Picture-02-GEN.blend`, SHA-256 `c39583173a972663…`, verified identical
  before and after; never saved), frames 9, 783, 1485, 1690.
- Reviewed draft tool: `draft_preset.apply_draft` (kit preset exactly, only percent + samples overridden,
  `preset_diff` refusal active), root `draft/bench-res/` so nothing landed in a real chunk folder.
  Manifest binding not used — these are measurement stills, not chunk frames.
- One Blender session under `render-slot/blender.lock`, threads 2 (kit preset). Startup + blend load
  3.8 s (separate from render times). One discarded warm-up render (1.11 s) paid the first-render
  kernel/BVH cost. Each figure below is the render call itself, per frame.
- Other workers were running during the session, so absolute seconds may improve on a quiet machine;
  the ranking and ratios are the result. Frame 9 (workshop wide) is the slowest at every setting.

## Measured seconds per frame

| Setting | Size | f9 | f783 | f1485 | f1690 | Mean | vs 50%/3 | 20 s chunk* | Whole Unit 3 draft* |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 50%, samples 3 | 640x360 | 3.04 | 2.19 | 2.71 | 2.23 | **2.54** | 1.0x | 8.5 min | 58 min |
| 50%, samples 1 | 640x360 | 1.52 | 1.19 | 0.88 | 1.01 | **1.15** | 2.2x | 3.8 min | 26 min |
| 40%, samples 3 | 512x288 | 2.01 | 1.50 | 1.33 | 1.50 | **1.58** | 1.6x | 5.3 min | 36 min |
| 40%, samples 1 | 512x288 | 1.14 | 0.60 | 0.55 | 0.67 | **0.74** | 3.5x | 2.5 min | 17 min |
| 30%, samples 3 | 384x216 | 1.41 | 0.84 | 0.86 | 0.89 | **1.00** | 2.5x | 3.3 min | 23 min |
| 30%, samples 1 | 384x216 | 0.87 | 0.40 | 0.40 | 0.46 | **0.53** | 4.8x | 1.8 min | 12 min |

\* At step 3 (every 3rd frame): a 20 s chunk renders 200 frames; Unit 3 (4,084 frames) renders 1,362.
Estimates from the measured mean, before assembly/encode.

Samples 3 -> 1 saves about half the time at every size (47–55%). Percent 50 -> 30 at samples 1 is 2.2x.

## What each size does to lines and labels (native pixels)

| Percent | 1.5 px solid line | 16 px axis caps | 20 px boat name | 24 px readout |
|---|---:|---:|---:|---:|
| 50% | 0.75 px | 8.0 px | 10.0 px | 12.0 px |
| 40% | 0.60 px | 6.4 px | 8.0 px | 9.6 px |
| 30% | 0.45 px | 4.8 px | 6.0 px | 7.2 px |

## The picture (contact-sheet-1690.png)

Frame 1690 (canoe/yacht/galleon labels, SMALLER/SIZE/LARGER caps, arrow, thin rule) at all six settings,
each shown 1080 px wide — what a phone shows, bilinear upscale like a video player.

- **50%** (either samples): labels and caps read cleanly; samples 1 adds visible speckle in the flat tray.
- **40%, samples 1**: boat names clear, caps readable, arrow and thin rule clear, edges slightly soft,
  grain visible but even. Nothing reads as blocks.
- **30%** (either samples): label positions and the arrow still read and boat names are mostly legible,
  but edges stair-step (tray rim, boat outlines) and the 16 px caps (SMALLER/SIZE/LARGER) are marginal —
  recognisable, not reliably readable. This is the "too pixelated" side of Hadi's line for a default.

## Recommendation

**Draft default: 40% (512x288), samples 1, step 3** — 0.74 s/frame measured, 3.5x faster than the current
50%/3 draft; a 20 s chunk drafts in about 2.5 min and a whole Unit 3 draft in about 17 min, so rendering
stays off the critical path, while labels, caps, arcs and label positions still read on a phone.

30%/1 (0.53 s/frame) is the fallback if a draft ever has to be faster still: motion, arcs and positions
read, but caps do not reliably. Either way, line weight and label legibility are judged on the
full-resolution still per chunk, never on the draft (DRAFT-METHOD known limits).

If this setting is adopted, the skill/policy/test wording that says 640x360 must change with it
(`test_skill_render_policy.py` currently requires that text) — flagged for Ravi, not changed here.

## Files

- `bench.py` — the measurement script (rerun refuses if a frame file already exists, so stale frames
  cannot fake a timing); `bench.log` — session log; `results.json` — every render's seconds and bytes.
- `u2/p<percent>s<samples>/f_<frame>.png` — the 24 measured frames (dimensions verified against setting).
- `contact-sheet-1690.png` — 1080x4012, six panels as above.
