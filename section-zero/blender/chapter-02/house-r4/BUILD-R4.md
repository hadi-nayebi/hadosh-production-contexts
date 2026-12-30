# Chapter 2 • R4 construction inputs

This archive accompanies the R4 Scene archive. Extract both into one new folder. Shared files are identical. The saved R4 scene is in the Scene package. The prior scene here is a construction input. To play the prior R3 version with all its own audio, use the original R3 Scene archive.

The R4 revision starts from the R3 camera and actions. It repositions the existing home bearings, retimes the chapter clock and binds the review mix. The new specimens and canoe recollection are native objects. The stem builder reads the original continuous music interval and only the unchanged sections of the prior narration. The two takes manifests retain history for reproducibility. Only the thirteen WAVs used in this passage are required. No voice service or network access is needed.

Run in an extracted working copy from its root. These commands regenerate the R4 outputs in place. Keep the downloaded archives intact. Begin with a fresh copy when changing a control. For a subsequent picture render use an empty rev/windows directory.

```sh
sha256sum -c SHA256-Build-R4.txt
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PAINT_THREADS=2
python audio4.py
blender -b -t 1 --factory-startup --disable-autoexec r3/Chapter-2.blend --python-exit-code 1 -P revise4.py
blender -b -t 1 --factory-startup --disable-autoexec rev/Chapter-2.blend --python-exit-code 1 -P geometry4.py
bash render4.sh
python inspect_movie4.py
```

**r4data.py** contains the chosen examples, physical references, Ward clustering, alternate limestone and sensitivity checks. **layout4.py** calibrates the display against the original departing steps after clustering. This is a change of coordinates, so even a feature kept in both views need not stay vertical on the screen after regrouping. **samples4.py** draws the three equal volumes. **transfer4.py** links the earlier canoe drawing. **audio4.py** controls cue timing, source spans and the uninterrupted music crop. **revise4.py** adjusts native animation channels and uses the unchanged chapter geometry outside the study.

The geometric checks measure positions of heads, shaft seats, the final Bézier controls, means and dashed projections in the scene. Small differences in renderer or compression builds can change file hashes. Use the decoded output and the supplied tolerance checks to distinguish those changes from altered content.
