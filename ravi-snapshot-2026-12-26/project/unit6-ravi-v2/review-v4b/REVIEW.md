# Review — Unit 6 · Ravi v4b (axes fade + 5→6 join head ease)

Reviewer: review worker, 2026-12-24. No Blender, one ffmpeg at a time, `-threads 1`.
Film: `unit6-ravi-v2/deliver/Unit-06-Ravi-v4b.mp4` (sha256 64fc2b4f…).
References: `Unit-06-Ravi-v4.mp4`, `unit5-ravi-v2/deliver/Unit-05-Ravi-v5b.mp4`, `review-v4/REVIEW.md`.

## VERDICT: PASS

Both v4 FAILs are fixed and nothing else changed:

1. **Axes exit fixed.** The three dashed axes fade with the grid and are gone by f586–590. At f670→f671 (0:22.3, just after "…a different three.") there is no change at all: lit px 42→42, frame-diff 80→77 px (v4: 266→46 lit px, diff spike 1,819 px). One honest note: the fade's last step (f585→586) is steep in the numbers, though gentler than v2's original fade and invisible at 400 px inside the grid exit — flagged below, not a fail.
2. **5→6 join fixed.** Unit 5 v5b last frame vs v4b f1: mean diff 0.248/channel, max 62, only 22 px differ by >32 (v4 join: mean 0.281, max 197, 284 px >32, all on the heads). Head mass and position match; heads then grow smoothly to full size by f30 with no frame step over 4.9%.

Everything else is identical to v4 outside the two changed ranges, audio is bit-identical, and no new flags arose. The three standing flags from review-v4 are carried below unchanged.

## Checks

| # | Check | Result | Evidence |
|---|---|---|---|
| 1 | Format 2346 fr / 1280×720 / 30 fps | PASS | ffprobe: 1280×720, 30/1, `nb_read_frames=2346`, 78.20 s |
| 2 | Axes fade with grid, gone ~f594–600, no one-frame pop | PASS (tail flagged) | Vertical-axis column (x636–645, y380–550): p90 brightness 215 (f564) → 201 (f570) → 153 (f578) → 142 (f580) → 108 (f585) → 45 (f586) → 43–44 (f590+, residual shafts only). Lit px (>80): 271–292 through the fade, 268 (f585) → 56 (f586) → 37 (f590, = shaft residual, same as v2). So the axes are fully gone by f586–590 while the grid ring is still fading (frame-diff falls to 0 at f594) — they leave together, axes first by a few frames. Frame-diff >12 px: f585 6,539, f586 6,887, f587 5,697 — no spike against neighbours (the grid ring dominates; v4 same frames 5,646 / 5,837 / 5,654). The f585→586 lit-count cliff is the uniform-alpha dashes crossing the >80 threshold together; brightness itself steps 108→45 in that frame after a 4-frame plateau at ~141 (f580–584). For comparison v2's original fade was steeper and earlier (p90 136 at f576 → 44 at f578). Crop: `crops/axes-exit-f583-589-crop.png`; phone strip f578/f585/f586/f590. |
| 2b | No pop at f671 (the v4 fail) | PASS | Lit px f665–675: 42,42,42,42,42,42,**42**,45,47,47,47 — flat through f671. Frame-diff >12: 61–95 across f665–675, f671 = 77 (v4: 1,819). Column mean 36.9 (f670) → 37.1 (f671). Phone strip f590/f620/f670/f671 vs v4 f670/f671: nothing vanishes in v4b; the v4 pop is plainly visible in its tiles. |
| 3a | Join 5→6: U5 v5b f3095 vs v4b f1 | PASS | Mean diff 0.248/channel (0.423 max-channel), max 62 at (683,497), >8: 2,751 px, >32: 22 px, biggest >32 blob 2 px. v4 join for contrast: mean 0.281, max 197 at (670,520), >32: 284 px in one head blob. Head widths (colour-classified max row, the review-v4 metric): houseboat 12→12 px, cutter 14→12 px. The cutter's −2 px is a classification-threshold artifact, not a size change: cutter blob area 363→369 px (+1.7%), bbox identical (x678–701), saturation mass +1.1%, centroid moves 0.1 px; houseboat area −5.8%, mass −1.6%, centroid 0.1 px. Crop: `crops/join56-U5v5bLast_U6v4bf1_diffx3_U6v4f1-3x.png` (diff×3 is near-black; v4 tile shows the old bigger heads). |
| 3b | Heads grow f1–40 smoothly, equal, no jump >8% | PASS | Classified area houseboat 262 (f1) → 346 (f30) → 346 (f40); cutter 369 → 453 → 453. Max one-frame area step 4.91% (houseboat f25) and 2.95% (cutter f24), both < 8%. Widths: both 12 px at f1, both 16 px from f20/f30 on — equal throughout (cutter reads 18 px on f22/f24 by classification noise while its area moves smoothly). v4b-vs-v4 diff decays to exactly 0 by f31, confirming full size reached at f30 as briefed. |
| 4a | Nothing else changed vs v4 | PASS | Frame-by-frame diff (one ffmpeg, blend difference, all 2,346 frames): outside f1–40 and f560–680 the worst frame is f743, mean 0.0027, 93 px >8, max 40 — encode noise (f41–559 worst f558 mean 0.0017; f681–2346 worst f743). Inside the changed ranges the diff is exactly where expected: f1 mean 0.0242 (heads), decaying to 0 at f31; axes diff rises from f572, plateaus at mean 0.1924 (f594–670, axes present in v4 only, 1,579 px >32), and ends cleanly at f671 (mean 0.0003). |
| 4b | Audio untouched, loudness | PASS | Decoded PCM sha256 a6c2ae504cc3… = v4 exactly (15,014,400 bytes). Loudness −14.76 LUFS, true peak −1.94 dBTP (target −14.8 ±0.3, TP ≤ −1). |
| 4c | End frame / common origin | PASS | f2346 diff vs v4 = 0 (mean 0, max 0) — Unit 7 starts from this frame unchanged, no grid. f1830 diff vs v4 = 0, glow only, no grid (strip tile). |
| 5 | Grid event D2 unchanged | PASS | f547 diff vs v4: mean 0.0001, 3 px >8 — the "dimensions" grid frame is unchanged: grid reads at 400 px, drums/labels on top, line ends dissolve (strip tile f547; v4 evidence stands). "axes?" pause f386–431: diff vs v4 exactly 0 on every frame — no pulse, nothing changed. |
| 6 | Arrowhead flicker, whole unit | PASS | One-frame pop scan (same tool/threshold as review-v4): v4b 1,141 pop frames ≥25 px vs v4 1,140 — the metric fires on ordinary motion in both. Known-bad window f395–459: 61 pop px, identical to v4 (v2 was 17,635). Frames only in v4b (f120, 125, 137, 201, 203, 220, 237) are 25–36 px at x475 (drum edge), matched by similar v4-only frames — encode noise, no head pops. Houseboat/cutter f380–470: every frame diff vs v4 = exactly 0, so v4's pass stands (areas 472–531 / 566–664, max step 0.8% / 1.5%); at f420 both heads measure 18 px wide, equal. |

## Flags for Hadi (not fails)

- **New, minor — Unit 6, 0:19.5 (f585–586), just after the grid pulse on "dimensions":** on screen the three dashed axes finish fading while the grid ring is still expanding and fading. The fade is smooth from f566 to f580, holds for four frames, then the last visible step happens over f585–586, so in stills the vertical dashed axis is faintly there at f585 and gone at f586. At 400 px phone size, inside the moving ring, nothing visibly vanishes (strip tiles f585/f586). Options: (a) accept as is; (b) reshape the alpha tail so the last step spreads over ~6 frames ending ~f592, costing a re-render of ~f560–600. Recommendation: accept (a) — it is already gentler than the v2 fade Hadi has seen, and it lands inside the grid exit where the eye is on the ring. Judge in motion on the joined film; only reshape if he spots it.
- **Carried — Unit 6, ~1:00–1:01 (f1800–1830), "it still points the same way":** both step arrows flare (fallback C). Readable at 400 px. Options: accept C, or restage the moment. Recommendation: accept C, because it reads at phone size and restaging costs a render for no clarity gain.
- **Carried — drum words:** the drum words are cream, while the axes use bright tints. Unit 6 ~0:01–0:45, drums SIZE / AGE / SPEED and PRICE / CAPACITY / TIME ABOARD on dark glass. The reserved violet would be unreadable there (about 0.8:1 contrast). Options: keep cream, or tint each word to its axis colour. Recommendation: keep cream (about 7:1 contrast, 16 px).
- **Carried, minor, judge in motion on the joined film:** the gold flare at f1830 (1:01) is blown flat for ~10 frames, the end-on head bulbs at f2190 (1:13), the glow plateau, and the camera swing. Both frames are bit-identical to v4; the stills show nothing new broken.

Nothing new beyond the f585–586 tail note. No other flags.

## Files
- Phone strip (400 px tiles, changed moments + v4 pop for contrast): `Unit-06-v4b-review-phone-strip.png` (also in `crops/`).
- Crops: `crops/join56-U5v5bLast_U6v4bf1_diffx3_U6v4f1-3x.png`, `crops/axes-exit-f583-589-crop.png`.
- Data: `work/results.json` (axis series, head growth, frame-by-frame diff, pop scan, audio hashes), script `work/analyze.py`, extracted frames in `work/`.
