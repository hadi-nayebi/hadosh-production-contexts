# Unit 4 assembly dry-run plan (U4-ASSEMBLY-DRYRUN-PLAN, Dec 26 2026)

Read-only plan, report-tier, pipeline freeze held: no spec edits, no Blender, no pins/manifests/delivery touched.
Derived numbers: `probe.py` / `probe.log` beside this file (run under cpulock from PROJ
`~/workspace/projects/section-zero-blender`), re-derived from `draft/CHUNKS.json` + `unit4-build/dump/`
headers, not copied from a report. Pattern: Unit 3 as built (`draft/u3/chunks.json`,
`unit3-build/C1-INPUTS.md`, `unit3-build/ASSEMBLY-DRYRUN.md`, section_zero_unit_upgrade skill).

## What already exists (measured)

- Reference dump accepted: `unit4-build/dump/` — 1,962 frames, 1,376 objects, 1,516 keys, 1,016 channels,
  acceptance PASS, reference blend `Picture-04-Ravi-v3.blend` SHA prefix `e6ecc3aa…4901`, source SHA
  unchanged by dumping. Beat markers B036 f1 … B048 f1842.
- **10 unreadable channels from f1865** (B001/B007 body_hash, Echo opening/fork/fork.001/junction
  bevel_start/end): never read as values; they sit in chunk C3 only and must not hold C1/C2.
- Inventory: `unit4-inventory/unit4-inventory.md`, 53 rows — but on the **pre-retime 1,908-frame Cut 16
  basis**; the dump/chunk basis is 1,962 frames. Every inventory frame number must be re-based through
  the retime map before it enters a spec; copying one verbatim is the known-bad.
- Chunk map exists in `draft/CHUNKS.json` (basis `Unit-04-Ravi-v5.mp4`, 1,962 f).
- Does **not** exist yet: `unit4-build/spec/`, `draft/u4/` (chunk table, pins), a Unit 4 compare script,
  a Unit 4 gate, a proven exact-length unit wav (candidate wavs under `unit4-ravi-v2/work/audio/`,
  none yet bound to 1,962 frames = 3,139,200 samples at 48 kHz).

## Chunk cuts by beats (re-snap before first draft)

Whole locked beats grouped by idea; each boundary snapped to a still, silent frame before the first
beat's voice onset (CHUNKS.json method). Boundaries are **re-snapped on the GEN evaluated dump**
before `draft/u4/chunks.json` is written — the numbers below are the v5 basis, not final. Draft =
every 3rd frame on the global grid (1,4,7…), plus an off-grid chunk's own first frame; 512×288
(40%), Cycles samples 1, same kit look; draft frames never reused in the final.

| Chunk | Frames | Length | Beats | Draft frames rendered | Draft render est. @0.74 s/f |
|---|---|---|---|---|---|
| U4-C1 (`draft/u4/c01`) | 1–680 | 22.67 s | B036–B039 | 227 | ~2.8 min |
| U4-C2 (`draft/u4/c02`) | 681–1298 | 20.60 s | B040–B044 | 207 (681 off-grid) | ~2.6 min |
| U4-C3 (`draft/u4/c03`) | 1299–1962 | 22.13 s | B045–B048 | 222 (1299 off-grid) | ~2.7 min |
| Total | 1,962 | 65.40 s | B036–B048 | **656** | **~8.1 min** |

Render estimate only (measured Unit 2 benchmark 0.74 s/frame); excludes build, dump, compare,
assembly/encode and lock queues — Unit 3 showed cpulock queue is a real estimate factor, so chunk
job estimates must count it. All three chunks sit in the 15–30 s chunk band; no split needed.
Note B036 is also Unit 3 C6's last beat id (shared hand-off beat); locked beats are never renamed.

## Gates before Unit 4 work starts

1. `LOCK-U3` — Hadi locks Unit 3 after watching; never asked unseen. Focus advances on lock.
2. `U4-GEN-INPUTS` — the 14 superseded old-method U4 jobs' fix intent folded into inventory/spec
   inputs as intended differences or checks, each traced, nothing dropped.
3. Sibling `U4-SPEC-FILL-INVENTORY` — per-layer spec declarations + story-order introduction moments
   (Z axis is first introduced in this unit: "We need a third number, pointing straight up", B036).
4. Hadi's open calls carried from the inventory, asked with full context, never assumed: label
   size/style (U4-02) and the inside-take pause after "Where could its arrow go?" (U4-47).
   Neither holds the crude first chunk; both are declared intended differences or taste flags.

## Real end-to-end first chunk, early and crude (C1, frames 1–680)

Run the whole path on C1 as soon as its own in-range inputs are reviewed; C2/C3 gaps never hold it.
Every fault the path can show should show on this first pass, then plan from the full list.

### Exact first-chunk inputs that must be reviewed before Blender

In-range only (drawn or deciding frames 1–680), each reviewed right way before admission:

1. `unit4-build/spec/` merged fills for the layers C1 reads: INDEX, layout, anim, hide
   (hide_render method), fades, look, sets (grid instance with `z_axis: true` + `z_axis_reason` —
   the story introduces Z here, declared, never a kit default), arrows (in-range subset of the 19),
   leaders (only where many word labels need them; count shapes incl. `Fleet | *`), camera rig
   (worst projected error ≤0.05 px, hold drift 0 px, sparse_keys-valid), assets/props library
   (linked, census exact, every builder lookup accounted), render preset, sound.
2. `spec/intended-differences.json` for C1 spans, incl. U4-GEN-INPUTS intents landing in C1 and any
   story-order removal (`removed_v6` / `must_not_draw_gen`); compare judges transformed equality,
   never span exemption.
3. Unit audio wav exactly 1,962 frames long (3,139,200 samples @48 kHz): one continuous music run,
   voice takes whole, shutter as its own sound (never baked in, never dipped over).
4. `draft/u4/chunks.json` written from the re-snapped boundaries (draft-tool schema, tiles 1–1962).
5. Compare + pin written by the same job: `unit4-build/compare_gen_u4.py` and
   `draft/u4/compare.json` (+ per-chunk `draft/u4/c01/compare.json` once C1 has its own blend),
   pin covering script SHA, reference dump files SHA, and every data input the compare reads.
6. Dry run by the builder: `python3 kit/dryrun_build.py unit4-build/spec --range 1-680` PASS, and
   `check_skeleton.py` PASS on the filled spec; preflight run by hand beside the build and saved
   (report-tier: a red code check files a job, it does not stop the chunk). The only pre-Blender
   refusals are spec content a build cannot use (placeholder, chunk-scope).

Explicitly **not** waited on for C1: C2 photo apply (photo moment is in C2), the 10 unreadable
f1865+ channels (C3), C2/C3 spec fills, final render, publish.

### Sequence (Unit 3 pattern, commands from PROJ)

1. Build: one Blender session under `render-slot/blender.lock` only,
   `kit/build_unit.py -- unit4-build/spec <Picture-04-GEN-c01.blend> --range 1-680`;
   builder verify in-session; classify every VERIFY composition row against the v3 dump
   (built==ref but spec!=ref is a check/spec defect; built!=ref is a film defect).
2. Dump the GEN chunk evaluated every frame (header binds blend SHA before/after).
3. Compare every frame 1–680 vs the v3 reference dump, declared intended differences only;
   NaN fails closed by name on every path. A film-check FAIL stops delivery of this chunk, not
   the other chunks; fix at source, re-dump, re-compare.
4. Draft: `bash draft/render_chunk.sh u4 c01 <blend> 1962 3 40 1` (227 frames, manifest binds
   blend + every picture-deciding input; a changed input supersedes the whole chunk recoverably).
5. Record film checks beside the draft, no caller command for the required two:
   `python3 draft/film_gate.py record u4 c01 draft-frames` and
   `python3 draft/film_gate.py record u4 c01 every-frame-compare`; extras with `-- <cmd>`
   (unit gate once written, screen floors every frame). A re-draw makes old PASSes stale: re-record.
6. Assemble chunk draft (exact audio slice, BT.709) + one full-resolution still per chunk
   (line/label judged on the still, never the 40% draft) + joined Units 1–2–3–4C1 draft
   (joined audio copied, never re-mixed).
7. Deliver only through `python3 draft/film_gate.py deliver <report.json> <your_files/…mp4>`;
   never hand-copy. Fresh review right way, then send chunk + joined + still to Hadi and log
   `dailies.json` in the same act. Class-B/C card fly-overs, if any, carried openly for his
   judgment; class A is must-fix before sending.

## Later chunks

- C2 (681–1298): same path; photo moment inside it, so the photo-apply sequence applies
  (build → dump → re-expose check → `kit/photo_apply.py apply --kind draft` → redraw → record
  `photo-apply` → re-dump from applied blend; derived check re-runnable at code-done, both SHA
  sides non-empty strings). Capture frame read from dump motion, never an old constant.
- C3 (1299–1962): same path; spec values for f1865+ come from evaluated presence/matrices/colour,
  never from the 10 unreadable channels — a named owner job must state the source for each before
  C3 spec fill is code-done. Camera dive/CRT hand-off to Unit 5 judged in the joined film.
- After all chunks: Hadi watches chunk drafts + joined Units 1–4; lock only on his verdict;
  final render queued until all video work is done; publish text branch + Drive binaries with
  SHA-256, read back.

## Uncertainties / named limits

- Chunk boundaries, draft counts and the 8.1 min render estimate are on the v5/dump basis and move
  if the GEN re-snap or a retime moves frames; re-derive with `probe.py` after any move.
- Build/dump/compare wall times for Unit 4 are unmeasured; C1's crude pass measures them, and chunk
  estimates are then set from the measured rate (incl. cpulock queue), never guessed here.
- Whether Ravi or ChatGPT builds Unit 4 is Hadi's unresolved split decision; this plan is
  builder-agnostic and travels with the handoff either way.
- Audio: no exact-length Unit 4 unit wav is proven yet; proving/binding it is a first-chunk input,
  not an assumption of this plan.
