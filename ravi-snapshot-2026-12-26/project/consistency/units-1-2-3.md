# Section Zero: Units 1, 2 and 3 production-consistency audit

This is a read-only review, done on Dec 23, 2026 between about 04:32 and 04:45 EST. It reuses the method from `consistency/unit1-vs-unit2.md`. Hadi asked (04:31) that Units 1–3 follow one production flow, that anything video-agnostic carries over, and that no unit produces a similar effect in a different way.

**What was compared**

| Unit | Blend file |
|---|---|
| Unit 1 FINAL | `unit1-final/Atelier-Ravi-FINAL.blend` |
| Unit 2 FINAL | `unit2-ravi-v1/work/project/opening/Picture-02-FINAL.blend` |
| Unit 3 · Ravi v1 | `unit3-ravi-v1/work/project/opening/Picture-03-Ravi-v1.blend` |

For each unit, the audit also read its build scripts and logs, the delivered MP4, and the published Cut 15 and Cut 16 films.

**Evidence files**
- Settings dumps: `consistency/dumps3/{u1final,u2final,u3v1}.json`, made with the same `dump.py` as the first audit.
- Glow, glint and accent dumps: `consistency/dumps3/fx_{u1,u2,u3}.json`.
- Frame sheet: `consistency/u1-u2-u3-frames.jpg`.

No project files were changed. The only Blender runs were headless `-t 1` reads, and nothing was rendered.

## Verdict: consistent in the production flow, with one real defect and one style gap

- **Same flow.** All three units are built the same way: one render preset, one colour pipeline, the same light and sign, the kit motion code, the kit exits, the kit audio, the kit QA and the kit encode. Unit 3 v1 calls the same kit functions as Unit 2.
- **Defect: the shutter sound has been out of sync since Cut 16.** In Units 3 and 4 the camera-shutter sound is baked into the score file. Cut 16 (and Unit 3 v1) moved each of those scores 62 frames earlier for the seamless music join, so the shutter now fires about 2 seconds before the picture flash. This must be fixed in v2, and the method decides how Hadi's item 5 ("move the flash and shutter sound onto 'keep'") can be done without editing the music.
- **Style gap: boat names look different in adjacent units.** The same kind of label, a boat name, is lowercase Lora on cream plaques in Unit 2 ("canoe", "yacht", "galleon") and capital Oswald tags in Unit 3 ("GALLEON", "YACHT"). It sits on the same tag frames as the 16 vs 24 px label-size test, so Hadi should decide both together in one render.

## Element table

| # | Element | Unit 1 FINAL | Unit 2 FINAL | Unit 3 v1 | Status |
|---|---|---|---|---|---|
| 1 | Render settings | Cycles CPU, 3 samples, no denoise, 0 bounces, Blackman-Harris 1.15, 1280×720, 30 fps, no motion blur, persistent data | identical | identical (`preset_check.json` passed against `kit/render_preset`) | **Consistent** |
| 2 | Renderer path | Full Cycles workshop | Tabletop fast rasterizer over Cycles room plates | Same tabletop path, with byte-identical `opening/fast/raster.cpp`, `render.py`, `backdrop.py`, `film.py`, `stage.py` and `studio.py` (hashes 841a61…, 54987a…) | **Acceptable difference** (workshop vs tray, same rule as the first audit). Units 2 and 3 are identical. |
| 3 | Colour management | Standard, Look None, exposure 0, gamma 1, sRGB | identical | identical | **Consistent** |
| 4 | Encode | H.264 High, yuv420p, AAC LC 256k 48 kHz, 1.88 Mb/s | same, 1.34 Mb/s | same, 1.23 Mb/s (`kit/encode`, CRF 15) | **Consistent**. Bitrate differs only because of content at CRF 15. |
| 5 | Workshop light | Sun "Window wash", 2.87, (1.0, 0.93, 0.82), angle 0.0105, rotation (0.688, 0, −1.132) | identical | identical | **Consistent** |
| 6 | Camera | 35 mm, 36 mm sensor, no depth of field, LINEAR baked keys | identical | identical | **Consistent** |
| 7 | LANGUAGE MODELS sign | present (Oswald, extrude 0.034) | present | present; v1 re-rendered the whole unit with it | **Consistent** |
| 8 | Fonts packed | Bfont, DM Mono, Fraunces, Lora, Oswald | identical | identical | **Consistent**. The 38 Bfont set objects (dictionary cover, keycaps) are a known low item from the first audit, fixed once in the future set file. |
| 9 | Label role: axis titles | n/a | "SIZE" in Oswald capitals | "SIZE", "EARLIER", "RECENT" in Oswald capitals | **Consistent** |
| 10 | Label role: direction words | n/a | "smaller" and "larger" in Lora lowercase | "smaller" in Lora lowercase | **Consistent** |
| 11 | Label role: readouts | n/a | "[8]" in DM Mono | "[6, 2]" and "[8, −5]" in DM Mono | **Consistent** |
| 12 | Label role: **boat-name labels** | n/a | Lora Bold lowercase on cream plaques (canoe, yacht, galleon) | Oswald Bold capitals on tags (GALLEON, YACHT, RUNABOUT, CANOE, KAYAK + 7 vessel words) | **Inconsistent**: same asset type, adjacent units. See fix F6 (Hadi's call, merged with the size test). |
| 13 | Label size | 3D title words (large) | plaques | tags ~16 px capitals vs `kit/style.MIN_TEXT_PX` 24 | Facts only. The 16 vs 24 test is with Hadi, so no proposal here. |
| 14 | Arc (flight) | `kit/motion.solve_arc`, apex ≥ 80 px | `KIT.solve_arc(... min_rise_px=KIT.MIN_RISE_PX, min_above_land_px=25)` | `KIT.solve_arc(... min_rise_px=KIT.MIN_RISE_PX, min_above_land_px=25)`, 16 frames | **Consistent** (same function, same rule) |
| 15 | Grow from a dot | `grow_profile`, 3%, full at the apex | `KIT.grow_profile` | `KIT.grow_profile`, `KIT.DOT` | **Consistent** |
| 16 | Landing bounces | 3 hops, contacts +0/+9/+15/+19 | `KIT.bounce_heights` and `KIT.contact_frames` | the same two kit calls | **Consistent** |
| 17 | Exits | Shrink into base (no fades) | Per-asset exits (pass 4), `exit_shrink` 14 frames | `KEXIT.exit_shrink`, `KIT.U1_SHRINK_FRAMES` = 14, 9 groups | **Consistent**. Unit 3's print-to-model crossfades (22 `crossfade_view` objects) are a transformation, not an exit, and mirror Unit 2's "Under the prints" layer. |
| 18 | Pauses | voice-only, researched table | voice-only; drop still frames (own numpy script, built before the kit) | voice-only via `kit/timing` + `kit/audio`; still points proven at 0 changed pixels | **Consistent in method**. Unit 2's code path is older but gives the same result; no rebuild needed. |
| 19 | Music run | one untouched run | one untouched run, Cut 16 equal-power join | one untouched run, `score_offset` = 62 frames (continues Cut 16's join), `verify_music_run` passed | **Consistent** |
| 20 | Timing units | seconds keys (`cues.py`) | local frames | local frames + cue JSON | **Acceptable** (pipeline only, same as the first audit). Units 2 and 3 match. |
| 21 | QA path | v5 checklist | `qa_kit_u2.py` on kit/qa | `qa_kit_u3.py` on kit/qa (13 items) | **Consistent** |
| 22 | Glow up and back (emphasis) | Material emission keyed up then back: CRT Phosphor "Glow" 1.22→2.8→1.22 over ~20 f; Junction amber glow; bulb | "Number \| warm focus": a warm reflection mesh (`Inlay #F6BF63`) scales 0→1 over 6 f, holds 6 f, off over 8 f (20 f) | Not used yet. v2 item 3 adds a glow on the galleon's arrow. | v2 must **reuse** this mechanism. See F2. |
| 23 | Glint or shimmer | "B007 \| Numeral glint": gold shine sweeps across "1, 2, 3…" (material Math node keyed, 20 f) | "Recognition \| glint": cream sheen mesh `Inlay #FFD694`, on 269→279, hold to 292, off at 301 | Not used yet. v2 item 2 adds a shimmer along the speedboat arrow. | v2 must **reuse**. See F1. |
| 24 | Colour change of a label or part | Glaze seafoam darkens and returns (Body node keys) | "Size \| smaller": `Body` input keyed 1923→1933 (10 f ramp), hold, 1989→2000 back; yacht glaze switch | Dims use the same `Body`/emission material keys (Fleet and Map materials, ~20 f) | Mechanism is **consistent**. v2 item 4 must use it. See F3. |
| 25 | Accent ring pulse | Junction ring scale 1→1.09→1 | warm focus (above) | "Accent \| x" rings: scale 0→1 over 12 f, hold, off over 10 f; v1 C3 lands at exactly 100% | **Consistent** family (rise, hold, fall) |
| 26 | Photo flash + shutter | n/a | n/a | Cut 13 `plane.py` mechanism: viewfinder (B033) scale 2957–2971, Flash 2970–2983, Shutter blades 2972–2981 (original numbering). Unit 4 uses the same mechanism for B040. | Mechanism is **consistent across Units 3–4**. Timing: see F4 and F5. |
| 27 | **Shutter sound sync** | n/a | n/a | The shutter is **baked into `u3-score.wav`** (onset at score frame 2975.7; `u4-score.wav` has one at 704). No other score has an effect (Units 1, 2, 5 and 6 scanned: no transient more than 25 dB above the median). Cut 16 and v1 use `score_offset` 62 f, so the shutter now sounds at original Unit 3 frame ~2913.7, about 1.9 s **before** the flash (2970) and roughly on "both" in "Yet both are boats". Unit 4 in Cut 16 is the same, 62 f early (642 vs 704). | **Inconsistent / defect** in published Cut 16, Unit 3 v1 and Unit 4. Measured in Cut 15 vs Cut 16 audio: the high-frequency burst sits at U3 2976–2979 / U4 704–707 in Cut 15, and at U3 2914–2915 / U4 642–643 in Cut 16. The v1 QA note "score transient at local 1:37.1, inside the score file" was this shutter, misread as a music transient. |

**Where the photo moment falls in Units 3 and 4 (Cut 13 cue words)**

| Unit | Shutter (score frame) | "Let's" | "keep" | Gap before "Let's" |
|---|---|---|---|---|
| Unit 3 | 2975.7 | 2984 | 2990 | 9 frames |
| Unit 4 | 704 | 711 | 718 | 7 frames |

The two moments are built identically. If Unit 3's flash moves onto "keep", the neighbourhood rule says Unit 4's flash should also move onto its "keep" (718) during the Unit 4 upgrade.

## Fix list for Unit 3 v2 (fold into the v2 build's one render)

All frame numbers below use the **original Unit 3 numbering**, as in `render_segments.sh`. Pauses are applied at assembly.

| ID | What to change | Mechanism or kit to reuse | Frames affected | Render cost |
|---|---|---|---|---|
| **F1** | Item 2, the shimmer on "perpendicular". | Reuse the Unit 2 recognition glint look: cream `#FFD694` sheen, rise / hold / fall shape. It travels tail → head along the speedboat arrow like Unit 1's numeral glint sweep, implemented as a keyed emission band on the arrow's own `Map \| speedboat \| line` material (Diffuse + Emission + Add, already keyed for dims). Do not add new geometry or a new colour. About 15 frames (~0.5 s): rise 4, travel, fall 5, then still. Keep the arrow's existing keys; `Head \| speedboat` carries 148 location keys, so do not touch them. | ~15 frames around "perpendicular" (+2 margin) | Held high shot, one segment ≈ 25–30 s (r-segment average from `render_times.csv`) |
| **F2** | Item 3, the glow on "direction". | Same envelope family as Unit 2's warm focus and Unit 1's CRT glow: emission strength on `Map \| galleon \| line` keyed up over 4 f, hold 2 f, back over 6 f (~12 f). Glow in the arrow's own hue, brightened. Do not use a new mesh unless the emission reads below a +15 luma step at 1280×720; if a mesh is needed, use Unit 2's "Warm reflection" `#F6BF63`. | ~12 frames on "direction" | one held segment ≈ 25–30 s |
| **F3** | Item 4, the arrowheads take one matching colour on "both". | Unit 2's colour-change mechanism: `Body` (and emission) inputs keyed with a **10-frame ramp**, exactly like "Size \| smaller" 1923→1933. Apply to the canoe and hovercraft `Arrowhead.*` materials (`Map \| canoe \| line` and `Map \| hovercraft \| line`). If those materials are shared with the shafts, duplicate them per head first. Use one palette colour from `kit/style` (e.g. HONEY `#E69F37` or INK `#132B39`). The return should ride the existing neutral return (inventory U3-56, 2923–2944) so there is no extra event. | "both" through 2944 | one held segment ≈ 30 s |
| **F4** | Item 5, move the flash onto "keep". | Shift **all** photo keys as one block by +20 f so the Flash starts on "keep" (2990): viewfinder/B033 2957→2977, Flash 2970→2990, Shutter blades 2972→2992. Then re-run `opening/exposure.py` and `verify_print.py` (Cut 13 README, line 100), because the packed photo must be the last clear frame before the new shutter. Check that the thumbnail-pin keys from 2982 on still start after the blades reopen. Re-check the QA frame allow-list (flash frames are now 2990–3003). | 2957–3070 | ≈ 30–40 s plus exposure/verify (~1 min) |
| **F5** | Item 5, move the shutter sound with the flash **and** fix the Cut 16 de-sync without editing the music. | The shutter is baked into the score, and the score may only change in volume. (1) Add a **volume-only duck** on the score: gain 0 across the baked shutter (score frames 2975–2984, which with `score_offset` 62 is Unit 3 original 2913–2922), with 2-frame ramps. The bed there is about −43 dB RMS under the voice line "Yet both are boats", so the dip is inaudible. (2) Place the shutter as a separate effect clip: score samples from frame 2975 to 2984 (bed ~30 dB below the click), onset ≈ 5.7 f after the new flash start, i.e. original ~2995.7, keeping the Cut 13 flash-to-sound relationship. (3) Extend `kit/audio.build_unit_audio` with `gain_env=[(frame, gain), …]` and `effects=[(wav, frame)]`, and make `verify_music_run` check "bed = score × envelope" sample-exactly. That keeps the proof that the music is one untouched run, changed only in volume. | Audio only | about 1 min build + verify |
| **F6** | Boat-name label style (Oswald capitals in Unit 3 vs Lora lowercase in Unit 2). **Hadi's call, not a unilateral change.** The objective rule (one font per label role, film-wide) points to Lora lowercase for word labels and Oswald capitals for axis titles, matching Unit 2 and Unit 3's own "smaller"/"SIZE". | Show it inside the label-size test as a third panel ("Lora lowercase at the chosen size"). If he picks it, apply it in the **same** render as the size change, since both touch every tag frame. | every frame with tags (~170–4084) | Effectively a full re-render ≈ 16 min (v1 full render 962 s, dominated by camera moves f2 431 s + f4 358 s; held stretches 64–96 s) |
| **F7** | QA additions for v2. | (a) An audio sync check: the shutter onset is within ±1 frame of the flash start + 5.7 f, and there is no shutter energy left at 2913–2922. (b) Frame-diff the photo inset against `verify_print`. (c) The `verify_music_run` envelope proof. (d) The existing blink, overshoot and exit-drift scans over F1–F4 frames. | n/a | seconds |

The cost of F1–F5 without F6 is about 2–3 minutes of render across 4 short held segments. The 4 segments can be merged into 2 runs if their ranges are within ~60 frames.

## Flags for Ravi or Hadi (not part of the v2 render)

1. **Cut 16 published defect.** In Units 3 and 4, the shutter sound plays about 2 s before the flash. Unit 3 is fixed by F5 in Cut 17. Unit 4 needs the same duck-and-effect fix. Do it in Cut 17 too, since it is audio-only and needs no render. Its flash also moves onto "keep" (718) if Hadi approves Unit 3's move as the film-wide treatment of the photo moment.
2. **`kit/style.py` mislabels the roles.** It says `tag = DM Mono` and `number = Fraunces`, but in use DM Mono is the readout font, Oswald capitals are axis titles, Lora lowercase is word labels, and Fraunces/Oswald are the Unit 1 title words. Correct the `FONTS`/`LABEL_KINDS` map once Hadi decides F6. This is a code-only change.
3. **Lesson for worker_review.** A "transient inside the score" flag must be checked against the picture's effect cues (shutter, flash) before it is filed as music. Also, any change to `score_offset` must re-check every effect baked into that score.
