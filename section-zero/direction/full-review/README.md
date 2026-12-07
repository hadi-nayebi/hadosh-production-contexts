# Section Zero Direction review assembly

Use the three existing Drive exports as source media. Store them as opening.mp4, recent.mp4 and prior.mp4 in in/.

- Opening 9137 frames: https://drive.google.com/file/d/1WyYDMxRIhOb_9WX8GjoP64hZvgUsBE6T/view
- Houseboat to House 4539 frames: https://drive.google.com/file/d/1rRYyzn2oJOxUvUj-9prFaV3ccnG9Uwdu/view
- Five Direction revisions, from original frame 4551: https://drive.google.com/file/d/1L3GV76O_VNaxpEMQ1nAPazjkUN1zBP-6/view

The published edit packages supply source/, earlier/ and overlay/. Read the Grounded Return build notes for their Drive IDs. Use FFmpeg, OpenCV, NumPy, SciPy, Pillow and system Open Sans. Put the new takes in voice/ and keep recognition.json and spec.json beside the render scripts.

```sh
OPENBLAS_NUM_THREADS=1 python audio_pass.py
PYTHONPATH=source:earlier:overlay OPENBLAS_NUM_THREADS=1 python build.py Section-Zero-Direction-Full-Cut.mp4
```

The words and camera timing are revised in the opening. The language, dictionary and initial token passage is redrawn against the established palette and plotted geometry. Source frame 9137 starts the computer chapter before the new narration holds are added. The original tower and exterior remain in the final dramatic sequence. The review is for editorial approval.

[Recorded voice and rebuild package](https://drive.google.com/file/d/1fYPn9FjhYH7vYyw15pdMLnKihsfo5COL/view).

## Final opening correction

After assembling the review, run `python repair_opening.py Section-Zero-Direction-Full-Cut.mp4 in/opening.mp4 prefix.mp4 Section-Zero-Direction-Review.mp4` with PyAV and NumPy. Deliver the repaired output. The approved workshop recording supplies Beat 001 verbatim. The visual change removes the tabletop MEANING animation across its entry, hold and exit. Beat 010 demonstrates the return to yacht. Check restored narration and the absence of the graphic independently against the exported video. Picture packets after the first opening GOP and audio packets after the hook splice are retained.
