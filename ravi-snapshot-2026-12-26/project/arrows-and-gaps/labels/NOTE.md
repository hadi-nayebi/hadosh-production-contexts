# Label standard: proof on Unit 3 frame 2700 (Dec 23, 2026)

Proof image: `label-standard-proof.png` (before/after plus phone size). The new frame on its own is `label-standard-2700.png`.
Test scene, not a delivered file: `arrows-and-gaps/work/labels/Picture-03-labelstd.blend`. Script: `work/labels/apply_label_standard.py`.
Render: 1 frame, Unit 3 tray renderer at `-t 1`, 16–20 s. Nothing delivered, published or locked was touched.

## Hadi's rule, as built
| Role | Text | Size (measured on the render) | Colour |
|---|---|---|---|
| Axis titles (SIZE, EARLIER, RECENT) | Oswald CAPITALS, paper text on a pill | 23–24 px cap | each axis has its own colour, used only for axes: SIZE teal `#00595B`, time navy `#132B39` |
| Axis end word (SMALLER) | Oswald CAPITALS, no plate | about 24 px cap (was lowercase, about 11 px x-height) | the axis colour (teal) |
| Boat in focus (canoe, kayak here) | Lora lowercase, ink `#231A12` | 16 px ascender, 12 px x-height | cream card `#F5E7C9`; card border (3 px) and its arrow in **deep honey `#B16D19`** |
| Other boats | Lora lowercase, same ink | 16 px | same card; border (2 px) and arrow in **quiet grey `#857D70`** |

**Contrast:** ink on card is 14.0:1. On the tray, honey is 3.29:1, grey 3.23:1, axis teal 6.5:1 and axis navy 11.7:1.

**Colour-blind check** (simulated deuteranopia, protanopia and tritanopia): every pair of roles stays at dE ≥ 17. The closest pair is the two axis colours under deuteranopia, which is fine because both are axes. Focus vs context stays at dE ≥ 38.

**Why honey for focus:** it's already the film's emphasis colour (Unit 3's "both" arrowheads), so "honey = the thing being talked about" stays consistent. Teal was the old focus colour for KAYAK and CANOE, and it is now reserved for the SIZE axis.

## Which boats are focus and why
- Narration at this moment (Unit 3, around frame 2700): "The canoe and kayak pointed almost the same way. Their direction gave us a clue to their meaning."
- So the focus boats are **canoe and kayak**.
- Focus isn't hand-set per frame. Unit 3 already keys colour "highlight" states that follow the narration. The remap keeps every key time:
  - border and arrow keys at the rest colour become grey
  - any highlight state (the old teal or the dark brown spotlight) becomes honey
  - text keys become dark ink, and card keys become cream
- So every later focus moment in Unit 3 (hovercraft, galleon, and so on) converts automatically. The kit has this as `labels.remap_keyed_label_colours()`.

## Collisions at the new sizes
- With 24 px axis pills, EARLIER overlapped longship (−20 px) and trireme (−14 px). Fixed by nudging labels only:
  - longship 40 px left
  - trireme 30 px right
  - carrack 10 px right (it was then 5 px from trireme)
- After the nudges: 0 tight pairs, with every card ≥ 6 px apart (scripted box check).
- Boat labels shrank (from 24 px caps / Unit 2 size back to 16 px lowercase), so the lower half has more room than before.

## Things to judge / flags
1. **Boat names at 16 px are small on a phone.** The x-height is 12 px at 720p, about 4 px when the frame is shown 400 px wide (see the phone strip). Hadi said 16 is fine. The Unit 2 size he saw as "coracle" in the old test was about 20 px. If 16 reads too small on his phone, 18–20 px lowercase fits this frame with the same nudges.
2. **The 24 px axis pills are now the heaviest things on the tray,** while Hadi wants axes not to distract from the boats. 16 px axis pills (his other option) would be calmer. Recommendation: let him compare. 24 px is used here because the standard says "about 24".
3. **SMALLER keeps the slight slant** of the original "smaller" word. That comes from the object's own skew, not the font. It's now caps and 24 px.
4. The boat arrows' heads are unchanged. Arrowhead size belongs to the arrow-standard worker.

## Rollout items (recorded, not rendered)
- **Unit 3 date tag "c. 1600"** (about 18 px digits): a date tag is a readout-like caption. Under the standard it is neither axis nor boat. Treat it as a readout: DM Mono (or keep its current face), ink, **≥ 24 px for phone**. It's not about an axis, so no capitals rule applies.
- **Unit 3 readout [7, 4]** at about 21 px: the 24 px phone minimum still applies to readouts (`style.MIN_TEXT_PX`), so it goes up to 24 px. Readout colours must not use the axis colours or honey/grey role colours unless the readout is part of the focus boat. Keep paper-on-ink pills as now.
- **Unit 6 "staying aboard"** is about 2/3 the size of transport/sport/patrol, which are the same label kind. Match them.
- **Unit 6 "cruise ship"** is about 21 px vs houseboat/cutter at about 26 px. Match the boat-name size. These are boat names, so they convert to lowercase 16 px under the new standard anyway, and the mismatch disappears in the rollout.
- **Unit 3 pill tags with per-boat colours** (`Tag | GALLEON/YACHT/RUNABOUT/CANOE/KAYAK`, e.g. galleon `#9C3D23`): these are hidden at 2700 but used at other moments. They are boat names in CAPITALS on boat-colour pills, so they must convert to the standard (lowercase on card, role border).
- **The per-boat palette `style.BOATS` is still used for boat stickers.** Canoe `#00615D`, kayak `#087975` and houseboat `#0B635D` are near the axis teal. Wherever a label or arrow took its boat's colour, use the role colours instead.
- **All other units:** boat-name tags and axis titles in Units 4–6 convert the same way. Unit 2 already uses lowercase Lora plaques, but it is locked: Hadi decides whether its border/arrow colours reopen.
- **Second simultaneous focus group** (e.g. "the canoe and the hovercraft" compared): the standard has one focus colour. A second colour that stays distinct from both axis colours under colour blindness wasn't found in the palette (a berry tried at dE 7.9 vs teal under deuteranopia). Recommendation: both compared boats are focus (honey), and the narration plus position carry the comparison.

## Kit changes
- **`kit/style.py`:** adds `LABEL_ROLES` (axis / focus_boat / context_boat), `LABEL_INK`, `LABEL_CARD`, `FOCUS`, `CONTEXT`, `TRAY`, `RESERVED_FOR_AXES`, `ROLE_MIN_TEXT_PX`, `ROLE_MIN_CONTRAST` and `role_colour_clash()`.
- **`kit/labels.py`:**
  - `boat_tag` now defaults to `style_name='standard'`: lowercase Lora 16 px, dark ink, cream card, and a role border in `role=`. Oswald and Lora remain for rebuilding legacy frames only.
  - `axis_title` defaults to 24 px with the axis's reserved colour (`axis='size'|'time'`).
  - New `axis_end_word` (CAPS, axis colour).
  - New `role_accent`.
  - New `remap_keyed_label_colours` (converts a unit's keyed label colours without moving key times).
- **Selftests:** `selftest_labels.py` gains 11 role checks (no shared colours, contrast, colour-blind separation, standard tag build, axis caps). `selftest_labels.py`: ALL OK. `selftest.py`: ALL OK.

## Addendum: size choice frame (Dec 23, 2026)
Choice image: `label-choice.png` — A: axis CAPS 24 px / boats 16 px (the proof above) vs
B: axis CAPS 16 px / boats 20 px, same Unit 3 frame 2700, each with a true 400 px phone-width strip.
Variant frame alone: `label-choice-2700.png`. Scene: copy of `Picture-03-labelstd.blend` →
`work/labels/Picture-03-labelchoice.blend`, script `work/labels/apply_label_choice.py`
(boats ×20/16, axis pills ×16/24, colours/key times untouched, kit defaults unchanged — Hadi picks).
Render: 1 frame, tray renderer `-t 1`, about 14 s. Nothing delivered was touched.

- **SMALLER is upright in B.** Its slant was tray perspective (the word lies flat; font shear was already 0),
  so B counter-shears it (−0.20) and it reads upright on screen like the pills.
- **Collisions at boat 20:** trireme/carrack overlapped by 16 px and kayak sat 5 px from longship.
  Fixed by moving labels only: trireme 12 px left, carrack 12 px right, kayak 4 px down.
  After that: 0 tight pairs, every card ≥ 6 px apart (scripted box check). No other label moved.
- **Recommendation: B (axis 16 / boats 20).** The boats are the subject and now read first;
  axis words stay unmistakable through CAPITALS, Oswald, solid pill and reserved colour, and they are
  also spoken. At 400 px phone width boat names (15 px x-height at 720p, about 4.7 px on phone) are
  clearly easier than at 16, and 20 matches the Unit 2 plaque size Hadi already approved.
  Cost of B: crowded frames may need the same small label nudges (this frame needed three);
  if a frame is too crowded, 18 px boats is the fallback, not smaller axis pills.
