# Unit 5 · Ravi v2: rollout build (Hadi "all yes", Dec 23, 2026 16:30 EST)

Build worker, 21:32–21:48 UTC (16:32–16:48 EST). Work was done on a new copy only. Delivered files, other units, kit/*.py, tools/apply_arrows.py and clean-music/logs/plan.json were not touched. The only renders were one-frame `-t 1` checks.

**Status: READY TO RENDER (except the photos).**
- Scene: `project/Direction-05-Ravi-v2-final.blend`, frames 1–3095 (v1 had 3085). SHA-256 8ff156e0578911e08d52f4bb5310d6d0d37ee154d13437bba341cd4dfc8fb03e.
- Render it the same way as v1: `CLIP=… SLOTS="a b" blender -b -t 2 -Y project/Direction-05-Ravi-v2-final.blend -P project/export.py`. `export.py`, `light/`, `assets/` and the other modules are symlinks to the unchanged v1 project.
- The Unit 5 renderer has no hard-coded frame numbers (grep of `export.py` and `light/`), and nothing in it reads `scene['retime']`.

## Pause list (for music and voice assembly; plan.json not edited)
Original (Cut 16) numbering, 3075 frames: `[[821,6],[1439,4],[2832,10]]`, giving 3095 frames.
- The new entry is a 10-frame hold of v1 frame 2842 (original 2832). That frame is the empty bundle after the "boatness" card has gone, and it is truly still: no curve changes between 2842 and 2843.
- Every voice take from "Now look back…" onward moves +10 frames: "Now" goes from v1 2843 to v2 2853, and the camera turn starts on it.
- The pause before "Now" goes from 0.76 s to 1.10 s.
- The music volume curve needs the same +10 after v1 2842. Units 6 onward shift +10 frames.
- The scene stores this composed map in `scene['retime']`.

## Changes, each timed (tool time is measured, edit time is my scripting estimate)

| # | Item | What changed | Tool time | Proof |
|---|---|---|---|---|
| C3 | 15 shimmer on "runs together" | The existing shimmer keys on the 13 heads, shafts, pins and nuclei moved 30 frames earlier: v1 1448–1532 became 1418–1502. The source and destination edges sit on still frames. | 15 s | Curve proof: 0 mismatches. Pixel check: v2 changes from 1432 ("runs" starts at 1430), while v1 is static until after 1446. Frames 1505 and 1540 are identical to the pre-shimmer frame, so the end leaves nothing behind. |
| C2a | 25 bend on "Or" → "origin." | 485 objects re-timed together over v1 frames 1561–1724: 429 arcs, the common run, the camera, the distant origin (2), and the heads, shafts, pins and nuclei (52). The straight side view holds until "Or" (1647). The bend starts there and is mostly complete on "origin." (1684). The last small settling ends by 1724, before the "fourth coordinate" pulse. The motion is a smooth cubic time-warp with no speed jumps, and it rejoins real time at 1724. | 139 s | Curve proof: 0 mismatches against old(w(g)). Frames 1648 (still straight), 1660 (bending), 1684 (bent) and 1724 in `checks/sheet-bend.png`. |
| C2b | 25 straightening ends on "need it." | The same 485 objects over v1 frames 1856–1988. The straightening runs about 1.23 times faster and is complete at 1963 ("need it."). It then holds until 1988, a span that was already static. | 138 s | Curve proof: 0 mismatches. In v2 frame 1963 the arrows are straight; in v1 they were still bending (`checks/sheet-straight-pause.png`). |
| C5 | 27 pause before "Now look back" | `kit/retime_scene.py --pauses [[2842,10]]` on the edited scene. The kit refuses a scene that is already re-timed, so a pre-step (`scripts/pop_retime.py`) removed the old property and `scripts/set_retime.py` then wrote the composed map. The kit itself was not edited. | 65 s (plus 34 s for a first refused attempt) | Retime proof: 9,473 curves, 0 mismatches. In the checks, 2842 and 2852 are the same still and the camera has started by 2856. |
| C1 | arrows, items 1/5 | `tools/apply_arrows.py baked`, a fresh run with the current kit: real-world thickness, doubled heads, dark back discs, glow cap and overlap separation. It ran last, on the final timing, so per-frame thickness follows the re-timed camera. 14 groups were upgraded and 11 boat heads were separated by overlap at some frames. | 38 s | Log: `project/Direction-05-Ravi-v2-final.blend.arrows.json`. |
| — | 26 no glow on "direction" | Nothing to do: v1 has no glow there (it was rejected in v1). Checked frames 215–250 in the v2 scene: the only changes are the arrowheads' alpha draw-in and photo 01 dimming, with no colour or brightness accent. | 0 | — |
| — | 28 no ghost | Kept as is. | 0 | — |
| — | 30 short crossfade pause | Kept as is. | 0 | — |

Total tool time is about 6.6 minutes; edit and design time is about 9 minutes.

## End-on arrows at phone size (item 5)
I scanned every 3rd frame, projecting every arrowhead. A head counts as dot-like if its visible length is under 14 px or under 1.15 times its width. Data: `checks/endon.json`.
- **All 13 boat arrowheads pass on every scanned frame.**
- **The only dot-like head is the Mean (average) arrowhead, from 2983 to the end (1:39.4–1:43.2).** I did not turn it, on purpose:
  - this is the shot where the narration says "look back down that arrow", so the camera is looking straight along the average arrow;
  - its head sits on the glowing origin hub, so it doesn't read as a stray dot (see `checks/sheet-end.png`);
  - turning the arrow or the camera would break the photo-02 pattern the shafts line up into.
  - So this is a deliberate case where the line of sight is the arrow, not a weak arrow. If the review disagrees, it is a call for Ravi or Hadi.

## Photo slots (item 29): ready for re-exposure, untouched
| Photo | Object | Image datablock | Frames (v2 = v1, before the pause) | Source |
|---|---|---|---|---|
| Photo 01, tray print | `Memory 01 • the tray` (material `Print / B033-exposure.png`, node `Exposure`) | `B033-exposure.png` (1280×720, packed, filepath `//assets/B033-exposure.png`) | 9–303 | upgraded Unit 3 still (last in the order) |
| Photo 02, speed arrows | `Memory 02 • speed` (material `Print / B040-exposure.png`, node `Exposure`) | `B040-exposure.png` (1280×720, packed, filepath `//assets/B040-exposure.png`) | 538–706 | upgraded Unit 4 still (first in the order) |

To swap a photo: replace the image pixels or filepath, then repack. The new still must be 1280×720 with the same framing as the old exposure, because overlays are positioned on the print:
- `Print accent 00/10/11` at frames 124–197 (photo 01);
- `Print example runabout/yacht/galleon/cutter/speedboat` at frames 614–696 (photo 02).

Check those overlays against the new stills, then re-render frames 9–303 and 538–706.

## Not in my brief (flag)
- Unit 5 has its own labels: 6 `Tag | …` boat tags (speedboat and houseboat, about frames 400–540) and `Axis word speed/size/history`. The film-wide label standard B (boat names lowercase 20 px in ink with focus/context role colours; axis words CAPS 16 px in axis colours) presumably applies to them as well. I did not convert them.

## Files
- Scene: `project/Direction-05-Ravi-v2-final.blend`. The re-timed scene before the arrow conversion is kept as `project/Direction-05-Ravi-v2-pre-arrows.blend`, so the arrow conversion can be re-run alone.
- Proof logs: `project/s1/s2/s3.blend.warp.json` (C3, C2a, C2b), `project/s4.retime.json` (C5), and the arrows log.
- Scripts: `scripts/timewarp.py` and its specs in `specs/`, plus the probes.
- Checks: `checks/v2/*.png`, `checks/v1/*.png` and the three contact sheets.

## Label pass (Dec 23, 2026, ~21:50–21:55 UTC) — label standard B
Scene out: `project/Direction-05-Ravi-v2-labels.blend` (`-final` untouched; frames 1–3095).
Script: `labels/convert.py` (imports kit `style`/`labels` read-only; sizes passed explicitly).
Every Blender run took the render slot (`flock -w 60 …/render-slot/blender.lock`), `-t 1`.

| Item | Change | Edit+verify | Proof |
|---|---|---|---|
| Boat tags (speedboat f400–540, houseboat f457–540) | Lettering Oswald CAPS → **Lora Bold lowercase** `speedboat`/`houseboat`, ink `#231A12`, measured **20 px ascender** on the render (was 26 px cap). Card → cream `#F5E7C9`. New rim plate behind each card, **3 px focus honey `#B16D19`** (both boats are the pair under discussion, so both honey). Leaders → same honey. | ~2 min (incl. 2 sizing iterations) | f440/500/530 full + 400 px phone (`labels/new*.png`, `labels/phone*.png`); ink rows measured 20 px at f500. |
| Axis words speed/size/history | Caveat handwriting → **Oswald CAPITALS on a pill** in the axis colour, paper text, **16 px cap** target (glyph box 14 px, pill 27–28 px tall): SPEED and SIZE teal `#00595B`, HISTORY navy `#132B39` (history = the time axis; speed has no kit colour, so it takes the teal reserved for axes — flag if Ravi wants a third reserved colour). | ~2 min | f500 (SPEED), f730/800 (all three) full + phone; paper rows 14 px. |

- **Timing untouched, proven:** every key time and every alpha (grow/bounce, leader fade, fade in/out) is identical to `-final` for all 9 converted objects; the 5 new objects (2 rims, 3 pills) copy their source object's keys exactly (`labels/verify.json` vs `labels/verify-final.json`). Only RGB of colour keys, font/body, and scale-key values changed. Objects 736 → 741.
- **No nudges needed:** visible boxes stay inside title-safe (leftmost 391, rightmost 1105, top 39, bottom 593 of 1280×720); the two cards are far apart, SPEED pill is ≥110 px from the speedboat card. No 18 px crowded floor needed.
- Photo textures (B033/B040) and print overlays untouched. Lora font packed into the scene.
- Note: the kit's `GLYPH_FRACTION`/`CAP_RATIO` constants under-size text in this scene's renderer (first pass measured 9–10 px); sizes here were set from measured glyph heights (Oswald cap 0.59, Lora ascender 0.70 of font size) and verified on pixels.

**READY TO RENDER (except photos).** Render `Direction-05-Ravi-v2-labels.blend` whole unit; photo frames 9–303 and 538–706 re-render after the re-exposed stills land.

## Review fixes (Dec 23, 2026, ~22:15–22:27 UTC) — axis size, SPEED colour, bend proof
Scene out: `project/Direction-05-Ravi-v2-labels2.blend` (`-labels` untouched; frames 1–3095).
Scripts: `labels2/fix.py` + `labels2/nudge.py`, rerun from `-labels` in one locked session
(`labels2/run3.sh`); every Blender run held flock on the absolute
`/home/hatch/workspace/projects/section-zero-blender/render-slot/blender.lock`, `-t 1`.

| Item | Change | Proof |
|---|---|---|
| Axis caps 14 → 16 px | SPEED/SIZE/HISTORY lettering and pills scaled ×1.16 (all three measured 13.8 px before by fractional row coverage; the review's 14 px). | Pixel-measured after: SPEED 15.7–16.4 px, SIZE 15.8–16.1, HISTORY 16.2 (`labels2/measure.json`); f440/500/530/730/800 full + 400 px phone (`labels2/new*.png`, `labels2/phone*.png`). |
| SPEED colour | Pill recoloured to the reserved SPEED violet `#5B2A86` (`style.SPEED`, one variable `SPEED_COLOUR` in fix.py); SIZE stays teal, HISTORY navy. Two traps fixed: the pills had no `flat` flag, so the renderer shaded them (violet rendered blue); and the old recolour skipped per-channel zero keys, leaving SPEED's red at teal's 0. Pills now `flat`, `bloom` 0, like every other label part. | Rendered fill measured `[92,43,134]` = `#5C2B86`; paper-on-pill 8.0:1. At 400 px the violet pill is distinct from SIZE teal and the honey rims (`labels2/phone-pair.png`, `cmp500.png`). |
| Title-safe | The bigger SPEED pill crossed the 36 px title-safe top (pixel top 32 at f800). Word + pill nudged 7 px down-screen (location z keys, timing unchanged); sampled f380–860. | Pixel top now 38–41; visible bbox top 44. No gap under ~112 px to the speedboat card. |
| Bend/camera proof | Frames 1640–1735 rendered (-t 1, 12 s) with the v1 mix at the same frames (window is before the +10 pause, so v1 audio lines up): `checks/bend-window.mp4`, strip `checks/bend-strip.png`. | Frame-diff ramps smoothly 0 → peak 6.5 at f1673 → still by ~f1713; no lurch (the one large step ratio is the "fourth coordinate" pulse starting from stillness at ~f1726). Strip: straight → bending → bent fan, settled by "origin." Judge the 2.13× camera speed by ear/eye in the clip. |

- **Timing untouched, proven:** every key time, alpha value and body identical to `-labels`
  for all 14 label objects (`labels2/verify.json` vs `labels/verify.json`).
- **Flag (not changed):** in this dark scene the axis pills sit at low contrast against the
  background — SPEED violet 1.78:1, SIZE teal 2.23:1, HISTORY navy 1.22:1 — while the paper
  lettering on them is 6.5–11.7:1 and reads clearly at phone size. The reserved colours were
  chosen against the cream tray; if Hadi wants the pills themselves to read in dark space,
  that is a standards call (e.g. a lighter pill variant for dark scenes), not a scene fix.

**READY TO RENDER (except photos)** from `Direction-05-Ravi-v2-labels2.blend`; photo frames
9–303 and 538–706 re-render after the re-exposed stills land.

## Photo-02 window fixes (Dec 23, 2026, ~22:31–22:40 UTC) — new print, no ghost heads, fitted underlines
Scene out: `project/Direction-05-Ravi-v2-labels3.blend` (`-labels2` untouched; frames 1–3095). Script `photo02fix/fix.py`, runner `photo02fix/run.sh`; every Blender run held flock on the absolute `/home/hatch/workspace/projects/section-zero-blender/render-slot/blender.lock`, `-t 1`. Total ~9 min incl. probes and proofs (estimate 30).

| Item | Change | Proof |
|---|---|---|
| 1. Print swap | Image `B040-exposure.png` now holds `photos/B040-exposure-v2.png` (packed, 1280×720; same name so every user follows). | f560/640/690 show the new print: grey cone arrows, lowercase cards, LANGUAGE MODELS sign. |
| 2. Ghost heads | **Decision: the live arrows step aside for the print** rather than being re-fitted onto it. Narration in 538–706 is "Here, each boat sits at the tip of its arrow. Size, history, and speed … how one differs from the next." The print already shows exactly that (every boat pin on its arrow tip, labelled), so live heads on top add nothing but a second, mis-registered copy; re-fitting 13 heads to a photo of another scene would just duplicate the print and break again on any print change. The live star exists to carry the 3D scene into and out of the memory, so its 65 parts (Head/Shaft/Pin/Nucleus/Arrow base × 13) now fade exactly against the print: alpha × (1 − print alpha / 0.985) per frame 538–706 → full live star at 538 and 706, crossfading over the print's own fade-in (538–556) and fade-out (679–706), zero during the hold 556–679. The origin glow (`Distant | hearth`) stays: it sits exactly on the print's origin, no ghost. | Max live alpha 556–679 = 0. f640 before/after zoom `photo02fix/heads-before-after-f640.png`: no ghost heads (kayak, trireme disc etc. gone); phone 400 px `photo02fix/proof-sheet-phone400.png`. |
| 3. Arrow colours | Resolved by item 2: during the hold only the print's arrows show (context grey, standard B). During the two 18/27-frame crossfades the live star keeps its unit-wide per-boat colours (same as before 538 and after 706); recolouring only inside a crossfade would flash colour. | f545 / f690 in `photo02fix/proof-sheet-full.png`. |
| 4. Underlines | Width (scale z keys) fitted to each new card's outer edge incl. border, centred: runabout ×0.971, yacht ×0.933, galleon ×0.913, cutter ×0.943; speedboat ×1.45 (its new focus card is larger than the old one, so its underline was 40 px short). Screen x after = card edges ±0.1 px (`photo02fix/fix-log.json`). | `photo02fix/underline-yacht-galleon-f640.png`, `underline-cutter-f690.png`. |

- **Timing untouched, proven** (`photo02fix/sig-compare.json`, every fcurve of all 741 actions): 0 key times removed, 0 keys added or values changed outside 538–706; inside the window only `color[3]` of the live-arrow parts (5,512 per-frame keys added, 3,324 values scaled) and underline `scale[2]` values. Evaluated alpha of all 65 parts identical on every frame outside 538–706 (`photo02fix/before|after/alpha-eval.json`).
- Proofs (-t 1): f545/560/640/690 full `photo02fix/after-f*.png` + 400 px `after-f*-phone.png`.
- Photo 01 (B033) slot untouched; it waits for the Unit 3 v3 still.

## Final prep + render (Dec 23, 2026, ~23:01–23:24 UTC / 18:01–18:24 EST) — DELIVERED
Scene out: `project/Direction-05-Ravi-v2-labels4.blend` (`-labels3` untouched; frames 1–3095, sha256 ef99d0f5…).
Scripts: `finalprep/fixsession.py` (probe + before proofs + fix + after proofs in one locked
session, 50 s), `finalprep/cmp_sig.py`, `finalprep/strip.py`. Every Blender run held flock
-w 60 on the absolute `/home/hatch/workspace/projects/section-zero-blender/render-slot/blender.lock`
(fix session `-t 1`, full render `-t 2`). Slot wait ~13 min behind Unit 4 segment 1 (prep done
meanwhile); total ~23 min against the 40-minute estimate.

| Item | Change | Proof |
|---|---|---|
| 1. Photo 01 print | Image `B033-exposure.png` now holds `photos/B033-exposure-v2.png` (packed, 1280×720, same name; landmarks vs old print 0 px, `photos/landmarks-B033.json`). | f150 before/after + phone 400 px (`finalprep/before-after-f150*.png`): new print with grey cone arrows, lowercase cards, EARLIER/RECENT/SIZE pills. |
| 2. Ghost heads, photo 01 | **Same decision as photo 02: live arrows crossfade against the print.** Live alpha is 0 at f150 but ramps to 1.0 over f185–220 ("Together they gave each word a direction"), while the print is still up (alpha 1.0 to ~f183, 0.84 at f220–260, 0 at f303); before-fix f220 shows coloured live heads offset from the print's bigger grey cones. Narration in 9–303 is about the photograph ("Remember this photograph? … two numbers … direction"), and the print already shows those arrows, so the live copy only ghosts. The 65 live parts' alpha is multiplied by (1 − print alpha/1.0) per frame 9–303: invisible while the print is full, ~0.16 at f220–260, back to 1.0 at f303 as the print leaves, so the silent lift-out (B049.1) still emerges from the fading photo. Origin glow (`Distant \| hearth`) untouched. | `finalprep/before-after-f220.png` / `f260` (+ phone 400 px): ghosts gone, print carries the moment. Max live alpha 185–272 before = 1.0; k samples in `finalprep/fix-log.json`. |
| 3. Underlines honey | `Print example runabout/yacht/galleon/cutter/speedboat` RGB keys all set to honey `#B16D19` linear (0.439657, 0.152926, 0.009721), 423 colour values; alpha/scale/timing untouched. | After f640 (`finalprep/after/f640.png`): honey underlines under runabout/galleon/yacht. |
| 4. Timing | Signature over all 9,619 curves (`finalprep/sig-compare.json`): 0 key times removed, 0 keys added and 0 values changed outside 9–303 (underline colour values excepted, item 3); inside the window only live-arrow `color[3]` (15,029 keys added, 2,712 values scaled). | — |
| 5. Render + encode | Whole unit the v1 route: `CLIP=finalprep/Unit-05-picture.mp4 SLOTS="1 3095" blender -b -t 2 -Y project/Direction-05-Ravi-v2-labels4.blend -P project/export.py` (231.8 s), muxed with `work/audio/u5-v2-mix.wav` (AAC 256k, 48 kHz, faststart) to `deliver/Unit-05-Ravi-v2.mp4` (17,866,615 bytes, sha256 9964a50e…). | ffprobe `-count_frames`: **3,095 frames counted**, 1280×720, 30 fps, duration 103.166667 s; loudnorm on the deliverable **−14.77 LUFS, −1.85 dBTP**. Phone strip (400 px tiles): `deliver/Unit-05-Ravi-v2-phone-strip.png` — photo 01 f150, photo 02 f640, shimmer f1440, bend f1685, axis pills f800, pause f2850, end f3095. |

**READY FOR REVIEW → Hadi's lock.** Flags: (a) during f200–280 the live arrows sit at ~16% over
the print (the crossfade factor follows the print's own dimming to 0.84), a faint coloured tint on
the grey cones rather than full invisibility — visible in `finalprep/after/f220.png`, judge at
phone size; (b) the fades at photo 01 entry/exit keep the live star's per-boat colours, same as
photo 02, to avoid a colour flash.

## Boat-name size fix (Dec 23, 2026, ~23:38–23:44 UTC / 18:38–18:44 EST) — v3 scene, render queued behind Unit 4
Scene out: `project/Direction-05-Ravi-v3.blend` (`-labels4` untouched; frames 1–3095,
sha256 52e83fc5…). Scripts: `v3fix/probe.py`, `v3fix/fix.py`, `v3fix/measure.py`;
render/splice/verify rehearsed as `v3fix/render-range.sh`, `v3fix/splice.sh`, `v3fix/verify.py`.
Every Blender run held flock -w 60 on the absolute
`/home/hatch/workspace/projects/section-zero-blender/render-slot/blender.lock`, `-t 1` proofs.

| Item | Change | Edit+verify | Proof |
|---|---|---|---|
| Boat names 15 → 20 px ascender | The unit has exactly two boat tags (`Tag \| speedboat/houseboat • lettering`; probe of all FONT/Tag objects). Lettering scale keys ×1.3333 (120 + 96 keys); cards, rims, leaders untouched. | ~6 min incl. probe, fix, proofs, signature compare | Pixel-measured ascender (baseline to top of tall letters) **20 px** for both names at f440/f500/f530 (`v3fix/measure.json`); proofs `v3fix/proofs/f440/f500/f530.png` + `-phone400.png`. Ink fits the unchanged cards: side pads 14–18 px, top pad ~9 px, speedboat descender ~5 px from card edge. Card gaps unchanged (SPEED pill ≥112 px away), all inside title-safe. |

- **Timing untouched, proven:** signature over all 9,619 curves (`v3fix/sig-before/after.json`):
  0 key times changed anywhere; values changed only on the 6 lettering scale curves.
- **Render range:** tags are visible f409–539 (alpha 0 at ≤408 and at 540), so only those
  131 frames re-render, spliced into v2 (1–408 + 409–539 + 540–3095), audio stream-copied
  bit-identical from v2. At 23:47 UTC the Unit 4 render held the slot (segment 1, frame ~21/400),
  so the range render waits its turn: run `v3fix/render-range.sh`, then `v3fix/splice.sh`,
  then `v3fix/verify.py` (frame count, audio hash, per-frame diff vs v2).

## v3 range render + splice + verify (Dec 23, 2026, 19:14–19:18 EST) — DELIVERED
Ran the queued scripts in order, one render / one ffmpeg at a time:
`v3fix/render-range.sh` (flock -w 60 on the absolute
`/home/hatch/workspace/projects/section-zero-blender/render-slot/blender.lock`, `-t 2`,
19:14:11–19:14:26 EST), `v3fix/splice.sh` (19:14:30–19:15:45 EST), `v3fix/verify.py`
(done 19:18 EST). Total ~4 min.
- Range segment `v3fix/segment-409-539.mp4`: 131 frames, 1280×720.
- Splice: v2 frames 1–408 + new 409–539 + v2 540–3095, CRF 15, audio stream-copied from v2.
- `deliver/Unit-05-Ravi-v3.mp4` (17,955,203 bytes, sha256 7ab820c7…): **3,095 frames counted**,
  1280×720, 30 fps, 103.166667 s.
- Audio bit-identical to v2: AAC stream sha256 344fb025… for both v2 and v3
  (`v3fix/verify.json`, `audio_identical: true`).
- Boat tags at a measured **20 px ascender** (both names, f440/f500/f530, `v3fix/measure.json`).
- Per-frame diff vs v2 (one decode pass, YAVG): outside 409–539 max 0.5242, mean 0.1137
  (whole-film CRF 15 re-encode noise); inside max 0.536, mean 0.395, argmax f500;
  seams f407–410 = 0.034–0.055, f538–541 = 0.140–0.200.

## v4 — arrowhead flicker fix (kit rule) + f1962 one-frame collapse (Dec 23, 2026, 19:29–19:42 EST) — SCENE READY, NOT RENDERED
Scene out: `project/Direction-05-Ravi-v4.blend` (sha256 bf2926ed…); v3 untouched (52e83fc5…). Not rendered on purpose:
the origin grid is added to this same v4 scene next and both render in one pass. Restart: `flicker/render_v4_full.sh [scene] [out]`
(rehearsed with SLOTS="1 3": 3 frames, mux OK). Every Blender run held flock -w 60 on the absolute render-slot lock, `-t 1`.

| Step | What | Time |
|---|---|---|
| Unshrunk heads | `flicker/run_dumps.sh`: dump v3 heads + `Direction-05-Ravi-v2-pre-arrows.blend` with the arrow standard re-run WITHOUT separation (in memory). Replay proven exact: v3 = k(f) × unshrunk on all 39,156 head-frames, uniform scale (5e-5), tips 0.01 px, rotation identical (`flicker/replay-proof.json`). | 19:30–19:33 |
| Kit factors | `flicker/kit_factors.py`: `kit/arrows.py overlap_need` + `stable_overlap_factors` per family as arrow_hook groups them (same code as the kit, no copy) → `flicker/factors-v4.json`. 12 boat heads shrink; houseboat/cutter shrink together. | 19:35 |
| Apply | `flicker/apply_v4.py` (Unit 6 method): only location/scale key VALUES of the 12 heads; tip fixed. Key-time signature identical (9,619 curves, sha 3945f23d…). | 19:36 |
| QA | `flicker/qa_kit.py` → `flicker/qa-kit.json`. kit `size_jumps`: v3 **271** jumps (185 on houseboat/cutter, worst 1.73×/frame) → v4 **0**. Every named range 0 in v4 (f320, 489–495, 694, 768, 888, 924–988, 1070–1142, 1177, 1205, 1292, 2973–2995). Max per-frame size step per head 0.05–1.73 → ≤0.060. Applied factor = kit factor (2e-5), tips moved 0.01 px, head alpha unchanged (0), non-boat heads unchanged. | 19:37 |
| f1962 | Cause: the arc→shaft hand-off. The curved `Arc |` (1,729 curves) and `Common run` objects switch OFF and the straight `Shaft |` objects switch ON between two frames. C2b's straightening time-warp re-sampled the per-frame keys as old(w(g)) with LINEAR interpolation at a fractional source time, so on f1962 all of them got an in-between value across that switch (arcs at ~61% alpha/colour and part-length, shafts at ~39% length): the star collapsed for one frame. Already in v2. Fix `flicker/f1962/fix.py`: the f1962 key of each switching curve (one side ≤2% of the other) holds its f1961 value (arcs on, shafts off); the swap now happens 1962→1963 as in v1. 3,101 key values; key times identical. Whole-unit scan: f1962 is the only frame with this pattern. | 19:38–19:41 |

Proofs: `flicker/before-after-950-1100-2985.png`, `flicker/proof-v4/f0950|f1100|f2985.png` + `-phone400.png`, size plots
`flicker/size-plot-all-heads.png`, `flicker/size-plot-houseboat-cutter-900-1160.png`; f1962 `flicker/f1962/after-sheet-1960-1964.png`,
`flicker/f1962/zoom-1961-1962-1963.png` (consecutive mean diffs 0.40 / 0.29 / 0.15; lit pixels 22,653 / 22,588 / 22,634 — was a collapse).
Photo windows: head alpha keys untouched, so prints still carry f9–303 / f538–706 (live heads stay at 0 during the holds; in the
crossfades the faint live heads now use the stable sizes). Tags: no tag key touched; f470 v3 vs v4 differs only inside the star (x471–836, y281–388), tags identical → still 20 px.
