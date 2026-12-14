# C3-MIGRATE-U08 report (row 53007, 2026-12-14 17:13 EST, dispatcher worker)

## STATS
- Built ONE compartments/3 unit-08 file (B079.1-B082.8, 15 beats, 13 voiced + 2 silent holds),
  sha256 cf51a511524b05da886a693b1ee6dbfdf2e9e8b353a2aa13e49f2bd3849e57f4, at
  work/c3-staging/system/scenes/section-zero/unit-08.json and plans/context/compartments/unit-08.json.
- Check 1 compartments_core exit 0; check 3 scene_load exit 0 (MAPPED 87.1428, background segments 1,
  SWAP moved camera.key:1 / stayed camera.key:0, IDENTITY ok); check 5 config already points at staging path.
- Check 2 identity: max |dt| = 0.000000 s vs staging pristine (timing windows + pause_after chain);
  max |dt| = 0.700000 s vs live/legacy unit-08 (two staging pause_after_s 0.35 preserved).
  Full table work/53007/identity.txt, copied into plans/jobs/ctx/53007.md.
- Check 4 deferred: no compartments/3 root yet (C3-ROOT row 53289 pending); b076-080.json shared
  with unit-07 beats B078/B081/B082/B079.
- Staged only: stage_writer enqueue 1797286367443-C3-MIGRATE-U08, 1 file, based 0 (new file).

## CLAIMS
- Row 53007 flipped claimed -> done-unreviewed with reviewer question (checks 1/3/5 pass,
  2 exact vs staging / 0.7 s vs live explained, 4 blocked on C3-ROOT 53289).
- Words inline in every voiced beat; C27 fixes transcript-true (ChatGPT merge, twelve/thousand).
- Background computer-void once at unit level; no music in unit file; live branch untouched.
