# Unit 5 · Ravi v5b — review (Dec 24, 2026, ~00:26 EST)

Review worker, changed nothing. No Blender. ffmpeg one process at a time, `-threads 1`.

## Verdict: PASS WITH 2 FLAGS — both v5 faults are fixed; ready for Hadi to watch

- **B event edges: FIXED.** Grid-added light on the top/bottom frame edges is now
  ≤1/255 on every frame f1640–1740 (v5 peaked at top 90 / bottom 184 at f1706).
  Lines and ring dissolve inside the frame, no hard end, no oval boundary.
- **Photo 02 underlines: FIXED.** All five moved down exactly 4 px; clear gap
  under each card is now ~4 px (v5: 0 px, touching).
- **FLAG 1 (new, taste) — B is much smaller.** At 42.5 % of the size Hadi
  approved in the proof, the grid is now a small patch around the hub and the
  arrows reach well beyond it. It still reads as the same vocabulary (grid +
  pulse ring, ring fully inside the frame), but it is noticeably quieter than
  events A2/C. His call whether to accept or ask for a middle size.
- **FLAG 2 (standing from review-v5) — Unit 5 → Unit 6 join.** Against the
  current Unit 6 v4 file the lower light-blue head is still bigger in Unit 6
  (cyan head pixels +7 % vs Unit 5's last frame; v2 was +16 %, so v4 partly
  fixed it). Recheck when Unit 6 v4b lands; expected to close then.
- Everything else is pixel-identical to v5 outside the two fix windows, and
  the audio is bit-identical.

## Method

- `review_check.py 5 --film …/Unit-05-Ravi-v5b.mp4` (it supports a film path;
  output in `review-v5b/check/`). Its "unchanged" checks compare against v3,
  so f303/f2995/f3050/f3095 "FAIL" there are the known v4 head fixes, not v5b
  changes; it also crashed writing results.json (numpy int64) after printing
  all checks. Format, C edges, f1962, mix, audio and loudness all PASS there.
- Own pass (`analyze.py`, per-frame stats in `diff-stats.json`): full decode
  of v5 and v5b (luma, frame by frame), plus v3 f1640–1740 as the no-grid
  reference for grid-added light at the edges (same method review-v5 used;
  it reproduces v5's edge values: f1706 top 88 / bottom 158 in luma vs
  review-v5's 90 / 184 max-channel).

## Checks

| # | Check | Result | Evidence |
|---|---|---|---|
| 1 | B edges f1640–1740, grid-added light ≤3/255 in outermost 2 rows/cols | **PASS** | v5b−v3 signed luma, every frame: top max **1**, bottom max **2**, right max **1**, zero pixels >3 on top/bottom/right. (v5−v3 same measure: top 128 @f1721, bottom 168 @f1716.) Left edge max 6–14 is **not** grid: it is the gold axis line entering at x=0, y≈374–376, present identically in v5 and after B ends (f1740). Grid-added >3 extent at f1706: y 68–663, so lines end ≥57 px inside top/bottom. Crops `crops/B-f1680-v5-vs-v5b-400.png`, `B-f1706-v5-vs-v5b-400.png`, `B-f1706-full-and-gridadded.png`: lines fade out, no hard end, no oval outline at 400 px or full frame. Proof frames `proofs-v5b/u5-B-f1680/f1706-v5b-400.png` match the encode resized to 400 px (mean Δ 1.14 / 1.17, encode+resize noise). |
| 2 | B still reads; ring inside; gone by f1726; no pulse in pause | **PASS** (size = Flag 1) | Phone strip f1680: grid patch visible left/below hub at 400 px, arrows on top, no line crosses a shaft/head. f1706: pulse ring fully inside the frame (grid-added extent y 68–663, x ≤977) and clearly readable at 400 px. Grid-added >8 px: f1680 9,515 → f1706 10,273 → f1726 698 ≈ f1730 baseline 659 (that residue is the v4 head-fix diff vs v3, not grid), so B is gone by f1726. f2832 (pause before "Now look back", 1:34) is pixel-identical to v5 — no grid, no pulse. |
| 3 | Underline gaps, five boats | **PASS** | Each underline is exactly 4 px lower than v5 (runabout y462→466, yacht 360→364, galleon 308→312, speedboat 196→200, cutter 486→490 core). Clear gap between card border and underline ≈4 px everywhere (runabout: cream ends y459, border 460–461, clear 462–465, underline 466–468; yacht clear 361–363 + AA row; galleon clear 307–311; speedboat clear 196–199; cutter clear 485–489). Widths still span the cards end to end within ~3 px (runabout underline x282–416 vs card 285–414; yacht 901–998 vs 903–996; galleon 868–981 vs 870–980; speedboat 700–842 vs 702–840; cutter 734–837 vs 735–835). Note: at the briefed peak frames f615 the runabout/yacht underlines have not appeared yet (diff vs v5 ≈ 0); measured at f630 (runabout/yacht), f651 (galleon), f660 (speedboat/cutter) where each is at full strength. Crop `crops/photo02-underlines-v5-vs-v5b-3x.png`. |
| 4 | Nothing else changed | **PASS** | Frame-by-frame luma diff v5b vs v5: **only f612–750 and f1646–1750 differ at all**; all other 2,822 frames are pixel-identical (Δ=0). The two windows are the splice/re-encode ranges: inside photo 02 (f538–706) diff is confined to the five underline strips (bbox at f630 x282–998, y308–469 = underline rows only); the tails f707–750 and f1727–1750 are encode noise only (worst frame f750: mean Δ 0.287, max 43, 906 px >12, on grid/AA edges; f1741–1750 mean ≤0.142). Outside both windows: max/mean Δ = 0/0. Audio: decoded PCM sha256 `d39e3e0f…` — identical to v3 and therefore to v5 (review-v5 proved v5=v3), 19,808,000 bytes. Format: 3,095 frames, 1280×720, 30/1 fps. Loudness −14.77 LUFS / −1.85 dBTP (review_check), matches the −14.8 log. |
| 5 | Joins | **U4→U5 PASS; U5→U6 FLAG** | `crops/joins.png`. Unit 4 v4 last frame → v5b f1: mean Δ 1.491, max 76 — identical numbers to v5 (f1 is pixel-identical to v5). v5b f3095 → Unit 6 v4 f1: mean Δ 0.281, max 197, 3,225 px >8; lower cyan (houseboat/cutter) head 2,733 px in U5 vs 2,920 px in U6 v4 (+7 %; U6 v2 was 3,158, +16 %). Head still grows slightly at the cut; recheck against v4b when it lands. |

## Flags for Hadi (full context)

### Flag 1 — Event B grid is now much smaller (Unit 5, 0:55–0:57)
At 0:56 the narration says "Or bend them at the **local** origin" and the local
origin grid pulses around the hub where the arrows bend. In v5 this grid was
the size approved in the proof, but its lines ran off the top and bottom of
the frame. In v5b the whole grid-plus-ring was shrunk to 42.5 % so everything
dissolves inside the frame. On screen now: a small, faint grid patch around
the hub with the pulse ring inside it; the coloured arrows reach well beyond
the grid, and at phone size the grid is quieter than the grids at 0:24 (A2)
and 1:38 (C). It still reads as the same idea — a local floor grid with a
pulse on "local" — just smaller. Options: (a) accept v5b as is; (b) a middle
size (roughly 55–65 %) with the fade radius tightened so lines still dissolve
inside the frame — one more small re-render of f1648–1726. Recommendation:
watch v5b first; if B feels lost next to A2/C, (b) is cheap and safe, but
(a) is defensible because the bend point itself is what the line is about.

### Flag 2 — Unit 5 → Unit 6 join, head size (Unit 5 end 1:43 → Unit 6 start)
Standing flag from review-v5. Unit 5's last frame and Unit 6's first frame
show the same arrow fan; the lower light-blue head (houseboat/cutter) is
still about 7 % bigger in the current Unit 6 v4 file, so it grows slightly
at the cut. Unit 6 v4b is rendering with the head fix; no decision needed
from Hadi — recheck the join against v4b and only raise it again if the pop
survives.

## Files
- `review-v5b/Unit-05-v5b-phone-strip.png` — 400 px strip (f630, 651, 1680, 1706, 1726, 2832)
- `review-v5b/crops/` — B v5-vs-v5b at 400 px (f1680, f1706), B full + grid-added ×6, photo02 underlines v5-vs-v5b 3×, joins
- `review-v5b/diff-stats.json`, `analyze.py` — per-frame v5b-vs-v5 diff and the script that made it
- `review-v5b/check/` — review_check.py output frames; `review-v5b/frames/` — extracted stills
