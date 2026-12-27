# REV-U-PREVIEW-MODE-3 — review of U-PREVIEW-MODE-3

Reviewer: review worker (beddeab2), 2026-12-25 05:42–05:52 EST. Scope fixed by Ravi: the two defects of
REV-U-PREVIEW-MODE-2 and the finite rule list in `png_check_bytes`' docstring. Every command ran alone under
`flock render-slot/cpu.lock nice -n 15`; no Blender, no kit/ edits, no full CI.

## Verdict: RIGHT WAY

## Defect 1 (done = matches render output) — fixed
- `png_check_bytes` compares all 7 IHDR fields to EXPECT (1280x720, 8-bit, colour type 6, compression 0, filter 0,
  interlace 0), enforces chunk order (IHDR once and first, len 13; IDATs >=1 and consecutive; PLTE once before IDAT;
  IEND last and empty; unknown critical chunk and APNG acTL/fcTL/fdAT fail) and proves the IDAT stream complete
  (zlib eof, no tail, exact 720 x (1+1280x4) bytes, filter bytes 0..4).
- Self-test rerun: PASS, 0 failures (69 lines). Reviewer probe from round 2 rerun: every header/chunk case not
  done, control done.
- **Mutation test (each check disabled in a copy, self-test rerun):** 18 of 22 mutants killed. Survivors:
  F1 (size pre-filter — documented as fast filter only; every case it guards fails on F2/C1 anyway),
  C3 (non-letter chunk type), H0 first-chunk/length-13, O4 "PLTE only once".
  The code itself enforces all three: my crafted probe (`scratch/rev-preview-3/probe_extra.py`) with recomputed CRCs gives
  not done for a non-letter type chunk, tEXt before IHDR, IHDR length 14 and two PLTEs, and done for the control
  and a single legal PLTE. None of these shapes can come from a crashed or truncated render (they need valid CRCs
  on crafted chunks), so they are proven by this review, not false passes.
  Flag (no redo): copy those four probe cases into `selftest_preview.py` when Ravi wires it into kit CI, so the
  mutants die in CI too.
- Ignored list is safe for Blender output: Blender's 8-bit RGBA PNGs carry only eXIf/oFFs/pHYs/tEXt (live Unit 1
  frames, 1,356/1,356 done); ffmpeg decodes pixels without applying those. A spec-illegal tRNS on RGBA (libpng
  never writes it) would not slip silently: ffmpeg's PNG decoder rejects it, and `run_preview` fails on any error
  line. Pixel values are correctly left to the every-frame compare.
- Note: EXPECT is hard-coded, and `kit/render_preset.py` does not pin `image_settings.color_mode`/`color_depth`
  (Blender default RGBA 8). If a future preset changed format, every frame would read not done — fail-closed and
  loud, not a silent hole. No action required for Unit 2 (same kit preset as Unit 1).

## Defect 2 (copies after every pass) — fixed
- `after_pass()` = quarantine damaged → copy every reuse dst whose src is now done; CLI `after-pass`, `ready` and
  `remaining` all call it first. PREVIEW-METHOD.md run sequence: resume → pass A → after-pass → preview →
  pass B → after-pass → final.
- Self-test: {3:2}, {6:4} and mixed maps give preview ready after pass A and final complete after pass B with no
  manual rerun; damaged source never copied; reviewer's exact case passes through after_pass.
- Round-2 probe's reuse section still shows "needs a second apply_reuse" because it calls the raw copy function on
  purpose; the after_pass path covers it.

## Register
REV-U-PREVIEW-MODE-3 done; U-PREVIEW-MODE-3 review_verdicts right way; U-PREVIEW-MODE and -2 superseded by -3.
Ravi: add `selftest_preview.py` (with the four probe cases) to kit CI CHECKS, then rerun CI once before the next
Blender admission.

Sources: W3C PNG 3rd ed. §5.3, §5.6, §11.2.2, §11.2.4 (chunk layout, ordering, IHDR, tRNS rules); mutation testing
as test-adequacy check (standard practice: a test suite is adequate when disabling a rule makes a test fail).
