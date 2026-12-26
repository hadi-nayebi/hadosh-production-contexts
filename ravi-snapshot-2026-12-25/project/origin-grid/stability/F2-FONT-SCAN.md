# F2 — Font scan, Units 2–6 (Dec 24, 2026)

Read-only. No scene saved, nothing in the film changed. Blender 4.3.2, one run at a time under `render-slot/blender.lock`, 2 threads.

## Answer in one line

The Unit 1 letter-hole fault **does** repeat in Units 2–4, in exactly the same objects: the workshop desk words `WORDS` and `1, 2, 3…` (Fraunces Bold) sit in the Unit 2, 3 and 4 scenes too, not hidden. **No other text object in Units 2–6 uses a glyph with overlapping contours.** Units 5 and 6 are clean.

## Method

- Every `FONT` object in the five final scenes was listed from Blender (name, body, font, extrude, bevel, hide_render, collection, scale, bold/italic character formatting). 340 objects total. No object uses bold/italic character formatting, so the bold/italic font slots (all Bfont) never render.
- Each font file was scanned with fontTools: every glyph for printable ASCII plus common punctuation/accents, contours flattened, checked for (a) two same-winding contours that cross or nest (overlap), and (b) a single contour that crosses itself. Blender fills text even-odd, so either one leaves a hole in the face — the Unit 1 wedge fault (FRAME-AUDIT Group F).
- Font files scanned are the ones packed in the scenes (md5-checked identical across Unit 2/Unit 3 copies and `work/cut13/opening/fonts/`). There are **no font files in `kit/`** today.
- Bfont (Blender built-in) has no file to scan; DejaVuSans.ttf was scanned as its proxy. Bfont objects are print/cover digits and words at extrude 0.00025; proxy scan is clean for every character they use. Exact Bfont build not verified — see Uncertain.
- Unit 5 was scanned in `Direction-05-Ravi-v7-edits.blend`, not the 1.5 GB `-land` file (memory; same reason as FRAME-AUDIT). Text objects are not changed by the later grid bake / W1 / landing edits, but this was not re-proven on `-land` itself.

## Fonts: which glyphs are bad

| Font file | Bad glyphs (overlap or self-crossing) | Used in U2–U6 by |
|---|---|---|
| `Fraunces_700Bold.ttf` | `#$&*+23456789<>@ABEFHKMNPQRVWXYZ^abdefghkmnpqrtuvwxyz±¼½¾ÀÁÂÄÇÈÉÊËÎÑÔ×Ûßàáâäçèéêëîñôùúûüýÿ≠≤≥` | Fraunces Bold — Unit 2, Unit 3, Unit 4 |
| `Fraunces_400Regular_Italic.ttf` | `#$&*+23456789<>@ABEFHKMNPQRTVWXYZ^abdefghkmnpqrtuvwxyz±¼½¾ÀÁÂÄÇÈÉÊËÎÑÔ×Ûßàáâäçèéêëîñôùúûüýÿ≠≤≥` | Fraunces Italic — no object (datablock only) |
| `Lora_700Bold.ttf` | `+±Ç×ç≠` | Lora Bold — Unit 2, Unit 3, Unit 4, Unit 5 |
| `Oswald_700Bold.ttf` | `g±Çç≠≤≥` | Oswald Bold — Unit 2, Unit 3, Unit 4, Unit 5 |
| `DMMono_400Regular.ttf` | `Çç` | DM Mono Regular — Unit 2, Unit 3, Unit 4 |
| `WorkshopSerif-Bold.ttf` | `— none —` | Workshop Serif Bold — Unit 5, Unit 6 |
| `Caveat_700Bold.ttf` | `#$+DKQRTXY]gy±¾Ç×ßçýÿ≠` | Caveat Bold — Unit 6 |
| `DejaVuSans.ttf` | `Çç` | Bfont Regular — Unit 2, Unit 3, Unit 4 |

Notes on the fonts:
- **Fraunces (Bold and Italic) is the problem font.** Most letters and digits 2–9 are built from overlapping same-winding contours or self-crossing single contours (e.g. W: 2 contours, areas −716462/−792680, both also self-crossing; R, 2 overlap; 3, 5–9, M, N, P, V, Z self-cross). Almost any Fraunces word will hole somewhere. Clean Fraunces glyphs include C, D, G, I, J, L, O, S, T, U, 0, 1.
- **Lora Bold is clean for all letters and digits** (only `+ ± × ç Ç ≠` overlap). So `ENGLISH` (Lora) has no contour fault: N is a single, non-crossing contour. The cream wedge Hadi saw in the Unit 1 N is **not** explained by contour overlap — likely the enamel/sides/brass-lip layering or bevel, not proven here. Merging Lora overlaps (J23) will not change ENGLISH.
- Oswald Bold: only lowercase `g` (plus symbols) is bad; all capitals and digits clean. Oswald is used for capitals, so no object is affected.
- DM Mono: clean except `ç Ç`. Workshop Serif Bold: **completely clean** — and it carries almost all Unit 5/6 text. Caveat Bold has bad glyphs (`D K Q R T X Y g y` …) but its two Unit 6 bodies (`patrol`, `a home`) use none of them.

## Affected objects (the whole list)

4 objects in each of Units 2, 3 and 4 — the same workshop desk words as Unit 1, collection `07 • B001–03 / The task`, `hide_render=False`, collection not excluded, parent profile scale 1, no hide/scale keyframes on the objects or their profile parents. Whether they are in frame in Units 3–4 shots was not checked frame by frame; in Unit 2 the workshop is on screen.

| Unit | Object | Body | Font | Extrude | Bevel | Bad glyphs |
|---|---|---|---|---|---|---|
| Unit 2 | `B001 | Words | enamel` | `WORDS` | Fraunces Bold | 0.012 | 0.006 | RW |
| Unit 2 | `B001 | Words | sides` | `WORDS` | Fraunces Bold | 0.072 | 0.012 | RW |
| Unit 2 | `B003 | First numbers | enamel` | `1, 2, 3…` | Fraunces Bold | 0.012 | 0.006 | 23 |
| Unit 2 | `B003 | First numbers | sides` | `1, 2, 3…` | Fraunces Bold | 0.072 | 0.012 | 23 |
| Unit 3 | `B001 | Words | enamel` | `WORDS` | Fraunces Bold | 0.012 | 0.006 | RW |
| Unit 3 | `B001 | Words | sides` | `WORDS` | Fraunces Bold | 0.072 | 0.012 | RW |
| Unit 3 | `B003 | First numbers | enamel` | `1, 2, 3…` | Fraunces Bold | 0.012 | 0.006 | 23 |
| Unit 3 | `B003 | First numbers | sides` | `1, 2, 3…` | Fraunces Bold | 0.072 | 0.012 | 23 |
| Unit 4 | `B001 | Words | enamel` | `WORDS` | Fraunces Bold | 0.012 | 0.006 | RW |
| Unit 4 | `B001 | Words | sides` | `WORDS` | Fraunces Bold | 0.072 | 0.012 | RW |
| Unit 4 | `B003 | First numbers | enamel` | `1, 2, 3…` | Fraunces Bold | 0.012 | 0.006 | 23 |
| Unit 4 | `B003 | First numbers | sides` | `1, 2, 3…` | Fraunces Bold | 0.072 | 0.012 | 23 |

Consequence for J23: repointing only Unit 1 text at overlap-merged Fraunces leaves the same holed `WORDS` / `1, 2, 3…` in Units 2–4. The merged font must be repointed in **every** scene that carries the desk words (Units 1–4 at least), or the desk words must be removed/hidden where they are not the subject. Unit 2 is locked, so this is part of the same Hadi decision as the Unit 1 fix.

## Per-unit summary

| Unit | Scene | FONT objects | Extruded (extrude>0) | Flat | Fonts used | Affected |
|---|---|---|---|---|---|---|
| Unit 2 | `unit2-ravi-v1/work/project/opening/Picture-02-FINAL.blend` | 89 | 89 | 0 | Bfont Regular, DM Mono Regular, Fraunces Bold, Lora Bold, Oswald Bold | 4 |
| Unit 3 | `unit3-ravi-v3/work/project/opening/Picture-03-Ravi-v6.blend` | 91 | 91 | 0 | Bfont Regular, DM Mono Regular, Fraunces Bold, Lora Bold, Oswald Bold | 4 |
| Unit 4 | `unit4-ravi-v2/work/project/opening/Picture-04-Ravi-v5-final.blend` | 102 | 102 | 0 | Bfont Regular, DM Mono Regular, Fraunces Bold, Lora Bold, Oswald Bold | 4 |
| Unit 5 | `unit5-ravi-v2/project/Direction-05-Ravi-v7-edits.blend` | 10 | 0 | 10 | Lora Bold, Oswald Bold, Workshop Serif Bold | 0 |
| Unit 6 | `unit6-ravi-v2/v5-prep/Direction-06-Ravi-v5g-baked.blend` | 48 | 0 | 48 | Caveat Bold, Workshop Serif Bold | 0 |

- Units 2–4: every text object is extruded (labels 0.0015–0.002, desk words 0.008–0.072, print digits 0.00025). Apart from the desk words, all bodies use clean glyphs (Lora boat names, Oswald capitals, DM Mono readouts, Bfont print).
- Unit 5: 10 text objects, all flat (extrude 0): Oswald `HISTORY/SIZE/SPEED`, Workshop Serif `boatness/dark/kind/ness`, Lora `houseboat/speedboat`. All clean. A Fraunces Italic datablock exists but no object uses it.
- Unit 6: 48 text objects, all flat: 46 Workshop Serif (drum words, `boatness`, `common origin`, `houseboat`…), 2 Caveat (`patrol`, `a home`). All clean.
- Flat text fills even-odd too, so flatness alone would not have saved a bad glyph; Units 5–6 are clean because their fonts/bodies are clean, not because they are flat.

## Mesh-converted labels (not FONT objects)

Some labels are already meshes (e.g. Unit 3 `CANOE | enamel`, `EARLIER | enamel`, `SIZE | enamel`; Unit 5 tag porcelain/rim/leader meshes with FONT lettering). A mesh carries no font name, so these cannot be glyph-scanned from the scene. Their visible text is Oswald-style capitals / Lora-style lowercase, both clean for those characters, so the risk is low — but it is not proven object by object. If J23 merges fonts, mesh labels will not change; any holed mesh label would need rebuilding from text.

## Uncertain / not checked

- Bfont exact glyph outlines (proxy scan only, clean).
- Unit 5 `-land` file itself (scanned `-edits`; text objects assumed unchanged by later edits).
- Whether the desk words are in frame during Units 3–4 (present and render-enabled; camera framing not checked).
- The Unit 1 Lora `ENGLISH` N wedge: no contour fault found; cause still open (layering/bevel suspected).
- Mesh-converted label text (no font recorded in scene).
- Hole *size* per glyph was not measured; a flagged glyph holes somewhere, but some overlaps are at serif joins and may be invisible at label size. The desk-word glyphs W, R, 2, 3 are the proven visible ones (Hadi screenshots #1–3).

## Appendix — every FONT object, Units 2–6

### Unit 2 — `unit2-ravi-v1/work/project/opening/Picture-02-FINAL.blend`

| Object | Body | Font | Extrude | Bevel | Hide render | Bad glyphs |
|---|---|---|---|---|---|---|
| `B001 \| LLM` | `LLM` | DM Mono Regular | 0.001 | 0.0005 | False | — |
| `B001 \| Numbers \| brass lip` | `NUMBERS` | Oswald Bold | 0.008 | 0.002 | False | — |
| `B001 \| Numbers \| enamel` | `NUMBERS` | Oswald Bold | 0.009 | 0.001 | False | — |
| `B001 \| Numbers \| sides` | `NUMBERS` | Oswald Bold | 0.065 | 0.005 | False | — |
| `B001 \| Words \| enamel` | `WORDS` | Fraunces Bold | 0.012 | 0.006 | False | RW |
| `B001 \| Words \| sides` | `WORDS` | Fraunces Bold | 0.072 | 0.012 | False | RW |
| `B002 \| English \| brass lip` | `ENGLISH` | Lora Bold | 0.008 | 0.002 | False | — |
| `B002 \| English \| enamel` | `ENGLISH` | Lora Bold | 0.009 | 0.001 | False | — |
| `B002 \| English \| sides` | `ENGLISH` | Lora Bold | 0.065 | 0.005 | False | — |
| `B003 \| First numbers \| enamel` | `1, 2, 3…` | Fraunces Bold | 0.012 | 0.006 | False | 23 |
| `B003 \| First numbers \| sides` | `1, 2, 3…` | Fraunces Bold | 0.072 | 0.012 | False | 23 |
| `B007 \| Google` | `Google` | DM Mono Regular | 0.001 | 0.0005 | False | — |
| `B007 \| LANGUAGE MODELS` | `LANGUAGE MODELS` | Oswald Bold | 0.034 | 0.003 | False | — |
| `Clear plate \| Ink \| SIZE` | `SIZE` | Oswald Bold | 0.0015 | 0.0 | True | — |
| `Clear plate \| Ink \| anything` | `anything` | Lora Bold | 0.002 | 0.0 | True | — |
| `Clear plate \| Ink \| c. 1600` | `c. 1600` | Lora Bold | 0.0015 | 0.0 | False | — |
| `Clear plate \| Ink \| canoe` | `canoe` | Lora Bold | 0.002 | 0.0 | True | — |
| `Clear plate \| Ink \| canoe.001` | `canoe` | Lora Bold | 0.002 | 0.0 | True | — |
| `Clear plate \| Ink \| canoe.002` | `canoe` | Lora Bold | 0.002 | 0.0 | False | — |
| `Clear plate \| Ink \| galleon` | `galleon` | Lora Bold | 0.002 | 0.0 | True | — |
| `Clear plate \| Ink \| galleon.001` | `galleon` | Lora Bold | 0.002 | 0.0 | True | — |
| `Clear plate \| Ink \| galleon.002` | `galleon` | Lora Bold | 0.002 | 0.0 | False | — |
| `Clear plate \| Ink \| larger` | `larger` | Lora Bold | 0.0015 | 0.0 | True | — |
| `Clear plate \| Ink \| smaller` | `smaller` | Lora Bold | 0.0015 | 0.0 | True | — |
| `Clear plate \| Ink \| twice` | `twice` | Lora Bold | 0.0015 | 0.0 | True | — |
| `Clear plate \| Ink \| yacht` | `yacht` | Lora Bold | 0.002 | 0.0 | True | — |
| `Clear plate \| Ink \| yacht.001` | `yacht` | Lora Bold | 0.002 | 0.0 | True | — |
| `Clear plate \| Ink \| yacht.002` | `yacht` | Lora Bold | 0.002 | 0.0 | False | — |
| `Clear plate \| Tag \| 4` | `4` | Oswald Bold | 0.0015 | 0.0 | True | — |
| `Clear plate \| Tag \| 4.001` | `4` | Oswald Bold | 0.0015 | 0.0 | True | — |
| `Cover \| Dictionary` | `DICTIONARY` | Bfont Regular | 0.0015 | 0.00045 | False | — |
| `Cover \| English` | `E N G L I S H` | Bfont Regular | 0.0015 | 0.0004 | False | — |
| `Ink \| SIZE` | `SIZE` | Oswald Bold | 0.0015 | 0.0 | True | — |
| `Ink \| [8]` | `[8]` | DM Mono Regular | 0.0015 | 0.0 | False | — |
| `Ink \| anything` | `anything` | Lora Bold | 0.002 | 0.0 | True | — |
| `Ink \| c. 1600` | `c. 1600` | Lora Bold | 0.0015 | 0.0 | False | — |
| `Ink \| canoe` | `canoe` | Lora Bold | 0.002 | 0.0 | True | — |
| `Ink \| canoe.001` | `canoe` | Lora Bold | 0.002 | 0.0 | True | — |
| `Ink \| canoe.002` | `canoe` | Lora Bold | 0.002 | 0.0 | False | — |
| `Ink \| galleon` | `galleon` | Lora Bold | 0.002 | 0.0 | True | — |
| `Ink \| galleon.001` | `galleon` | Lora Bold | 0.002 | 0.0 | True | — |
| `Ink \| galleon.002` | `galleon` | Lora Bold | 0.002 | 0.0 | False | — |
| `Ink \| larger` | `larger` | Lora Bold | 0.0015 | 0.0 | True | — |
| `Ink \| smaller` | `smaller` | Lora Bold | 0.0015 | 0.0 | True | — |
| `Ink \| twice` | `twice` | Lora Bold | 0.0015 | 0.0 | True | — |
| `Ink \| yacht` | `yacht` | Lora Bold | 0.002 | 0.0 | True | — |
| `Ink \| yacht.001` | `yacht` | Lora Bold | 0.002 | 0.0 | True | — |
| `Ink \| yacht.002` | `yacht` | Lora Bold | 0.002 | 0.0 | False | — |
| `Numeral \| 2` | `2` | Oswald Bold | 0.0015 | 0.0 | False | — |
| `Numeral \| 4` | `4` | Oswald Bold | 0.0015 | 0.0 | False | — |
| `Numeral \| 8` | `8` | Oswald Bold | 0.0015 | 0.0 | False | — |
| `Print \| 0` | `0` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| 1` | `1` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| 2` | `2` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| 3` | `3` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| 4` | `4` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| 5` | `5` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| 6` | `6` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| 7` | `7` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| 8` | `8` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| 9` | `9` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| A` | `A` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| B` | `B` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| C` | `C` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| D` | `D` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| E` | `E` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| F` | `F` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| G` | `G` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| H` | `H` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| I` | `I` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| J` | `J` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| K` | `K` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| L` | `L` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| M` | `M` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| N` | `N` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| O` | `O` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| P` | `P` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| Q` | `Q` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| R` | `R` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| S` | `S` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| T` | `T` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| U` | `U` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| V` | `V` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| W` | `W` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| X` | `X` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| Y` | `Y` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| Z` | `Z` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Tag \| 4` | `4` | Oswald Bold | 0.0015 | 0.0 | True | — |
| `Tag \| 4.001` | `4` | Oswald Bold | 0.0015 | 0.0 | True | — |

### Unit 3 — `unit3-ravi-v3/work/project/opening/Picture-03-Ravi-v6.blend`

| Object | Body | Font | Extrude | Bevel | Hide render | Bad glyphs |
|---|---|---|---|---|---|---|
| `B001 \| LLM` | `LLM` | DM Mono Regular | 0.001 | 0.0005 | False | — |
| `B001 \| Numbers \| brass lip` | `NUMBERS` | Oswald Bold | 0.008 | 0.002 | False | — |
| `B001 \| Numbers \| enamel` | `NUMBERS` | Oswald Bold | 0.009 | 0.001 | False | — |
| `B001 \| Numbers \| sides` | `NUMBERS` | Oswald Bold | 0.065 | 0.005 | False | — |
| `B001 \| Words \| enamel` | `WORDS` | Fraunces Bold | 0.012 | 0.006 | False | RW |
| `B001 \| Words \| sides` | `WORDS` | Fraunces Bold | 0.072 | 0.012 | False | RW |
| `B002 \| English \| brass lip` | `ENGLISH` | Lora Bold | 0.008 | 0.002 | False | — |
| `B002 \| English \| enamel` | `ENGLISH` | Lora Bold | 0.009 | 0.001 | False | — |
| `B002 \| English \| sides` | `ENGLISH` | Lora Bold | 0.065 | 0.005 | False | — |
| `B003 \| First numbers \| enamel` | `1, 2, 3…` | Fraunces Bold | 0.012 | 0.006 | False | 23 |
| `B003 \| First numbers \| sides` | `1, 2, 3…` | Fraunces Bold | 0.072 | 0.012 | False | 23 |
| `B007 \| Google` | `Google` | DM Mono Regular | 0.001 | 0.0005 | False | — |
| `B007 \| LANGUAGE MODELS` | `LANGUAGE MODELS` | Oswald Bold | 0.034 | 0.003 | False | — |
| `Cover \| Dictionary` | `DICTIONARY` | Bfont Regular | 0.0015 | 0.00045 | False | — |
| `Cover \| English` | `E N G L I S H` | Bfont Regular | 0.0015 | 0.0004 | False | — |
| `Ink \| ,` | `,` | DM Mono Regular | 0.0015 | 0.0 | False | — |
| `Ink \| ,.001` | `,` | DM Mono Regular | 0.0015 | 0.0 | False | — |
| `Ink \| 01` | `01` | DM Mono Regular | 0.0015 | 0.0 | False | — |
| `Ink \| 2` | `2` | DM Mono Regular | 0.0015 | 0.0 | False | — |
| `Ink \| 4` | `4` | DM Mono Regular | 0.0015 | 0.0 | False | — |
| `Ink \| 6` | `6` | DM Mono Regular | 0.0015 | 0.0 | False | — |
| `Ink \| 7` | `7` | DM Mono Regular | 0.0015 | 0.0 | False | — |
| `Ink \| 8` | `8` | DM Mono Regular | 0.0015 | 0.0 | False | — |
| `Ink \| CANOE` | `canoe` | Lora Bold | 0.0015 | 0.0 | False | — |
| `Ink \| CANOE.001` | `canoe` | Lora Bold | 0.0015 | 0.0 | False | — |
| `Ink \| CARRACK` | `carrack` | Lora Bold | 0.0015 | 0.0 | False | — |
| `Ink \| CORACLE` | `coracle` | Lora Bold | 0.0015 | 0.0 | False | — |
| `Ink \| EARLIER` | `EARLIER` | Oswald Bold | 0.0015 | 0.0 | False | — |
| `Ink \| GALLEON` | `galleon` | Lora Bold | 0.0015 | 0.0 | False | — |
| `Ink \| GALLEON.001` | `galleon` | Lora Bold | 0.0015 | 0.0 | False | — |
| `Ink \| HOUSEBOAT` | `houseboat` | Lora Bold | 0.0015 | 0.0 | False | — |
| `Ink \| HOVERCRAFT` | `hovercraft` | Lora Bold | 0.0015 | 0.0 | False | — |
| `Ink \| KAYAK` | `kayak` | Lora Bold | 0.0015 | 0.0 | False | — |
| `Ink \| KAYAK.001` | `kayak` | Lora Bold | 0.0015 | 0.0 | False | — |
| `Ink \| LONGSHIP` | `longship` | Lora Bold | 0.0015 | 0.0 | False | — |
| `Ink \| RECENT` | `RECENT` | Oswald Bold | 0.0015 | 0.0 | False | — |
| `Ink \| RUNABOUT` | `runabout` | Lora Bold | 0.0015 | 0.0 | False | — |
| `Ink \| RUNABOUT.001` | `runabout` | Lora Bold | 0.0015 | 0.0 | False | — |
| `Ink \| SIZE` | `SIZE` | Oswald Bold | 0.0015 | 0.0 | False | — |
| `Ink \| SPEEDBOAT` | `speedboat` | Lora Bold | 0.0015 | 0.0 | False | — |
| `Ink \| TRIREME` | `trireme` | Lora Bold | 0.0015 | 0.0 | False | — |
| `Ink \| YACHT` | `yacht` | Lora Bold | 0.0015 | 0.0 | False | — |
| `Ink \| YACHT.001` | `yacht` | Lora Bold | 0.0015 | 0.0 | False | — |
| `Ink \| [` | `[` | DM Mono Regular | 0.0015 | 0.0 | False | — |
| `Ink \| [.001` | `[` | DM Mono Regular | 0.0015 | 0.0 | False | — |
| `Ink \| [8]` | `[8]` | DM Mono Regular | 0.0015 | 0.0 | False | — |
| `Ink \| ]` | `]` | DM Mono Regular | 0.0015 | 0.0 | False | — |
| `Ink \| ].001` | `]` | DM Mono Regular | 0.0015 | 0.0 | False | — |
| `Ink \| c. 1600` | `c. 1600` | Lora Bold | 0.0015 | 0.0 | False | — |
| `Ink \| c. 1600.001` | `c. 1600` | Lora Bold | 0.0015 | 0.0 | False | — |
| `Ink \| canoe` | `canoe` | Lora Bold | 0.002 | 0.0 | False | — |
| `Ink \| galleon` | `galleon` | Lora Bold | 0.002 | 0.0 | False | — |
| `Ink \| smaller` | `SMALLER` | Oswald Bold | 0.0015 | 0.0 | False | — |
| `Ink \| yacht` | `yacht` | Lora Bold | 0.002 | 0.0 | False | — |
| `Ink \| −5` | `−5` | DM Mono Regular | 0.0015 | 0.0 | False | — |
| `Print \| 0` | `0` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| 1` | `1` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| 2` | `2` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| 3` | `3` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| 4` | `4` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| 5` | `5` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| 6` | `6` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| 7` | `7` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| 8` | `8` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| 9` | `9` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| A` | `A` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| B` | `B` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| C` | `C` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| D` | `D` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| E` | `E` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| F` | `F` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| G` | `G` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| H` | `H` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| I` | `I` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| J` | `J` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| K` | `K` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| L` | `L` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| M` | `M` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| N` | `N` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| O` | `O` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| P` | `P` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| Q` | `Q` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| R` | `R` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| S` | `S` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| T` | `T` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| U` | `U` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| V` | `V` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| W` | `W` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| X` | `X` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| Y` | `Y` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| Z` | `Z` | Bfont Regular | 0.00025 | 0.0 | False | — |

### Unit 4 — `unit4-ravi-v2/work/project/opening/Picture-04-Ravi-v5-final.blend`

| Object | Body | Font | Extrude | Bevel | Hide render | Bad glyphs |
|---|---|---|---|---|---|---|
| `B001 \| LLM` | `LLM` | DM Mono Regular | 0.001 | 0.0005 | False | — |
| `B001 \| Numbers \| brass lip` | `NUMBERS` | Oswald Bold | 0.008 | 0.002 | False | — |
| `B001 \| Numbers \| enamel` | `NUMBERS` | Oswald Bold | 0.009 | 0.001 | False | — |
| `B001 \| Numbers \| sides` | `NUMBERS` | Oswald Bold | 0.065 | 0.005 | False | — |
| `B001 \| Words \| enamel` | `WORDS` | Fraunces Bold | 0.012 | 0.006 | False | RW |
| `B001 \| Words \| sides` | `WORDS` | Fraunces Bold | 0.072 | 0.012 | False | RW |
| `B002 \| English \| brass lip` | `ENGLISH` | Lora Bold | 0.008 | 0.002 | False | — |
| `B002 \| English \| enamel` | `ENGLISH` | Lora Bold | 0.009 | 0.001 | False | — |
| `B002 \| English \| sides` | `ENGLISH` | Lora Bold | 0.065 | 0.005 | False | — |
| `B003 \| First numbers \| enamel` | `1, 2, 3…` | Fraunces Bold | 0.012 | 0.006 | False | 23 |
| `B003 \| First numbers \| sides` | `1, 2, 3…` | Fraunces Bold | 0.072 | 0.012 | False | 23 |
| `B007 \| Google` | `Google` | DM Mono Regular | 0.001 | 0.0005 | False | — |
| `B007 \| LANGUAGE MODELS` | `LANGUAGE MODELS` | Oswald Bold | 0.034 | 0.003 | False | — |
| `Clear plate \| Ink \| CANOE.001` | `canoe` | Lora Bold | 0.0015 | 0.0 | False | — |
| `Clear plate \| Ink \| CARRACK` | `carrack` | Lora Bold | 0.0015 | 0.0 | False | — |
| `Clear plate \| Ink \| CORACLE` | `coracle` | Lora Bold | 0.0015 | 0.0 | False | — |
| `Clear plate \| Ink \| CUTTER` | `cutter` | Lora Bold | 0.0015 | 0.0 | False | — |
| `Clear plate \| Ink \| GALLEON.001` | `galleon` | Lora Bold | 0.0015 | 0.0 | False | — |
| `Clear plate \| Ink \| HOVERCRAFT` | `hovercraft` | Lora Bold | 0.0015 | 0.0 | False | — |
| `Clear plate \| Ink \| KAYAK.001` | `kayak` | Lora Bold | 0.0015 | 0.0 | False | — |
| `Clear plate \| Ink \| LONGSHIP` | `longship` | Lora Bold | 0.0015 | 0.0 | False | — |
| `Clear plate \| Ink \| RUNABOUT.001` | `runabout` | Lora Bold | 0.0015 | 0.0 | False | — |
| `Clear plate \| Ink \| TRIREME` | `trireme` | Lora Bold | 0.0015 | 0.0 | False | — |
| `Clear plate \| Ink \| YACHT.001` | `yacht` | Lora Bold | 0.0015 | 0.0 | False | — |
| `Cover \| Dictionary` | `DICTIONARY` | Bfont Regular | 0.0015 | 0.00045 | False | — |
| `Cover \| English` | `E N G L I S H` | Bfont Regular | 0.0015 | 0.0004 | False | — |
| `Ink \| ,` | `,` | DM Mono Regular | 0.0015 | 0.0 | False | — |
| `Ink \| ,.001` | `,` | DM Mono Regular | 0.0015 | 0.0 | False | — |
| `Ink \| ,.002` | `,` | DM Mono Regular | 0.0015 | 0.0 | False | — |
| `Ink \| ,.003` | `,` | DM Mono Regular | 0.0015 | 0.0 | False | — |
| `Ink \| ,.004` | `,` | DM Mono Regular | 0.0015 | 0.0 | False | — |
| `Ink \| ,.005` | `,` | DM Mono Regular | 0.0015 | 0.0 | False | — |
| `Ink \| 0` | `0` | DM Mono Regular | 0.0015 | 0.0 | False | — |
| `Ink \| 02` | `02` | DM Mono Regular | 0.0015 | 0.0 | False | — |
| `Ink \| 2` | `2` | DM Mono Regular | 0.0015 | 0.0 | False | — |
| `Ink \| 2.001` | `2` | DM Mono Regular | 0.0015 | 0.0 | False | — |
| `Ink \| 3` | `3` | DM Mono Regular | 0.0015 | 0.0 | False | — |
| `Ink \| 4` | `4` | DM Mono Regular | 0.0015 | 0.0 | False | — |
| `Ink \| 6` | `6` | DM Mono Regular | 0.0015 | 0.0 | False | — |
| `Ink \| 6.001` | `6` | DM Mono Regular | 0.0015 | 0.0 | False | — |
| `Ink \| ?` | `?` | Oswald Bold | 0.0015 | 0.0 | False | — |
| `Ink \| CANOE.001` | `canoe` | Lora Bold | 0.0015 | 0.0 | False | — |
| `Ink \| CARRACK` | `carrack` | Lora Bold | 0.0015 | 0.0 | False | — |
| `Ink \| CORACLE` | `coracle` | Lora Bold | 0.0015 | 0.0 | False | — |
| `Ink \| CUTTER` | `cutter` | Lora Bold | 0.0015 | 0.0 | False | — |
| `Ink \| EARLIER` | `EARLIER` | Oswald Bold | 0.0015 | 0.0 | False | — |
| `Ink \| GALLEON.001` | `galleon` | Lora Bold | 0.0015 | 0.0 | False | — |
| `Ink \| HISTORY` | `HISTORY` | Oswald Bold | 0.0015 | 0.0 | False | — |
| `Ink \| HOUSEBOAT` | `houseboat` | Lora Bold | 0.0015 | 0.0 | False | — |
| `Ink \| HOVERCRAFT` | `hovercraft` | Lora Bold | 0.0015 | 0.0 | False | — |
| `Ink \| KAYAK.001` | `kayak` | Lora Bold | 0.0015 | 0.0 | False | — |
| `Ink \| LONGSHIP` | `longship` | Lora Bold | 0.0015 | 0.0 | False | — |
| `Ink \| RECENT` | `RECENT` | Oswald Bold | 0.0015 | 0.0 | False | — |
| `Ink \| RUNABOUT.001` | `runabout` | Lora Bold | 0.0015 | 0.0 | False | — |
| `Ink \| SIZE` | `SIZE` | Oswald Bold | 0.0015 | 0.0 | False | — |
| `Ink \| SIZE.001` | `SIZE` | Oswald Bold | 0.0015 | 0.0 | False | — |
| `Ink \| SPEED` | `SPEED` | Oswald Bold | 0.0015 | 0.0 | False | — |
| `Ink \| SPEED.001` | `SPEED` | Oswald Bold | 0.0015 | 0.0 | False | — |
| `Ink \| SPEEDBOAT` | `speedboat` | Lora Bold | 0.0015 | 0.0 | False | — |
| `Ink \| TRIREME` | `trireme` | Lora Bold | 0.0015 | 0.0 | False | — |
| `Ink \| YACHT.001` | `yacht` | Lora Bold | 0.0015 | 0.0 | False | — |
| `Ink \| [` | `[` | DM Mono Regular | 0.0015 | 0.0 | False | — |
| `Ink \| [.001` | `[` | DM Mono Regular | 0.0015 | 0.0 | False | — |
| `Ink \| ]` | `]` | DM Mono Regular | 0.0015 | 0.0 | False | — |
| `Ink \| ].001` | `]` | DM Mono Regular | 0.0015 | 0.0 | False | — |
| `Ink \| smaller` | `SMALLER` | Oswald Bold | 0.0015 | 0.0 | False | — |
| `Print \| 0` | `0` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| 1` | `1` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| 2` | `2` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| 3` | `3` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| 4` | `4` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| 5` | `5` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| 6` | `6` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| 7` | `7` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| 8` | `8` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| 9` | `9` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| A` | `A` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| B` | `B` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| C` | `C` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| D` | `D` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| E` | `E` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| F` | `F` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| G` | `G` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| H` | `H` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| I` | `I` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| J` | `J` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| K` | `K` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| L` | `L` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| M` | `M` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| N` | `N` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| O` | `O` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| P` | `P` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| Q` | `Q` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| R` | `R` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| S` | `S` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| T` | `T` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| U` | `U` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| V` | `V` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| W` | `W` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| X` | `X` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| Y` | `Y` | Bfont Regular | 0.00025 | 0.0 | False | — |
| `Print \| Z` | `Z` | Bfont Regular | 0.00025 | 0.0 | False | — |

### Unit 5 — `unit5-ravi-v2/project/Direction-05-Ravi-v7-edits.blend`

| Object | Body | Font | Extrude | Bevel | Hide render | Bad glyphs |
|---|---|---|---|---|---|---|
| `Axis word history` | `HISTORY` | Oswald Bold | 0.0 | 0.0 | False | — |
| `Axis word size` | `SIZE` | Oswald Bold | 0.0 | 0.0 | False | — |
| `Axis word speed` | `SPEED` | Oswald Bold | 0.0 | 0.0 | False | — |
| `Name • boatness` | `boatness` | Workshop Serif Bold | 0.0 | 0.0 | False | — |
| `Root \| dark` | `dark` | Workshop Serif Bold | 0.0 | 0.0 | False | — |
| `Root \| kind` | `kind` | Workshop Serif Bold | 0.0 | 0.0 | False | — |
| `Suffix \| dark` | `ness` | Workshop Serif Bold | 0.0 | 0.0 | False | — |
| `Suffix \| kind` | `ness` | Workshop Serif Bold | 0.0 | 0.0 | False | — |
| `Tag \| houseboat • lettering` | `houseboat` | Lora Bold | 0.0 | 0.0 | False | — |
| `Tag \| speedboat • lettering` | `speedboat` | Lora Bold | 0.0 | 0.0 | False | — |

### Unit 6 — `unit6-ravi-v2/v5-prep/Direction-06-Ravi-v5g-baked.blend`

| Object | Body | Font | Extrude | Bevel | Hide render | Bad glyphs |
|---|---|---|---|---|---|---|
| `Boatness` | `boatness` | Workshop Serif Bold | 0.0 | 0.0 | False | — |
| `Common origin` | `common origin` | Workshop Serif Bold | 0.0 | 0.0 | False | — |
| `Destination` | `houseboat` | Workshop Serif Bold | 0.0 | 0.0 | False | — |
| `Drum 1 engraved 00 size` | `SIZE` | Workshop Serif Bold | 0.0 | 0.0 | False | — |
| `Drum 1 engraved 01 mass` | `MASS` | Workshop Serif Bold | 0.0 | 0.0 | False | — |
| `Drum 1 engraved 02 width` | `WIDTH` | Workshop Serif Bold | 0.0 | 0.0 | False | — |
| `Drum 1 engraved 03 length` | `LENGTH` | Workshop Serif Bold | 0.0 | 0.0 | False | — |
| `Drum 1 engraved 04 crew` | `CREW` | Workshop Serif Bold | 0.0 | 0.0 | False | — |
| `Drum 1 engraved 05 draft` | `DRAFT` | Workshop Serif Bold | 0.0 | 0.0 | False | — |
| `Drum 1 engraved 06 range` | `RANGE` | Workshop Serif Bold | 0.0 | 0.0 | False | — |
| `Drum 1 engraved 07 price` | `PRICE` | Workshop Serif Bold | 0.0 | 0.0 | False | — |
| `Drum 2 engraved 00 age` | `AGE` | Workshop Serif Bold | 0.0 | 0.0 | False | — |
| `Drum 2 engraved 01 range` | `RANGE` | Workshop Serif Bold | 0.0 | 0.0 | False | — |
| `Drum 2 engraved 02 fuel` | `FUEL` | Workshop Serif Bold | 0.0 | 0.0 | False | — |
| `Drum 2 engraved 03 depth` | `DEPTH` | Workshop Serif Bold | 0.0 | 0.0 | False | — |
| `Drum 2 engraved 04 crew` | `CREW` | Workshop Serif Bold | 0.0 | 0.0 | False | — |
| `Drum 2 engraved 05 width` | `WIDTH` | Workshop Serif Bold | 0.0 | 0.0 | False | — |
| `Drum 2 engraved 06 draft` | `DRAFT` | Workshop Serif Bold | 0.0 | 0.0 | False | — |
| `Drum 2 engraved 07 weight` | `WEIGHT` | Workshop Serif Bold | 0.0 | 0.0 | False | — |
| `Drum 2 engraved 08 length` | `LENGTH` | Workshop Serif Bold | 0.0 | 0.0 | False | — |
| `Drum 2 engraved 09 volume` | `VOLUME` | Workshop Serif Bold | 0.0 | 0.0 | False | — |
| `Drum 2 engraved 10 capacity` | `CAPACITY` | Workshop Serif Bold | 0.0 | 0.0 | False | — |
| `Drum 3 engraved 00 speed` | `SPEED` | Workshop Serif Bold | 0.0 | 0.0 | False | — |
| `Drum 3 engraved 01 crew` | `CREW` | Workshop Serif Bold | 0.0 | 0.0 | False | — |
| `Drum 3 engraved 02 length` | `LENGTH` | Workshop Serif Bold | 0.0 | 0.0 | False | — |
| `Drum 3 engraved 03 mass` | `MASS` | Workshop Serif Bold | 0.0 | 0.0 | False | — |
| `Drum 3 engraved 04 range` | `RANGE` | Workshop Serif Bold | 0.0 | 0.0 | False | — |
| `Drum 3 engraved 05 power` | `POWER` | Workshop Serif Bold | 0.0 | 0.0 | False | — |
| `Drum 3 engraved 06 draft` | `DRAFT` | Workshop Serif Bold | 0.0 | 0.0 | False | — |
| `Drum 3 engraved 07 fuel` | `FUEL` | Workshop Serif Bold | 0.0 | 0.0 | False | — |
| `Drum 3 engraved 08 depth` | `DEPTH` | Workshop Serif Bold | 0.0 | 0.0 | False | — |
| `Drum 3 engraved 09 width` | `WIDTH` | Workshop Serif Bold | 0.0 | 0.0 | False | — |
| `Drum 3 engraved 10 crew` | `CREW` | Workshop Serif Bold | 0.0 | 0.0 | False | — |
| `Drum 3 engraved 11 range` | `RANGE` | Workshop Serif Bold | 0.0 | 0.0 | False | — |
| `Drum 3 engraved 12 power` | `POWER` | Workshop Serif Bold | 0.0 | 0.0 | False | — |
| `Drum 3 engraved 13 time aboard` | `TIME ABOARD` | Workshop Serif Bold | 0.0 | 0.0 | False | — |
| `Follow cutter` | `cutter` | Workshop Serif Bold | 0.0 | 0.0 | False | — |
| `Follow houseboat` | `houseboat` | Workshop Serif Bold | 0.0 | 0.0 | False | — |
| `House` | `house` | Workshop Serif Bold | 0.0 | 0.0 | False | — |
| `ID cutter` | `cutter` | Workshop Serif Bold | 0.0 | 0.0 | False | — |
| `ID houseboat` | `houseboat` | Workshop Serif Bold | 0.0 | 0.0 | False | — |
| `Role cutter` | `patrol` | Caveat Bold | 0.0 | 0.0 | False | — |
| `Role houseboat` | `a home` | Caveat Bold | 0.0 | 0.0 | False | — |
| `Use 0` | `transport` | Workshop Serif Bold | 0.0 | 0.0 | False | — |
| `Use 1` | `sport` | Workshop Serif Bold | 0.0 | 0.0 | False | — |
| `Use 2` | `patrol` | Workshop Serif Bold | 0.0 | 0.0 | False | — |
| `Use 3` | `staying aboard` | Workshop Serif Bold | 0.0 | 0.0 | False | — |
| `Voyage` | `cruise ship` | Workshop Serif Bold | 0.0 | 0.0 | False | — |

