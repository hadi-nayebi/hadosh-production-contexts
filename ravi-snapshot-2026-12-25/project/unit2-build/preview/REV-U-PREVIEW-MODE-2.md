# REV-U-PREVIEW-MODE-2 (Dec 25 2026 05:33–05:35 EST) — verdict: SHORTCUT (narrow)

## Holds (re-run by reviewer, each under cpu.lock nice 15)
- selftest_preview.py: PASS, 0 failures (every truncation length, every byte flip, wrong dims, no IEND, trailing
  bytes, 0-byte, quarantine, reuse, n=1..300 property).
- tests/probe_ffmpeg_preview.py (real ffmpeg): N=20 → 20, N=21 → 21, truncated frame → run_preview raised
  (ffmpeg rc 0 + "chunk too big"), as claimed.
- Items 1–5 of REV-U-PREVIEW-MODE done: CRC/IEND/IHDR-first/dims, quarantine to _damaged/ before the no-overwrite
  resume, any stderr line or frame-count mismatch fails, doc says p99.9 (54.2 px), not "largest".
- Damaged reuse source is never copied (apply_reuse copies only from a png_check-valid source) — probe OK.
- Data after IEND (e.g. extra IDAT) → "bytes after IEND" — probe OK.

## Defect 1 — "done" checks dims but not the rest of IHDR
Probe `scratch/rev-preview-2/probe.py` (real Unit 1 frame f_0001.png; IHDR = 1280×720, **bit depth 8, colour type 6
RGBA, interlace 0**), chunk CRCs recomputed so only the field differs. Judged DONE (false pass):
RGB 8-bit, RGBA 16-bit, grey, palette, interlaced; also no IDAT at all (IHDR + tEXt padding + IEND, spec requires
≥1 IDAT), APNG acTL, a second IHDR.
- Why it matters: the reason to check dims is "frame from the wrong render settings" (preset drift between pass A
  and pass B, a re-admitted session with another output format). Bit depth/colour type are the same class and in the
  same 13 bytes already parsed. A 16-bit or RGB frame would be judged done, never re-rendered, and mixed into the
  final; ffmpeg converts silently, and assemble_u1 only checks PIL mode in ('RGB','RGBA') — 16-bit and RGB pass there
  too. So nothing downstream catches it.
- Practice: render QC validates output against the expected output settings (resolution AND format/bit depth),
  not just "is it a PNG" (W3C REC-PNG §11.2.2 IHDR fields; §5.6 chunk ordering: exactly one IHDR first, ≥1 IDAT,
  consecutive IDATs, IEND last; Deadline/render-farm "check output" compares against job output settings).

## Defect 2 — reuse copies for sources rendered in this run are never applied before preview/final
Probe (n=8, reuse {3: 2}): `remaining` copies, lists [2,4,6,8]; after those render, preview_ready = False,
missing [3], until apply_reuse runs again. The `ready` CLI does not apply reuse; PREVIEW-METHOD only says copy
*before* listing. Fail-closed (no false pass), but with Unit 2's planned evaluated-identical reuse (~1/3 of frames)
pass A would end with the preview refused and the final ~1,000 frames short until someone reruns `remaining`.
The flag in REV-U-PREVIEW-MODE asked for copies "before remaining() runs"; the redo covered only sources that
already exist.

## Out of scope, not defects
zlib stream corruption with a valid CRC (not produced by a killed write; needs decode); taste of 15 fps.

## Right way (redo U-PREVIEW-MODE-3)
1. png_check compares the whole IHDR to the expected render output (w, h, bit depth, colour type, compression 0,
   filter 0, interlace 0), taken from a reference frame or the preset (Unit 1/2 = 1280×720, 8-bit, RGBA, 0,0,0);
   enforces chunk order: exactly one IHDR first, ≥1 IDAT, IDATs consecutive, IEND last, no acTL/fcTL/fdAT.
   Known-bads = each probe case above.
2. Reuse is applied after every pass, not only at resume: `ready` (and a `after-pass` step the render command calls
   after pass A and after pass B) runs quarantine + apply_reuse first; preview/final readiness counts copied frames.
   Test: reuse {odd dst: even src} and {even dst: even src} → preview ready after pass A render with no manual rerun;
   final complete after pass B.
3. Doc: PREVIEW-METHOD states the run sequence (resume → pass A → after-pass → preview → pass B → after-pass → final).
