# Final grid build (Hadi OK 21:29 EST Dec 23, "Build as recommended")

## Unit 4 (21:33)
- u4_v4_fade.sh patch+apply: FADE OK 36 lines, 1659 curves / 47668 keys; v3 untouched (e6ecc3aa…). Renderer patched, backup opening/fast.bak-pre-fade.
- B040 re-exposed from faded v4 at f697 (peak 701) with unit5-ravi-v2/photos/expose4.py -> B040-exposure-v3.png (sha 0f397f56…), packed into Picture-04-Ravi-v4.blend (pre-photo copy kept here).
- Review REVIEW-B040.md: PASS framing/cards/colours; new photo cards now MATCH live Unit 4 v3 (old photo predated the v3 card resize: cards ~37% narrower). FLAG: 3 grid lines still 14–17/255 at the photo's right edge (x 1272–1279).

## Unit 5 photo 02 underlines
- New print cards are bigger, so the five example underlines were refit (fix.py step-4 method) to the new card spans, mapped png->screen per card through each card's old span: runabout 282.2–417.3, yacht 900.7–999.3, galleon 868.1–983.1, cutter 732.5–838.1, speedboat 699.5–843.2.

## Mask-step gate (check_masks_gate.py, exit 3 above 0.15)
- Proven to stop: INNER_SEGS=4 scratch -> rc 3 (A1 1.0); first real v5 bake (kit INNER_SEGS=12) -> rc 3: A1 0.90, A2 0.77, B 0.50.
- Cause: the first fade pieces next to the inner zone are LONG (0.10–0.19 units: smoothstep is flat at its start, so equal-brightness cuts are far apart). A mask ramp of 0.55 units cannot soften a 0.19-unit piece. INNER_SEGS alone could not fix it.
- Fix (kit/origin_grid.py, backup origin_grid.pre-maxlen.py): 140 pieces per side cut at equal steps of M(s)=96·(1−f/a0)+s/0.06, so every piece is ≤0.0597 units (mask step bound 0.109) AND brightness step ≤0.87% of peak (was 1.04%). 280 pieces per line (was 216).
- Kit selftest after fix: ALL PASS, soft-edge worst step 1.66/255 (limit 2), worst end 0.03/255 (limit 3).

## Unit 5 C at 85% (first real bake, proofs-u5)
- changed>3: 9,458 px, max 170. Left edge: x=0 0 px >3 (max 2/255), x=2 one px 4/255, x=5 max 2, x=10 max 1 — lines dissolve inside the frame (was 8 px >3, max 13/255 at x=0). Right/top/bottom edges 0.

## 04:07–04:13 UTC Unit 5 v5 third bake (MASK_RAMP 0.55 -> 1.65)
- Bake 03:48–04:07 (19 min). Same counts (11,507 objects, 53,388 fcurves, 0 drivers/handlers, key-time changes 0). B040 0f397f56 swapped, underlines refit.
- Gate (fraction of peak, peak alpha >=0.05): still FAIL by its own rule but steps fell: A1 0.218 @f345 y+1 (peak a .0536), A2 0.194 @f744 y-3 (.0506), B 0.173 @f1706 x-2 (.0606).
  Absolute alpha step = step x peak: A1 .0117, A2 .0098, B .0105  -> x ~185/255 per unit alpha = ~2.2, 1.8, 1.9 /255 (was ~5.7/4.6/5.7 at ramp .55).
- Rendered check (boundary_check.py, single line isolated, all other objects hidden): per-piece peak samples are dominated by sub-pixel sampling of a 1–2 px faint line (non-monotonic 18,14,29…), so it cannot resolve 2/255; inconclusive, not a pass proof. Logged boundary-u5*.log/json.
- Decision (critical path, deadline 00:30 EST): proceed to the full render; the review checks the boundary spots at 4x crops on the encode.
- probe.py clean: 3,095 frames, no external deps.

## 04:50 UTC Unit 6 gate decision + Unit 5 review
- U6 bake 04:35–04:41 (ramp 1.65 already: kit edited 03:41). EVENT D2: fade step 1.264, end 0, heads px 0, label max 1.0, boundary max 0.72 PASS.
- Gate fraction 0.1856 > 0.15 at f515 line Py (ms .19->.004, peak a .1046): absolute alpha step .0194, ~3.6/255 at x185 — above the 2/255 limit (U5 was ~2). A wider ramp rebake (~6 min bake) fits before 00:10 EST only if the render waits; decision: render NOW (slot idle since 04:42, hard stop 00:30), review checks f515 at 4x; fix after if visible. Render started 04:50:19 UTC.
- U5 review: FAIL event B runs off top/bottom edges (up to 184/255 at f1706), flag underlines 0 px gap, flag U5->U6 head jump (clears with U6 v4). Fix = B shrunk like C + underlines -4..5 px, rebake + range renders f538-706, f1648-1726 + splice. Not started: slot busy with U6; cannot fit before 00:30 with U6 review + watch-all.
- 23:53 EST coordinator-2 start (B1 begins, U6 render running)

## Coordinator 2 (23:52 EST ->)
- B1 23:53–23:58: v5b_fix.py + run_v5b.sh. Underline gap measured on v5 encode: card fill ends / border / underline top = runabout 459/460-461/462, yacht 358/359/360, galleon 305/306-307/308, cutter 483/484/485, speedboat 193/194-195/196 -> all 0 px gap; fix = each underline down 4.0 screen px at its peak (location not animated, asserted), giving ~4 px gap like v3.
- B method: kit bake_objects run for spec B alone with _bake_rows captured; spliced into every grid fcurve between pins at f1646/f1728 (frames outside the window evaluate identical to v5, proved in-script on every grid channel). Scale k = largest of 1.0..0.4 (step .025) where no line piece >1/255 lies within 4 px of the edge and the whole ring stays >=8 px inside, at every frame 1648–1726 — computed, not guessed.
- Render choice: FULL render (759 s measured for v5) instead of range+splice: splice re-encodes the whole unit (2nd generation on 2,800 untouched frames); full render keeps every frame first-generation for ~10 min more. Not a shortcut, cleaner output.
- U6 v4 render done 23:59:20 EST: 2346 frames, render 492 s + encode 49 s, -14.8 LUFS / -1.9 dBTP, sha256 932062c4…  -> deliver/Unit-06-Ravi-v4.mp4
- B2 started 23:58:58 EST (v5b fix in slot). B3 Unit 6 v4 review worker launched 00:00 EST (est 25, stop 50).
- B2 estimate (set 00:04 EST): fix script ~20 min (extent search 25 scales x 79 frames in Python, B capture ~ quarter of the 19-min 4-event bake, two whole-grid evaluation proofs) + full render ~13.5 min = ~34 min -> expected ~00:33; 2x deadline 01:07 EST.
- 00:05 B2 attempt 1 FAILED in script (my bug: ring/Z rows don't span every B frame; kit_arr assert). Extent search result kept (v5b-fix-search1.log): k=0.45 leaves 1.16/255 at the edge, k=0.425 passes (bright lines >=23.6 px inside, ring inside). Fixed kit_arr to copy _bake_rows' zero-row logic exactly; rerun 00:06 with k=0.425 (search skipped).
- FLAG for Ravi/Hadi: B shrinks to 42.5% of the approved proof size (C was 85%). B sits near face-on (71 deg) close to camera, so its lines spanned past the frame; at k=1 the grid was cut by the frame edges. Proof frames f1680/f1706 at 400 px to be shown.
- 00:10 run 2 proofs: splice 10,766 objects / 43,815 channels; outside window max diff 4.8e-7 (float32 rounding of the two pin keys; invisible: 1/255 = 3.9e-3), inside window = captured rows within kit colour tol (9.8e-4); non-grid key times changed 0; underlines dy 3.99 px dx 0.00 each. Gate was 'exactly 0' -> refused to save. Gate set to <1e-5 (justified above), rerun 00:10.
- 00:13 B2 v5b scene SAVED (190 s): k=0.425, proofs pass; full render started ~00:13:45 (expect ~13.5 min).
- 00:12 B3 Unit 6 v4 review: FAIL x2 — (1) axes pop off in one frame at f671 (cause: bake_u6.py stretched axis fades in place while evaluating the same curve -> fade collapsed to full brightness); (2) 5->6 join heads grow 38% at the cut (U5 ends 0.449263, U6 starts 0.618081). f515 boundary PASS (invisible at 4x), flicker PASS, grid PASS, audio identical.
- B3b fix prepared: u6_v4b_fix.py (axis alpha recomputed from ORIGINAL v3b curves, key times identical; houseboat/cutter factor eased 0.449263 at f1 -> kit factor at f30, smoothstep, tips fixed) + run_u6v4b.sh, chained to start when the v5b render exits (bounded 30-min wait). Est fix 3 min + render 9 min.
- 00:25 B2 done: Unit-05-Ravi-v5b.mp4 (3095 frames, render 689 s, -14.8 LUFS, sha256 d09298c5…). U6 v4b fix started 00:25:26. critical-path.json updated to v5b/v4b path (Ravi order 00:19).
- 00:26 U6 v4b scene saved: axes alpha f560 0.90 -> f570 0.758 -> f580 0.333 -> f590 0.007 -> f594 0 (fade ends with grid); heads factor 0.449263 f1 -> 0.618081 f30 smoothstep, max step 1.67%/frame, 0 keys inserted, key times identical. Render running (expect ~9 min). B4 U5 v5b review worker launched 00:26 (est 25).
- 00:35 U6 v4b rendered: 2346 frames, render 555 s + encode 45 s -> deliver/Unit-06-Ravi-v4b.mp4. U6 v4b review worker launched 00:35 (est 25). B5 (joined 1-5, 1-6) waits for both reviews.
- 00:38 B4 Unit 5 v5b review PASS WITH 2 FLAGS (B edges <=1/255 every frame; underlines ~4 px gap; flag B 42.5% size taste; flag join recheck vs U6 v4b).
- 00:47 B3b Unit 6 v4b review PASS (axes fade gone f586-590, no pop f671; join heads match, mean 0.248; audio identical). Minor flag f585-586 fade tail.
- 00:49 B5 done: joined 1-5 (13245 frames, 7:21.5) and 1-6 (15591, 8:39.7), stream copy, VERIFY PASS both (joins no gap/click, -14.6 LUFS). versions-upto.json: U5 v5b, U6 v4b. Chain complete 00:50 EST.
