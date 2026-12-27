# DAILY-U3-C4 — Unit 3 chunk C4 + joined through C4, assembled and gate-delivered

Files in `~/workspace/your_files/unit3-c4/` (Ravi sends + logs dailies.json after review;
not sent by this worker):

- `Unit-03-C4-draft.mp4` — frames 2189–2948, 760 frames, 25.333 s, 512×288 (step 3, 40%, samples 1),
  SHA-256 `1c7c1053091fa1d6fcc3504f55249448be405bff3708c75adc75cdb4d0558fd3`
- `Units-01-02-03C1C2C3C4-joined-draft.mp4` — 7,052 frames
  (1356 + 2748 + 842 + 460 + 886 + 760), 235.067 s,
  SHA-256 `d43e38749f8955470db3d259a9084aa858578ad9f25590999b96033d929668ea`
- `Unit-03-C4-still-f2774.png` — 1280×720 full-res still, frame 2774 (chunk_stills choice:
  124 settled labels/lines, camera still; card stage — 13 boat word cards, kept leader threads,
  axis words EARLIER/RECENT/SMALLER/SIZE, no Z spindle — viewed),
  SHA-256 `4f5197a8a761c3053e862b99f82747528f2150068632f34467d6f018732fe29c`

## Classified unit-gate FAIL — pending Hadi judgment (stated openly)

C4 film checks: `draft-frames` PASS, `every-frame-compare` PASS, `unit-gate` **FAIL** (G11 card
clearance). Delivery admitted only through the reviewed classification mechanism
(`U3-GATE-CLASSB-DELIVERY`, reviewed right way): `draft/u3/c04/gate-classification.json` covers
exactly the fresh failing+flagged pairs — **19 class B** (transient card fly-over overlaps,
settled gaps ≥21 px) **+ 5 class C** (clearance-only), **no class A**, classified by
`U3-CARD-CLEARANCE-C4`, reviewed by `REV-U3-CARD-CLEARANCE-C4`, judgment `pending-hadi`.
Both `film_gate.py deliver` runs printed the classified-FAIL line verbatim
(deliver-c04.log, deliver-joined.log):

    FILM GATE CLASSIFIED FAIL: u3 c04: unit-gate FAIL (G11) delivered for Hadi judgment:
    19 class B + 5 class C pairs classified by U3-CARD-CLEARANCE-C4, reviewed by
    REV-U3-CARD-CLEARANCE-C4; judgment pending-hadi

The fly-overs are Hadi's to judge in this draft; no layout fix was made and the FAIL was not
re-recorded or hidden.

## How

- C4 chunk assembled fresh from the c04 draft frames (assemble-c04.log, DRAFT OK 760 frames,
  blend `1c38fb7f…`).
- Joined audio `unit3-build/audio/units-01-03c1c2c3c4-joined.wav`
  (build_joined_c4_audio.py, same method as C2/C3: unfaded Units 1–2 mix + u3-gen.wav
  sample-exact to frame 2948, raised-cosine fade on music stem only over last 99,216 samples,
  voice untouched): 11,283,200 samples = 7,052 frames, identical to full joined before fade,
  voice residual 2.98e-08, verdict PASS (joined-audio-proof.json). NU3=2948 asserted in the
  script after the C3 sed-miss lesson (first sed left 2188; caught by grep, fixed by asserted
  replace before running).
- Joined assembly parts: locked Unit 1 GEN (`8d5556fb…`), locked Unit 2 preview (`2f53ecb3…`),
  C1 (`ccc32ec1…`) / C2 (`21ca62df…`) / C3 (`f51ef021…`) drafts from work/daily-u3-c3
  (byte-identical to their deliveries), C4 draft; audio = joined wav (assemble-joined.log).
- Delivery only through `draft/film_gate.py deliver`: C4 rc 0 (1 chunk PASS + classified FAIL
  line); joined rc 0 (4 chunks PASS, locked parts matched by SHA-256, classified FAIL line).
- Still frame picked by chunk_stills on the c04 GEN dump (still-pick.log: f2774), rendered from
  `unit3-build/Picture-03-GEN-c04.blend` under blender.lock via the exact chunk_stills command
  (still2774.log), copied to your_files.

## Proof

- from PROJ `python3 work/daily-u3-c4/verify.py` → verify.log: frame counts exact (760 / 7,052),
  audio = video duration both files, still 1280×720, classification B=19 C=5 judgment
  pending-hadi, film checks draft-frames/every-frame-compare PASS and unit-gate FAIL, verdict PASS.
- Story order: still f2774 viewed — card stage, no Z spindle, leader threads only at the
  many-label stage.

## Limits

- Draft quality only (step 3, 40%, samples 1); final renders queue after lock.
- The 19 class B fly-overs + 5 class C are delivered for Hadi's judgment, not approved;
  if he rejects them, the fix re-draws only chunk C4.
- Joined C1–C3 parts are the work/daily-u3-c3 assemblies (SHAs match their deliveries);
  they were not re-assembled in this job.
