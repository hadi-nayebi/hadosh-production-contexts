# Direction production contract

Apply this to every new unit and every revision, starting from the delivered source for the previous cut. Keep each unit independently editable in Blender. Preserve the approved picture, audio, timing and source files for earlier units. Do not begin a subsequent unit with a known gap between the current movie and its delivered project.

1. Before animating, add the unit scene, relative links, clock, cue and asset records, render entry point and tests to the working project. Keep each new render paired with the source revision that produced it.
2. Build the master from the complete set of units. Update the cumulative film, each affected standalone, original inputs, per-unit packed sound, stereo mix, text, captions, word timings, description, rendering tools and licenses together. Check that every new scene participates in the master, renderer and verification. Never substitute an older archive for a new cut.
3. Maintain a production copy with original recordings, inputs and exact assembly recipe. Prepare a separate viewer snapshot with the actual editable picture, synced stereo track, source, assets and instructions. Exclude credentials, provider identifiers, voice references, held takes and private review files. Preserve the author's authority over sharing and publication.
4. Run the production copy's Tools/verify_delivery.py and timeline check. Verify the downloadable source with python3 verify.py --film followed by the actual cumulative MP4 path. Test that a mismatched film fails. Reopen a clean copy without old working directories. Test an isolated edit, a render with audio and both sides of every changed join. Run test_join.py and render a five-frame preview straddling each new unit boundary. Require a continuous 30 fps clock and 1,600 stereo sample frames per picture. Recheck the protected prefix frame by frame and sample by sample. Inspect motion and listen at normal speed.
5. Transfer the files, read them back, compare digests, and repeat the checks in a different directory. Record the exact cut, film hash, source commit, archive path, access level and test outcomes. A render, upload attempt, private folder or editable branch alone cannot establish viewer delivery. Keep the status incomplete if the viewer package is stale, access is unverified or dependencies are missing. Fix the current package before advancing to the next unit.

Video review links use the matching Google Drive uploads. Source links pin a specific revision. Keep technical delivery, editorial approval and publication distinct.

## Adding a unit

Edit the working production.json once. Derive scene order, frame offsets, chapter times, render choices and mix boundaries through production.load(). Never copy a list of units into Python. The private Source folder carries a generated copy of that manifest. Run the extension test and deliver.py as described in BUILD.md. A changed unit requires a clean rebuild of the matching packages and successful verification against the actual cumulative MP4. Keep the approved revision available. Verify the exact Git tree and the downloaded package before advancing.

## Narration continuity

Treat each scene’s approved.json as a verbatim lock. Compare cue order, spoken words, guide, subtitles and timing to it before rendering. Keep visual directions and holds separate from speech. Use the picture to clarify a passage first. Require explicit author approval of a specific text change before editing a locked line or its reference. Keep a copy of the earlier version. Check the next unit’s first discovery before setting the outgoing camera and geometry.
