# Unit 5 · Ravi v1: changes log (Dec 23, 2026, overnight; NOT published)

Source: Cut 16 Unit 5 (3,075 frames). v1: **3,085 frames (+10, two pauses)**, 1:42.83. Scene: `work/project/Direction-05-Ravi-v1.blend` (original kept as `Direction-05-Cut16-orig.blend`).
Scope: the 15 "apply overnight" rows of the Unit 5 inventory. 13 applied, 1 rejected after testing (U5-06), 1 found already done (U5-51). The 5 rows for Hadi are not applied; they're questions (HADI-QUESTIONS.md).

## Per-fix table (each fix had its own worker; times measured by the worker)

| Row | What changed (Unit 5 frame, word) | Worker time (edit / verify / total) | Estimate | Proof chosen and why |
|---|---|---|---|---|
| U5-03 | Print accent on SIZE badge: +3 f, 100 % on F137 "size" | 211 / 52 / 263 s (110 s lost to an OOM kill) | 480 s | Code (alpha curve hits 1.0 on F137) + 13-frame render: timing is a curve fact. |
| U5-06 | **Not applied.** Amber glow on 13 arrowheads on "direction." F222 | 190 / 215 / 405 s | 660 s | 3 PNG pairs: needed eyes on contrast. Glow lowered head-vs-paper contrast 53 → 25 levels, so it hides the heads. Became Q2. |
| U5-12 | SPEEDBOAT tag: was a dark rectangle fading up F401–417; now hidden until F409, 3 % dot → 100 % at F417 (ease-out), plate + lettering as one unit, Unit 1's three bounces (contacts 426/432/436), settled before the lift at F437; leader stays attached | 405 / 70 / 475 s | 960 s | Code (scale, gap ≤ 0.01 px, screen-up hops) + strip: motion shape needs a look. Reusable `items/W12/tag_grow.py`. |
| U5-14 | HOUSEBOAT tag: same grow as SPEEDBOAT; dot F458 → 100 % F466 on "above"; bounces land 475/481/485, settled as the drop starts F485 (landing moved from F484 because a later landing would put the bounces inside the drop) | 210 / 120 / 330 s | 600 s | Code + 15-frame strip. |
| U5-20 | Galleon highlight −3 f → 100 % on F639 "history," | 186 / 48 / 234 s | 480 s | Code + 12-frame render. |
| U5-21 | Cutter + speedboat highlight −3 f → "speed" F661 (merged blend shows F660, −1 f, inside ±1) | 136 / 89 / 225 s | 480 s | Code (alpha values prove landing). |
| U5-24 | Pause after "But what makes them all boats?": 1.41 → 1.61 s. Picture holds F821 ×6 (camera still), voice gets 9,600 silent samples at the same moment | 0 / 388 / 388 s | 480 s | Analysis only; applied at assembly (voice moved whole). |
| U5-27 | Glow on the distant hearth + heart on "is." F1031 (Units 1–3 glow mechanism, peak 0.6, centre +16.6 luma, no clipping) | 250 / 55 / 307 s | 660 s | 2 peak-test renders: glow strength needs pixels. |
| U5-34 | Pause "…runs together." → "There are two ways": 0.577 → 0.710 s. Hold F1439 ×4 (last still frame; the shimmer runs through the gap), voice +6,400 samples. Picture trails voice 4 f over F1440–1446, max 8 luma levels (invisible) | analysis 318 / 60 / 378 s | 480 s | Analysis; applied at assembly. |
| U5-45 | "boatness" card lettering +4 f → 100 % on F2447 "Boatness." (porcelain + edge were already on the word) | 150 / 190 / 278 s | 480 s | Code + 20-frame render. |
| U5-46 | "ness" ending accent −7 f → F2500 "ness" | 125 / 61 / 186 s | 480 s | Code. |
| U5-47 | "kind" −11 → F2554, "ness" −11 → F2580 "kindness." | 190 / 30 / 220 s | 480 s | Code. |
| U5-48 | "dark" −11 → F2608, "ness" −11 → F2629 "darkness." | 150 / 89 / 239 s | 480 s | Code. |
| U5-49 | "boat" root −7 → F2662 "boat". Its rise now crosses the fading "ness" at ~F2653 (was 7 f later; judged not confusing; your eye to confirm) | 106 / 106 / 212 s | 480 s | Code. |
| U5-51 | **No change.** The Keystone amber edge already warms on "understood" (F2732–2792; measured change 35,757 px, up to 93 levels). The inventory missed it. | (coordinator, ~1 min) | — | Pixel measurement of Cut 16. |

Merge: all applies run in order on one scene copy (2.6–10.4 s each). After merge every landing is 0 or −1 f, and every untouched curve is identical (signature check).

## Render
- One full-unit re-render at `-t 1` (Unit 4 render was running at `-t 2`), 4 chunks one after another: 172 + 133 + 229 + 140 s = 674 s (11.2 min) for 3,075 frames; assembly + encode 358 s.
- Why not splice only the changed frames: unchanged frames re-rendered now differ from Cut 16's decoded frames by up to 31–101 luma (encoder generations), so splices would show seams. Same choice as Unit 3.

## Audio (final)
- Voice: Cut 16 voice takes, each moved whole; silence inserted only at the two pauses.
- Music: `clean-music/units/u5-clean-bed.wav` (job J9): the clean recording from 59.372 s, one continuous run, volume only, ducking re-timed to the pauses. Mix = voice + bed.

## Lessons
- Cap parallel Blender verify workers at about 4 (each ~600 MB); 6+ caused an OOM kill.
- Test the seam before planning a splice; this time it failed and forced a full render.
- An accent must raise contrast on its background; test it in pixels (U5-06).
- Check the screen before proposing: U5-51's accent already existed.

## Follow-up after independent review (Dec 23, 2026 ~06:21–06:45 EST, worker W12L)
| Row | Change | Edit / check / render | Why this render |
|---|---|---|---|
| U5-12 / U5-14 leader lines | SPEEDBOAT (F409) and HOUSEBOAT (F458) leader lines no longer snap on at full strength while the tag is a 3 % dot. Each line's opacity now follows the tag's own grow profile over the same 8 frames (0.02 → 0.20 → 0.35 → … → 0.78 at full size), so line and tag arrive together. Geometry unchanged (the tag end still rides the growing, bouncing plate). | 8 s / 33 s (curve signature: only the 2 leader alpha curves of 9,473 changed) + 9 s proof frames (F409/411/413) | One proof frame set, then only 405–420 and 454–470 re-rendered (10 s + 8 s at -t 1), spliced. A curve check alone can't show visibility, so the pixels were checked. |
| HADI-QUESTIONS.md | Times now in the v1 video (Cut 16 film time in brackets); "(C)" spelled out; internal beat label removed from Q6 heading; Q2 no longer cites Unit 3 v2's galleon glow, cites the 3:1 contrast standard. | ~2 min | No render. |

**Why fade with the tag (not draw out from the boat):** every connecting line in Unit 5 enters by fading in (the wire-boat lines, F1995–2273), and in Cut 16 these two leaders faded in together with their tag. Tying the fade to the tag's own grow keeps the "grow from a dot" entrance and the unit's line language.

**Splice:** seam test passed (unchanged edge frames 405–408, 418–420, 454–457, 467–470 differ from the full render by mean ≤ 0.15 levels). Re-assembled with `scripts/assemble_u5v1_leader.py` (220 s); audio is the same final mix file (SHA-256 unchanged) and decodes bit-identical (same audio MD5). Previous file kept as `deliver/Unit-05-Ravi-v1-pre-leader.mp4`.
