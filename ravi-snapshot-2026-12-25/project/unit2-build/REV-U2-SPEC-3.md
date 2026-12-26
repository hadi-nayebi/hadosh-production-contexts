# REV-U2-SPEC-3 — verdict: right way

Review 2026-12-25 06:02–06:04 EST. No Blender/ffmpeg/full CI; probe under
cpu.lock nice 15 (scratch/rev-u2-spec-3/probe.py). Scope = the finite
REV-U2-SPEC-2 redo list.

## What holds (independently probed)
- Live spec: validate_spec problems [] against dump-FIX1 + keys-FIX1 + audio
  proof; counts 1,591 = 1,223 kept + 297 Clear + 71 leftover.
- Group set equality both ways: deleting EACH of the 6 assets groups in turn
  FAILs with the missing group named; inventing a group FAILs (extra named);
  renaming a group FAILs (missing + extra); deleting the whole `groups` key
  FAILs. Other layout groups accounted by name exactly
  (static_set / rigged_assets:dictionary / unit_camera).
- Builder inputs vs declared values (extract_spec.py): perturbing
  render.preset, render.layer, assets.library, assets.procedural,
  assets.layer, assets.dictionary.library, or deleting assets.dictionary
  all FAIL. Declared values match extract_spec.py layer 2 / render layer 0.
- Round-trip proof re-proven by builder: proof/roundtrip.json job
  U2-SPEC-3+U2-DISSOLVE, verdict PASS, 697 channels worst 0.363× tol,
  composition 3.63e-6, presence 0 bad, fade opacity diff 2.03e-07,
  completeness problems [], known-bads string includes each assets group.

## Flag (no redo; outside the finite redo list)
- validate_spec does not compare per-group `collection` / `animated`, which
  kit/build_unit.py L2_assets consumes (link_collection name, override vs
  plain link): perturbing either PASSes my probe. Live values are correct
  (collection = 'U2 | ' + group suffix for all 6; animated lists match
  extract_spec.py derivation), and a wrong collection fails loudly at link
  time in the build session. Cheap hardening for the next spec/assets job:
  assert collection derivation and animated set in validate_spec. The
  docstring phrase "builder links/renders/builds from exactly those fields"
  overstates until then.
