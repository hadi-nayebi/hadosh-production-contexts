# Cut 17 consolidation plan (Section Zero / "Direction", Units 1–6)

Prepared Dec 23, 2026 (~05:40–06:05 EST) by J6 (build, light, no render). **Local only. Nothing pushed, published, shared or created in GitHub or Drive.** The goal is that publishing takes about an hour once Hadi locks Units 3–5.

Status: **SKELETON.** Units 4 and 5 are still TBD (their v1 builds had not finished when this was written). Fill them in when J2 and J4 deliver.

## 1. Inputs per unit

| Unit | Version | Picture (stream-copied) | Sound | Frames | Film frames (1-based) | Film start |
|---|---|---|---|---|---|---|
| 1 | FINAL (locked) | `cut14-build/out/Direction-01-FINAL.mp4` | Cut 16 film track, samples 0 to 4104×1600 (= locked Units-01-02-FINAL-v2) | 1,356 | 1–1356 | 0:00.000 |
| 2 | FINAL (locked) | `cut16-build/out/Unit-02-FINAL-video.mp4` (yuv420p assembly) | same locked prefix | 2,748 | 1357–4104 | 0:45.200 |
| 3 | Ravi v2 (awaiting lock) | `unit3-ravi-v2/deliver/Unit-03-Ravi-v2.mp4` | `unit3-ravi-v2/work/audio/u3-v2.wav` (mix), `u3-v2-music-bed.wav` (bed, identical to `clean-music/units/u3-clean-bed.wav`) | 4,084 | 4105–8188 | 2:16.800 |
| 4 | Ravi v1 (**TBD**, J2) | `unit4-ravi-v1/deliver/<Unit-04-Ravi-v1>.mp4` | its mix WAV = voice + `clean-music/units/u4-clean-bed.wav` + `u4-effects.wav` (shutter) | **1,928 per clean-music plan (TBD, confirm)** | 8189–10116 if 1,928 | 4:32.933 |
| 5 | Ravi v1 (**TBD**, J4) | `unit5-ravi-v1/deliver/<Unit-05-Ravi-v1>.mp4` | its mix WAV = voice + `clean-music/units/u5-clean-bed.wav` | **3,085 per plan (TBD, confirm)** | 10117–13201 if 3,085 | 5:37.200 |
| 6 | Cut 16, unchanged picture | `work/cut14-movies/Direction-Unit-06-Cut-13.mp4` | see §3 (a Hadi call) | 2,340 | 13202–15541 if U4/U5 as planned | 7:20.033 |

If Units 4 and 5 come in at 1,928 and 3,085 frames, the film is **15,541 frames (8:38.033)**: 31 frames shorter than Cut 16's 15,572. The arithmetic is Unit 3 −61, Unit 4 +20, Unit 5 +10. Recompute from the real deliverables. The script derives every offset from `inputs-final.json`.

Morning fill-in: copy `inputs-dryrun.json` to `inputs-final.json` and set Units 4 and 5 to their delivered `video`, `mix`, `bed` and `frames`, with `"pause_map": "plan"`. Then check that `clean-music/logs/plan.json` has the same `frames` and pauses that each build actually used. The script asserts this.

## 2. Picture
- Stream-copy concat of the six per-unit MP4s (ffmpeg concat demuxer, `-c:v copy`). There is **no RGB round-trip and no re-encode**: the Cut 15 assembly darkened Unit 2 by 1.15 levels that way. All six inputs probe identical: h264 High, yuv420p, 1280×720, 30/1, timescale 1/15360.
- QA: framemd5 of every decoded film frame against its source frame must give 0 mismatches (`--qa`).

## 3. Music bed (from `clean-music/PLAN.md`, plan P2)
- **Units 1–2:** locked prefix, exactly the Cut 16 samples (checked: the max difference must be 0).
- **Unit 3:** one run of the clean recording, 42.507→178.640 s, with a 1 s equal-power crossfade in from Unit 2's run inside Unit 3's first second.
- **Unit 4:** seamless continuation, 178.640→242.907 s. The shutter is a separate effects track at sample 1,104,043 of Unit 4, on "keep".
- **Unit 5:** restart at 59.372 s, with a 1 s crossfade from Unit 4's run.
- **Unit 6 (Hadi's call, recommend B):**
  - **A. Keep the Cut 16 Unit 6 sound** (`"u6_music": "cut16"`). The old score starts near-silent, so the 5→6 dip returns: a restart against Unit 5's run, plus about 2 s with no music at the film end.
  - **B. Clean seamless run** (`"u6_music": "clean"`, `u6_clean_p_sample` = Unit 5 in-point + Unit 5 samples; plan value 7,785,864 = recording 162.206 s). This removes the dip and the music-free ending. Two flags remain for the Unit 6 upgrade: the Cut 16 Unit 6 envelope fit residual is about −55 dB, so its duck sits 1.6 dB lower than Units 3–5; and the envelope for the last 62 frames is held flat. The fade-out to the last frame must be authored in that upgrade. B touches no Unit 6 picture.
- Every bed is volume only, and no sound effect is inside any music. The proofs live in the unit builds (`max error 1 LSB`).

## 4. Shutter effect placements (each its own sound)
- Unit 3: onset 5.7 frames after the flash start (local out-frame 2964 → 2969.7), on "keep" (`unit3-ravi-v2/deliver/QA-shutter.json`).
- Unit 4: at Unit 4 sample 1,104,043 (moved flash start 688 + 4,843 samples, audible ~693.7) (`clean-music/units/u4-effects.json`). Re-confirm against the Unit 4 v1 picture.
- No other unit has a photo moment.

## 5. Guide files (SRT, Cues.csv, Words.csv, Direction-Cues-01-06.csv)
`assemble_cut17.py` re-times every master and local frame and time with each unit's pause map, from `plan.json`, so words follow their moved voice takes. Units 1–2 are unchanged. Output goes to `Guide/` with `Direction-Cut-17.srt`. After the fill, check spoken words and cue order against each scene's `approved.json`, and run `verify.py`'s cue check. Transcript.md times also need the same shift (they are not scripted yet; there are few, so do it by hand or extend the script).

## 6. production.json
The script writes a draft: edition/timeline/cut/movie set to Cut 17, the frames of Units 3–6, and `mix_frames` re-split with the same segment count per unit as Cut 16 (13 FLACs). By hand, set each changed unit's `scene` and `stem` (for example `opening/Picture-03-Ravi-v2.blend` and `Direction-03-Ravi-v2`, the real file names from the builds) and copy those scenes into the project. Then run the Cut 17 equivalent of `cut16-build/scripts/finalize_cut16.py` (it re-cuts the Mix-*.flac from the film track and writes pcm/film/prefix hashes), create the master `Direction-Cut-17.blend`, update the README, and add a "Cut 17 handoff" at the top of AGENTS.md.

## 7. GitHub (morning, after locks)
- Branch `ravi/direction-cut-17` from `ravi/direction-cut-16` (head a1dfa437). One commit through `~/workspace/custom-connectors/custom.github-pat/bin/gh_api.py` (reread its CONNECTOR.md first; no force-push).
- Draft PR into `ravi/direction-cut-16`, titled "Cut 17: Units 3–5 upgraded".
- Files >100 MB (the film) go only to Drive, with their SHA-256 in the PR body.
- Read back the head SHA and file list.

## 8. Drive (morning, after locks)
- Create the folder **"Direction • Cut 17 • Units 01–06 • Production"** directly in the root `1qoR2vO1fNHDNJN5RlnioHlBPbixDAeOv`, with subfolders Movies / Scenes / Guide / Audio. **Create only, no moves.**
- Upload the film, new per-unit movies (3, 4, 5, and Unit 6 if its sound changed), the SRT, SHA256SUMS and new scene blends.
- Server-copy unchanged files from Cut 16.
- Read back and compare SHA-256 (`cut16-build/scripts/drive_upload.sh` pattern).

## 9. Timings (target ~60 min after locks)
| Step | Estimate |
|---|---|
| Fill inputs + run assemble `--qa` | 10 min (dry run measured, see `dryrun/report.json`) |
| Full QA checklist | 15 min |
| production.json, finalize, guide check, verify.py | 10 min |
| GitHub commit + PR + read-back | 10 min |
| Drive folder + uploads + read-back | 10 min |
| Handoff + memory update + voice note | 5 min |

## 10. Open, not in this cut
- Unit 6 upgrade (picture items, music flags above).
- Cut 16 per-unit movies for Units 1 and 3–6 carried the old sound; Cut 17's per-unit movies for 3–5 come from the new builds.
- Label size and boat-name style (Hadi's call).
- Unit 5 sign inside the photo (Hadi's call).

## 12. One command: `run_cut17.sh` (added Dec 23, ~06:00–06:35 EST)
```
./run_cut17.sh inputs-final.json final --final            # Unit 6 option B (default, recommended)
./run_cut17.sh inputs-final.json final --final --u6 A     # Unit 6 keeps its Cut 16 sound
```
Steps run in order, and the run stops at the first failure (`set -e`, and every step asserts). Log: `OUT/run.log`; reports: `report.json` and `steps-report.json`. Use `--from STEP` to resume.
1. **assemble**: `assemble_cut17.py --qa`, then a gate that checks samples, the locked 1–2 audio (diff 0), the frame count, the first video PTS against the sources, picture framemd5, loudness, and the joins. Joins are a FAIL in `--final` and a FLAG in a dry run.
2. **package**: copies `work/cut16`, the Cut 16 package, to `OUT/package` (no caches, no .blend1).
3. **production**: production.json gets the Cut 17 names, frames and mix_frames, plus the `scene`/`stem` of each changed unit (inputs keys `scene`, `stem`, `scene_src`). It copies the built blend in, drops scenes that are no longer used and the Cut 16 timeline, and loads each new scene in Blender (`-t 1`, no render) to confirm it loaded and that every linked file resolves inside the package. In `--final`, a placeholder or any `TBD` value **fails loudly**. Template: `inputs-final-TEMPLATE.json`; Units 4 and 5 there are all TBD until J2/J4 deliver.
4. **guides**: copies the re-timed Cues/Words/Direction-Cues CSVs and `Direction-Cut-17.srt`, and sets the `Picture` column to each unit's scene. It checks that the words and cue order are identical to Cut 16, that the SRT text is identical (only times change), and runs the package's `check_rows()`.
5. **transcript**: re-times every `**time · Bxxx**` in `Guide/Transcript.md` from the new Cues.csv `Master first`, rewrites the 6 unit ranges and scene links, and changes Cut 16 to Cut 17 and the total duration. It asserts the words are unchanged.
6. **audio**: re-cuts the 13 `Audio/Mix-*.flac` from the film's decoded track (the Cut 13–16 convention, so verify.py's pcm hash matches) and writes the pcm/film/prefix hashes. It asserts the Unit 1 prefix hash equals Cut 16's. It also writes **separate stems** for the Drive Audio folder in `OUT/stems/`: `Music-bed` (clean music only), `Effects` (the shutters only, from each unit's `effects` input: Unit 3 as a list from `u3-v2.json`, Unit 4 as the full-length `clean-music/units/u4-effects.wav`), and `Voice-PRIVATE`, an isolated recording that stays out of the public package. There is also a `SHA256SUMS` for the stems. Two proofs: mix = voice + bed + effects; and at every shutter position the effect track carries energy while the bed shows no transient (bed HF ≤ 2× the second before). That second proof catches an effect baked into the music.
7. **master**: `Direction-Cut-17.blend` via the package's `assemble_picture.py` (link and save, no render), then its `-- check`.
8. **sums**: package `SHA256SUMS` by the deliver.py inventory rules. In `--final` it first requires README.md and AGENTS.md to carry the hand-written Cut 17 handoff.
9. **verify**: `verify.py --film`, covering hashes, cues, narration against approved.json, the FLAC mix against the film audio, and the master check.

**Unit 6 music flag** `--u6 A|B`. **B** (default, pending Hadi) sets `u6_music=clean` and `u6_clean_p_sample` = Unit 5 in-point + Unit 5 samples, from `clean-music/logs/plan.json`; it asserts this equals the plan's Unit 6 in-point. If Unit 5's real frame count differs from the plan, the run refuses until plan.json is updated and the beds are rebuilt. **A** sets `u6_music=cut16`. In `--final`, B must give a music-free end of 0 s. **Real Unit 6 (no `cut16_region`, e.g. Ravi v1):** `--u6` is ignored; `u6_music=own` uses the unit's own built mix/bed (report mode `own`); `--final` allows ≤0.5 s music-free only if the last 0.5 s blocks are strictly fading (`tail_profile_db` in report.json). Both variants scripted and regression-tested Dec 23 ~08:37 EST (REHEARSAL.md "Folded").

**Bug found and fixed in this pass (picture/sound offset).** The ffmpeg concat demuxer started the film's video at PTS 328/15360 s (**+21 ms late against the sound**). The decoded frames were identical, so framemd5 per frame passed, but the Unit 1 prefix hash moved by one frame. `assemble_cut17.py` now measures that shift on a 3-frame probe and cancels it on the video input only with `-itsoffset` (a first try with `-output_ts_offset` also shifted the sound and lost 1,025 samples; the sample-count check caught it). The report now has `film_first_video_pts` (film = source), and the gate fails if they differ. Proof: the Units 1–2 concat with the offset gives prefix `e75daf04…` = Cut 16.


**BLOCKER found by this dry run (needs a build job before Cut 17 can publish): Unit 3 v2's scene is not re-timed.** `unit3-ravi-v2/work/project/opening/Picture-03-Ravi-v2.blend` still runs frames 1–4145 with the Cut 16 marker positions (B036 at 4114). The 7 pause edits, net −61 frames, exist only in the assembled movie (4,084 frames). The package needs scene = movie: `assemble_picture.py` asserts each scene is 1..unit frames, with markers on the cue frames. `Picture-02-FINAL.blend` is 1–2748 with 13 markers, so Unit 2's scene was re-timed. The `production` step now fails loudly on this. **Fix (a build job, render-free except a proof):** apply the same pause map from `clean-music/logs/plan.json` unit 3 to every F-curve key, NLA strip and marker in a copy (`Picture-03-Ravi-v2-timed.blend`). Then prove frame equality on a few frames around each pause against `Unit-03-Ravi-v2-PICTURE-ONLY.mp4` (hold = duplicated frame, trim = dropped frames). Point `scene_src` at it. Units 4 and 5 v1 must deliver a re-timed scene too, so tell J2/J4.

**Tested (Dec 23 ~06:00–06:30 EST), `dryrun-full/` (Unit 3 v2 real, Units 4–5 Cut 16 placeholders, `--u6 B`, `--no-qa`):**
- assemble: 155 s, 15,511 frames; locked audio diff 0; first video PTS film = source (after the fix); music-free end 0 s; 5→6 flagged (placeholder Unit 5).
- package: 3 s. production: 6 s (before the timing check was added).
- guides: check_rows pass; words and SRT text identical to Cut 16. transcript: 70 cues + 6 ranges, 08:37.033, words identical.
- audio: 67 s. 13 FLACs; prefix hash = Cut 16 (`e75daf04…`). Unit 3 shutter effect placed at film 235.668 s; bed HF at the shutter 0.00030 vs 0.00036 the second before, so the bed is clean. Stems written.
- master: first stopped on a relative `-P` path (fixed: absolute path), then on the Unit 3 scene length, which is the blocker above.
- Mechanics test `inputs-mechanics-cut16.json` → `dryrun-mech/`: all units as Cut 16, `--u6 A`. **Whole chain passed** (assemble 120 s, audio 80 s, master 32 s, sums 3 s, verify 32 s; ~4.5 min): `verify.py --film` checked 217 files, 6 scenes, 73 cues, 15,572 frames and 24,915,200 samples. The re-cut pcm hash `6d6a4222…` and prefix `e75daf04…` both match Cut 16 exactly, so the audio re-cut and the package steps reproduce the published cut.

**Still by hand in the morning:** fill `inputs-final.json` from the template (real Unit 4/5 video/mix/frames/scene/stem/scene_src); write the README "Cut 17" section and the AGENTS.md handoff; then the GitHub and Drive steps of §7–§8. The stems go to the Drive Audio folder (Voice stays private).

## 11. Dry run (Dec 23, ~05:44–05:59 EST): `dryrun/report.json`
This run uses Unit 3 v2 for real. Units 4 and 5 are **Cut 16 placeholders** and Unit 6 is Cut 16 (`inputs-dryrun.json`).
- 15,511 frames (517.03 s). Packets match the expected count. **Picture framemd5 shows 0 mismatches** against the per-unit sources, so there is no re-encode and no tone step.
- Locked Units 1–2 audio max diff **0.0**. 1,600 samples per frame. −14.6 LUFS, true peak −1.8 dBTP.
- Joins (per 0.5 s):
  - 1→2 pass (−58.0 dB, 1.0 s, unchanged locked Cut 16 join).
  - 2→3 pass (−52.7).
  - 3→4 pass (−46.4, placeholder Unit 4).
  - 4→5 pass (−59.5, 0.5 s).
  - **5→6 FAIL (−76.7 dB, 2.5 s)**. This is the known Cut 16 dip, expected with a placeholder Unit 5 and option A. It proves the check catches it. Music-free end 2.0 s (option A).
- Option B audio test (`inputs-dryrun-u6clean.json`, `dryrun/u6clean/report.json`): Unit 6 clean run, recording 162.206→240.206 s, music-free end **0 s**. 5→6 still fails in this test only because the placeholder Unit 5 ends on its old fading score. With the real Unit 5 clean bed, the join is sample-contiguous (clean-music QA: −49.6 dB).
- Guides: 324 SRT times are monotonic. The Unit 3 cues move with its pause map (up to −2.033 s at its end), and Units 4–6 cues move −2.033 s. A seconds-rounding bug in SRT times was found and fixed in this run.
- Time: audio + stitch ~3 min. `--qa` framemd5 + loudness ~8.5 min while two other Blender jobs were running. Total 11.5 min.
- Not yet scripted: Transcript.md times, the scene/stem names of new units in production.json, and the finalize step (FLAC re-cut + hashes). Copy `cut16-build/scripts/finalize_cut16.py` with 17 and the new frame total.

## 13. Scene re-time (J6c, Dec 23 ~06:25–07:05 EST) — clears the §12 blocker

Tool: `kit/retime_scene.py` (Blender, `-t 1`, writes a COPY only; refuses to overwrite its source or an existing output, or a scene already re-timed).
`blender -b -t 1 SRC --python kit/retime_scene.py -- --unit N --out DST.blend` (map from `clean-music/logs/plan.json`; `--pauses JSON` to override).
It moves every F-curve key and handle (linked actions made local), bakes only key segments that move across a pause window, moves markers by the cue rule
(first new frame whose old frame >= marker), sequencer strips and frame range, stores `scene['retime']` = {orig_frames, pauses}, and writes `DST.retime.json`.
Built-in proof: every curve at every new frame equals its old value at the mapped frame (tolerance 2e-5), else exit 1 and nothing saved.

Re-timed finals (sources unchanged, SHA-256 checked before/after):
- Unit 3: `unit3-ravi-v2/work/project/opening/Picture-03-Ravi-v2d-RETIMED.blend` from `Picture-03-Ravi-v2d.blend` (J7c+J7d final). 4145 → 4084, 1,869 curves, 0 mismatches.
- Unit 5: `unit5-ravi-v1/work/project/Direction-05-Ravi-v1-RETIMED.blend` from `Direction-05-Ravi-v1.blend` (J4b final). 3075 → 3085, 9,473 curves, 429 actions made local (no library links left), 0 mismatches.
- `inputs-final-TEMPLATE.json` scene/scene_src now point at both.

Renderer finding: Unit 3 (and Unit 4) renderer code hard-codes ORIGINAL frame numbers for workshop backdrop poses (`opening/move.py workshop_pose`, `opening/film.py bg`, `render.py backdrops`).
Fix: `cut17-prep/overlay/` (`opening/retime.py`, patched `opening/film.py`, `render.py`) maps new → original frames using `production.json` unit `retime`.
`cut17_steps.py` now copies the overlay into the package, writes `retime` for `pause_map: plan` units, and asserts the scene's `retime` equals it. Unit 5's renderer is scene-only (no frame numbers in code).

Proof renders (-t 1) vs delivered movie, frame g vs g: see `retime/proof3*/compare*.json`, `retime/proof5/compare.json`.

Still to do:
- **Unit 4: run retime_scene.py on `unit4-ravi-v1/work/project/opening/Picture-04-Ravi-v1.blend` after R4** (and any join fix):
  `blender -b -t 1 Picture-04-Ravi-v1.blend --python kit/retime_scene.py -- --pauses '[[318,10],[655,-27],[760,8],[1160,9],[1263,-9],[1506,17],[1777,20]]' --key-frames 1900 --expect 1928 --orig-from-plan 4 --out Picture-04-Ravi-v1-RETIMED.blend`
  Why special: C8 already pulled keys >= 1279 by −8 (keys run 1..1900, frame_end/markers still 1..1908), so keys use the assembly map from `scripts/assemble_u4v1.py` (proven identical to its 1,928-frame order) while markers and `scene['retime']` use the plan map in original numbering. Test on a copy: 0 mismatches (max rel. error 2.3e-6). If R4 changes the pauses, update that list from the new assemble script.
  Then also check Unit 4 renderer code-keyed frames (`f<97`, portal 1788–1908/1859, `focus.py`, `chamber.py`) map through `retime` like Unit 3's backdrops, and prove a few frames (incl. 1800–1928) against `deliver/Unit-04-Ravi-v1.mp4` before packaging.

Unit 4 re-time DONE (Dec 23 ~07:23–07:31 EST, after J2b review fixes): exact command above on the final
`Picture-04-Ravi-v1.blend` → `Picture-04-Ravi-v1-RETIMED.blend` beside it (1,619 curves, 0 mismatches,
max rel. error 2.3e-6, 13 markers, scene 1–1928 = movie 1,928 frames, no external dependencies;
source scene/movie SHA-256 unchanged). `inputs-final-TEMPLATE.json` Unit 4 scene/scene_src now point at it
(frames/video/mix/stem still TBD for the morning fill).
Renderer mapping checked: overlay `opening/film.py` maps every Unit 4 frame through `retime` before the
`f<97` / portal 1788–1908 / complete ≥1859 backdrop choice, and `focus.plate` derives its frame from the
backdrop filename (original numbering), so focus follows. `render.py backdrops()` requests original frames;
`backdrop.py`/`chamber.py` portal build 1788–1908 and `focus.optics` keys are original-numbering build/backdrop
generation, correct as-is. Dev-only scripts (`sample.py`, `exposure.py`, `verify_*.py`) still assume original
numbering and are not in the package render path.
Proof renders (-t 1, overlay film.py on the RETIMED scene, backdrops generated original-numbered;
`retime/proof4/compare.json`): frames 50, 700–702 (flash peak 701), 1423 (HISTORY), 1816–1817 (portal/splice
seam), 1879 (first complete-backdrop frame), 1928 (last) vs delivered movie — best offset 0 for every frame;
right-frame mean abs diff 0.00–2.76 (codec noise, signed bias −0.61…+0.07), vs 3.3–160 at ±10 (1423 is
near-static: 1.20 vs 1.24/1.34, still best at 0).

## Rollout refresh (Dec 23, 2026 ~19:50 EST)
Cut 17 now = Units 1–2 locked FINAL + rollout Units 3–6 (all four real units; Unit 6 no longer the Cut 16 picture). Inputs, hashes, dry run and pending list: REHEARSAL.md "Rollout refresh"; gate: CHECKLIST.md.
