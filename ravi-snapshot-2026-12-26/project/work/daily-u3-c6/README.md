# DAILY-U3-C6 — joined Units 1–2 + Unit 3 C1–C6 delivered through film_gate

All five rebinds (c01–c05) and their reviews right way; C6 chunk + still were
already delivered alone by DAILY-U3-C6-CHUNK and stay frozen. This job adds the
joined film beside them. Nothing sent to Hadi; Ravi sends and logs dailies.json
after the delivery review.

## Delivered (~/workspace/your_files/unit3-c6/)

- `Units-01-02-03-joined-draft.mp4` — 8,188 frames (1356 + 2748 + 4084),
  272.933 s, 512×288 draft parts, SHA-256
  `e34c02b5590f723f2b91666c3cf5bcd16ee88307309f14262eb293ebb7d7d620`
  (assemble-joined.log, verify.log). Parts: locked Unit 1 `8d5556fb…`, locked
  Unit 2 preview `2f53ecb3…`, then C1–C6 chunk assemblies below. Audio
  `unit3-build/audio/units-01-03-joined.wav` `50c774a6…`, proven sample-exact
  (Units 1–2 film mix + u3-gen.wav, 13,100,800 samples, 0 differing samples;
  joined-audio.log).
- Already there, frozen, SHA-verified unchanged: `Unit-03-C6-draft.mp4`
  `2093c8fb…` (623 frames), `Unit-03-C6-still-f3960.png` `c19ebb42…`.
  Delivered C5 files also SHA-verified unchanged (verify.log).

## Method

- Chunk parts re-assembled from the rebound drafts (work/daily-u3-c6/):
  from PROJ `python3 draft/assemble_draft.py chunk --unit u3 --chunk c0N --frames 4084 --wav unit3-build/audio/u3-gen.wav --blend unit3-build/Picture-03-GEN-c0N.blend --step 3 --percent 40 --samples 1 --out work/daily-u3-c6/Unit-03-CN-draft.mp4`
  under `render-slot/cpulock --job DAILY-U3-C6 -- nice -n 15`, N=1..5
  (assemble-c01..c05.log). Every re-assembled chunk is byte-identical to the
  chunk assembly Hadi already has (C1 `ccc32ec1…`, C2 `21ca62df…`,
  C3 `f51ef021…`, C4 `1c7c1053…`, C5 `b31cc73c…`): the bead is undrawn in
  c01–c05, so the rebind changed provenance, not a pixel. C6 part is the
  DAILY-U3-C6-CHUNK assembly `2093c8fb…` (blend `fdbc8d35…`, current).
- Joined audio proof: from PROJ `~/workspace/tools/audioenv/bin/python3 work/daily-u3-c6/check_joined_audio.py`
  under cpulock (joined-audio.log PASS).
- Joined assembly: from PROJ `python3 draft/assemble_draft.py joined --parts unit1-final/out/Unit-01-GEN.mp4 ~/workspace/your_files/unit2-gen/Unit-02-GEN-preview.mp4 work/daily-u3-c6/Unit-03-C1-draft.mp4 work/daily-u3-c6/Unit-03-C2-draft.mp4 work/daily-u3-c6/Unit-03-C3-draft.mp4 work/daily-u3-c6/Unit-03-C4-draft.mp4 work/daily-u3-c6/Unit-03-C5-draft.mp4 work/daily-u3-c6-chunk/Unit-03-C6-draft.mp4 --audio unit3-build/audio/units-01-03-joined.wav --out work/daily-u3-c6/Units-01-02-03-joined-draft.mp4`
  under cpulock (assemble-joined.log, DRAFT OK 8188 frames).
- Delivery only through from PROJ `python3 draft/film_gate.py deliver work/daily-u3-c6/Units-01-02-03-joined-draft.mp4.report.json ~/workspace/your_files/unit3-c6/Units-01-02-03-joined-draft.mp4`
  under cpulock (deliver-joined.log: FILM GATE OK, 6 chunks PASS draft-frames +
  every-frame-compare on current manifests/pins, locked parts matched by
  SHA-256; FILM GATE CLASSIFIED FAIL line for c04, below).
- Verify: from PROJ `python3 work/daily-u3-c6/verify.py` under cpulock
  (verify.log PASS: 8188 frames counted, delivered SHA == report SHA,
  audio == video duration, frozen delivered SHAs unchanged, rebound chunk
  assemblies == delivered, required checks PASS c01–c06, c04 classification
  19B+5C judgment pending-hadi).

## Flags for Hadi (carried openly, not decided here)

1. C4 card fly-overs: unit-gate FAIL G11 only, classified 19 class B + 5
   class C, class A 0, judgment pending-hadi — carried by film_gate as a
   classified fail, never re-recorded PASS.
2. Q4 overlapping arrows (~1:48 into Unit 3, C5): even shrink as built;
   Hadi judges from the film.
3. Fleet threads: houseboat/speedboat shapes return while threads + labels
   stay (C5–C6); keep/drop is Hadi's judgment.

## Hostile probe

Bogus delivery report (probe/bogus.mp4.report.json, assembled MP4 missing)
refused by name rc 4, nothing copied (probe.log).

## Named limits

- Joined parts are draft resolution (512×288) except locked Units 1–2, per
  render policy until lock; line/label quality judged on the per-chunk
  full-res stills already delivered.
- No new still in this job: the C6 still f3960 was delivered with the chunk.
