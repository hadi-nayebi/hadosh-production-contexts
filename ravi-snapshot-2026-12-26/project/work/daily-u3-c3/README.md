# DAILY-U3-C3 — Unit 3 chunk C3 + joined through C3, assembled and gate-delivered

Files in `~/workspace/your_files/unit3-c3/` (Ravi sends + logs dailies.json; not sent by this worker):

- `Unit-03-C3-draft.mp4` — frames 1303–2188, 886 frames, 29.533 s, 512×288 (step 3, 40%, samples 1),
  SHA-256 `f51ef0219e39e2032afc586f27f4278baacfbec6ea3aaf9d45efc9f5cd446833`
- `Units-01-02-03C1C2C3-joined-draft.mp4` — 6,292 frames (1356 + 2748 + 842 + 460 + 886), 209.733 s,
  SHA-256 `4aaa3c569569a431c41b386f6fc8609ac4121ac07435c2e4ab7ea9ddb6a4362d`
- `Unit-03-C3-still-f1944.png` — 1280×720 full-res still, frame 1944 (chunk_stills choice: 114 settled
  labels/lines, camera still; five boats canoe/kayak/galleon/runabout/yacht, arrows from hub, XY grid,
  no Z spindle, no leader lines — viewed),
  SHA-256 `8ff59ad3606c93448a5bb679ca5631d8ec64473e6880829fcb4d7a554e4e82ae`

## How

- Chunk drafts re-assembled fresh for c01/c02/c03 from the redrawn frames (assemble-c01/c02/c03.log);
  c01/c02 MP4 SHAs identical to the 02:28 delivery (`ccc32ec1…`, `21ca62df…`), so the redraw is
  byte-identical picture; fresh reports bind the current manifests for the joined gate.
- Joined audio `unit3-build/audio/units-01-03c1c2c3-joined.wav` (build_joined_c3_audio.py, same method
  as C2: unfaded Units 1–2 mix + u3-gen.wav sample-exact, raised-cosine fade on music stem only over
  last 99,216 samples, voice untouched): 10,067,200 samples = 6,292 frames, identical to full joined
  before fade, voice residual 2.97e-08, verdict PASS (joined-audio-proof.json).
  Note: first run of the adapted script still had NU3=1302 (sed miss) and wrote the old-length wav;
  caught by sample count, fixed, re-run — final proof above is the 6,292-frame file.
- Joined assembly parts: locked Unit 1 GEN (`8d5556fb…`), locked Unit 2 preview (`2f53ecb3…`),
  C1/C2/C3 drafts; audio = joined wav (assemble-joined.log).
- Delivery only through `draft/film_gate.py deliver`: C3 rc 0 (1 chunk PASS). Joined first refused
  rc 4 by name: `u3 c02: film check every-frame-compare-c02 PASS belongs to an older draft` — the stale
  extra record the repin review archived as non-blocking does block joined delivery. Re-recorded that
  extra check with its own recorded command (compare PASS 0 fails, frames 813–1330), then joined
  deliver rc 0: 3 chunks PASS, locked parts matched by SHA-256.
- Still rendered from `unit3-build/Picture-03-GEN-c03.blend` under blender.lock via the exact
  chunk_stills command (still1944.log), copied to your_files.

## Proof

- from PROJ `python3 work/daily-u3-c3/verify.py` → verify.log: frame counts exact (886 / 6,292),
  audio = video duration both files, still 1280×720, verdict PASS.
- Film checks c01/c02/c03: draft-frames / every-frame-compare / unit-gate PASS on current manifests
  (repin job; c02 extra compare re-recorded by this job).
- Story order: still f1944 viewed — no Z spindle, no leaders, five boat shapes with word labels.

## Limits

- Draft quality only (step 3, 40%, samples 1); final renders queue after lock.
- The stale-extra-record refusal is a film_gate behaviour worth a between-units look: a stale PASS
  extra check blocks delivery although the required checks are fresh (archive item from
  REV-U3-REPIN-C01-C02 said it would not block; it does). Worked around by honest re-record, not by
  editing records.
