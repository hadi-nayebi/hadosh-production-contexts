# REV-U-PREVIEW-MODE (Dec 25, 2026 05:24–05:27 EST) — verdict: SHORTCUT (narrow)

## Holds (right way)
- Two-pass order (odd = pass A, even = pass B, same folder, nothing rendered twice) is standard studio practice:
  block/judge on twos, finish on ones (animperia.com/learn/animating-on-twos; stopmotiondatabase.com/wiki/on-twos —
  Justin Rasch blocks on twos, finishes on ones; Pinocchio tracking shots strobed on twos; cgw.com Eternal Spring:
  characters on twos, camera moves on ones).
- 15 fps hold-twice assembly, probed with real ffmpeg (synthetic 64x36 PNGs + silent wav, real preview_args/kit encode, under cpu.lock; probe script was in /tmp and was cleaned up, results recorded here):
  N=20 → 20 frames 0.667 s; N=21 (odd, last frame odd) → 21 frames 0.700 s; N=9 → 9 frames 0.300 s; audio duration
  equal each time; decoded frame sequence pairs exactly (3 3 9 9 15 15 …; N=21 ends on single 63) → odd frame k shows
  at t=(2k−2)/30 = its own time. No audio drift. BT.709 tagged.
- Pan threshold: 7-second rule (RED, reddigitalcinema.com/red-101/camera-panning-speed: "a full image width every
  seven seconds", based on 24 fps; DVinfo ASC summary) → 1280/(7×24) = 7.62 px per displayed image. Correct scaling.
- Object threshold anchored on what Hadi already watched in locked Unit 1 — empirical, not invented; flags only.
- Camera choice: new dumps use camera_key_exact; old Unit 1 GEN dump has two CAMERA keys of the same name and the
  scan takes the moving one and prints it. Acceptable fallback, visible in output.

## Defect (why shortcut)
- `done_frames()` / `preview_ready()` judge a frame done by size ≥ 1024 B only. A render killed mid-write leaves a
  TRUNCATED PNG that can be well over 1 kB. Probe: f_0009.png cut to 3,508 B →
  preview_ready = ready, ffmpeg rc 0 (only a stderr "chunk too big"), output shows 21 21 21 33 33 33 — frame 9 silently
  replaced by its neighbour. Worse, `remaining()` treats that frame as done, so pass B never re-renders it and the final
  carries a hole until assembly decode-check catches it.
- Standing lesson (AGENTS.md, Dec 25 03:08): delete 0-byte **or undecodable** placeholders before resume. Industry
  practice: truncated PNG/EXR containers "still look normal in a directory listing"; checks are chunk CRC + IEND +
  dimensions (vaster.cloud/docs/troubleshooting/blender-incomplete-frames; vfxrendering.com
  corrupted-render-output-files-recovery; Deadline scans size only as a FIRST check, then open suspects).

## Right way (redo U-PREVIEW-MODE-2)
1. A frame is done only if: PNG signature, IHDR = 1280×720 (expected dims), every chunk CRC valid, last chunk IEND.
   Plain Python (struct + zlib.crc32), no decode needed. Size ≥ 1 kB stays as a fast pre-filter.
2. preview_ready lists missing AND invalid odd frames; remaining() re-renders invalid frames (delete-or-overwrite
   them first so Blender no-overwrite doesn't skip).
3. Assembler treats any ffmpeg stderr line at -v error as failure (rc 0 is not proof).
4. Known-bads: truncated PNG > 1 kB, bad CRC, missing IEND, wrong dims → not done; selftest proves each.
5. Doc fix: object limit is p99.9 of Unit 1 per-frame jumps, not "largest"/"bigger than any he has seen" (max was
   108.3 px per preview image in U1; say p99.9).

## Flags (not redo)
- Integration with evaluated-identical reuse (RENDER-ROUTE): copied frames must be written before remaining() runs.
- Unit 2 "Line | Datum" 430 px in 2 frames at 0:50.3 — inventory check, not this job.
