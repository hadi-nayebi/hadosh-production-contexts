# Section Zero · Five Direction revisions

The five spoken passages and the four changed visual sequences keep the established 30 fps cut clock. Use this section after the approved workshop. Full-film time equals the section timestamp plus 5:04.567.

- Beat 053, 5:35.734. The existing camera move reveals the common travel of the same arrows. The line no longer introduces a fourth direction during that move. The workshop's purpose question and the later purpose comparison carry the case for a new coordinate.
- Beat 090, 9:53.867. Show boatness alone, then the illustrative boat/ness split. The combination beat retains the same two pieces before the full phrase returns.
- Beat 092, 10:11.667. The definition reaches the aqua boat direction, and the gold boatness direction remains distinct. Read the close tips as related meanings.
- Beat 098, 11:00.833. Follow departure, crossing and landing inside the first chapter. Settle that chapter before introducing the coast and river chapters.
- Beat 103, 11:43.600. Swap the house inset's third displayed direction from material to location. Leave the rest of the map in place. The exact width still arrives with the GPT-3 line in the following beat. The return camera carries the revised recap on the same CRT.
- Separate review flag for Beat 105, 12:01.067. The question moves to a word in context while the picture still emphasizes model width. The first concrete interpretation waits until Beat 106. No edit to the wording or placement was approved in this pass.

## Rebuild

From the Continuity cut setup, put this directory at five/. Obtain the [Continuity cut and its editable package](https://github.com/hadi-nayebi/hadosh-production-contexts/commit/1e3b1a9d53a525395b24168c0c4cf2e8c364b20e) and follow the existing inputs and dependencies in rel/README.md. The baseline MP4 and baseline narration must sit together in final/. The aligned readings, timings and recap texture are in this package. The optional preparation step uses the local Whisper recognition model.

```sh
export PYTHONPATH=rel:ground:source OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
mkdir -p five/renders
for n in 77 78 79 80 81 85 86 89 90 91; do
  python five/changes.py prior.mp4 --beat "$n" || exit
done
python five/changes.py prior.mp4 --screen
python rel/set3d.py five/assets/closing-map.png five/renders/exit.mp4 --seconds 15.8
python five/build.py final/Section-Zero-Direction-Continuity.mp4 master.mp4 five/Section-Zero-Direction-Five-Revisions.mp4
python five/verify.py final/Section-Zero-Direction-Continuity.mp4 five/Section-Zero-Direction-Five-Revisions.mp4
```

The new drawings reuse the teaching-map renderer, fonts, direction symbols and color palette. Remux the source picture between the affected cuts and preserve the exact audio packets outside the five chosen speech windows. Patch the middle of each window over its aligned existing music bed. Refer to verification.json for the exact source comparisons and audio alignment. Human listening and editorial approval are separate from the mechanical checks.
