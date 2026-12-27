# DAILY-U3-C5 — assembled, BLOCKED at film_gate delivery (stale compare records after re-pin)

Not code-done. Nothing copied to `~/workspace/your_files/unit3-c5/` (empty), nothing sent
to Hadi, `dailies.json` not logged. Job left `running` for Ravi's decision.

## Assembled (work/daily-u3-c5/, same method as daily-u3-c4)

- `Unit-03-C5-draft.mp4` — frames 2949–3461, 513 frames, 17.1 s, 512×288 step 3/40%/samples 1,
  blend `1704572d…` (applied photo blend), SHA-256
  `b31cc73c7bb68694d71bc195da8362eadf235b7ce49381ee0154b36e81461127` (assemble-c05.log).
- `Units-01-02-03C1C2C3C4C5-joined-draft.mp4` — 7,565 frames
  (1356 + 2748 + 842 + 460 + 886 + 760 + 513), 252.167 s, SHA-256
  `e3131006f2a956ea5bfd6b9612ee7165dd054d3817d261bc1491b55702df3f03` (assemble-joined.log).
  Parts: locked Unit 1 `8d5556fb…`, locked Unit 2 `2f53ecb3…`, C1 `ccc32ec1…` / C2
  `21ca62df…` / C3 `f51ef021…` (work/daily-u3-c3 assemblies), C4 `1c7c1053…`
  (work/daily-u3-c4), C5 above.
- Joined audio `unit3-build/audio/units-01-03c1c2c3c4c5-joined.wav` (build_joined_c5_audio.py,
  NU3=3461 asserted before running; unfaded Units 1–2 mix + u3-gen.wav sample-exact to frame
  3461, raised-cosine fade on music stem only over last 99,216 samples, voice untouched):
  12,104,000 samples = 7,565 frames, identical to full joined before fade, voice residual
  2.98e-08, PASS (joined-audio-proof.json, joined-audio.log). SHA-256 `82617917…`.
- `Unit-03-C5-still-f2968.png` — 1280×720, frame 2968 (chunk_stills choice: 134 settled
  labels/lines, camera still; still-pick.log), rendered from
  `unit3-build/Picture-03-GEN-c05.blend` under blender.lock via the exact chunk_stills
  command (still-cmd.sh, still2968.log), SHA-256 `bd0e7da9…`. Viewed: tray map with boat
  word cards, overlapping canoe/kayak and houseboat/speedboat arrow pairs visible, axis
  words SMALLER/SIZE, no Z spindle.

## Flags for Hadi (carried openly, not decided here)

1. Q4 overlapping arrows (~1:48 into Unit 3, this chunk): built as spec declares — static
   overlap shrink canoe/kayak ×0.826, houseboat/speedboat ×0.627 (recommendation A, even
   shrink). Hadi judges from the draft (source: work/u3-gen-c5/README.md).
2. Fleet threads: Fleet | Houseboat drawn from f3246, Fleet | Speedboat from f3274, while
   their leader threads and all 12 word labels stay. Threads kept as built; keep/drop for
   3246–3643 is Hadi's judgment.
3. The joined film also carries C4's classified unit-gate FAIL (19 class B + 5 class C,
   judgment pending-hadi) exactly as delivered in DAILY-U3-C4.

C5 film checks on record: draft-frames PASS, every-frame-compare PASS, unit-gate PASS
(G11 clear), photo-apply PASS (draft/u3/c05/film-checks.json).

## Blocker (measured, both attempts logged)

`U3-COMPARE-EPISODE-AXIS` edited `unit3-build/compare_gen_u3.py`
(`e60ccf72…` → `daad52b4…`) and re-pinned all chunk pins c01–c05 + unit pin through
`draft/pin_compare.py --write` while this job ran (compare review since verdict
"right way", job done). Every chunk's recorded `every-frame-compare` PASS still binds the
OLD pin/script, so delivery refuses by name. Attempt 1 (deliver-c05.log) and the one
bounded-wait retry after the compare review passed (deliver-c05-retry.log) both rc 4:

    DELIVERY REFUSED BY FILM GATE: u3 c05: required film check every-frame-compare is not
    film_gate own run on this chunk (recorded under another compare pin (pin changed
    since): rerun)

Per brief this worker did not hand-edit a pin and did not re-record a check. The joined
delivery would refuse the same way on c01–c05 (all records predate the re-pin).

## Unblock (registered for Ravi)

`U3-RERECORD-COMPARE-C01C05` (scheduled, video): re-record `every-frame-compare` for
c01–c05 under the new reviewed pin via `draft/film_gate.py record u3 cNN
every-frame-compare` (no caller command), then this job delivers chunk + joined through
film_gate, copies the still, runs verify.py, registers REV-DAILY-U3-C5 and marks code-done
structured. Assembly above needs no redo: reports bind the assembled MP4 SHAs.

Hostile probe: bogus delivery report refused by name rc 4, nothing copied (probe.log).
verify.py is written for the delivered files and runs after delivery.
