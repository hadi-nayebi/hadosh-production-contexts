# Direction · Units 1 and 2

The two approved scenes span 136.8 seconds. Unit 1 uses frames 1 through 1356. Unit 2 starts at 1357 and ends at 4104. The shared audio starts at frame 1. Its packet stream was copied from the approved joined GEN preview.

## Open the working package

Extract the complete ZIP into a new folder. Keep the folders together. Open `opening/Direction-Opening.blend` in Blender 4.3.2 for the linked timeline. Open either unit file for animation edits. The untouched Unit 1 scene still refers to the original workstation's separate sound strips. Use the master to hear the joined mix. This package provides the stereo master, without the isolated recordings.

## Reproduce the timed draft

The working package has the media under `opening/`. Git stores the recipe and checksums separately. Use Bash, Blender 4.3.2, Python 3 with NumPy, FFmpeg with libx264 and libass, and ffprobe. Run `bash run.sh` from a fresh extraction. The two outputs use the same freshly rendered pictures. The review copy adds only the hollow circles defined in [moments.csv](moments.csv). Change the CSV and run `python3 rings.py && bash assemble.sh review` to revise annotations without rerendering.

The render reads both GEN scene files directly. It uses Cycles on eight CPU threads with one sample, 512 × 288 pixels, no denoising and every third source frame. Assembly holds each picture for three frames at 30 fps. The editor uses the full timeline. The fast draft is intended for motion review.

## Restore library links

The working package already contains relative links. The three original libraries are preserved under `originals/`. For a separate relocation test, copy the prepared `opening/` directory to a new folder named `trial/` and run `python3 prepare.py originals trial` with Python zstandard installed. This one-time adapter is restricted to three SHA-256-identified files with a specific Blender 4.3 layout. It redirects nine library and font path fields. Do not use it on other files. Keep the source scenes unchanged.

To verify the linked timeline from a fresh location, run the check command in [master.py](master.py). To avoid drawing a stale picture, always start a new render with a fresh frames folder. The ten-picture draft cadence can emphasize a brief overlap. Check each observation at the matching instant in the approved source before changing the animation.

## Measured result

See [benchmark.json](benchmark.json) for the run conditions, elapsed times and checksums. The clean draft took 9 minutes 29 seconds from a local starting point. Rendering the two units took 8 minutes 19 seconds of that time. The first review export took another 21 seconds. The final review copy with wider circles was ready 10 minutes 39 seconds after the start. The circles leave the words inside the marked area legible. Both exports use identical source pictures and the same approved audio stream.

The two boat-card overlaps occur at 49.2 s and 97.6 s. The green 4 covers the yacht name at 51.4 s. The little chain appears to separate at 59.7 s. All four are visible in the approved preview as well. They are observations for creative review. Neither approval changed.
