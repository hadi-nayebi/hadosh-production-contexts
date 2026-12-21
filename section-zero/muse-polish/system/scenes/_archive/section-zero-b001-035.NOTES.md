# section-zero-b001-035.json — notes (Beats 001–035, 0:00.000–3:58.000)

Muse built this overnight on 2026-12-10 (overnight mode). The worker started at 07:47 EST (12:47 UTC) and finished the scene, checks, clip and these notes at about 10:10 EST (15:10 UTC). One runtime restart happened during the full render (about 09:37 EST); the resumable chunk renderer picked up where it stopped (the interrupted chunk was deleted and re-rendered).

Batch 7 is Beats 031–035, 3:13.733–3:58.000:
- the ceramic boats give way to a **word map**, and seven more vessel words arrive one by one (B031, Hadi's comment #14: coracle first);
- canoe and kayak light up as green capsules (same direction), then canoe and hovercraft (opposite directions) (B032);
- "Keep that picture for later": a shutter flash and a print of the map that shrinks to the upper-left corner (B033);
- houseboat (teal) and speedboat (amber) (B034, first beat of Unit 4);
- dashed guides from the size axis, the speedboat's point pulses, then the speedboat chip slides right and back (size) and up and back (history) (B035).

It is a faithful rebuild of the current cut with no polish. **Status:** awaiting Hadi's review, not pushed.

This file extends `section-zero-b001-030.json`, which is kept as the batch-6 record.

**Unit 4 / 3D:** REBUILD_PLAN classes Beats 022–035 as 2.5D (the flat oblique tray), and the cut confirms it: B034–B035 stay on the same tray shot, with no camera move. No 3D geometry was needed, and nothing was invented.

## Nothing before 193.733 s changes
- **Audio:** rendering both JSONs with the same player, the b001-035 mix is sample-identical to the b001-030 mix for all of 0–193.7333 s.
- **Picture:** see "Identity" below (every 7th frame of Beats 001–030 rendered from both JSONs, same frame grouping, clean folders).
- **What the JSON changes before 193.733 s:** nothing. New keys are only *appended* after each node's last key (the assembler asserts this), and only to tracks that already existed; all of them are at frame 5811 (193.700 s) or later. New layers (`wordmap-names`, `word-map`, `snapshot`) start at 193.733 s or later. Stage-grade keys start at frame 5812. Lesson: adding a *new* track type (such as x/y) to an existing node changes how it rasterises even before its first key, so use a new node instead.

## Where each decision lives
- **Assets (new):**
  - **STAND-IN chips** (14): `assets/opening/muse-derived/b031-035/standin/chip-<word>.webp`. The 12 cream chips are crops of review-cut frame 6520; `houseboat-teal` and `speedboat-amber` are crops of frame 6700. No package holds chip art (this section, like batches 5–6, exists only as MP4s). Made by `tools/assets_b031_035.py` (+ `.meta.json`: crop box and frame per chip).
  - **System-derived print picture:** `assets/opening/muse-derived/b031-035/snapshot-6258.webp`, the system's **own** render of frame 6258 (the last frame before the flash), cropped to the tray rect measured on the cut ([86,145,1134,532]). Made by `tools/snapshot_b031_035.py`. No pixels from the cut.
  - **STAND-IN bed:** `assets/opening/muse-derived/score-bed-b031-035.wav` (cut minus placed voice, 193.733–238.0 s). It also carries the B032–B033 voice (see the honest list). The real score is still not placed.
- **JSON, rendering layer:**
  - `two-numbers` (existing): the ceramic boats (`vessels`), `pulses`, the thick arrows (`arrow-*`), the dashed recent row/columns and both half-plane tints fade out over 5812–5841 on the cut's crossfade curve. The plane names step back to full strength on frame 5813 (`label-size` itself).
  - `wordmap-names` (new root layer, same node grade as `two-numbers`): copies of "Longer history" and "More recent designs" take over from the originals on frame 5813 and glide to their word-map places (5813–5838, keyed from per-frame measurements). They are copies because adding x/y tracks to the original nodes changed their rendering by up to 5 levels from 4151 on (found by the identity check; see below).
  - `word-map` (new root layer), bottom to top:
    - `word-rays`: one thin brown ray per word (shaft, arrowhead, dark-green point), fading in with the crossfade (the five known boats) or one by one with their chip (7 new words, B031).
    - `word-leaders`: faint dashed leaders from chip to point.
    - `capsules-alike` (canoe, kayak) and `capsules-opposite` (canoe, hovercraft): outlined green capsules drawn from the centre outward (`draw` tracks), with the measured fades (B032).
    - `word-chips`: the chip images, the houseboat's teal glaze, and `speedboat-set`, a group (chip, amber glaze, leader, point) whose `x`/`y` tracks are the B035 slide.
    - `ray-houseboat-teal`, `ray-speedboat-amber`: coloured rays (halo, core, ring, running arrowhead) at the measured angles. They draw outward (B034), and the halos and rings fade to leave thin cores. The amber ray's `angle`, its core/halo `stretchX` and its head/ring `x` follow the sliding point frame by frame (B035).
    - `size-guides` (two dashed verticals and one horizontal) and `speedboat-ring-pulse` (B035).
    - The layer's node `grade` is the inverse of the stage grade at frame 6520. Every colour and chip here was read off the cut, which already carries the cut's grade; without this the stage grade would be applied twice (chips came out about 15 levels dark in the first render).
  - `snapshot` (new root layer): the `flash` (a full-frame cream-white rect with the measured alpha curve) and the `print` (shadow, card and picture). The picture's position and scale are registered on the cut frame by frame (6266–6295, `tools/data_b031_035_print_fit.json`); the print holds, then slides up and away (6556–6576). `print-photo`'s node grade undoes the stage grade the system frame already carries and sets the print's tone (gain/offset measured on the cut).
  - **Stage `grade`:** 15 new hold keys (frames 5812–6711) for the cut's small splice brightness steps (at 5818, 5821, 5887, 5917, 6137, 6534, 6545, 6559, 6566, 6576, 6692, 6711). Each is a per-channel gain/offset fitted on static background against a first full render, composed with the grade in force at 190.85 s (`tools/data_b031_035_grade.json`).
  - **`audio`:** `dialogue-b031`, `dialogue-b033` and `dialogue-b034-035` play ChatGPT's clean dialogue stem (`dialogue-stem-b021`) at the cut's measured offsets (+1.567 s, −15.233 s, −14.733 s; ncc 0.998 / 0.996 / 0.995). Plus `score-bed-7`, the STAND-IN bed.
  - `duration` 238.0. There are now 22 root layers.
- **JSON, editorial layer:** B031–B035 have `visual.layers` (with why and props), `on_screen_text` (the 12 chip words and the 3 axis names, read from the cut, marked "draft: needs Hadi"), `audio` notes and clips, and status. There are still 297 draft fields; the on-screen-text notes are marked draft too.
- **Player:** unchanged. It is byte-identical to batches 5–6; everything used (`draw`, `stretchX`, node `grade`, path `fill`, stroke `dash`) already existed.
- **Validator:** 0 errors, 0 warnings. 107 beats, 10 units, 16 motifs, 22 root layers.
- **Authoring provenance (all data in, JSON out):**
  - `tools/measure_b031_035.py` writes `tools/data_b031_035_measured.json`, with the measurement scripts copied in `tools/b031_035_measure/`.
  - The three fitted data files: `tools/data_b031_035_grade.json`, `tools/data_b031_035_print_fit.json` and `tools/afit_b031_035.py`.
  - `tools/data_b031_035_editorial.json` holds the editorial text.
  - `tools/assemble_b031_035.py` writes the scene (run with `--snapshot`).
  - Measurement scratch is in `polish/scratch-b7/`.
  - From here on, the JSON is the source of truth.

## Match (cut vs system)
Picture is PSNR on full 1280×720 frames, every frame 5812–7139. Audio is the SNR of the mix.

| Beat | Time | Picture avg | Picture worst (frame) | Frames < 28 dB | Frames < 25 dB | Audio SNR |
|---|---|---|---|---|---|---|
| B031 | 193.733–196.5 | 29.78 dB | 28.93 (5891) | 0 | 0 | 67.1 dB |
| B032 | 196.5–207.733 | 28.79 dB | 28.36 (6137) | 0 | 0 | exact* |
| B033 | 207.733–217.6 | 26.70 dB | 19.55 (6272) | 268 | 28 | 68.5 dB |
| B034 | 217.6–224.9 | 28.25 dB | 26.06 (6560) | 70 | 0 | 62.4 dB |
| B035 | 224.9–238.0 | 28.39 dB | 27.78 (7052) | 46 | 0 | 62.3 dB |

\* B032 has no voice clip of its own (no clean take exists), so only the bed plays, and the bed is the cut minus the other clips: sample-exact by construction, not a real match.

- **Picture:**
  - The word map runs about 28.5–29.8 dB, about 2 dB below batch 6. The extra error is spread over many thin marks (12 rays, leaders, points, chip edges) that are each a pixel or so off in width or anti-aliasing, plus a tray about 1–3% darker than the cut's.
  - B033's 28 frames below 25 dB are the flash and the print's shrink (6260–6287). The cut's print is motion-blurred while it shrinks, and the cut's flash isn't a plain white wash; the system's print is sharp.
  - The hold (6296–6527) averages 27.0 dB: the small print in the corner holds a lot of fine detail.
- **Audio:**
  - The lag is 0 for every beat.
  - The first audio render was 2 samples early (clip times rounded to 4 decimals) at about 15 dB SNR. Fixed in JSON by keeping 6 decimals; now 62–68 dB.

## Identity
- **Audio:** sample-identical to the b001-030 mix for 0–193.7333 s (both rendered with the same player).
- **Picture:** 833 frames of Beats 001–030 (every 7th frame from 0 to 5810, plus 5809–5811) were rendered from both JSONs with identical 60-frame chunks in clean folders (`scratch-b7/idA` = b001-030, `idB2` = final b001-035).
  - **829 are byte-identical.**
  - The other 4 (1120, 1127, 1169: the B009 push; 3794: the B021 tilt) are `views` cross-fade frames, the known run-to-run render quirk.
- **The first identity run failed, and that was a real change:** 247 frames from 4151 differed by up to 5 levels, inside the plane-name boxes. Cause: I had added x/y glide tracks to the existing `label-longer-history` / `label-more-recent` nodes, and a node with transform tracks rasterises slightly differently even before its first key. Fixed by moving the glide to new copies (`wordmap-names`); the originals only get appended opacity keys. The second run (above) is clean.
- **The full render and clip predate that fix**, so frames 5813–5871 in `sysB` and the clip were made with the earlier label nodes. Re-checked: the final JSON's frames 5813 and 5840 differ from the clip's by at most 2 levels (79–84 dB PSNR), with the same PSNR against the cut. The clip and match numbers stand.

## Self-review (strict)
**What I checked**
- Every frame's PSNR, plus per-beat stats.
- Static-region level ratios frame by frame, which found the splice steps.
- Side-by-side cut/system sheets at about 30 moments (lead-in, every chip arrival, the capsules, flash, shrink, hold, exit, glazes, chevrons, guides, both slides) and close-ups of the capsules and rays.
- Error maps on the flash and shrink frames.
- Registration of the print on the cut (phase correlation over a scale sweep).
- Audio prefix identity, per-beat lag and SNR.
- Picture identity and the validator.

**What was fixed during the review** (all JSON or assets):
1. The half-plane tints stayed on in the first render; the cut fades them with the boats. They now fade too (+0.7–1 dB).
2. Splice brightness steps became stage-grade keys (+~1 dB). **Under Hadi's new rule this copies a defect: see D1 below.**
3. **Double grade:** chips and colours measured on the cut were being darkened again by the stage grade. Fixed with an inverse node grade on `word-map`, documented in its why.
4. **Print:**
   - The picture is now re-made from the *final* system frame 6258.
   - The earlier pale wash was replaced by a measured tone grade.
   - The position and scale come from frame-by-frame registration on the cut.
   - The shrink starts at 6266, not 6268 (the first pass was 3–4 px off and slightly large).
5. The capsule strokes were re-measured: a 9.5 px dark outline and a 6 px light core, as in the cut's profile.
6. The audio clip times were rounded too coarsely (2 samples early).

**Considered, not changed:**
- The thin rays: perpendicular profiles disagree from ray to ray (the cut's are 2–3.5 px wide), so I kept the measured 2.6 px rather than guess.
- The points (dark-green dots) read a little stronger than the cut's.
- A tray "lift" wash to cover the remaining 1–3% tray difference: it would be a guess layered on the grade, so I left it out.

## What still differs (honest list)
1. **Flash and print shrink** (6260–6287, 28 frames, 19.6–25 dB): the cut's print is motion-blurred while it shrinks, and the system's isn't. The player has no motion blur; the `blur` track could approximate it, but that would be a guess. Visually the move and timing match.
2. **Word-map fine marks:** rays, leaders and points are each about a pixel off in width or softness, and the points read slightly darker. This is why the word map sits about 2 dB under batch 6.
3. **Chips are STAND-INs** (crops of the cut, so their text and placement are exact, but they are not art). The two glazed chips are crops of frame 6700.
4. **B032–B033 voice** (about 196.4–212.4 s, "The canoe and kayak…" to "Keep that picture for later.") has **no clean take** in any local package: the best ncc was under 0.45 across about 86 candidate WAVs. That voice is heard through the STAND-IN bed (the cut's own mix), not as a dialogue clip. A newer package may exist on Drive (Drive was not touched).
5. **The print picture** is the system's own frame (by design, consistent with the system). Any later change to the word map before 6258 means re-running `tools/snapshot_b031_035.py` (an asset re-render).
6. **The tray** reads 1–3% darker than the cut's in the word-map stretch: the cut's tray brightens slightly at the lead-in, and the background-fitted grade doesn't cover it.
7. **Carried over from earlier batches, not changed:** the plane-name decals are STAND-INs; the stand-in music bed (the real score is still pending); the `views` cross-fade render quirk (B009/B021).

## Defects of ChatGPT's cut that batch 7 COPIES (to fix; Hadi's rule of 2026-12-10 09:59 EST)
Hadi's rule: never copy anything objectively wrong from the cut; "faithful" means content and design only. Batch 7 was built before the rule, so it copies the defects below. Nothing has been changed or re-rendered for them yet (instruction: list, don't re-render). Each fix is JSON-only unless noted.

| # | Defect copied | Frames (time) | Where it lives in the JSON | Fix |
|---|---|---|---|---|
| D1 | **Splice brightness jumps.** The worst: +~4% at 5887, back at 5917 (a 1-second brightness bump), +~4% at 6137, steps at 6534 / 6545 / 6559 / 6566 / 6576, +~5% at 6692 and 6711. Plus 3-frame flicker steps at 5818 / 5821 and a small drift step at 5846 / 5941 | 5812–6711 (193.733–223.700 s) | 15 stage `grade.keys` at t = 193.733, 193.933, 194.033, 194.867, 196.233, 197.233, 198.033, 204.567, 217.800, 218.167, 218.633, 218.867, 219.200, 223.067, 223.700 (data: `tools/data_b031_035_grade.json`) | Delete all 15 keys, so the grade in force at 190.85 s holds. Then set the `word-map` node grade (now the inverse of the key at 6520) to the inverse of that held grade. |
| D2 | **One-frame pop:** the plane names jump from 0.8 / 0.34 / 0.33 to full strength in a single frame | 5813 (193.750 s) | `label-size` opacity key [193.741667 → 193.75 hold]; the hand-over on `label-longer-history` / `label-more-recent` (→ 0 hold) and `wordmap-label-*` (opacity 1 hold at 193.75) | Ramp them up with the crossfade (5812–5841) instead of a hold step. |
| D3 | **Stop-start glide with jitter:** the names move at constant speed with a hard start and stop, and "Longer history" zig-zags about 0.2 px a frame vertically | 5813–5839 | `wordmap-label-longer-history`, `wordmap-label-more-recent` x/y keys (per-frame, `label_glide` in the measured data) | Two keys per axis with a smooth ease. |
| D4 | **Ghost trace:** after the canoe/kayak capsules fade, the kayak capsule lingers at 13% and the canoe's at 2.5% | 6066–6092 (202.2–203.07 s) | `capsule-kayak` opacity tail (`cap_fade1_kayak_tail`: hold 0.13 to 6080, gone 6092); `capsule-canoe` residual keys to 6081 | End both fades at 0 by 6066. |
| D5 | **Stuttering slide:** the speedboat moves in 1-2-3 px integer steps (for example 7020–7026, 7083–7088, 7105–7121), with stalls and creeps at the ends (7069–7072, 7101–7104); the amber ray copies it | 7007–7123 (233.567–237.433 s) | `speedboat-set` x/y; `ray-speedboat-amber` angle, halo/core `stretchX`, head/ring x (all from `speed_slide`) | Replace each of the four moves (right 7007–7036, back 7052–7071, up 7072–7090, back 7101–7123) with one smooth two-key move, and derive the ray from the same curve. |
| D6 | **Print shrink jitter:** the per-frame registration includes reversals and near-stalls (x goes back at 6289→6290 and 6292→6293) | 6266–6295 (208.867–209.833 s) | `print-shadow` / `print-card` / `print-picture` x, y, stretch, scale keys (`tools/data_b031_035_print_fit.json`) | A smooth curve fitted through the registration (eased position and scale). |
| D7 | **Flash bump:** the flash alpha rises again on its second frame (0.88 → 0.916) before decaying | 6260–6261 | `flash` opacity keys | Start at the peak and decay smoothly. |
| D8 | **Possible handover pops (to check):** the brown thin rays of houseboat and speedboat cut from 1 to 0 in one frame where their coloured rays finish drawing; mostly hidden under the coloured ray | 6569/6570, 6590/6591 | `ray-houseboat`, `ray-speedboat` opacity | Hand over under full cover, or fade over 3–4 frames. |
| D9 | **Audio copied wholesale:** the STAND-IN bed is the cut minus the placed voice, so any ghost audio, stray sound effect or splice click in the cut's 193.733–238.0 s is in it, along with the B032–B033 voice. I have not audited it for ghost audio | 193.733–238.0 s | audio `score-bed-7` (asset `score-bed-b031-035.wav`) | Replace with the real score plus clean takes. Until then, audit the bed and trim defects in the asset. |

Not defects (design, kept): the crossfade from boats to word map; the chips' one-by-one arrival; the capsule draws and fades; the teal and amber glazes and running arrowheads; the guides; the two speedboat pulses; the print's hold and exit.

## Clip
`~/workspace/your_files/section-zero/B031-035_system_vs_cut.mp4`: cut on top, system below, with the system's own sound. It is 44.27 s, 720×814, and 1328 frames (193.733–238.000 s). The stacking and labels were done with ffmpeg only.
