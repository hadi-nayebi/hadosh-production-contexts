# Direction restoration review

The full cut runs 12:16.033 at 30 fps. [Review cut](https://drive.google.com/file/d/1J58Q0n5RBjmZ6C7s0Ny1NGmpLBzTovR3/view) · [Beat transcript and visual notes](https://docs.google.com/document/d/1R4kEHMTSWb3mlEJ3_0LIwbmCt_YrkMTJOGH6EqW2yL0/edit)

## Editorial decisions

- Beats 083–087 restore wide, close on boat/barco, then wide again, with both atlases sharing the same projected origin and faceted local concept maps. The earlier computer-only review provides the spatial reference at 4:13.8, 4:19.6 and 4:26.65. Use its positions, topology, camera scale and palette. Keep the latest recorded narration. Clear both names on the recorded cue and bring the existing English boat arrow into the dictionary as a single object. Leave the covered phrase for the following beat.
- Beats 062–064 use the archived copy action frame-for-frame at the aligned position. The copy keeps its angle and length on the way to the origin and grows after it reaches that point.
- Beat 068 keeps the approved existing price-or-durability sentence. The existing house arrows stay on the graph, with continuously varying cost values and overlapping material colors. Open cost on “price.” The two added lines from Beats 069 and 070 are archived in the document and removed from playback. The full-cut clock advances by 12.800 seconds after the cut at 7:32.600. Keep the exact spoken “Pull back” entrance.
- Beats 021 and 036 clear the duplicated workshop graphics on the moving tray. Beat 038 makes the fixed footprint legible during the rise.
- Keep the original narration and score apart from the approved removal and the localized edits. Bridge the two abrupt instrumental joins in the workshop and keep the complete last syllables of “way,” “too,” and “idea.” The grounded river effect was a mix layer. Remove the layer from future exports and cancel it against the synchronized reference in the current master. No fresh narration generation or effects.

## Rebuild from the prior review

Use the earlier revision `0B8cQFVe714vCSjRLMzFEYldwOEJ0TWhyMHZqaVdjYmlEQi9BPQ` of the same Drive review file as `Section-Zero-Direction-Workshop-Corrected.mp4`. Its MD5 is `89eae9a0bdd09b5d3a8be7b7604b24dc`. Keep the earlier review in Drive revision history for comparison. Stage the existing full-review source as `source-ref/`, the continuity assets as `scopes-0/`, the third-axis workshop project as `scopes-1/`, the grounded source as `ground/`, and the approved comment-pass takes and cue JSON as `cont-takes/` and `cont-cues.json`. The earlier [computer-cut visual reference](https://drive.google.com/file/d/1x539Ub1Aa1wnIiY0yAIbXv9Cw93-OUHT/view) is for reference. Save the [house copy review](https://drive.google.com/file/d/1rRYyzn2oJOxUvUj-9prFaV3ccnG9Uwdu/view) as `language-review/house-copy-reference.mp4`. Run in the full-review directory with FFmpeg, PyAV, OpenCV, SciPy, NumPy and the established fonts.

```sh
python finish_workshop_cues.py
python finish_workshop_audio.py
python material_continuity.py
python restore_language_reveals.py
python clean_direction_audio.py Section-Zero-Direction-Language-Restored.mp4 Section-Zero-Direction-Restored-Clean.mp4
python restore_house_copy.py
python finish_third_axis_handoff.py
python tighten_materials.py
python verify_restored_direction.py Section-Zero-Direction-Restored-House-Materials.mp4 Section-Zero-Direction-Language-Restored.mp4 Section-Zero-Direction-Full-Review-Restored.mp4
ffmpeg -v error -xerror -i Section-Zero-Direction-Full-Review-Restored.mp4 -f null -
```

## Acceptance checks

Judge both spatial wides, the close-up, and the dictionary entrance in the rendered cut. Compare at native and phone display size. Check the frame sequence around each restored movement, the source footage at the house-copy boundaries, and word onsets against the locked text. Compare each new audio join against its dry take or score source. Do not use recognition alone to judge final words. Confirm that the renderer has no added effect layer and test the released file against the exact removed source effect.

The review upload was checked against the local MD5 `9302c465ab6e107fee6fce15a5380913`. The final decoded file has 22,081 contiguous picture frames and 34,503 AAC packets. The local materials splice measured a largest mean luma step of 0.015 levels across the checked frame window. The rendered closing audio matched less than 1% of the original river stem signature over the final hold. Audio checks were by waveform, source comparison and transcription rather than a listening session.

## Direction browser reference

Use the generic [Section Zero compiler](../../index.html) with the manifest in this folder. Copy that same `index.html` into this folder locally, stage the master as described in [assets](assets/README.md), then open the copied HTML and choose this folder. You can also serve the folder locally and open it in a browser.

[The timeline](timeline.json) carries the 30 fps clock, cut boundaries, narration and visual direction. It represents 105 active beats over 22,081 frames and retains Beats 069 and 070 as archived rows. Clip ends are exclusive. The source map lists archives used to recover individual layers. Source clocks, including the first 9,137 frames of the approved workshop parent, are distinct from the clock of this review.

The manifest mounts the existing composite as the reference picture and program audio. This preserves the complete review in one playable sequence while the edit is reconstructed. The early layered timeline remains at the Section Zero project root. The 2D atlas and restoration overlay documented in the source map use their own clocks. The first continuation anchor in the current review is Beat 036 at frame 7140, where the existing camera begins the move into the third axis. Recover the tray and the two vessel layers from the registered workshop source, then align the reference grid and height changes for Beats 037–038.

The audio splice around 0:29 is open. The shared handoff's newer Beat 007 take changes the approved sentence and has a different duration. Any replacement in this cut needs the approved wording, matched word cues and a listening pass.
