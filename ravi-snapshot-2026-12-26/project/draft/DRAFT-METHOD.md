# Draft renders until lock (Hadi, Dec 25 2026 15:28-15:29, request H143)

Hadi: until a unit is locked, every render is a fast **draft**. He watches drafts and locks units and chunks from
them. Final-quality renders happen only for locked units, queued until all video work is done (a faster machine
only with his yes). Checks, reviews and proofs stay exactly as they are; only the render stops being the
bottleneck.

## What a draft is

| Setting | Final (kit/render_preset) | Draft |
|---|---|---|
| Engine, bounces, filter, view transform, motion blur, DOF, denoise | as preset | **identical** (same Cycles look, so the lighting he judges is the real lighting) |
| Cycles samples | 3 (kit preset) | **1** by default (`DRAFT_OVERRIDES['samples']`; explicit override up to the kit value) |
| Resolution | 1280x720 at 100% | 1280x720 at **40%** = 512x288 by default (`DRAFT_OVERRIDES['percent']`; explicit override honoured) |
| Frames rendered | every frame | every **3rd** frame on a GLOBAL grid ((f-1) % step == 0: 1, 4, 7, ...), plus a chunk's first frame when it is off the grid (step is a parameter, default 3; H147) |
| Playback | 30 images/s | 10 images/s at step 3, each frame held until the next rendered frame -> 30 fps file, full audio |
| Unit of work | whole unit | **chunk** = a scene of several beats, ~15-30 s, from `draft/<unit>/chunks.json` |

Measured on locked Unit 2 GEN frames (DRAFT-BENCH-RES, reviewed right way Dec 25 17:09): the 40%/samples-1
default is **0.74 s/frame** vs 2.54 s at the old 50%/3 (3.5x); a 20 s chunk drafts in about 2.5 min and a whole
Unit 3 draft in about 17 min at step 3, before assembly/encode. 30%/1 (384x216, 0.53 s/frame) is the faster
fallback; at 30% the 16 px caps are marginal, so it is not the default.

## Professional practice this follows

- Blender Manual, Output > Format > Resolution %: the percentage slider "is useful for small test renders that
  have the same proportions as the final image" (docs.blender.org, render/output/settings). Frame Range **Step**
  renders every Nth frame (same page).
- Studio pipelines review blocking and lighting in cheap passes (playblasts, low-res test renders, proxies) and
  render final quality only after approval; a draft setting must never leak into the final (common Cycles
  guidance: "switch back ... before anything goes out", partilock.com faster-renders guide, 2026-11-13).
- Hadi 16:31 Dec 25 (H147): go lower than 15 fps, chosen from human perception. Motion still reads as motion at
  about 10-12 images/s (animation "on twos" is 12/s at 24 fps); at step 3 a ~16-frame label arc keeps ~5 samples,
  while step 5/10 leaves 1-3 per flight, too few to judge an arc. Hadi 16:46 (H149): drafts may be smaller and
  grainier if phone-watchable and not blocky; the benchmark above picked 40%/samples 1. Draft frames are never
  reused in a final.
- Chunking by shot/scene is how render farms split jobs: a fix re-renders only the shot it touches.

## Files (staged outside kit/, which is frozen while RENDER-U2 runs)

- `draft_core.py` plain Python: the override, draft size, preset judge, chunk-table validator, frame checks,
  audio windows, CLI `range|prep|check`.
- `draft_preset.py` Blender `-P` script: `render_preset.apply` then the draft percent/samples (default 40/1); refuses (exit 2 via
  `--python-exit-code`) if any other look row differs from the final; output `draft/<unit>/<chunk>/f_####.png`
  (global frame numbers), no overwrite, placeholders on. Never saves the .blend.
- `render_chunk.sh UNIT CHUNK BLEND FRAMES` takes `render-slot/blender.lock` (refuses if busy), quarantines
  damaged/placeholder frames (recoverable `_damaged/`), renders the chunk's draft frames (grid + off-grid start), then checks every one.
- `assemble_draft.py chunk|unit|joined`: hold-twice encode with kit/encode (BT.709 tagged); a chunk gets its exact
  slice of the unit audio; a unit draft is ONE image sequence + the whole unit audio (never chunk audio glued: AAC
  joins click and the music must stay one continuous run); a joined draft scales each part once to draft size,
  joins by stream copy, and copies the audio of a published joined film (`--audio` required, never re-mixed).
- `selftest_draft.py` plain-Python self-test (fake scene, chunk known-bads + catalogue, synthetic frames end to end).

## Chunk table (`draft/<unit>/chunks.json`)

```json
{"unit": "u2", "frames": 2748, "chunks": [
  {"id": "c01", "start": 1, "end": 900, "beats": ["B001", "B002"]},
  {"id": "c02", "start": 901, "end": 1800},
  {"id": "c03", "start": 1801, "end": 2748}]}
```
Rules: chunks tile 1..frames with no gap or overlap (no parity rule since H147: an off-grid chunk start renders its
own first frame, so no output frame ever holds a frame from another chunk); unique plain ids; unknown keys refused. Boundaries come from the unit's beat/scene table (separate job per unit);
a boundary sits at a beat change, never mid-motion.

## Known limits of a draft (say these when a draft is sent)

- Lines and text are drawn at 40% size: a 1.5 px solid line reads ~0.60 px, a 16 px label ~6.4 px. Judge line weight
  and label legibility on one full-resolution still per chunk, or on the final, never on the draft.
- Motion faster than ~54 px per frame at full size can strobe at 10 images/s (worse than the old 15/s preview) (preview stutter limits); flag those
  stretches (unit2-build/preview/stutter_scan.py) with the draft.
- A draft frame is never used in a final. Finals re-render at 100% on every frame.

## After lock

Locked unit -> appended to the final queue (all frames, `kit/render_preset` at 100%, existing two-pass render
scripts), run when all video work is done. Unit 2 Pass A frames already rendered at final quality stay in
`unit2-build/render-gen/` and count toward its final.

## Provenance and audio binding (DRAFT-PRESET-2, after REV-DRAFT-PRESET, Dec 25 2026)

- **Frames are bound to the blend that drew them.** `render_chunk.sh` runs `draft_core.py prep --blend BLEND`
  before Blender: it hashes the blend (SHA-256) and compares `draft/<unit>/<chunk>/manifest.json`
  (unit, chunk, start, end, percent, blend, blend_sha256). Any difference, a missing or malformed manifest moves
  EVERY frame of the chunk (and the old manifest) to `_superseded/<time>/` with a `WHY.txt` (recoverable), then
  writes the new manifest; the no-overwrite render therefore re-draws every frame. Same blend + same range =
  resume: only damaged/placeholder frames go to `_damaged/`. `check --blend` re-hashes after the render.
  Method: Blender Manual, Output properties — with Overwrite off, existing frames are skipped; render managers
  version each submission or clear the shot's frames first.
- **Assembly refuses unbound frames.** `assemble_draft.py chunk|unit` require `--blend`; a chunk whose manifest is
  missing or names another blend SHA/range/percent is refused by chunk id. A unit draft mixing blends must name
  each differing chunk with `--chunk-blend cNN=PATH`; the report lists them under `mixed_blends`.
- **Audio is bound to its length.** `--wav` for chunk and unit drafts must be exactly the unit length (PCM: to the
  sample, frames × 1600 at 48 kHz); joined `--audio` exactly the joined length (AAC in a published film within one
  1,024-sample codec frame). Every report records the blend and audio SHA-256.
- Beat ids may carry a sub-beat (`B052.1`); locked beats are never renamed.

## Step, percent and the input set (DRAFT-PRESET-3, Dec 25 2026; H147 16:31; default size H149 benchmark)

- **Step, percent and samples are parameters** (`render_chunk.sh UNIT CHUNK BLEND FRAMES [STEP [PERCENT [SAMPLES]]]`,
  defaults from `draft_core`: step 3, `DRAFT_OVERRIDES` percent 40 / samples 1; `render_chunk.sh` reads them from
  `draft_core`, never a second copy). Explicit overrides (e.g. the old 50/3) are honoured and manifest-bound. Rendered frames = global grid frames inside
  the chunk + an off-grid first frame (`render_frames`); `draft_core.py blender-args` gives Blender exactly those
  (`-f START` for an off-grid start, then `-s FIRST_GRID -e END -j STEP -a`). Assembly links one image per output
  frame (`held_frames`: nearest earlier rendered frame) at 30 images/s. All three values are in the manifest; a change
  of step, percent or samples supersedes every frame of the chunk (so a chunk drawn at the old 50/3 default
  re-draws under 40/1, WHY.txt naming percent and samples). Assembly at another step/percent/samples is refused by name.
- **Frames are bound to every input that decides the picture**, not only the shot blend (REV-DRAFT-PRESET-2 P1: a
  linked-library fix left the shot SHA unchanged). `draft_preset.py`, inside Blender before any frame is drawn,
  records in the manifest every library (direct + indirect), every used unpacked image / font / volume / cache /
  movie clip (paths resolved Blender's way: `//` relative to the owning file, a library relative to its parent
  library), plus `kit/render_preset.py`, `draft/draft_preset.py`, `draft/draft_core.py`, each with SHA-256.
  Packed data, generated/viewer images, unused (0 users) datablocks and the built-in font are skipped; an image
  SEQUENCE/UDIM or volume sequence, a used file with no path and a missing file are refused by name.
- prep (outside Blender) re-hashes the recorded set: any changed, missing or unreadable input, or a manifest whose
  input set is pending/absent (unknown provenance, e.g. made before this change), moves every frame to
  `_superseded/<time>/` with a WHY.txt naming the input; prep then writes a pending manifest (`inputs: null`) that
  the Blender stage fills (`bind_inputs`). bind also supersedes when the set Blender loaded differs from the record
  (a file added or removed) and refuses if the blend changed after prep. `check` and assembly re-hash the whole set
  and name the changed input. Method: build systems key an output on a hash of ALL its inputs and tools (Bazel
  action keys); an undeclared input causes wrong reuse.
- Not covered (flags): python modules a blend's drivers import; a deliberately forged manifest copied next to other
  frames; audio identity beyond exact length (its SHA-256 is recorded in the report).

## DRAFT-PRESET-4 (Dec 25, 2026)

- **Library paths follow Blender after load.** Every relative `Library.filepath`, direct or indirect, is relative to the MAIN shot blend (Blender `readfile.cc` `fix_relpaths_library` re-makes it from the absolute path at load). Data owned by a library resolves against that library's file. This is `bpy.path.abspath(lib.filepath)` and `bpy.path.abspath(fp, library=idb.library)` (Blender 4.3 `scripts/modules/bpy/path.py`, `abspath`). Inside Blender, `draft_preset.py` compares our resolved set with `bpy.path.abspath` on every datablock and refuses on any difference before binding.
- **Samples is a draft parameter (Hadi H149, 16:46).** Drafts may be grainier: Cycles samples defaults to 1 (benchmark above), may be overridden up to the kit preset value (3), never above the final. It is recorded in the chunk manifest like step and percent; a change re-draws the chunk and assembly at another value is refused by name. Every other preset row must still equal the final look.

## Retimed chunks (U4-FILMGATE-RETIME, Dec 26, 2026)

When a chunk is drawn from a RETIMED copy of the GEN blend (Unit 4: GEN and the every-frame compare stay on the 1962-frame basis, drafts use the `kit/retime_scene.py --pauses '[[119,-9],[1290,-3]]' --expect 1950` copy), write the retime provenance record right after the retime saved its copy and before `film_gate.py record ... every-frame-compare`: from PROJ `python3 draft/retime_record.py u4 c01 --src <GEN chunk blend that was dumped> --out <retimed copy rendered by render_chunk.sh> --expect 1950 --pauses '[[119,-9],[1290,-3]]'` (real paths, the chunk folder draft/u4/c01 must exist). It reads the report the retime wrote beside the copy (`<copy>.retime.json`: src/dst must be exactly these files and still hash to the report's src_sha256/dst_sha256 bound at retime time, curve_mismatches 0, plain `--pauses` map exactly the pinned `[[119,-9],[1290,-3]]` from draft/u4/chunks.json) and writes `draft/u4/c01/retime.json` (source/output SHA-256, edit list, frame counts). film_gate then requires GEN dump SHA == record source, manifest blend == record output and its on-disk re-hash, and judges dump/proof coverage on the source frames the draft frames map to (c01 draft 1-671 -> source 1-680). A chunk with no record is judged exactly as before; a record that does not fit refuses by name, never falls back. Re-retiming the copy needs a fresh record and a fresh compare record.
