# Section Zero editing review

**Scope** — Units 1–4 and the handoff to B049 at 336.307255 seconds. The picture and sound reference is [Muse's 3e59ba8 cut](https://github.com/hadi-nayebi/hadosh-production-contexts/tree/3e59ba8293cb35f8f9df57c37a19308080eed8bc/section-zero/muse-polish/system). The comparison also covers the equivalent 42fbe55 object reorganization. Later changes to the grid and the B045 speedboat timing are a different edit. This branch keeps the earlier cut for a controlled comparison.

**Start with a moment.** At 1:09.392 the [locator](tools/locate.mjs) returns U02 → U2-S2 → B014, 1.25 seconds inside the beat. A temporary request to move the galleon 40 pixels for 0.8 seconds changes one record in [U2-S2.json](scenes/section-zero/scenes/U2-S2.json). The shadow follows, the label stays fixed and no audio or beat timing changes. The [second test](tests/moment.py) moves the “twice” token with its glow. Both edits leave the film unchanged after testing.

**Why separate scene files?** An agent can read the beat returned by the locator, see the surrounding choreography and edit one scene. With the same canonical serialization, a randomly chosen beat would sit in a unit file averaging 122 KB. A separate scene averages 24 KB including its wrapper. A beat alone averages 6.9 KB, but splitting it would also require writing a sibling file and updating the parent order. A scene keeps that split in one file. Of 1,176 distinct pairs of beats, 46 share a scene and 292 share a unit. These are counts of shared files. A stale full-cut preview still requires a fresh check before applying it.

An initial test inspected the CSS of an inactive galleon and could pass without moving anything onscreen. A later test moved the active image but left its shadow behind. The locator now evaluates ancestor visibility, time maps and opacity. The compiler binds twelve contact shadows to their objects. Rendered regression tests check the visible displacement and unedited neighbors in both playback directions.

[Make a first edit](COMPOSITION.md) · [Preview and apply a plan](tools/EDITING.md) · [Review word timing](WORD_TIMING.md)

## Self-assessment

Scores are engineering judgments out of ten for the tested cut. A 10 means a bounded requirement was checked exhaustively in this scope. A 9.5 means the core edit works on the film with a documented limit on generalization. Scores between those values reflect the breadth of coverage. None is a probability or an audience rating.

| Criterion | Earlier | Now | Evidence and remaining judgment |
| --- | ---: | ---: | --- |
| Preserve Muse's branch | 10 | 10 | All work stayed on the separate review branch. No merge, publication or edit to Muse. |
| Preserve picture | 9.5 | 9.7 | 138 full-resolution images matched a freshly repainted reference. The forward drawing trace also matched at 10,180 positions. One exact boundary has a deliberate correction, detailed below. |
| Preserve sound | 9.5 | 9.8 | Both 48 kHz stereo mixes matched to within repeat-render precision through two seconds of Unit 5. A full listening review remains separate. |
| Film → unit → scene → beat | 9 | 10 | The manifest owns four ordered units, which own 20 scenes and 49 beats. All 73 items were individually removed in disposable edits. |
| Stable identity and references | 8 | 9.7 | ID-based moves and replacements preserve mounts and adjacent work. Missing or duplicate IDs, stale replacements and dangling references are rejected. |
| Automatic downstream timing | 9 | 10 | All 73 half-second changes shifted every later beat exactly once. The original handoff, total duration and continuity were checked. |
| Pause ownership | 8 | 9.8 | Local speech spacing, beat pauses, scene holds and unit holds have distinct owners. The split and hold tests preserve the two source slices. |
| Background music | 7 | 9.6 | The score keeps a bar grid across cuts. Short edits can omit a fill. Extensions of 100 and 600 seconds add one and four joins. New musical phrasing needs listening. |
| Sound effects | 8 | 9.7 | Both shutters belong to their beats. They follow edits. Invalid effect sources are rejected. |
| Narration | 7 | 9.7 | 55 local voice clips keep their takes, trims and onset offsets. A conflict unique to the Ravi track is caught even when the mixed track works. |
| Word synchronization | 5 | 9.5 | 951 markers cover the spoken text. A test pulse on “One” in B009 follows the two takes at 2.3137 and 1.7237 seconds. New acoustic estimates have finite precision. |
| Asset independence and reuse | 7 | 9.6 | Shared identities, local asset substitution and a one-shot prop change were tested. New imagery still needs a registered asset. |
| Beat insertion and splitting | 7 | 9.6 | The B047 split preserves both voice modes, shot and marker IDs. Gaps are rejected. A new cut inside a camera move needs an intermediate pose. |
| Beat removal and reordering | 5 | 9.8 | All 49 removals and cross-unit moves worked. Of 48 adjacent swaps, 47 worked immediately and the conflicting swap passed after the local hold. |
| Scene removal and reordering | 5 | 9.8 | All 20 removals, 20 cross-unit moves and 19 adjacent swaps compiled. All six unit swaps passed too. |
| Camera ownership | 4 | 9.5 | Local shots select reusable moves. Changing an eye key changed projection inside the move while preserving endpoints and later views. Creating a new route still requires a path. |
| Visual continuity after edits | 3 | 9.5 | B043's move changed three joins. Rendered entries and repeated seeks matched. Removing U4-S5 kept silent screen travel into B049. New story order still calls for creative review. |
| Detection of unsafe edits | 5 | 9.7 | Checks include both voices, camera paths, references and stale inputs. A simulated failure on the second file restored the first. Semantic storytelling errors need an editor. |
| Documentation and handoff | 8 | 9.7 | The guide includes an ownership map, expected timing deltas, worked edits, recovery and repeatable checks. |
| Independent authoring | 6 | 9.5 | A separate two-scene, six-beat unit plays in both modes and inserts at 133.07415 seconds using JSON and existing assets. A new author has not completed a blind usability study. |

## What the tests establish

1. **Edit safety.** [The stress test](tests/stress-edits.mjs) makes 288 independent edits. The 287 valid changes compile. Moving B047 before B046 would overlap speech by 35.917 ms. The editor rejects it. A 40 ms pause after B047 fixes just that test order. [The file editor tests](tests/edit-cli.mjs) exercise actual writes and recovery on copies. The main film retains its approved order.
2. **Playback.** Browser rasterization left stale pixels on some jumps, including a small mark on a yacht. The player now refreshes the affected transforms and repaints the graded scene on large or backward jumps. [The seek test](tests/seek.py) compares direct access with forward rendering at 196 desktop positions and 196 phone-size positions. [The changed-join test](tests/joins.py) checks the moved B043, label overlap, the isolated B014 prop and silent travel. The phone check uses a 412 × 890 browser viewport.
3. **Reference fidelity.** [The picture test](tests/motion.py) checks PNGs and the identities of the images drawn. A freshly repainted reference avoids mistaking stale tiles in the old browser view for authored pixels. The 138 positions used 452 image paths. The separate forward trace compared DOM, SVG and canvas commands. [The sound test](tests/mix.py) compared 16,238,748 samples per channel in each voice mode. Peak absolute difference was about 1.2 × 10⁻⁷, also seen on rerendering the reference. The tests used Chromium 159 and verified local media.

## The exact start of B034

The [strict comparison](tests/motion.py) found equal IDs, start times and image sets at every beat start. It found 48 matching PNGs out of 49 at those exact instants. At 243.02915 s the reference still draws U03 and U3-S4 under U04 and U3-S5 because the outgoing layers end at 243.02915000000002 s. The reviewed cut assigns the boundary only to the incoming shot. The two players match one representable time step before and after it. This is an intentional correction. The strict test continues to flag the difference. No 30 fps sample lands on that instant.

## What remains shared

The ordered beat list determines the film clock. Original prop animations still use their own source coordinates inside a shared stage. They can span a cut, be sampled out of order or be replaced for one occurrence. Rewriting an entire recurring performance still calls for changes to its shared source. For a fresh scene, the [direction study](scenes/direction-study.json) demonstrates local artwork, camera and timing without an old stage.

The earlier production checks assume flat lists of beats, scenes and audio in each unit. Their structural check reports 20 layout and 49 membership findings, and the old editing script stops at its flat beat lookup. The same check counts 669 legacy node ownership flags, 353 direct asset uses and 21,001 numeric source-time entries, as in the comparison cut. These counts describe the retained source material and limit direct interchange. The [new edit checks](tests/editing.mjs) exercise the actual nested records, including the B047 split, B043.1 picture hold and linked B014 move. This review branch is independent of the live production workflow.

## Review boundaries

The new authoring model stops at the Unit 5 entrance. Later units retain their previous representation. The source edit includes a 125 ms trim into the first word of B018, marks beside two B042 labels and a score gain change 4.978 seconds after the first fill. These content decisions were left available for separate editing. The B020 overlay stays still over its pulsing stage element. The [word notes](WORD_TIMING.md) flag places where a critical cue merits listening.

Rendered samples cover the reference and selected changed joins. The mutation suite checks the structure, schedules and edit rules across the larger set. It cannot decide whether every reordering teaches the idea well. The public network path, a physical phone and a full human listening pass remain outside the verified results.
