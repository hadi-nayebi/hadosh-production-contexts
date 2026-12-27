# U3-C5-PHOTO-PREP — photograph capture preparation (research, no Blender, no spec edits)

Chunk C5 = frames 2949–3461. Evidence: `probe.py` / `probe.log` beside this file
(from PROJ: `render-slot/cpulock --job U3-C5-PHOTO-PREP -- nice -n 15 python3 work/u3-c5-photo-prep/probe.py`).

## What the photograph shows, and when (measured from v6 dump `unit3-build/dump-gen/v6`)

- Viewfinder `B033` drawn 2951–2970; `Flash` drawn 2965–2976.
- Shutter blades (children of Flash) enter the view at 2967, fully cover at 2970,
  clear again 2974. Derived capture frame = **2966**, the last unobstructed frame
  = the shutter firing instant (`check_photo_reexpose.derive_capture_frame`,
  re-run here: 2966; coverage table in probe.log). The old `exposure.py` peak
  frame 2972 is 61% blade-covered — known-bad, never use it.
- The print (`B033 | Photograph`, `Photo | Full frame/paper/rim`) is drawn
  2977–3046, after the shutter, on "keep that picture for later" (B033 take
  2961). Story order clean; the viewfinder appearing 10 frames before the take
  is audit U3-57, already Hadi's call — not re-opened here.
- The picture on the print must show the tray map as the viewer just saw it:
  all 12 `Map pin | *` objects are drawn at 2966 (first draws 2478–2567, all
  to 4084), at their true GEN positions.

## How v6 built it (the fault)

The print's image is `cam1385.png`, packed into its material in the props
library (`unit3-build/extract_u3_props.py`: "the packed B033 exposure image
rides its material; asserted packed"), rendered by the old fast compositor
from the old boat positions (SCREENSHOT-TRACE gap G2, screenshot #15 class).
GEN moves boats to true XY and renders Cycles, so the packed picture would
disagree with the 3D tray behind it. `print-world` intended difference only
moves the print into world space; it does not change the picture.

## What GEN already has (done and reviewed)

- `unit3-build/photo_reexpose.py` (U3-PHOTO-REEXPOSE + redo, both reviewed
  right way): run inside Blender on a GEN blend whose range covers 2966.
  Hides the whole camera rig structurally (Flash / B033 / B033 | Photograph +
  children_recursive, keyed hide_render muted in memory, evaluated visibility
  asserted after final frame jump), renders `B033-exposure-final.png`
  (1280×720, kit Cycles preset) and `B033-exposure-draft.png` (512×288,
  samples 1), writes `manifest.json` binding blend SHA, capture frame +
  derivation, camera, pin world positions, image SHAs. Never saves the blend.
  Refuses by name: capture frame ≠ derived, frame outside scene range, print
  parented, pin hidden/non-finite, rig member still visible.
- `unit3-build/check_photo_reexpose.py`: plain-Python judge — capture frame
  re-derived from v6 blade motion, rig fully hidden in manifest, every pin
  projected through the manifest camera vs the GEN dump pin at 2966 ≤ 2 px,
  image/blend SHAs match. Refuses if the GEN dump does not cover 2966.

## The missing piece (blocker for C5 draft)

**No apply step exists.** Nothing in `kit/` or `unit3-build/spec/` replaces
the packed library image with the re-exposed one (grep: no image-swap route;
`assets.json` carries no image entry; the exposure PNGs are written to
`work/u3-photo-reexpose/` and consumed by nothing). Building C5 today would
draft the old cam1385 picture.

Sequencing constraint: the exposure must be rendered from a GEN blend that
evaluates frame 2966 — that is the C5 chunk blend itself (C4 ends 2948).
So the order inside the C5 job is: build C5 GEN blend → dump GEN (covers
2966) → re-expose → check → apply → rebuild/redraw C5 draft. The apply route
must be decided before that, because the two options cost differently:

1. **Swap the packed image in `unit3-build/assets/u3_props.blend`** — simplest,
   but the library SHA changes, which stales every chunk manifest that binds
   it (c01–c04 redraw/re-record, the same cost just paid for draft_core.py).
2. **Spec/kit image override scoped to C5+** — a spec entry naming the
   exposure source (GEN blend SHA + frame + camera, per SCREENSHOT-TRACE G2)
   and a kit layer that points the Photo material's image node at the
   exposure file at build time. Library untouched; earlier chunks unaffected.
   Draft builds use the draft exposure, final queue the final exposure —
   the spec entry must say which, by render kind.

Option 2 is the objectively correct one: the photo only exists from C5 on,
and option 1 re-stales four reviewed chunks for a picture none of them shows.

## Follow-up registered

`U3-PHOTO-APPLY` (video build): spec entry + kit image-override layer +
known-bads (wrong-frame exposure refused by manifest SHA/frame binding;
old packed image still showing must fail a check; draft/final exposure
selection by render kind), dry-run C5 range, before `U3-GEN-C5` draft.
The C5 builder then runs re-expose + check + apply in the order above.

## Named limits

- No Blender session run (C4/redraw own the queue); exposure render time
  unmeasured — one 1280×720 Cycles frame at preset samples plus one draft
  frame, inside the C5 build session.
- Pin projection ≤2 px is judged by check_photo_reexpose against the GEN
  dump; that dump does not exist until C5 builds.
