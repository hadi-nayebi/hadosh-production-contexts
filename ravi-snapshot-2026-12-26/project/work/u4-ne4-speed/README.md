# U4-NE4-SPEED-PULSE — speed already glows on the word; no second pulse

Fill: `unit4-build/spec-rows-NE4-speed-fill.json`, apply after the NE-1 fill and
the NE4 pulse fill. Entries 0: declaration only, in
`values.speed_glow_existing`. Live spec and the spec-c2 copy untouched.

## Census (word frame 1139)

Census members 44: speed axis subtree, SPEED tag family, grid lines drawn
38 of 38. Drawn speed members: `B036 | Speed axis` runs [[58, 1325]] and its
mesh `Spindle | inlay` runs [[58, 1325]], material `Speed grid | Spindle`.
Not drawn: `Arrowhead` runs [[58, 514]], `Tag | SPEED` runs [[84, 514]],
`Ink | SPEED` runs [[84, 514]], `SPEED | enamel` runs [[84, 514]].
The spindle material's only drawn user at the word is `Spindle | inlay`.

## What pulses

The drawn speed axis already acknowledges the word: material glow channel
`Speed grid | Spindle` in look.json, window [1135, 1147], peak plateau
[1139, 1141] — peak on the word frame 1139, base restored by 1147.
base_rgb [0.127438, 0.119538, 0.093059], peak_rgb [0.79841, 0.394036,
1.572434], peak_over_base [6.265, 3.296, 16.897]: far above the tag-pulse
brightness mapping on every channel, so no amplitude is added.

Sibling axis-glow grammar is the same: size window [1095, 1109] plateau
[1100, 1102] on its word, history window [1109, 1123] plateau [1114, 1116]
on its word. A second, later speed pulse would double-acknowledge speed and
retime it off that grammar; scaling the data axis was refused. Hadi judges
strength and timing in the chunk watch.

## Proof

From PROJ `python3 work/u4-ne4-speed/build_fill.py` (log build.log) and from
PROJ `python3 work/u4-ne4-speed/proof_speed.py` (log proof.log), heavy runs
under cpulock. In-memory spec-c2 copy, NE4 pulse fill applied first
(NE4 was_keys match spec-c2, entries 9), then this fill: census files 19,
judged 1620, unjudged 0, maxdiff 0.0 over frames 1 to 1962, CHECK PASS.
Known-bads caught 5 / 5: shifted peak, outside-window change, empty fill
without declaration, invented axis-scaling entry, wrong declared peak.
PROOF PASS.
