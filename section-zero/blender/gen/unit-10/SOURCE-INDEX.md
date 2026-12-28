# Direction · sources for Units 1–10

These are development branches of [hadosh-production-contexts](https://github.com/hadi-nayebi/hadosh-production-contexts). A checkout of Unit 10 does not contain the complete history of the earlier units. Use each pull request's Files changed tab to inspect its full contribution. Each source link here pins a reference revision. Record the live head as well if it has advanced.

| Scope | Development branch | Source at reference revision |
| --- | --- | --- |
| Original Unit 1 mechanism | [#76 · codex/section-zero-blender-unit-01](https://github.com/hadi-nayebi/hadosh-production-contexts/pull/76) | [df903c106e](https://github.com/hadi-nayebi/hadosh-production-contexts/tree/df903c106e2e38198973471ce01513da2286f6ec/section-zero/blender/unit-01) |
| GEN atelier and kit | [#82 · ravi/direction-unit01-gen](https://github.com/hadi-nayebi/hadosh-production-contexts/pull/82) | [46f30a0b92](https://github.com/hadi-nayebi/hadosh-production-contexts/tree/46f30a0b92278d728b2300ef4796ae28d7e6b0d3/section-zero/blender/unit-01-gen) |
| Units 1–2 and linked kit | [#83 · codex/direction-approved-opening](https://github.com/hadi-nayebi/hadosh-production-contexts/pull/83) | [b65cc58759](https://github.com/hadi-nayebi/hadosh-production-contexts/tree/b65cc58759a4510cbd2fc0d328534f0e59b4889d/section-zero/blender/gen) |
| Unit 3 | [#86 · codex/direction-03-06](https://github.com/hadi-nayebi/hadosh-production-contexts/pull/86) | [266dd428b2](https://github.com/hadi-nayebi/hadosh-production-contexts/tree/266dd428b2a76c9a749d20573086705720a5e4ec/section-zero/blender/gen/unit-03) |
| Unit 4 | [#87 · codex/direction-unit04](https://github.com/hadi-nayebi/hadosh-production-contexts/pull/87) | [4a39f85d5a](https://github.com/hadi-nayebi/hadosh-production-contexts/tree/4a39f85d5abaa9e2947b80131d3db72a10e89880/section-zero/blender/gen/unit-04) |
| Unit 5 | [#84 · codex/direction-unit05](https://github.com/hadi-nayebi/hadosh-production-contexts/pull/84) | [6186f5fa0d](https://github.com/hadi-nayebi/hadosh-production-contexts/tree/6186f5fa0d179cd69ebba222224e3ef8e0d2680b/section-zero/blender/gen/unit-05) |
| Unit 6 baseline | [#85 · codex/direction-unit06](https://github.com/hadi-nayebi/hadosh-production-contexts/pull/85) | [233558cb76](https://github.com/hadi-nayebi/hadosh-production-contexts/tree/233558cb76b5e2a71e168fc545ee222d02f9e2b8/section-zero/blender/gen/unit-06) |
| Unit 7 and revised Unit 6 lead-in | [#89 · codex/direction-unit07](https://github.com/hadi-nayebi/hadosh-production-contexts/pull/89) | [b856d12053](https://github.com/hadi-nayebi/hadosh-production-contexts/tree/b856d12053352bb02fda59e461075e9071f2fe4f/section-zero/blender/gen/unit-07) |
| Unit 8 | [#88 · codex/direction-unit08](https://github.com/hadi-nayebi/hadosh-production-contexts/pull/88) | [270ae8fb84](https://github.com/hadi-nayebi/hadosh-production-contexts/tree/270ae8fb8484be59535ed445b1a6dc2d535cb375/section-zero/blender/gen/unit-08) |
| Unit 9 and preceding assembly | [#90 · codex/direction-unit09](https://github.com/hadi-nayebi/hadosh-production-contexts/pull/90) | [e33c282bf1](https://github.com/hadi-nayebi/hadosh-production-contexts/tree/e33c282bf142c5a9d7b6c6e927bb3a08ede9d7d5/section-zero/blender/gen/unit-09) |
| Unit 10 map and camera | [#91 · codex/direction-unit10](https://github.com/hadi-nayebi/hadosh-production-contexts/pull/91) | [5fae9554c3](https://github.com/hadi-nayebi/hadosh-production-contexts/tree/5fae9554c3d386e97bd70c8b5595cc61c38abe3c/section-zero/blender/gen/unit-10/filmwork/r3) |

## Checking continuity

* Trace the grid, arrowheads, dashes, type, object links and camera through the GEN kit, the concept-space library and each unit’s local transformations. Compare effective projected sizes, positions and geometry as well as filenames. Establish what is linked, copied, adapted or newly drawn.
* Inspect the Unit 7 assembly and the Unit 9 assembly separately. Record the exact input revision used for a join. A later generator on a sibling branch does not establish what appeared in an earlier export.
* For Unit 10, use the [current R3 build instructions](filmwork/r3/README.md) on this branch. The pinned Unit 10 link above refers to the map and shot sources before the staging compatibility update. The isolated camera proof plays 480 frames in 16 seconds, spanning 32 seconds of map time. Use the full 30 fps scene for pacing. A survey can use a generated entrance fixture. For a seam test supply the actual preceding exit and compare the last rendered picture to the opening sequence.
* Report each finding with the revision, object or source path, frame, comparison, viewer impact and a minimal reproducible test. Identify evidence from rendered output separately from predictions based on code.
