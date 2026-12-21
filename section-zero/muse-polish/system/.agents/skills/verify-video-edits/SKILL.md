---
name: verify-video-edits
description: Check Section Zero JSON edits for dangling references, timing changes, broken transitions, asset scope and visual or audio regressions before review.
---

# Verify a contained video edit

Work in a trusted checkout at `section-zero/muse-polish/system/`. Identify the active root, the intended edit, neighboring joins, affected assets and expected duration change. Keep a clean comparison copy. An unchanged duration is expected for a straight split or reorder. A longer take can shift later starts without changing later beat-local timing.

## Run the compiler on both versions

Use Node 20 or newer. The [read-only check](scripts/check-edit.mjs) runs this checkout's player and audio code on local JSON. It does not fetch media. Run before editing, then repeat with `after.json` in the same temporary directory. Keep the snapshots out of the repository.

```sh
work=$(mktemp -d)
entry=scenes/section-zero-b001-035.final.json
check=.agents/skills/verify-video-edits/scripts/check-edit.mjs
node "$check" "$entry" U01 U02 U03 U04 > "$work/before.json"
```

```sh
node "$check" "$entry" U01 U02 U03 U04 > "$work/after.json"
diff -u "$work/before.json" "$work/after.json"
```

Add the new unit ID to the second command when testing another unit. The IDs select strict ownership checks. The dependency scan still covers the full resolved picture, layers and audio. The report lists beat starts, ends, source windows and visual hashes. For each mode, voice rows contain clip ID, asset ID, file offset, beat-local start and end, selected voice and gain.

A nonzero result requires inspection. A resolver error can prevent a snapshot. A completed snapshot lists detected problems at the end. Distinguish existing findings from newly introduced ones. The baseline at `12b3cd2` already has descending opacity times on `origin-dot-lifted` in the root picture. Check the intended fade before changing it. Never sort all tracks blindly.

The check covers selected parts of the structure, including direct asset and signal fields and numeric node track order. It cannot verify every nested reference, external file, selected frame, semantic word cue, music edit or camera trajectory. Compare the source diff and actual playback too. Use the player resolver for scene ownership. Older capture helpers can omit scene layers.

## Compare by identity

- Check complete coverage of each edited unit, unique IDs, contiguous scene endpoints and every source and destination join. Compare the resolved order with the requested order. Find all consumers of retired IDs, including music, variants, shared objects, masks and story references.
- Check the changed beat's visible picture source. Sample immediately before and after the cut. A new silent beat with no source clock needs its own or a parent picture. Confirm that a pause holds the intended pose.
- Compare unchanged beats at **the same local offset**. Before the edit their starts must match. After it their start times must differ only by the expected cumulative shift. In a move also compare the material between the old and new positions. Check the selected audio windows in every voice mode for overlap, gaps, missing onsets or a repeated phrase.
- Confirm every changed asset exists, decodes, and matches its recorded hash. Check shared assets in all consumers. Verify that the player code is unchanged for an ordinary film edit.

## Watch and listen

Serve the working directory on loopback, for example with `python3 -m http.server 8080 --bind 127.0.0.1`. Open [the generic player](http://127.0.0.1:8080/compiler/v2/player.html?scene=../../scenes/section-zero-b001-035.final.json&voice=mixed) and repeat with `voice=ravi`. Substitute the active root if different. When the page is ready, `await window.museFilm.renderTime(SECONDS)` in the console selects a frame while playback is stopped. Reload before playing from the beginning.

Watch the entire affected action and both joins at normal speed with audio. Check desktop and phone widths, then seek across the joins on the review player. Follow the same objects, shadows and origin. Check camera position, direction, velocity and framing through the move. Listen for cut consonants and doubled words and check emphasis against the selected take. Inspect transitions and A/B re-entry when affected. For a lock decision, compare the entire protected interval with the accepted reference.

Report the tested revision, intended changes, observed differences, pre-existing findings, fixes and outstanding evidence. A matching timeline or successful render cannot establish editorial approval.
