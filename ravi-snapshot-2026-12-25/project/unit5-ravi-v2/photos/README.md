# Rollout photo re-exposure (Dec 23, 2026, 17:17–17:30 EST)

## How the old exposures were made
`opening/exposure.py` (Units 3/4): the photo is the **complete last clear frame before the shutter** (peak − 4), rendered by the fast renderer over the workshop backdrop (Unit 4: `cam0097.png` through `focus.plate` blur; Unit 3: `cam1385.png`), including the camera-space viewfinder corners and the "01"/"02" badge. The PNG is packed into the unit's `Bxxx | Photograph` material (the inset after the flash). Unit 5 uses the **same bytes**: Unit 4's packed B040 = Unit 5 `B040-exposure.png` (sha 6814e372…), so one new image serves both.

## B040 (Unit 4 inset + Unit 5 photo 02) — DONE
- Unit 4 v2 shutter peak read from the scene: viewfinder `B040` last full frame **701** → capture frame **697** (same rule as the original). Backdrop cam0097 regenerated from `unit4-ravi-v2/work/project/unit-01/Atelier.blend` (LANGUAGE MODELS sign present).
- New image: `B040-exposure-v2.png` (sha 4a99ff9b…). Upgraded cone arrows, lowercase boat labels, sign visible behind the arrows.
- Framing vs old: viewfinder corners 0 px, origin 0 px, badge 0 px, scale 1.000/1.000, background shift 0,0 → PASS (`landmarks-B040.json`, `sbs-B040-old-new.png`).
- Unit 4 scene: packed into `B040 | Photograph` of `unit4-ravi-v2/work/project/opening/Picture-04-Ravi-v2.blend` (sha cca925cc…, saved compressed: 1.8 MB vs 17.5 MB; objects 1376, actions 427, keys 47668, materials 222 identical to before). Backup of the builder's file: `Picture-04-Ravi-v2-prephoto.blend` (sha 4178f9cb…). `capture_frame` now 697 (scene-local). Proof: `u4-inset-f735.png`.
- Unit 5 proof (scene not edited; image swapped in memory, frames 540–706 rendered): `u5-photo02-v1-vs-new-strip.png` (top v1, bottom new; f600/640/670/690), `u5-photo02-f640-zoom.png`, `u5-photo02-f640-heads.png`.

## B033 (Unit 3 print + Unit 5 photo 01) — NOT DONE (waiting on Unit 3)
Unit 3 v3 full render still running at 17:29 EST and no clean still named. Ready to run: `expose3.py` (same method, viewfinder `B033`, backdrop cam1385 already copied to `scratch/cache/u3/`), then `landmarks.py`.

## Flags
1. Unit 5 draws its own live coloured 3D arrows over the print for the whole photo-02 hold. The new photo's bigger grey heads no longer sit exactly under the live heads: small grey ghosts beside kayak, trireme (photo's end-on disc), and some others (`u5-photo02-f640-heads.png`). Fix is in the Unit 5 scene (live head geometry/size during 538–706 to match the photo, or hide them), not the photo.
2. Unit 5 live arrows over the print still use per-boat colours; photo arrows are context grey (standard B). Combined look is coloured arrows on a grey-arrow print.
3. Unit 5 example underlines (runabout/galleon/yacht/cutter) were sized for the old capital cards; now ~4 px wider than the lowercase cards each side. Minor.
