# DAILY-U3-C6-CHUNK — C6 chunk alone delivered through film_gate

Chunk only, per Hadi Dec 25 21:46 (chunk sent once its film checks pass, joined
follows). Joined film NOT built: c01–c05 mid-rebind, stale pins; joined stays
with DAILY-U3-C6. Delivered C5 files and c01–c05 pins/manifests/draft folders
untouched. Nothing sent to Hadi; Ravi sends and logs dailies.json after review.

## Delivered (~/workspace/your_files/unit3-c6/)

- `Unit-03-C6-draft.mp4` — frames 3462–4084, 623 frames, 20.766667 s,
  512×288 step 3/40%/samples 1 (209 draft frames held 3× to 30 fps), blend
  `fdbc8d35…`, SHA-256
  `2093c8fb83426b5134a9fad195a5d3e8b97bf4306f6578ac43ec47e17cd05ea3`
  (assemble-c06.log, verify.log). Audio: exact chunk window of
  `unit3-build/audio/u3-gen.wav` (`0afb0d8d…`), video_s == audio_s.
- `Unit-03-C6-still-f3960.png` — 1280×720, frame 3960 (chunk_stills choice:
  134 settled labels/lines, camera still; still-pick.log), rendered from
  `unit3-build/Picture-03-GEN-c06.blend` under blender.lock (queued behind
  rebind redraws) via the exact chunk_stills command (still3960.log),
  SHA-256 `c19ebb42b7c707d4a0fe82a2d7fbb21590336dae5dbfa1917ddfb38b5abaa631`.
  Viewed: tray map, 12 boat word cards, carrack + houseboat leader threads,
  [6, 2] readout, EARLIER/RECENT/SIZE/SMALLER axis words, no Z spindle.

## Method (same as DAILY-U3-C5 chunk)

- from PROJ `python3 draft/chunk_stills.py --unit 3 --dump unit3-build/dump-gen-c06/gen --blend unit3-build/Picture-03-GEN-c06.blend --chunk U3-C6` (still-pick.log; first attempt `--unit u3` refused by argparse, rc 2, no output)
- from PROJ `python3 draft/assemble_draft.py chunk --unit u3 --chunk c06 --frames 4084 --wav unit3-build/audio/u3-gen.wav --blend unit3-build/Picture-03-GEN-c06.blend --step 3 --percent 40 --samples 1 --out work/daily-u3-c6-chunk/Unit-03-C6-draft.mp4` under `render-slot/cpulock --job DAILY-U3-C6-CHUNK -- nice -n 15` (assemble-c06.log, DRAFT OK)
- still: `python3 draft/film_gate.py still u3 U3-C6` then Blender f3960 under `flock render-slot/blender.lock` (still3960.log)
- delivery only through from PROJ `python3 draft/film_gate.py deliver work/daily-u3-c6-chunk/Unit-03-C6-draft.mp4.report.json ~/workspace/your_files/unit3-c6/Unit-03-C6-draft.mp4` under cpulock (deliver-c06.log: FILM GATE OK, 1 chunk PASS draft-frames + every-frame-compare, copied sha256 2093c8fb8342); still copied beside it
- verify: from PROJ `python3 work/daily-u3-c6-chunk/verify.py` under cpulock (verify.log PASS: 623 frames counted, delivered SHA == report SHA, audio == video duration, still 1280×720, c06 checks PASS)

## Film checks on record (draft/u3/c06/film-checks.json)

draft-frames PASS, every-frame-compare PASS (fails 0, frames 3432–4084, bead
judged 26), unit-gate PASS (G11 card clearance clear). Cards clear per
U3-CARD-CLEARANCE-C6 (0 hit pairs). Reviews REV-U3-GEN-C6 and
REV-U3-BEAD-ON-ARROW right way.

## Flags for Hadi (carried openly, not decided here)

1. Fleet threads: Fleet Houseboat/Speedboat shapes drawn to f3643, gone f3644,
   while their leader threads and all 12 word labels stay through C6. Threads
   kept as built; keep/drop is Hadi's judgment (also in C5).
2. Q4 overlapping arrows was C5 (~1:48 into Unit 3); nothing new in C6.
3. C4 card judgment (19 class B + 5 class C) unchanged, still Hadi's; C6 cards
   clear, no B/C from C6.

## Hostile probe

Bogus delivery report (probe/bogus.mp4.report.json, no assembled MP4) refused
by name rc 4, nothing copied (probe.log).

## Named limits

- Joined film not in this delivery by design; DAILY-U3-C6 after rebinds.
- cpulock queues dominated wall time (still-pick first attempt waited 115.3 s,
  deliver waited 105.9 s behind sibling suites/rebinds).
