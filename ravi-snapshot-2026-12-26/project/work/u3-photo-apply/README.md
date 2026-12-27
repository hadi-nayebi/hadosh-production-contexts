# U3-PHOTO-APPLY — apply the re-exposed B033 photograph (build, no Blender session)

Option 2 from `work/u3-c5-photo-prep/README.md`: spec entry + kit image
override scoped to the print, library untouched. c01–c04 manifests/pins do
not stale: chunk manifests bind blend + libraries + draft scripts +
render_preset (verified in `draft/u3/c04/manifest.json`), none of which this
job edits; library SHA after the job is still `22a5d50d…` (command below).

## What was built

- `unit3-build/spec/photo.json` — the declaration: material
  `B033 | Photograph`, surface `Photo | Full frame` (the only object carrying
  that material; paper/rim carry Inlay materials, read from
  `spec/layout.json`), capture frame 2966 with its derivation source named,
  exposure dir/manifest, draft/final image names and resolutions.
- `kit/photo_apply.py` — pure validation core + Blender apply + plain-Python
  judge:
  - `apply` (inside Blender, on the built GEN blend): validates spec +
    exposure manifest against live bytes (capture frame, source blend SHA,
    kind image path/resolution/SHA), finds the declared surface/material
    exactly once, refuses zero/several distinct image nodes, makes a local
    copy of the linked material (library untouched), points its image node
    at the exposure, packs it, asserts the swap, saves, writes
    `<blend>.photo-apply.json` binding spec/manifest/image/blend SHAs, kind,
    old image name.
  - `check` (plain Python, record beside the draft): re-checks every binding
    against live bytes. Missing record FAILs by name ("the old packed
    picture may still be showing"); wrong kind, changed blend/manifest/image
    all FAIL by name.
- `kit/test_photo_apply.py` — honest draft+final paths on temp files with a
  fake bpy, plus known-bads. Registered in `kit/ci.py` CHECKS as film-tier
  `photo-apply` (one added row; pre-edit copy `ci.py.pre` beside this file).

## Deviation from the brief's wording, with reason

The brief said "kit layer … at build time". The exposure is rendered FROM
the C5 blend, so that blend must exist before apply; a build-time layer
refusing a missing exposure deadlocks the first C5 build, and one keeping
the packed picture drafts the old image. Apply-after-build is the prep
report's own sequence (build → dump → re-expose → check → apply → redraw),
and delivery is guarded by the `check` record. C5 builder order stands;
record the check beside the C5 draft (`film_gate.py record u3 c05
photo-apply -- python3 kit/photo_apply.py check --spec
unit3-build/spec/photo.json --kind draft --blend <C5 blend>`).
Final queue: apply `--kind final` to the final blend before rendering
(a draft-applied blend refuses a second apply: the manifest binds the
pre-apply blend SHA — build the final blend fresh, as finals do).

## Proof (logs beside this file)

- from PROJ `render-slot/cpulock --job U3-PHOTO-APPLY -- nice -n 15 python3 kit/test_photo_apply.py`
  — 34 PASS lines, FAILURES none (`test.log`, re-run before code-done).
- from PROJ `python3 kit/photo_apply.py check --spec unit3-build/spec/photo.json --kind draft --blend unit3-build/Picture-03-GEN-c04.blend`
  — FAIL by name, no record (the known-bad, live).
- from PROJ `render-slot/cpulock --job U3-PHOTO-APPLY -- nice -n 15 python3 kit/dryrun_build.py unit3-build/spec --range 2949-3461`
  — rc 0 (`dryrun-c5.log`); `--range 1-842` rc 0 (`dryrun-c1.log`): the new
  spec file breaks neither the C5 nor an earlier chunk scope.
- Blender's python3.11 parses `kit/photo_apply.py`, `kit/test_photo_apply.py`,
  `kit/ci.py` (CI-CLOSURE-PY311).
- from PROJ `sha256sum unit3-build/assets/u3_props.blend` — `22a5d50d…`,
  unchanged.

## Named limits

- No Blender session run (redraw owns the queue): the apply path is proven
  against a fake bpy with the real validation core; the first real run is
  the C5 builder's, and every unproven shape (node count, slot link, mesh
  linkage) refuses by name rather than guessing. `Photo | Full frame` mesh
  data reads `lib: local` in layout.json, so the DATA-slot assignment path
  is the expected one; if the built blend differs, apply refuses naming it.
- The local material copy may be named `B033 | Photograph.001` (the linked
  original keeps the name); the record carries `applied_material` and the
  checker accepts exactly that shape.
- `check` judges the record + live bytes, not pixels; pixel judgement of
  the exposure itself is `check_photo_reexpose.py` (already reviewed).
