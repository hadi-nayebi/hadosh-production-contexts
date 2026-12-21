# Editing a cut by ID

Run from the system directory with Node 18 or newer. Keep a clean copy or a branch for review. Use the film's own compiler beside this tool. No package install is needed.

## Start from a moment

Suppose the request is “At 1:09.392, move the picture of the galleon 40 pixels right for 0.8 seconds. Leave the label where it is.”

```sh
film=scenes/section-zero-b001-035.final.json
node tools/locate.mjs "$film" 1:09.392 > location.json
node tools/at.mjs "$film" 1:09.392 0.8 comparison-galleon-print '{"x":40}' > plan.json
node tools/edit.mjs "$film" plan.json > preview.json
```

The lookup follows the picture clock, nested group clocks and visibility. It returns U02 → U2-S2 → B014, 1.25 seconds into the beat. The plate on screen is `comparison-galleon-print`. The similarly named `rank-print-galleon` is inactive and the plan generator rejects it. The contact shadow follows the image through the stage plan’s attachment list. The label is independent. A node can be active behind another object, so check the rendered result.

The generator translates the original timestamp into a local interval of 0.85–1.65 s. It eases in and out over 0.1 s. The resulting plan contains a guarded replacement of B014. The only file changed on apply is [U2-S2.json](../scenes/section-zero/scenes/U2-S2.json). The visual change moves with the beat if it is subsequently reordered. Keep the plan outside the live cut. Read the preview, then use the apply command below.

The time is the centre of the window. Values for `x`, `y` and `angle` are offsets. Values for `scale` and `opacity` are multipliers. A request crossing a beat boundary requires explicit changes to each affected beat. The generator refuses to overwrite an overlapping adjustment. A positional change to the “twice” token carries its attached glow. The same rule applies to twelve image and contact-shadow pairs. A shared camera or a new pose belongs in the stage plan.

Use `--voice ravi` with the locator to check a different reading. Its word is the last indexed onset within the current spoken clip. For an effect that must follow a word after a new recording, use a word ID as described in [WORD_TIMING.md](../WORD_TIMING.md).

## Split one recorded line

For one shared recording and a stationary shot use a cut measured in the original recording.

```sh
node tools/split.mjs "$film" B047 B047.1 1.49 1.77 > split.json
node tools/edit.mjs "$film" split.json > split-preview.json
```

Here 1.49 s in the WAV corresponds to 1.92 s of picture. B047 keeps five words and B047.1 gets the other twelve. The 1.77 s pause moves B048 and later beats exactly once. Only [U4-S4.json](../scenes/section-zero/scenes/U4-S4.json) changes. For several takes or a moving camera, use the explicit two-record split described below.

## Preview a move

Save this array as `plan.json`. It moves B043 after B046 and keeps its shot, narration, words and beat effects together.

```json
[
  {"op":"move","kind":"beat","id":"B043","to":"U4-S4","after":"B046"}
]
```

```sh
film=scenes/section-zero-b001-035.final.json
node tools/edit.mjs "$film" plan.json > preview.json
cat preview.json
```

On the reference cut, B042 now leads to B044. The other new joins are B046 → B043 and B043 → B047. Check all three in playback. B043 retains its contrast shot, 19 word markers and voice clip. Both voice modes still schedule 195 clips and Unit 5 starts at the same time.

Only the following command applies the reviewed plan. The revision covers the plan, compiler and input files. If the revision changed, preview again.

```sh
node tools/edit.mjs "$film" plan.json --apply --expect "$(node -p 'require("./preview.json").revision')"
git diff -- scenes
```

## Write a plan

Each step sees earlier steps. The tool checks IDs as it goes and compiles the final cut before saving. Every operation needs a `kind` of `unit`, `scene` or `beat`. Use the ID shown in the authored JSON. The continuation and generated camera bridges are outside the editable tree.

| Operation | Fields and behavior |
| --- | --- |
| `hold` | Set `id` and nonnegative `seconds`. This replaces the existing hold at that level. Zero clears its effect. Beat pauses, scene holds and unit holds add together. |
| `move` | Give `id`, optional destination parent `to`, and a sibling `before` or `after`. Omit the sibling to append. Units have one parent. |
| `reorder` | Like `move` within the current parent. Omit `to`. |
| `insert` | Supply the complete `value` and destination `to` for a beat or scene. A unit value is a mount such as `{"source":{"$include":"section-zero/new-unit.json"}}`. Add new files before running the plan. |
| `replace` | Supply a complete `value` with the same ID. Edit a beat, a scene object or a unit source object in its existing file. Generate a guarded plan as shown below. |
| `remove` | Give `id`. If it is the only child, replace it in the same plan or set `prune` to `true` to unmount its empty parents too. Unmounted files remain available. |
| `split` | For a beat, supply `id` and a `value` array of two complete beats. Keep the original ID first. Partition its shot, text, clips, effects and markers explicitly. |

Keep editable unit and scene includes relative to the manifest. Each unit file holds one source object. Each scene file holds a one-element array. Inline sources and scenes also work. Including a JSON pointer as an editable mount, sharing an editable ID, and following symlinks outside the entry directory are refused.

## Replace a record safely

Generate the plan from the current record before editing. Each command writes a separate plan to standard output. Choose the record that owns the change.

```sh
node tools/edit.mjs "$film" --prepare-replace beat B042 > line.json
node tools/edit.mjs "$film" --prepare-replace scene U4-S4 > scene.json
node tools/edit.mjs "$film" --prepare-replace unit U03 > unit.json
```

In `line.json`, change the `at` of `voice-b042` inside `value.clips` from 0.06 to 0.26. Leave the ID and `expected` untouched. Run `node tools/edit.mjs "$film" line.json > preview.json`. On the reference cut both word highlights and the start of B043 shift 0.2 seconds later. Review and apply as above with `line.json` as the plan.

The complete `value` replaces the selected record. Omitting a field removes it. A scene value includes its beats. A unit value includes `unit` and `scenes`, keeping the original mount and its hold in place. Referenced files remain separate. The generated `expected` field rejects a stale record even if another editor changed it before your first preview. A hand-written plan without `expected` skips that check. Use the preview revision to catch changes made between preview and apply.

## Check timing and dependencies

For a separate example on the original cut, this plan adds half a second to B042 and removes the last voiced beat of Unit 4.

```json
[
  {"op":"hold","kind":"beat","id":"B042","seconds":0.5},
  {"op":"remove","kind":"beat","id":"B048","prune":true}
]
```

B048 was the only child of U4-S5. Its scene file stays on disk. The camera still has to reach the screen. The compiler supplies a silent 4.039125-second bridge, so removing that narration saves no picture time. The half-second hold moves the start of B049 to 336.807255 seconds.

Read `files` for the exact write set, `joins` for both sides of changed cuts and `shifted` for ranges sharing a start-time change. `dependencies` lists affected owners, shots, bridges, clip IDs, word IDs and linked pulses. `music` reports score edit times. Voice fallbacks count alternate takes the mode permits. A missing selected take, invalid trim, broken join or compiler error stops the batch.

A split must cover the same picture and audio source intervals and keep each original clip and marker ID once. Assign new IDs to additional pieces. Put each word with its recording slice. The [working B047 example](../tests/edit-cli.mjs) cuts the file at 1.49 seconds and its shot at 1.92 seconds, with five words before the cut and twelve after it. A shot that changes camera pose may require a new authored rig before it can be divided safely.

## Review and recovery

Previewing writes no film files. Applying stages every changed file, checks the inputs again, then replaces the files under an exclusive editor lock. An ordinary write failure rolls back earlier replacements. Independent readers may see a mixed cut during a multi-file save. Wait for completion before reloading playback. If the process is interrupted, inspect the manifest's sibling `.edit-lock` directory. Its `files.json` maps zero-based indexes to names and each numbered `.original` holds the previous file. Compare or restore those copies before clearing the lock.

Run `node tests/edit-cli.mjs` on a clean reference checkout to reproduce the examples and failure tests on temporary copies. For any new edit, play and seek through all reported joins in both modes. Compilation checks the schedule and declared media bounds. Listen for the actual words and inspect the rendered camera motion, captions and art.
