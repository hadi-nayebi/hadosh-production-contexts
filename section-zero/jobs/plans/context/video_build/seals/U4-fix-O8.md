# Seal U4 FIX-O8 — unit-04 duplicated truths reconciled (Noema D97 O8, ruling n-3185)
- Maker: worker W10 (O8 reconciliation), 2026-12-19 14:52 EST.
- Winner (descriptive truth): `plans/context/compartments/unit-04.json` (landed abda983a, checker-clean).
  Staging copy: `system/scenes/section-zero/unit-04.json` on muse/sz-next a4cdc6b.
  Neighbours: `plans/context/compartments/unit-03.json` carry_out, `unit-05.json` carry_in.
  Approved reference: `plans/context/units/unit-04-APPROVED-v7.pdf` + `unit-04/VISUAL_NARRATION_v7.md` panels P1–P18.
- Method: whole-file recursive field diff (141 leaf diffs, mostly layer-list insertions shifting indices);
  each differing field group judged against the U3 carry_out / U5 carry_in contract
  (`plans/context/COMPARTMENT_HIERARCHY.md`: carry_out → next unit's carry_in, checked C23) and the approved panels.
  Staging copy alone in the config = 7 findings (C28×5 assets without kind, C23 carry_in at unit-04 and at unit-05), exit 1.
- No capture: descriptive-layer fix only, no film/render change in this job — no capture taken, explicitly.

## Field-by-field verdicts
| Field(s) | Staging vs winner | Verdict | Evidence |
|---|---|---|---|
| `unit.visual.carry_in` (4 entries: tray-world/speedboat-3d/houseboat-3d/readout-chip-620, PDF-precise poses) | differs from winner (= U3 carry_out verbatim: tray-plane/houseboat lower-left/speedboat lower-right/readout-chip-62 [6,2] TARGET) | SUPERSEDED — winner kept | C23: staging carry_in != unit-03 carry_out. Staging poses match approved P1–P2 better (houseboat right, readout settles [6,2,0]); owed as a neighbour job moving U3 carry_out + U4 carry_in together — not portable into unit-04 alone. |
| `unit.visual.carry_out[0].state.pose` (dot #F7F0D8 on #101418, 16.2:1, push continuous) | winner: "one tiny pale dot, hinge into Unit 5" (= U5 carry_in verbatim) | SUPERSEDED — winner kept | C23 at unit-05: staging carry_out != unit-05 carry_in. Owed with U5 carry_in in the same neighbour job. |
| `unit.visual.carry` | identical both copies | — | tray-world B037–B048, no diff. |
| `unit.visual.assets` (+camera-shutter, screen-dot, bracket-three-names, trial-3; b036-world kind dropped) | 5 entries, none with `kind` | PORTED with `kind` added (background/sfx/image/image/image); camera-shutter path corrected `assets/audio/sfx/…` → `system/scenes/assets/audio/sfx/camera-shutter.wav` | C28×5 fixed. Sha256 verified in staging tree: screen-dot, bracket-three-names, trial-3, camera-shutter (at corrected path) all match registry. |
| B037 layers +floating-speed-grid, guide-lines-to-axis, readout-623; layer ends `{voice_end, off:-0.20275}` | winner: 4 layers, ends `{take:B037, edge:end}` | PORTED | Approved P3: floating grid reference, guide lines, readout [6,2,3], SPEED label. |
| B037 choreography.move tail "climb does not start in B037"; `speedboat-climb-start` layer absent | winner: climb-start layer [4.7, take-end−0.19275] | SUPERSEDED — winner layer + choreo kept | Approved P4: "About one second before the beat ends the speedboat starts climbing toward the top edge, anticipating 'Watch the speedboat rise'." |
| B038 layers +b038-houseboat-wait, b038-drop-line-foot-ring, b038-still-hold | winner: speedboat-rise only | PORTED | Approved P5–P6: houseboat waits, drop line to foot ring, long still hold, no pulse on mark/stays put. Unit nodes houseboat-wait/drop-line-foot-ring/still-hold already in winner. |
| B038 `speedboat-rise` time/why (climb starts on Watch, word-pointer start) | winner: [0.25, 1.59], "finishes climb", pulse 0.25/B038.w01 | SUPERSEDED — winner layer kept | Approved P5 "finishes its climb" + P4 climb start in B037 (above). |
| B039 +boats-grid-clear [0, 0.25] fade | winner: arrow-flower-twelve only | PORTED | Approved P7: boats and grid clear, flower grows from +0.25. |
| B040 sfx-shutter at 0.5243→0.94 (+src, why); layers b040-arrow-flower-13ray, b040-keepsake-card, snapshot-flash [0.95,1.33] pulse B040.w04, snapshot-shrink | winner: flash [0.25,2.97] pulse B040.w03 | PORTED | Approved P8 flash on "picture": word table B040.w04 picture t0 0.82 + lead 0.25 = 1.07 beat-local; flash 0.95 = picture−0.12, shutter 0.94. |
| B041 layers b041-arrow-flower-13ray, b041-keepsake-card, search-hold to voice_end+0.32102 | winner: search-hold [0,2.44] only | PORTED | Approved P9: flower + keepsake held, silent pause. |
| B042 layers b042-arrow-flower-13ray, dim-eleven, pair-lit to voice_end, tip-ring-houseboat [0.76,1.1] pulse w04, tip-ring-cutter [2.02,…] pulse w07 | winner: keepsake-leave, pair-lit, single tip-rings pulse 0.8/w03 | PORTED | Approved P10 ring at each tip as name spoken: houseboat w04 onset 0.78, cutter w07 onset 2.04 (lead 0). |
| B043–B045 | identical | — | No diff. |
| B046 `fourth-slot` time[0]/pulse 2.2/B046.w11 → 3.4/B046.w12 + `fix` note (FIX-V1) | winner pre-fix | PORTED | Approved P16 fourth slot on "fourth number": w12 "fourth" onset 3.4 in this word table; staging fix note records the take-sha caveat. |
| B047 +bracket-three-names layer (box [196,546,354,46], geometry, text), trial-lines asset/box/geometry (trial-3 tip [688,612]), choreo bracket/trial-3 clauses | winner: right-angle-mark + trial-lines only | PORTED | Approved P17 bracket back to three names, trial lines on tray floor; asset sha verified (above). |
| B048 +screen-dot layer (box/geometry/asset), camera key at 3.91, choreo dot spec, retro-computer why, screen-push exit carry | winner: retro-computer + screen-push (exit fade) | PORTED | Approved P18 one pale dot, push continuous into Unit 5. Contrast 16.2:1 recomputed for #F7F0D8 on #101418; geometry 14.5 is the measured frame rgb(216,216,194) on black, stated in the layer why — both kept as labelled. |
| `unit.visual.nodes` +arrow-flower-13ray, +keepsake-card | winner: 4 nodes | PORTED | Approved P8–P10 carry spans B040–B042. |

## Result
- Reconciled unit-04.json sha256 `7dfe98d41eab23363b34f0aa385a18080c06f9ade08aa46193e14fbe88bcaa49`,
  installed at `plans/context/compartments/unit-04.json` and copied byte-identical into the local staging tree
  `system/scenes/section-zero/unit-04.json` — one descriptive truth, two locations, same bytes.
- Checker: `cd ~/workspace/section-zero/polish && python3 plans/core/compartments/check_all.py --config plans/context/compartments.config.json`
  → exit 0, 0 findings, all 14 units checked (summary by_check {}).
- Staging landing BLOCKED (not landed): `stage_writer.py enqueue FIX-O8 --root …/staging/section-zero/muse-polish
  --base-from …/pristine-a4cdc6b --msg "vbuild/FIX-O8: unit-04 compartment reconciled to landed copy"
  system/scenes/section-zero/unit-04.json` → exit 1, exact output:
  `REFUSED beat compartments: asset ravi-b026: file changed since measurement (sha256 mismatch; re-run tools/audio_meta.py --write); asset ravi-b026: dur_s 6.246667 but file is 5.827833 s; asset ravi-b042: file changed since measurement (sha256 mismatch; re-run tools/audio_meta.py --write); asset ravi-b042: dur_s 2.275708 but file is 2.240917 s; asset ravi-b043: file changed since measurement (sha256 mismatch; re-run tools/audio_meta.py --write) (plans/context/JSON_COMPARTMENTS.md)`
  Queue 0 after refusal (`--status`: head a4cdc6b, queue 0); nothing queued, `--once` not run.
  The refusing assets (ravi-b026/b042/b043) are not in unit-04.json — other workers' staging audio; not touched here.
  Staging branch muse/sz-next still holds the old unit-04 copy at a4cdc6b until the audio_meta gate clears and
  FIX-O8 is re-enqueued; the local staging tree file already holds the reconciled bytes.
- Staging commit sha: none (blocked above). Sz-jobs commit: this seal + reconciled unit-04.json, one Trees commit.
- Owed follow-ups: (1) re-enqueue FIX-O8 to staging once ravi-b026/b042/b043 measurements are refreshed by their owners;
  (2) neighbour carry job: U3 carry_out + U4 carry_in to the approved P1–P2 poses, and U4 carry_out + U5 carry_in
  to the screen-dot spec, moving both sides of each contract together (C23 stays 0).
