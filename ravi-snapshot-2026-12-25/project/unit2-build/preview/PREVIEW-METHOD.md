# Preview mode: odd frames first (U-PREVIEW-MODE, Hadi H137, Dec 25 2026 05:16 EST)

Hadi: "make intermediate renderings before the final rendering with less frames ... as long as it's a continuous
movie for a human perception. And not jaggedy."

## Method
- Pass A renders the odd frames (1, 3, 5 ...) into the unit's final render folder. Preview = those frames at
  15 images/s, each shown twice, 30 fps file, full audio, BT.709 (kit/encode VIDEO/AUDIO). Half the render time
  to a watchable version.
- Pass B renders the even frames into the same folder (no-overwrite, resumable). A + B = the final. No frame is
  rendered twice; nothing from the preview is thrown away.
- Code: `unit2-build/preview/preview.py` (order / remaining / preview_ready / preview_args),
  `unit2-build/preview/stutter_scan.py` (where 15 fps steps), self-test `selftest_preview.py` (count grows with each redo; 0 failures required).
  Promote to kit/ only after review, then rerun kit CI before the next Blender admission.

## Research (cited)
- Animators block and judge "on twos" (12 new images/s at 24 fps) and finish "on ones"; twos read smooth for most
  motion; fast action that crosses a big distance in a few frames strobes on twos, and camera pans/sliding
  backgrounds judder, so those go on ones (animperia.com/learn/animating-on-twos; frameanim.org.in/tutorials/animation-timing-fps;
  stopmotiondatabase.com/wiki/on-twos — Pinocchio lateral tracking shots strobed on twos; animator Justin Rasch blocks on twos, finishes on ones).
- Our preview is 15 images/s, above the classic 12/s twos floor (flipanimation.app/guides/animation-frame-rate: 15 fps a "middle step").
- Pans: the 7-second rule (ASC table summarised by RED, reddigitalcinema.com/red-101/camera-panning-speed; dvinfo.net) —
  a full frame width in no less than ~7 s at 24 images/s → 1280/(7×24) = **7.62 px per displayed image**.

## Thresholds used (no invented numbers)
- Camera: median screen motion of static scene points per preview image > 7.62 px (pan rule).
- Objects: largest origin jump per preview image > **54.2 px** = the **99.9th percentile** of per-frame object jumps
  in locked Unit 1 GEN at 30 fps (Hadi watched and accepted it). It is NOT the largest jump: Unit 1's maximum is
  108.3 px per preview image. Over 54.2 px = rarer than 1 in 1000 of the jumps he accepted = strobe risk, flag only.

## Measured (evaluated dumps; outputs unit2-build/preview/out/u1-stutter.json, u2-stutter.json)
- Unit 1 GEN: camera exceeds the pan rule once, **0:44.0–0:45.2** (12.9 px/image, the closing camera move);
  objects over 54.2 px in 12 short bursts, 1.9 s total — the fastest frames of the word/number flights from the
  book (2.6–3.8 s, 8.2–8.8 s, 11.9–12.5 s) and the eraser (17.4 s, 36.7 s), tray drop 40.6 s. None over 2× the limit.
- Unit 2 FIX1 (reference, before rebuild): camera never exceeds (max 7.2 px). Objects: 21 bursts, 6.8 s total,
  mostly flight launches; over 2× the limit: galleon prints at 0:03.6, 0:24.0, 0:52.0 (~120–130 px), B016 growing
  head 0:56.6, porcelain pin 0:58.3, and **Line | Datum at 0:50.3 jumping 430 px in two frames** — that looks like a
  snap, not motion; the rebuild inventory checks it.
- Reading: the preview will look continuous almost everywhere; during the fastest 2–4 frames of a flight it steps
  slightly, which is exactly what twos do in studio blocking. It is for judging timing, composition and story, not
  final smoothness; the final (pass B) restores every frame. If a flagged stretch must be judged for smoothness,
  render its even frames early (a few frames) rather than the whole pass.

## Boundary
Frame list only (the render command consumes it); audio passed through; taste of 15 fps is Hadi's call after
watching; a unit without an evaluated dump gets no stutter list until dumped. Sensor 36 mm per the build dump.

## Frame validity and resume (U-PREVIEW-MODE-2, Dec 25 2026, after REV-U-PREVIEW-MODE)
- A frame is done only when `png_check` passes: PNG signature, IHDR first and exactly 1280×720, every chunk's CRC-32
  valid, last chunk IEND, nothing after it (PNG spec, W3C REC-PNG §5 chunk layout/CRC; render-QC practice checks CRC,
  end marker and dimensions, not size). Size ≥ 1 kB is only a fast pre-filter. Pixels are not decoded.
- Why: a render killed mid-write leaves a truncated PNG well over 1 kB; ffmpeg exits 0 with one error line and
  repeats the neighbour, and a size-only resume never re-renders it.
- Resume (`preview.py remaining N --folder DIR [--reuse map.json]`): quarantine damaged frames into `DIR/_damaged/`
  (recoverable; Blender no-overwrite would otherwise skip them), then copy evaluated-identical reuse frames
  (dst ← src, only from a valid source), THEN list what is left. Reuse destinations are never rendered; an even
  source feeding an odd destination is promoted into pass A so the preview completes.
- `run_preview(argv, N)`: any ffmpeg stderr line at `-v error` or an output frame count ≠ N is a failure.
- Proof: selftest_preview.py (every truncation length of a real 1280×720 PNG and every single-byte flip judged not
  done; wrong size, missing IEND, trailing bytes, 0-byte; quarantine; reuse; n=1..300 reuse property test;
  `--live` = all 1356 Unit 1 frames done + 9,952 edge truncations of a real Unit 1 frame not done) and
  tests/probe_ffmpeg_preview.py (real ffmpeg: N=20/21 exact, truncated frame → raise).
- Out of scope (U-PREVIEW-MODE-2): a structurally valid PNG with wrong pixels. (zlib/IDAT and format checks were added in -3, below.)

## Done = matches the render output; reuse after every pass (U-PREVIEW-MODE-3, Dec 25 2026, after REV-U-PREVIEW-MODE-2)
- `png_check` now compares the WHOLE IHDR to the render preset (kit/render_preset.py; Unit 1 GEN f_0001 IHDR):
  1280×720, bit depth 8, colour type 6 (RGBA), compression 0, filter 0, interlace 0. A frame from the wrong output
  settings (RGB, 16-bit, grey, palette, interlaced) is NOT done and gets re-rendered; before, it passed and nothing
  downstream caught it (ffmpeg converts silently; assemble_u1 accepts any RGB/RGBA mode).
- Chunk order per PNG spec §5.6: exactly one IHDR first; ≥1 IDAT; IDATs consecutive; PLTE (optional) once, before
  IDAT; IEND last and empty; unknown critical chunk fails; APNG acTL/fcTL/fdAT fail. Ancillary chunks (Blender writes
  eXIf, oFFs, pHYs, tEXt) are ignored on purpose.
- Image data: the IDAT zlib stream must inflate to its end with nothing left over, to exactly 720 × (1 + 1280×4)
  bytes, and every scanline filter byte must be 0–4 (§10, §9.2). Inflate only, no unfiltering: ~10 ms per frame.
- The complete, finite rule list (F1–F3, C1–C3, H0–H7, O1–O5, D1–D3, plus what is deliberately ignored) is in the
  `png_check_bytes` docstring, so a review checks it item by item.
- Reuse is applied after EVERY pass by `after_pass` (quarantine damaged → copy every reuse destination whose source
  is now valid). Before, it ran only at resume, so an odd destination whose even source rendered during pass A left
  the preview refused until someone reran `remaining`.

### Run sequence (every unit render)
1. **Resume / start:** `preview.py remaining N --folder DIR --reuse map.json` → after_pass (quarantine + copy), then
   prints the frames left to render, pass A first (odd frames + even sources promoted for odd destinations).
2. **Pass A:** render the pass-A part of that list (no-overwrite).
3. **After pass A:** `preview.py after-pass N --folder DIR --reuse map.json` → quarantine + copy; JSON says
   `ready` (preview) true/false with the missing odd frames. If any are missing, go back to step 1 (they are listed).
4. **Preview:** `preview_args` + `run_preview` (refuses a missing odd frame; any ffmpeg error line or frame count
   ≠ N fails) → send Hadi the 15 fps preview.
5. **Pass B:** render the rest of the list.
6. **After pass B:** `preview.py after-pass ...` again → `final_ready` must be true, else step 1.
7. **Final:** assembly (decode check as before).
`preview.py ready ...` is the same as `after-pass` (it applies quarantine + copy first).
- Proof: selftest_preview.py — every case of the reviewer probe (scratch/rev-preview-2/probe.py) as a must-fail test,
  on the fixture and (`--live`) on a real Unit 1 frame; wrong compression/filter/grey+alpha, unknown critical chunk,
  non-consecutive IDATs, PLTE after IDAT, filter byte 9, one scanline short/extra, bytes after zlib end, IEND with
  data; must-pass: re-framed single IDAT, unknown ancillary chunk; real ffmpeg RGB8 file fails. Reuse after every
  pass: {3:2}, {6:4}, mixed — preview ready after pass A and final complete after pass B with no manual rerun; CLI
  `ready` copies. The same self-test run against the -2 code fails every new case (checked).
- Fixture: tests/smpte-1280x720-rgba.png (real ffmpeg RGBA8 encode, same format as the renders); the old RGB fixture
  is now a known-bad.
