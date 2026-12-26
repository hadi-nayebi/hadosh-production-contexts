# Unit 3 · Ravi v3 — rollout changes (Hadi "all yes", Dec 23 2026 16:30 EST)

Base: `unit3-ravi-v2/work/project/opening/Picture-03-Ravi-v2d-RETIMED.blend` (4,084 frames, unchanged length).
Final scene: `work/project/opening/Picture-03-Ravi-v3.blend`. Audio: delivered Unit 3 v2 audio, untouched
(music never edited inside the unit). One build, one render (`-t 2`). Times are UTC, Dec 23 2026;
edit = writing/running the change, verify = checks + proof frames, render = proof-frame renders
(the single full render is at the end). Started 21:33; edits+checks done 22:00 (27 min of the 40 min estimate).

## C0 · Item 5b — houseboat/speedboat heads at 1:48–1:52: push-in cannot work (WAITING ON HADI)
- Edit/verify ~7 min, proof frame 3331 (1:51) rendered and checked at 400 px phone width.
- Measured with the kit overlap check at frame 3331 after the doubling upgrade. Required shrink to keep the
  two doubled cones apart: 0.612 at the current camera; dolly-in to 0.9/0.8/0.7/0.6 of the distance needs
  0.624/0.636/0.648/0.661 (worse — zoom scales heads and gap together); camera angle 0.0/0.2/0.457/0.7/0.9 rad
  needs 0.628/0.628/0.612/0.624/0.652. The doubled cones overlap in world space, so no push-in or angle fits
  both at full size. A push-in would also need new Cycles backdrop renders (workshop pose is cached after
  original frame 1385) and renderer changes.
- Decision taken: no push-in. The pair keeps the kit's one-factor shrink 0.612 each (≈1.3× the old size,
  tips unmoved) in every shot, as in the approved proof. Alternative not built: thinner-only heads for this
  pair (width shrink, length kept) — needs Hadi's call.

## C1 · Arrows (item 5/arrow standard) — converter, tray mode
- Edit 105 s (converter run, rc=0), verify ~2 min (`.arrows.json`), render: shared proof frames.
- 14 tray arrowheads upgraded to doubled 32-side rod-cones; 3 B016 heads already at standard, left alone.
- Overlap rule: canoe/kayak heads ×0.904, houseboat/speedboat ×0.612; nothing unresolved; tips never moved.

## C2 · Labels B + roles (items 6, 11) — `scripts/apply_labels_v3.py`
- Edit+verify ~12 min (21:43–21:55 incl. sweeps), proof frames 1249/2000/2680/3331.
- Transplanted the proven label-choice B values (41 objects: Word label font/body/scale/spacing, card
  geometry, delta nudges, axis Tag delta_scale, SMALLER upright Oswald caps with −0.20 shear).
  Axis titles 16 px CAPITALS in reserved axis colours; boat names 20 px lowercase Lora, ink #231A12 on
  cream card #F5E7C9. Card borders uniform 3 px (focus moves between boats over time; geometry is static,
  so colour carries the role — the standard's 3 px focus / 2 px context cannot both hold on one card).
- Role colours on every keyed `Map | <boat> | ink/tablet/edge/line` material, key times untouched:
  ink → LABEL_INK constant, tablet → LABEL_CARD constant, edge/line: teal/red/honey states → focus honey
  #B16D19, dark/rest states → context grey #857D70. **Deviation from the label-proof note** (dark → honey):
  the dark state is all boats at once (frames 1–1661, 2492–2587, 2924–3251), i.e. neutral, not a spotlight,
  so it maps to grey. Both compared boats are honey whenever either was highlighted (item 11), including
  houseboat (teal at 3251) and speedboat (red at 3283) at 1:48–1:52.
- Box check ≥6 px at 2680/2000/1720/2440/450/3800/3331: clean. Full sweep every 12 frames: only the
  pre-existing fly-in transients at 2521–2569 (labels crossing in flight, present in v2 too).

## C3 · Item 7 — readouts ≥24 px
- Edit+verify ~4 min (shared with C2/C5 runs), proof frames 540/3800.
- `[7, 4]` readout group (B035) scaled ×1.136 (digits 22.0 → 25 px), nudged (−3, +8) px so it clears the
  speedboat card (was −1 px) and sits ≥6 px from hovercraft.
- `c. 1600` wide-shot ticket (B017 .001) scaled ×1.30 as one object (digits 19.0 → 24.7 px) and slid
  56 px right so it no longer covers EARLIER (overlap was up to −40 px at 469–589). Paper-on-ink look kept,
  no role colours. The close-up ticket (27.6 px) untouched.

## C4 · Items 19–21 — kept, no halo
- Edit 0 (no change), verify in C2 proof frames 1509/2903/3934.
- Honey arrowheads on "both" kept; under roles both heads are already honey before 2893, so the teal→honey
  ramp becomes honey holding, then fading to grey by 2924 (flagged for review — the beat is now invisible).
- Galleon glow peak kept absolute (1.287, 0.286, 0.015); ramp re-anchored on the new grey base.
- Speedboat shimmer bead kept: base red → honey, bead peak scaled by the same luminance ratio (×1.56),
  so it is a brighter honey; strength keys untouched. Pixel-checked at 3934: visible, subtle.

## C5 · Caption pills GALLEON/YACHT/RUNABOUT/CANOE/KAYAK (frames ~205–2485)
- Edit+verify ~5 min (shared runs), proof frames 540/1249/2000.
- These are on screen, not hidden: converted to the boat-name standard — lowercase Lora ink on the cream
  card, same em size as the boat cards (41.8 px), 3 px border in the boat's role colour (new `PillRim`
  meshes using the boat's edge material, so focus switching follows the existing keys).
- Nudges (labels only): kayak −15 px, canoe −19 px (EARLIER grew to B size and touched kayak),
  galleon +20 px (touched EARLIER already in v2, 0 px at 1249).

## Kit (sole owner: kit/labels.py, kit/style.py)
- B defaults: boat_tag 20 px (18 floor), axis_title/axis_end_word 16 px, readout 24 px.
- Sizing constants fixed: CAP_RATIO = true glyph ratios (Oswald cap 0.484 em, Lora cap 0.479 em,
  Lora ascender 0.70 em, DM Mono digit 0.566 em), GLYPH_FRACTION = 1.0. The old pair double-counted and
  **oversized** glyphs (~22% Oswald, ~11% Lora) when px_per_unit was right; builders now land on the
  asked pixels (selftest pixel-measures standard boat tag + axis title: 16/24 px asked, 16–17/24–25 px
  measured). If a pass measured 9–10 px, its px_per_unit was ~2× too small — use
  `labels.px_per_unit_at`; REFERENCE_PX_PER_UNIT 186 is only the Unit 3 tray.
- SPEED axis colour added film-wide: deep violet **#5B2A86** (`style.SPEED`,
  `LABEL_ROLES['axis']['colours']['speed']`, in RESERVED_FOR_AXES; written into section_zero_standards
  Labels). 7.9:1 on tray, PAPER on it 8.8:1, min ΔE 23.9 to teal/navy/honey/grey under deut/prot/trit.
  Unit 4's local `#085353` is a green-teal too close to SIZE teal — replace with #5B2A86.
- All three kit selftests pass (labels incl. new pixel + SPEED checks, kit, arrows).

## Render + delivery
- Full render `-t 2`, started 21:59 UTC. Backdrops (157 Cycles poses) took ~20 min under CPU contention
  from other Blender runs; the film phase was killed by a service/VM restart at ~22:25 at frame ~3600/4084.
  Backdrop PNGs had been preserved (`work/backdrop-cache/`), so the render resumed via film.py with that
  cache at 22:26 and finished 22:32:50 (rc=0). Total render wall ~34 min vs 16 min estimate
  (re-estimated to 55 min by Ravi at 17:18 EST). NOTE: the resumed film.py run was not wrapped in the
  render-slot flock, so Unit 4 proof frames ran alongside it for part of the resume.
- Encode: kit preset video (libx264 CRF 15, yuv420p, 30 fps); audio stream copied bit-identical from the
  delivered v2 (decoded MD5 da667b68f799134b833c87f9238b4bea, same as v2). 4,084 frames, 136.13 s.
- `deliver/Unit-03-Ravi-v3.mp4`; `deliver/Unit-03-Ravi-v3-phone-strip.png` (400 px tiles: f400, 540, 1249,
  1509, 1720, 2000, 2680, 2903, 3331, 3800, 3934, 4050); `deliver/Unit-03-Ravi-v3-frame-3331-1m51.png`;
  clean tray still for the photo re-exposure: `deliver/Unit-03-Ravi-v3-tray-still-frame-2680.png`
  (**frame 2680**, all labels/arrows on, canoe+kayak focus).
- `work/project/production.json` is render-only (retime/length for this unit; audio not taken from it).

## B033 print re-exposure → Unit-03-Ravi-v3b (photo worker, Dec 23, 2026 17:39–18:05 EST)
- Method as opening/exposure.py: viewfinder B033 shutter peak 2970 → capture frame 2966 (peak−4), fast renderer over cached cam1385 backdrop, 870 actors. New image unit5-ravi-v2/photos/B033-exposure-v2.png (sha 5e10a1a8…565b); old sha b4ac83bd…d369.
- Framing vs old: corners/origin/badge 0 px shift, background shift 0,0 (landmarks-B033.json, sbs-B033-old-new.png). PASS. Content: lowercase B labels, SMALLER caps, grey context cone arrows.
- Scene: packed into `B033 | Photograph` of work/project/opening/Picture-03-Ravi-v3.blend (sha 3414255d…126e); backup Picture-03-Ravi-v3-prephoto.blend (sha 9980d092…4667, = rendered v3). capture_frame 2966.
- Render choice: only frames where the print is visible (Photo | Full frame scale keys 2976–3047), 72 frames, render.py tabletop route under the absolute lock, 66 s. Diff vs v3 picture: ends at encode noise, change confined to print area.
- Splice: v3 picture 1–2975 + new 2976–3047 + v3 3048–4084, kit encode (CRF 15), audio stream-copied from v3: audio sha identical (0b5a6290…23df). deliver/Unit-03-Ravi-v3b.mp4 4084 frames, 136.133 s (sha b0641c2e…b3a6). v3 untouched. Encode 492 s.

## v4 — three objective fixes from the post-render review (build worker, Dec 23 2026, 18:09–18:28 EST edits+proofs)
Base `work/project/opening/Picture-03-Ravi-v3.blend` (carries B033 v2 print; backup `v4/Picture-03-Ravi-v3-preV4-backup.blend`, sha 3414255d…).
New scene `work/project/opening/Picture-03-Ravi-v4.blend` (sha b5762c28…). Script `v4/edit_v4.py` (run `v4/run3`, env TICKET_EM=51.5 TICKET_DY=-4, K=0.952).
Edit+proof ≈19 min wall of the 25 min estimate, ~6 min of it waiting for the render slot (Unit 4 / Unit 5 renders).
Key-time signature (every object/material/node-tree action) identical before/after: ede4ccc8…5c74, 1,868 curves, 25,296 keys.
1. **Boat names 22→20 px.** All 12 boat cards and the 5 caption pills: ink ×0.952 (em 41.79→39.78 px), card glaze ×0.952 about its centre,
   border rebuilt to 3 px. Card centres unchanged. Measured on pixels (l/h/b ascender, grey<90 — the method that read 21 on v3):
   **20 px** at 2680, 3331, 4084 (houseboat, coracle, carrack, hovercraft, runabout, longship). Layout check ≥6 px clean at 450/540/1249/2000/2680/2903/3331/3800/4084; all title-safe.
2. **`c. 1600` wide ticket.** Measured on v3 pixels: 24 px at f400 but 20–22 px from 466–581 (the ticket shrank 0.874→0.715 while the camera moved), i.e. *under* the 24 px floor, not over it (no frame of v3 shows ~38 px; the close-up ticket at frames 1–86 is ~27 px and is untouched).
   Fix: existing scale-key values at 446/469/580 re-solved so the digits hold ~24.5 px through the whole read (key times unchanged); ticket nudged 29 px right and 4 px up to keep ≥8 px from EARLIER and ≥6 px from the galleon pill.
   Pixels: **24 px f400, 24–25 px f470, 24–25 px f540.**
3. **Item 19 pulse on "both".** Canoe and hovercraft heads (`head honey W4b` Bounce emission): brightness pulse 2898–2911, peak 2902–2904 (proof 2903) at the galleon "direction" glow peak (1.287, 0.286, 0.015); 42 existing keys per material re-valued, none added. Pixel: head mean RGB 165,107,39 → 210,127,49 (canoe), 174,113,41 → 217,133,54 (hovercraft). No halo.
Proofs (one frame, -t 1, film.py over cached backdrops): `v4/proofs/v4-{400,470,540,2680,2903,3331,4084}.png`.
Unit 4 handoff written before the full render: `handoff/u3-f4084-cards.json` (camera, 12 cards + inks + rims, border px, colours, axis pills, SMALLER, `[6, 2]` readout B035, arrowheads + shrink factors) and `handoff/u3-f4084.png`.
Render + delivery (v4): full render film.py over `work/resume-cache` (-t 2, under the absolute render-slot lock), 18:29–18:35:50 EST = **7 min** of the 40 min estimate (slot free, backdrops cached).
Encode kit preset (libx264 CRF 15, medium) 149 s, audio stream copied from v3: audio packet sha 0b5a6290… identical to v3/v3b.
`deliver/Unit-03-Ravi-v4.mp4`: 4,084 frames, 136.133 s. Total v4 job ≈ 31 min wall (18:09–18:40 EST).

## v5 (prepared 18:52–18:56 EST, waiting for render slot)
Item 19 pulse moved 9 frames earlier onto "both" (2890–2899; review-v4 flag 1: peak was 2901–2905, on "are"). Peak now 2893–2895, peak colour +15% (modest at phone size). Method: frames 2898–2911 restored to v3 values, profile re-applied to existing keys 2889–2902 — no key times move. Scripts in `v5/`: step1_edit.sh (dump v3 keys + edit v4→Picture-03-Ravi-v5.blend, signature proof), step2_render.sh (proof f2894 -t 1, range 2885–2915 -t 2), step3_splice.sh (CRF 15, audio copy), step4_verify.sh (count, audio hash, PSNR vs v4, phone crop). First lock attempt 18:55 EST timed out behind Unit 4 render; queue Unit 4 → Unit 5 range → this. Not yet run.

## v5 run (Dec 23, 2026, 19:19–19:25 EST) — DELIVERED
Ran `v5/step1_edit.sh` → `step2_render.sh` → `step3_splice.sh` → `step4_verify.sh` in order,
one render / one ffmpeg at a time; every Blender run held flock -w 60 on the absolute
`/home/hatch/workspace/projects/section-zero-blender/render-slot/blender.lock`.
First step-1 attempt 19:19 EST exited 75 (slot held by a Unit 6 flicker replay); Unit 5's
CHANGES entry was written meanwhile, then step 1 ran 19:22 EST. Total ~6 min incl. slot wait.
- **Script fix needed:** no keys existed at 2889–2892 (first dense key 2893, LINEAR from a
  distant prior key), so the prepared `edit_v5.py` assert failed on the missing rise keys —
  and without rise keys the 2893 peak would ramp in from far before "both" (evaluated R
  1.448 already at 2886). Fix: insert the 4 rise keys per channel at the profile values
  (24 keys total, 2 materials × 3 channels × 2889–2892; existing keys edited before
  inserting, since inserting invalidates obtained keyframe-point references). All existing
  key times unchanged; signature diff is exactly the 6 Bounce curves gaining 2889–2892
  (`v5/edit_v5.log.json`). Original kept as `v5/edit_v5.py.orig`.
- **Pulse now on "both":** evaluated R 0.44 through 2889, 0.596 / 0.960 / 1.324 at
  2890–2892, **peak 1.48 at 2893–2895**, decaying to baseline 0.44 by 2902 (both materials).
  Proof `v5/proofs/v5-2894.png` (-t 1) + phone crop `v5/proofs/v5-phone-2890-2894-2899.png`.
- Range render 2885–2915 (-t 2): 31 frames, `v5/range-v5.mp4`. Splice into v4
  (1–2884 + 2885–2915 + 2916–4084, CRF 15 medium, audio stream-copied).
- `deliver/Unit-03-Ravi-v5.mp4` (sha256 ffb2ba57…): **4,084 frames**, 1280×720, 30 fps.
  Audio bit-identical to v4: stream sha256 0b5a6290… for both.
- PSNR vs v4 (one decode pass, `v5/psnr.txt`): outside 2885–2915 max RMSE 1.59, mean 0.38
  (whole-film CRF 15 re-encode noise); inside 0.9–1.2 per frame, highest 1.2 at the
  2892–2896 peak window (heads are a small frame area, so whole-frame RMSE dilutes it).
- Scene: `work/project/opening/Picture-03-Ravi-v5.blend`; v4 untouched.
