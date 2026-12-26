# Unit 5 v2 post-render review (Dec 23, 2026)

Verdict: **FAIL (one item) / otherwise PASS, with flags for Hadi.** The boat-name
tags measure a 15 px ascender, not the approved 20 px. Everything else checked
passes; the average-arrowhead end-on hub and the faster bend are flags for Hadi.

Evidence in this folder: `phone-sheet.png`, `join-sheet.png`, `crop-f*.png`,
`card-*.png`, `axis-*.png`, `avg-3000.png`, `diff.npy`, `step1.npy`, `step2.npy`,
extracted `frames/` (one decode pass per film).

| # | Check | Result | Evidence |
|---|---|---|---|
| 1 | Frame count / format | PASS | ffprobe counted 3,095 frames, 1280×720, 30 fps (v1 3,085 + 10). |
| 2 | Nothing unapproved changed | PASS | Aligned frame-diff vs v1 (v2 = v1 to f2842, +10 after): f1–8 mean diff 0.02 (noise floor); changes only where approved — photo 01 f9–303 (4.20), tags/arrows f400–537 (1.37), photo 02 f538–706 (5.15), arrows/labels mid (0.99), shimmer window, bend/straighten windows (v1 already bending pre-"Or", mean 6.93 f1551–1646), late arrows (0.48), hold (0.34), end (0.84). Every approved range does differ. No black frames (min mean luma 23.3). |
| 3 | Arrows at phone size | PASS | f500/f800/f1684/f3000 at 400 px: doubled cone heads read as directions, tips on dots, no merged blobs; bend fan heads separated. |
| 4 | Average head, 1:39.4–end | FLAG | From f2983 the amber average arrow points straight at camera; its head is the glowing origin hub (centre crop `avg-3000.png`) — no pointed cone silhouette, visible length < 14 px, merged with star centre. Deliberate (see question below), but it does not meet the item-5 end-on rule as written. |
| 5 | Boat names 20 px ascender | **FAIL** | Pixel rows inside the cards at f440/f500/f530: ascender top row 12, baseline row 26 → **15 px** for both `speedboat` and `houseboat`, below the 18 px crowded floor. The builder's "20 px" was total ink height of `speedboat` including the `p` descender (rows 12–31); `houseboat` total ink is 15–16 px. Cards themselves (cream, honey rim, lowercase Lora ink) are correct. Fix: scale lettering ×1.33 (ascender 15→20) and re-check card fit; tags only, f400–540. |
| 6 | Axis words 16 px cap | PASS | SPEED f500/f730/f800, SIZE and HISTORY f800: solid paper rows 16 px at threshold 160 (15 px at 200); builder fractional 15.7–16.4. SPEED violet `#5C2B86` distinct from SIZE teal / HISTORY navy at 400 px. |
| 7 | Photo 01 (f150, f220) | PASS | New print (grey cones, lowercase cards, EARLIER/RECENT/SIZE pills); no coloured ghost heads at 400 px at f150/f220/f260; the ~16% live tint in f200–280 is not visible as ghosts at phone size. |
| 8 | Photo 02 (f640) | PASS | No ghost heads; LANGUAGE MODELS sign visible behind the star; honey underlines under runabout/galleon/yacht fitted to card edges (builder ±0.1 px; visually exact in `crop-f640.png`). |
| 9 | Item 15 shimmer | PASS | Frame-step: v2 motion from f1420, running through "runs" (f1430) with steps 0.03–0.06; v1 was static (max step 0.0017) f1418–1445. Peak step f1495 (0.125) vs v1 f1501 (0.175) — same character, ~30 frames earlier. |
| 10 | Item 25 bend | PASS + FLAG | Still to f1647 ("Or"), motion from f1648, smooth ramp 0.06→3.41 by f1655, bent by f1684 ("origin."); peak frame step 7.18 at f1671 vs v1 peak 4.53 = 1.58× (brief ceiling ~1.6×), neighbours 6.6–7.2, no single-frame jump. Camera peak step 2.13× v1 (builder) — Hadi to judge in `checks/bend-window.mp4`. |
| 11 | Item 27 pause | PASS | Voice silence before "Now look back" = 1.10 s (94.00–95.10 s at −40/−45 dB thresholds). |
| 12 | Music / loudness / shutter | PASS | −14.77 LUFS, −1.85 dBTP on the deliverable. Bed residual (mix − voice) 0.5 s levels: minimum −54.8 dB at 10.5 s, no stretch below −55 dB; music present first to last 0.5 s (−41 to −42 dB bed). No click transient beyond voice (max sample step 0.292 vs voice 0.293); no shutter/chime baked in. |
| 13 | Join 4→5 | FLAG (provisional) | Against Unit 4 v1 last frame: both are the glowing origin on dark; mean luma 30.61 → 29.37, step 1.24 levels (brief ~1). Repeat on Unit 4 v4 before lock; planned music restart at this join. |
| 14 | Join 5→6 | PASS | Mean luma 23.26 → 23.24 (step 0.02); star pattern and origin hub match Unit 6 v2 frame 1 (`join-sheet.png`); music continues with no dip or music-free tail. |
| 15 | Timing table (item 37) | PASS | CHANGES.md times every change, edit/check separate from render. Hadi judges the speed test. |

## For Hadi (full context)

**Average arrowhead, Unit 5, 1:39.4 to the end (1:43.2).** Narration: "…our
second photograph comes back into view" and looking back down the average
arrow. On screen now: the live star holds the photo-02 pattern and the amber
average arrow points straight at the camera, so its head is the glowing dot at
the centre where all shafts meet — it does not read as a cone or a direction
by itself. Options: (A) leave it — the line of sight *is* the arrow here, the
pattern matches the photograph, and the hub reads as the shared origin;
(B) turn the camera or the average arrow slightly so a cone silhouette shows —
but then the star no longer lines up with the photograph and "look back down
that arrow" is no longer literally true. Recommendation: A, leave it, because
the narration is about looking along that arrow; flagging only because the
film-wide end-on rule (visible length ≥ 14 px, pointed silhouette) is not met.

**Bend speed, Unit 5, 0:54.9–0:56.1** ("Or bend them at the local origin"):
the bend now completes on "origin." as approved, about 1.6× the picture motion
of v1 and 2.13× the camera step. Measured smooth with no lurch; judge the feel
in `unit5-ravi-v2/checks/bend-window.mp4`.

**Boat-name size is a fix, not a question:** `speedboat`/`houseboat` tags
(0:13.3–0:18.0) measure 15 px ascender against the approved 20 px (18 px
floor). Lettering needs ×1.33 before lock; cards/rim/leaders unchanged in
timing.
