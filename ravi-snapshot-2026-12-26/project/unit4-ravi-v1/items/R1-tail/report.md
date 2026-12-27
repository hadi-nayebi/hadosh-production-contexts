# R1 — Unit 4 tail splice prep (build worker, Dec 23 2026)

Fixes independent-review Fail 1 by splicing Cut 16 local 1796–1908 into
out 1816–1928. Nothing published; `deliver/`, scene and other items
untouched. All work in `unit4-ravi-v1/items/R1-tail/`.

## Script

`items/R1-tail/splice_tail.py` — usage:

```
python3 splice_tail.py CANDIDATE.mp4 OUTPUT.mp4 AUDIO.wav [--film CUT16.mp4]
```

- Candidate must be exactly 1928 frames, 1280×720, yuv420p, 30 fps
  (asserted via ffprobe).
- Out 1–1815: **stream-copied** from the candidate, so decoded frames are
  identical to the candidate's (a whole-file re-encode like
  `assemble_u4v1.py` would not preserve that).
- Out 1816–1928: Cut 16 local 1796–1908 (film 0-based 10044–10156, since
  local 1 = film frame 8250 1-based), decoded to raw **yuv420p** (no RGB
  round-trip, as in `assemble_u4v1.py`) and re-encoded with the kit preset
  (libx264 CRF 15, medium, yuv420p, 30 fps, threads 2), starting on an IDR.
- Head+tail joined by concat-demuxer stream copy; supplied audio muxed as
  AAC 256 kb/s, 48 kHz (kit preset) with faststart. Temp files are created
  beside the output and removed.

Coordinator reuse on the final candidate: run the command above with the
final candidate path, the chosen output path, and the final audio wav
(`--film` only if the Cut 16 film path differs). Runtime ≈47 s, mostly
decoding the Cut 16 film up to frame 10156. Then re-verify (below;
`verify.py` path constants at its top point at the current deliver /
test-splice / Unit 5 v1 — update CAND/TEST if reusing on the final).

## Test splice

`items/R1-tail/test-splice.mp4` (14,642,450 bytes) built from current
`deliver/Unit-04-Ravi-v1.mp4` with existing `work/audio/u4-v1.wav`.
Video h264 1280×720 yuv420p 30 fps, 1928 frames; audio AAC, both streams
64.266667 s.

## Verification (`items/R1-tail/verify.py`, decoded frames)

Metric definitions match the review's (its Cut 16 1795→1796 step
reproduces exactly): step = mean absolute per-channel RGB difference,
px>30 = pixels with any channel difference >30; mean = per-pixel RGB
mean; origin dot = pixels with R+G+B >600.

| Check | Result | Expected |
|---|---|---|
| Test frame count | **1928** | 1928 |
| Frames 1–1815 vs candidate (raw yuv420p sha256) | **1815/1815 identical** | identical |
| Tail 1816–1928 vs Cut 16 local 1796–1908 | 113 frames; mean \|Y diff\| avg **0.5523**, max **1.0022** (out 1857); Y-identical 0/113 (CRF 15 re-encode of the tail) | match |
| Last frame mean | **31.4592** (Cut 16 last: 31.4589) | ~31.46 |
| Last frame origin dot px >600 | **364** (Cut 16 last: 359) | ~359 |
| Seam out 1815→1816 | **2.5049 mean / 5,116 px>30** | vs Cut 16 own below |
| Cut 16 own local 1795→1796 | **2.1760 / 4,572** | 2.18 / 4,572 |
| Join out 1928 → Unit 5 v1 first frame | **1.5026 / 302** | ~1.50 / 290 |
| Cut 16 last → Unit 5 v1 first (reference) | 1.5008 / 288 | 1.50 / 290 |

Seam note: 2.50/5,116 vs Cut 16's own 2.18/4,572 — same magnitude (the
dive's own motion), consistent with the review's measurement of this seam
(2.41/5,056 before the tail re-encode). The 4→5 join is back to Cut 16's
own step, so Fail 1 is closed by this splice.

## Also produced

- `items/R1-tail/note.md` — draft CHANGES-LOG warning text on the
  `film.py` backdrop mapping (rendered f ≥ 1788 needs backdrop f+8 after
  the C8 pull, including complete-backdrop f ≥ 1859). `film.py` itself
  not edited.

## Timing

- Edit/build: ~3 min (script + test splice; splice run itself 46.6 s).
- Verify: ~6 min wall (two full `verify.py` passes (2m07, 2m38), one
  interrupted by a service restart and re-run, plus metric calibration
  against the review's numbers). Single verify pass ≈2–2.5 min.
