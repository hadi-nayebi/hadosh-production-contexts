# Unit 3 v4 post-render review (review worker, Dec 23, 2026, 18:42–19:05 EST)

Compared: deliver/Unit-03-Ravi-v4.mp4 against deliver/Unit-03-Ravi-v3b.mp4. Method: one ffmpeg pass decoded both films together (difference stream + 54 extracted frames each), so there was one decode per film. Nothing was changed. No Blender was used.

**Verdict: PASS with 3 FLAGs, no FAIL.**

| # | Check | Result | Evidence |
|---|---|---|---|
| 1 | Frames, format | PASS | Both 4,084 frames, 1280×720, 30 fps, 136.133 s |
| 2 | Audio | PASS | Stream-copy MD5 0b4c4453… identical; decoded MD5 da667b68… identical to v3/v3b |
| 3 | Frame-diff vs v3b | PASS | Frames 1–203 are exactly zero. See note A |
| 4 | Boat names 20 px | PASS | Table below |
| 5 | c. 1600 digits 24–25 px | PASS | Table below |
| 5b | Ticket vs galleon model | FLAG | Note B |
| 6 | Item 19 pulse on "both" | FLAG | Note C |
| 7 | B033 print | PASS | Note D |
| 8 | Gaps and title-safe | PASS | Note E |
| 9 | Join 2→3 | PASS | v4 f1 = v3b f1 (difference 0) |
| 10 | 5b pair 1:48–1:52 | PASS | Note F |

**Note A (frame-diff).** The diff mass clusters only on the boat cards and caption pills, at every position they take during the film. Every cluster above 10 frames sits on a card (diff-heatmap.png). One cluster at x 370–555, y 392–446 does not appear in any of the 54 sampled frames. It lies on the runabout card's path, so I read it as a card in motion; I did not verify it frame by frame. Frames 1305–1360, during a camera move, show scattered single pixels across the frame: encode noise, 0.5% of the diff mass. Overall mean difference is at most 2.56/255.

**Boat-name ascender** (pixels, baseline to the top of l/h/b/k, threshold grey<90, connected components):

| Frame | v4 | v3b |
|---|---|---|
| 2680, 3331, 4084 (same shot, same values) | carrack 20, coracle 20, galleon 20, hovercraft 20, kayak 20, longship 20, runabout 20; houseboat 21, speedboat 21, yacht 21 | 21–22 (coracle 22, longship 22, runabout 22, the rest 21) |

trireme measures 17 because its only tall letter is t, which is shorter than the ascender. The 21 readings are antialiasing; the builder's measure, which read 21 on v3, reads 20 here.

**c. 1600 digit height** (DM-style lining digits "1600", grey<90 components):

| Frame | 380 | 400 | 420 | 446 | 466 | 470 | 500 | 540 | 560 | 580 |
|---|---|---|---|---|---|---|---|---|---|---|
| v3b px | 24 | 24 | 24 | 24 | 22 | 21–22 | 20–21 | 19–20 | 19 | 19 |
| v4 px | 24 | 24 | 24–25 | 24–25 | 24–25 | 24–25 | 24 | 24–25 | 24–25 | 24–25 |

By f600 the ticket has left.

**Why the v3 review said ~38 px.** The figure came from review/z_c1600_v3.png, a 1020×240 nearest-neighbour zoom. Every edge in that image sits on a multiple of 3 px, so it is a 3× zoom. Its digits are 72 px tall: 72/3 = 24 px, which matches f380–446. Reading it as a 2× zoom gives about 36–38 px. The builder was right: v3 was never near 38 px, and its problem was 19–22 px during 466–580, under the floor.

**Note B (FLAG, small).** In v4 the ticket is larger and sits 29 px further right, so at f540 it covers about half of the galleon model's front sails. In v3b it overlapped only the sail edge. The digits read cleanly at phone size. Recommend accept; label in front of a model is normal. Evidence: ticket-crop-540-v3b-v4-2x.png and ticket-phone-*.png.

**Note C (FLAG).** The pulse is real and measured on the canoe and hovercraft heads (mean red channel):

| | Before | Rise starts | Peak | Back to base |
|---|---|---|---|---|
| canoe | 196 | f2899 | 215 at f2901–2905 | f2910 |
| hovercraft | 209 | f2899 | 226 at f2901–2905 | f2910 |

v3b stays flat there. Word timing comes from local faster-whisper on the v4 audio:
- "yet" f2882
- **"both" f2890–2899** (96.30–96.60 s)
- "are" f2899–2912
- "boats." f2912

So the pulse starts as "both" ends and peaks on "are", about 11–15 frames (0.4–0.5 s) after the onset of "both". The Unit 6 item 16 glow was accepted at about 6 frames after onset. At 400 px the brightening is visible but modest (pulse-phone-2893-2903-2912.png).

Recommendation: move the existing pulse keys about 9 frames earlier, so the rise starts around 2890 and the peak lands around 2892–2896. That is a value/time edit on the 42 existing keys of the two head materials. A range render of about 2885–2915 plus a splice proves it. Optional: a slightly stronger peak. Ravi decides; this is objective timing against the approved "lands on 'both'" brief.

**Note D (print).** At f3010 the corner print shows the new B033 exposure: lowercase names, grey cones, "01" badge. Print-area difference vs v3b is 1.6–2.1 mean, i.e. the same print. Minor: the print was exposed from the v3 scene, so its cards are about 5% larger than the live v4 cards. That is invisible at inset size. In Unit 5 photo 01 the print is shown full frame, where its names would read about 21 px instead of 20. Recommend no re-exposure; a ±1 px difference is not visible.

**Note E (gaps and title-safe).** From handoff/u3-f4084-cards.json rim boxes plus pills/SMALLER at f4084, the minimum gap is 10 px (kayak–longship), then canoe–kayak 12 and carrack–trireme 13.5. Everything is inside the 10% title-safe box; hovercraft's bottom is at y 646.8 against 648. At f470/f540 the ticket is about 37 px from EARLIER and about 16 px from the galleon pill.

**Note F (5b pair).** In the head area at f3240/3283/3331/3360, mean difference vs v3b is 0.8–1.1; the residue is houseboat card shadow edges. The heads are separate and readable (5b-crop-3331-3x.png). The 5b A/B question for Hadi is unchanged.

Files: framediff.json, diffacc.npy, diff-heatmap.png, asc.json, fr/ (v3b_/v4_ frames), pass.py, asc.py, clip90.wav.
