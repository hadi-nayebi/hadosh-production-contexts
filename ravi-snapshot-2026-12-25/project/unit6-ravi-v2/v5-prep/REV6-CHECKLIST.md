# REV6-prep — Unit 6 v5 review checklist (everything the v5b splice will not change)

Reviewed 2026-12-24 ~18:20 EST from `deliver/Unit-06-Ravi-v5.mp4` (2346 f, 1280×720/30,
78.2 s), `proof-v5e/` (incl. `rev6-contact-400.png`, frames extracted from the mp4 in one
decode pass at 400 px phone width), `audit-v5e/audit.json`, `atomic/reports/B14.json`.
No Blender, no slot. Overall: **PASS with flags**; the only FAIL-range is the landing ball
f2162–2273, already owned by U6-land (v5b splice).

## PASS
- Format: 2346 frames, 1280×720, 30 fps, h264 + AAC 48 kHz, 78.200 s. No black segments
  (blackdetect d=0.1, pix_th=0.10: none).
- Motion audit v5e (`audit-v5e/audit.json`): OVERALL PASS, 0 fails, 0 flags. Grid #14
  f1–672 and #17 f2220–2346: G1 origin drift 0, G2 axes 90.000°, G3 centre-to-O
  4.13e-07 u / 0.00 px, G6 grid-caused step 0.000 px. Text objects Boatness/Destination/
  House: OK-text (face camera, rotation only).
- Grid #14 start join: origin (3.792702, 2.224241, 1.026972) = Unit 5 landed O exactly,
  L 0.040438 = Unit 5 landed L; f1 picture shows the landed grid + dashed axes carrying
  over, no restart. (Hub offset / view angle are flags below, not join faults.)
- Drums f300–1356: f300 SIZE/AGE/SPEED drums framed with houseboat/cutter models and
  labels legible at 400 px; f791 PRICE/VOLUME/DEPTH·WIDTH and f1200 PRICE/CAPACITY/
  TIME ABOARD framed, arrows read as 3D cones; f1356 drums fade out large/see-through
  as the camera moves past (Drum 3 crosses right edge at opacity ~0.06 — world-fixed
  exit, accepted; worth Hadi's eye, not a fail).
- Close-up f1479–1770 (B14): houseboat model on screen at (1124, 320) px f1479–1650
  (was off screen 1710,−818), "houseboat" label at (1104, 204), "boatness" label at
  (874, 575), all legible at 400 px; step arrow reads as a direction at f1505 (head
  base 15.0 px, shaft 4.6 px; was ~78/34 px); "To mean" leader 1.7 px at ref f1505
  (was the thick yellow bar); houseboat leader 1.67 px; "Outside hull" knee leg removed
  (no floating teal line in far shot — confirmed f1770/1900). Copy at f1650 head
  14.9 px (was 133 px). B14 asserts: other objects bit-identical, grid curves untouched.
- Music join Unit 5→6: Unit 5 bed ends at recording sample 8,027,464 = Unit 6 music
  in-point (`u6-v5-mix-QA.json` music_in_sample 8027464, bed_max_err <1 LSB24); bed
  tail/head RMS −44.0/−44.3 dB (J03). One continuous run, no cut/loop inside the unit.
- Loudness: delivered file measures −14.77 LUFS integrated, true peak −1.90 dBTP
  (ffmpeg loudnorm measure), matching mix QA −14.7 / −1.9 and Unit 5's −14.7.

## FLAG (for Hadi, accepted cost of the world rule unless he says otherwise)
- Grid #14 hub 37.7 px off centre at f1 and 9.54° edge-on view for its whole life
  f1–672 (audit edge_on_min 9.54 at f632): inherited Unit 5 landing view; re-aiming
  would break the 5→6 join. Lines read shallow/slanted at f1–632.
- Grid #17 (f2220–2346) lines run to the frame edges (edge band 40.9 vs limit 3):
  camera 0.1426 u from the grid looking down the house axis; pulling back 1.40× would
  shrink the house ending to 72% and push every house head under 14 px. Accepted.
- Far shot f1770–2100: houseboat model ~16 px wide, "houseboat"/"boatness" labels
  ~3 px (illegible at 400 px, confirmed f1770–2100 tiles), step head under 14 px
  f1706–2116 (B14 flags; min 1.93 px), shaft under 1.6 px f1739–2116, points ~1.3 px
  across f1770–2150. Houseboat is named again ~f1995 while ~16 px; the "house" label
  and the copy arrow carry that line (f1995 tile: "house" legible, cluster tiny).
- Step/copy overlap: 6 frames still touching at overlap factor 0.5 (B14), down from 8.
- Head sizes elsewhere (B13, unchanged by splice): canoe/galleon/longship 11.4 px and
  eight house heads 11.2–12.3 px at main frame (under 14); Mean 8.0 px, Step original
  10.4 px; fleet heads drop 3–6 px after dolly-out ~f1730–2140.

## v5b splice must re-check (exact frames)
Range f2100–2346 (splice span; landing ball f2162–2273, head 108 px at f2273 in v5):
1. f2100 and f2099/f2101 either side of the splice in-point: no brightness step
   (mean luma within ~0.1 level), no position jump; framemd5 outside span identical
   to v5, audio stream-copied identical.
2. f2162 (ball onset in v5), f2200, f2250, f2273 (peak): copy/House-mean head reads
   like v4b's small head, no gold ball, shaft not fat; House mean point (6.1 px at
   f2346, B7r) and grid centre not covered.
3. f2281, f2346: house grid #17 with small glow at centre; last frame vs Unit 7 start
   pose (house grid, 12 arrows, labels) — final frame changed by B6/B13/B7r/B14, so
   Unit 7's start must be re-proved against v5b f2346, not v4b.
4. Head px spans after re-reference: report under-14 px span in far shot; confirm no
   frame-to-frame head-size jump through f2100–2346.
5. Re-run motion audit --preset u6 --frames 1-2346 on the v5f scene (PASS required)
   and loudness/format on v5b (2346 f, 1280×720/30, −14.7 LUFS).
