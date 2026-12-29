# Direction · Chapter 1

The opening workshop is one 10,150-frame chapter. Its four scenes remain editable on local clocks. **R5 is the creative authority.** This working edition is for source editing and verification. The generated camera master has no baked playback layer until a conform has been built. It will show continuous motion where the approved release uses held poses. Keep the approved R5 film for viewing until a fresh full comparison passes.

**Production R2.** Start with [READINESS.md](READINESS.md) for measured edit times, scope and remaining release checks. R2 identifies the tools. The approved picture and sound are still R5.

## Open the working edition

Extract the entire private package into a new writable directory. Preserve its tree. Open `Chapter-1.blend` in Blender 4.3.2. Its sequencer contains one stereo mix and four linked camera strips. Open a linked file in `out/` to inspect its objects, native animation curves, libraries and Scene custom properties. A separate Unit 2 base pass supplies the earlier scale image beneath the corrected type. It is never a fifth shot.

The Git draft contains code and editable specifications. The private package also supplies the workshop and props libraries, five fonts, the locked continuous mix, compressed audio, generated scenes, cached exposures and test evidence. Keep private inputs and evidence out of source control. If combining a Git checkout with the package, compare `inputs/private-files.json` and copy the listed files to the same relative locations. Rebuild scenes when changing renderer builds.

Run the examples from the folder holding `studio.py`. Use Linux, Python 3.11 or later, Blender 4.3.2 with Cycles CPU and FFmpeg and ffprobe 7.1.6 on PATH. Install Pillow and NumPy for the comparison tests. The driver uses advisory locks and filesystem links. Keep assertions enabled. The authored data and review recipe assume 30 fps. Give full production a writable disk with room for several gigabytes of images and revisions. Set `CHAPTER_CACHE` to place the cache on a separate volume.

```sh
sha256sum --check SHA256SUMS
python3 tests/plan_check.py
python3 studio.py inspect 05:25:13
python3 studio.py inspect "choose the numbers"
python3 studio.py inspect "Head | canoe" --unit 4
python3 studio.py scenes
python3 studio.py verify
```

Run the checksum command on a newly extracted private package. The files change when you work. Verify the supplied scenes on the original renderer or regenerate them on a new build. The master check reopens the files and tests the linked cameras, lengths and sound. The independent film check below has a separate, higher standard.

## Try a local change first

Use a new copy. This example moves one label for exactly one frame in the middle of a five-frame hold. The first three commands show where it is, predict the work and apply it. The two plans report missing poses before spending time on them.

```sh
python3 studio.py inspect 403 --unit 3
python3 studio.py edit hold 0.1
python3 studio.py edit hold 0.1 --apply
python3 studio.py quick hold --plan
python3 studio.py estimate hold
python3 studio.py quick hold
python3 studio.py estimate hold
python3 studio.py listen 401 405 --unit 3
python3 studio.py review-cut --plan
python3 studio.py review-cut
python3 tests/visible.py . hold
python3 studio.py restore
python3 studio.py review-cut
python3 studio.py verify
python3 studio.py times
```

1. Open the file printed by `quick` in `out/quick/`. It contains five seconds centered on the control. The first frame in this example is 4432. Frame 76 in the clip is joined frame 4507. The listening file in `out/listen/` covers exactly the selected five frames, 8,000 stereo sample frames. For any named control in the table below, replace `preview` with `quick` for the same five-second interval with approved context.
2. Open `out/Joined-review.mp4` after the continuous decode check finishes. Its adjacent JSON lists the source change, affected encoding groups, validation results and timing. The visibility test is designed for the exact trial value in the table. A verified clip remains usable after its temporary pictures are discarded. Use `resume` to repair missing source pictures when needed. Keep the previous review separately if needed. Undo moves it to `out/previous-reviews/`.
3. `restore` returns the exact control file bytes. It restores cached generated scenes, photographs and a matching unconformed Blender master when the sealed originals are present. Read its `next_step` field. Run `scenes` if it requests a relink. A hand-modified generated file must first be saved separately. With every control back at default, `review-cut` restores the exact approved movie. The delivery conform stays separate.

**Which path to use.** The private R2 archive includes a removable `review-inputs/` directory. Its R5 movie supplies unchanged surroundings. The earlier scale pass in the R3 opening is used only underneath the freshly drawn B016 strip. No reference picture is entered in a Blender pose cache. Warm review checks the reference files, audio, registered inputs and allowed controls. Changing other source material, including a shared asset, requires `preview` and `build`. Run those commands for the independent source path. They have no dependency on `review-inputs/`. All trials belong in disposable copies. Do not publish the review files.

**If a process stops.** Rerun the same command in the same project. A verified pose survives an interrupted batch. On a memory-constrained machine, keep the cache on disk, avoid running several Cycles jobs together and try `python3 studio.py --threads 3 quick hold`. Back up the source and use `scenes` for a linked editing master at the new revision. Previewing pictures alone does not refresh the master.

## Know what the next review costs

Run `python3 studio.py estimate hold` after applying a change. Replace `hold` with any listed ID. The first estimate reflects the current five-second window, full review, missing poses, scene generation and photograph jobs. When a measured preview and join match the planned work, `clip_plus_join` includes both the preview and the subsequent checked chapter. Use it once. `join_after_clip` is just the second part. `new_verified_join` estimates a join starting immediately from the current cache. Run the estimate again after the short clip because a join then has less work. `already_finished` distinguishes a verified file from an encode awaiting its images. A fresh edit, a clip made from existing pictures, a replay and the checked full-length join are separate measurements. Record a new observation with the same thread count, layer, pose count, scene preparation and exposure requirements to refine the estimate. Unknown cases stay unmeasured. The reference table is visible even at default values. The low and high figures describe observed runs. One observation is an initial measurement. Run `python3 tests/forecast_check.py` in the unedited package to exercise all seven forecasts and their rollback checks.

A phrase search returns both the speech window and any corresponding control windows. For example, “choose the numbers” begins at joined 2806. The revised SIZE appears from 2932. Run `python3 studio.py quick size` for the edit. Use `python3 studio.py preview 2806` for the spoken moment.

## Check the renderer before a long job

The private package carries a copy of the independent reference hashes in `verification/`. Keep the original reference ZIP separately. Run `python3 tests/preflight.py` on an unedited project to regenerate 21 sensitive poses from source in a fresh directory. This checks Unit 2's first pose, both recovered Unit 3 details and six Unit 4 poses spanning the first differences, largest measured pixel count, highest peak and later held pose. The script prints exact hashes and affected presentation frames. Exit 2 with a completed report is a comparison failure. A pass still requires full verification. Use `python3 tests/picture_audit.py --reference verification --all` after a full map render. Without `--all` a partial match is reported separately with the missing count.

### Narrow the Unit 2 difference


Run `python3 tests/renderer_probe.py` in an unchanged working copy. This renders Unit 2 frame 1 in temporary storage and compares the raw RGB digest to the archived reference. The supplied scene is held fixed so this check can be repeated with `--blender /path/to/blender` on a different installation. Use `--scene /path/to/Picture-02-GEN.blend` to test the original scene from its intact archive. An optional `--reference-png /path/to/p1.png` reports pixel differences after verifying the archival image hash. Exit 2 indicates a mismatch when the JSON result says `"exact": false`. The optional archive image is supplied in `evidence/r2/opening-p1.png`. See READINESS.md before committing to a full render. A passing probe checks one pose only.

## Make an edit in a disposable copy

Find the **control** first. A timestamp uses zero-based minutes, seconds and frames. Plain integer frame numbers and the inclusive ranges below are one-based. `inspect 1576 --unit 4` and `inspect 05:25:13` describe the same moment. Cue IDs include overlapping beats at boundaries. A phrase search uses authored wording. The final unit uses picture markers, so its result locates the visual beat without promising an exact syllable. A source lookup outside the seven scoped controls reports the files that own the named channels. A direct specification edit conservatively rebuilds its consumers.

```sh
python3 studio.py inspect question
python3 studio.py edit question 286
python3 studio.py edit question 286 --apply
python3 studio.py plan --unit 4 --range 1568 1603
python3 studio.py preview question
python3 studio.py times
python3 studio.py restore
python3 studio.py scenes
```

The first edit command predicts support without writing. The second commits the source change and an undo record. `plan` counts actual required work given the cache. A first preview may need all pictures in its five-second window. A warm edit only needs the affected poses. `out/Preview-09689-09838.mp4` is a five-second local review with the matching mix excerpt. The changed question-mark crest is tested at frame 1576. The fixed endpoints at 1568 and 1603 do not change. Restore reverses the last edit. Repeat it to walk back more than one change. Rebuild the scene or movie after restore. Older master files still point at the live linked scenes and should not be used as snapshots.

| Unit | Try on a copy | Source property | Affected output when warm | Preview |
| --- | --- | --- | --- | --- |
| 1 | `edit sign 0.05` | `unit1-build/controls.json` → `sign_lift` on B007 | 20 full frames, 986–1005 | `preview sign` |
| 2 | `edit dolly 0.535` | `unit2-build/controls.json` → normalized `dolly` at local 25 | Three base poses at 23, 25 and 27, joined 1379–1384 | `preview dolly` |
| 2 | `edit size 1.75` | Same file → `size` on Ink / SIZE | 72 narrow renders over joined 2932–3811, base retained | `preview size` |
| 3 | `edit galleon 48` | `unit3-build/controls.json` → `flight_top` | 38 poses, joined 4285–4322, photograph retained | `preview galleon` |
| 3 | `edit print 0.1` | Same file → `print_shift` at shutter 2964 | B033 plus 14 printed poses, joined 7085–7154 | `preview print` |
| 3 | `edit hold 0.1` | Same file → `hold_shift` at local 403 | One new pose at joined 4507 inside the five-frame hold | `preview hold` |
| 4 | `edit question 286` | `unit4-build/controls.json` → `arc_top` in 720p pixels | 34 interior poses, joined 9757–9790, B040 retained | `preview question` |

Prefix each example with `python3 studio.py`. Add `--apply` only to the edit you intend to test. For a joined source build, run `python3 studio.py build` before restoring. After restoring, run it again. Encoded differences may extend beyond changed poses. Keep the lossless pictures for localization. `times` reports comparable trials in wall seconds, with the prior estimate, measured error and revised estimate separated by operation. The launch and render timers overlap the end-to-end wait.

The estimate uses the median of up to five previous successful runs in the same group. A positive error means the job took longer than estimated. A single observation yields a first planning figure and no error measurement. For previews, compare the same window, rendered count, layers, threads, exposures and movie work. In the movie work field, `encode-3,mux` means a Unit 3 encode followed by assembly, `mux` means assembly alone, and `reuse` means the finished movie was already available. Older logs without this detail stay separate. Recheck on a different host or under a different load.

## Capture an artist change

Open an individual generated scene. Change a supported Scene custom property beginning with **Edit •**. Save As a separate file, such as `artist.blend`, with relative remapping enabled. These properties are proposals for the generator. Capture and regenerate to see their effect. For Unit 1 run the following commands.

```sh
python3 studio.py capture 1 artist.blend
python3 studio.py capture 1 artist.blend --apply
python3 studio.py preview sign
python3 studio.py restore
python3 studio.py scenes
```

Capture rejects nonnumeric and nonfinite values. Two indistinguishable floating-point values cannot be submitted as a new edit. The numeric ranges are input bounds. Review the actual pose for clearance and legibility. The Unit 4 scene test checks the flight before any new animation poses are rendered.

An arbitrary mesh, shader or keyframe edit does not automatically round-trip. Preserve that work in its own file and update the owning asset or specification. A changed generated output or an undo record based on different source values is rejected. Move the artist's file aside after saving it, then rebuild. There is no automatic merge of conflicting edits.

## Render, recover and compare

```sh
python3 studio.py plan --unit 3 --range 401 405
python3 studio.py pictures --unit 3 --range 401 405
python3 studio.py resume --unit 3 --range 401 405
python3 studio.py build
python3 studio.py verify --reference verification
```

`pictures` and `resume` both check complete pose receipts and render missing or corrupt work. An interrupted pose has no valid receipt. Reissue the interrupted command with the same range. Finish a full job with `build`. It creates `out/Chapter-1.mp4` and adds the current conform to channel 3 in the master. Mute that channel to inspect the continuous cameras. The movie uses the original AAC stream. Short previews encode only the corresponding PCM excerpt. Run one writer per project copy. Inspect the job log and the named input on failure before retrying.

Keep the full independent reference archive outside the working project. The review inputs are excluded from the source-only acceptance copy. The reference check requires both original hold maps, 2,924 matching pre-encode RGB hashes and the independent 10,150-frame comparison, including audio payload, packet timing and decoded PCM. An incomplete cold test cannot certify the movie. See `METHOD.md` for the from-scratch and transfer procedures and `READINESS.md` for current measurements. `STATUS.md` preserves the previous checkpoint.
