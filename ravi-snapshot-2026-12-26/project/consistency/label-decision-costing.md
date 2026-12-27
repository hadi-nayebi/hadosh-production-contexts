# Section Zero: boat-name label decision — film-wide costing

Research only, Dec 23, 2026. Nothing changed. Sources: the Unit 3 fair
label-test frame (`unit3-ravi-v2/label-test/three/NOTE-v2.md`, frame 2700),
Unit 4 taste item 2, `kit/labels.py`, `consistency/units-1-2-3.md`, the
Unit 1/3/4/5/6 inventories, and the Unit 2/3/4/5 build logs for measured
render rates and seam evidence.

## The three options

- **A — keep today:** capital Oswald tags, capitals ~16 px, in Units 3–5.
  Unit 2 keeps its lowercase Lora plaques, Unit 6 its lowercase labels.
  The same kind of label (a boat name) looks different in neighbouring
  units, and 16 px is below the kit's 24 px phone minimum.
- **B — 24 px capital Oswald:** every Oswald tag grows half as tall again
  (plaques scale with the text, same proportions). As tested, this is a
  size change in Units 3–5 only; Unit 2 stays Lora and Unit 6 stays
  lowercase, so the style inconsistency remains. (Making Oswald the style
  everywhere would also mean restyling locked Unit 2 and Unit 6 — costed
  as a variant at the end.)
- **C — Unit 2's lowercase Lora plaque at a readable size:** boat names
  look the same wherever they appear; capital Oswald then means only axis
  titles (SIZE, EARLIER, RECENT), which is already how Units 2–3 use it.
  Unit 2 is already this style at a readable size (word-card ascenders
  ~26 px, x-height ~18 px, Unit 2 QA), so Unit 2 does not change at all.

`kit/labels.py` already builds both styles at any `cap_px` (16 and 24
proven, measured from pixels), with leader lines that fade/grow in with
the tag and the kit fly-in. So for B and C the edit is scripted geometry
replacement/scaling on existing roots — the grow, bounce, exit and leader
curves stay; what costs time is layout checking where bigger/wider tags
crowd, the re-renders, and re-QA.

## Where boat-name tags are on screen

| Unit | Length | Frames with boat-name tags | Style today |
|---|---:|---:|---|
| 1 FINAL (locked) | 1,356 | **0** — no boat names; title words are large cast type | n/a |
| 2 FINAL (locked) | 2,748 | ~2,000 (print cards from ~F41, trade cards F721–1296, rank plaques ~F1517 on) | Lora lowercase plaques, readable size |
| 3 v2 | 4,084 | ~3,900 (tags from ~F170 to the end; 12 tags) | Oswald capitals ~16 px |
| 4 v1 | 1,928 | ~1,750 (F1–21, houseboat/speedboat tags from ~F203, all 11 names back F564–623 to the dive) | Oswald capitals ~16–18 px |
| 5 v1 | 3,085 | 144 live (SPEEDBOAT/HOUSEBOAT tags F400–543) + 169 printed inside photo 02 (F538–706, a texture) | Oswald capitals |
| 6 (Cut 16 / v1 build) | 2,340 | ~1,900 of labels, but already lowercase (houseboat, cutter, transport, sport, patrol, cruise ship, house; "common origin" smallest) | lowercase, sizes sampled only |

Axis titles (SIZE, EARLIER, RECENT, SPEED), direction words
(smaller/larger), number readouts ([8], [6, 2], digits) and the
LANGUAGE MODELS sign are **identical under all three options** — this
decision is only about boat-name tags. (Readout digits ~14 px in Units
3–4 are a separate, smaller question not costed here.)

## Splice or whole-stretch re-render? (seam evidence)

- Units 3 and 4: tags are on screen for ~95% and ~90% of the unit, so
  there is nothing to splice *around* — the tag stretch **is** the unit.
  Whole-unit re-render either way. This matches prior evidence: Unit 3
  was re-rendered whole when the set changed; Unit 4's unchanged frames
  could splice from Cut 16 only because the sign was already there.
- Unit 5: the live tags are one short stretch (F400–543). Splicing into
  the v1 full render is proven: the leader-line fix spliced F405–420 and
  F454–470 with edge differences ≤0.15 levels. (Splicing against Cut 16
  failed — 31–101 levels — but v1 is now the base.) Photo 02's printed
  labels are a texture: regenerate the still from the new Unit 4 frame
  (which also fixes the missing-sign question Q5 in the same swap) and
  re-render F538–706.
- Unit 6: labels span most of the unit; whole-unit re-render on the
  light export path is cheaper than seam-testing five stretches.
- General: ~2 levels mean per-pixel difference is re-encode noise on this
  footage, not a seam (overlay test, Dec 23); splice checks compare
  average-brightness shift against frames ±10.

## Per unit, per option

Render rates are measured: Unit 3 whole unit 962 s (~16 min, camera
moves dominate); Unit 4 changed-range batch 970 frames ≈36 min at
2 threads (dive segment alone ~20 min), so whole-unit ≈45–60 min;
Unit 5 whole unit 674 s at 1 thread (0.22 s/frame), assembly ~6 min;
Unit 6 whole unit ≈9 min at 1 thread. One render at a time; edit/layout
work can run in parallel workers, renders queue.

### Unit 1 (locked) — A/B/C: no work
No boat names. Untouched under every option.

### Unit 2 (locked) — A: none. B: none as tested. C: none.
Already Lora lowercase at readable size, so C needs nothing and the lock
holds. B-as-tested leaves Unit 2 Lora (style gap remains). Only the
"Oswald everywhere" variant touches Unit 2: restyle ~2,000 tag frames,
whole-unit re-render (camera-push backdrops are the slow part; segment
evidence suggests ~20–40 min), plus breaking Hadi's lock and re-QA.
Not recommended.

### Unit 3 v2 — A: none.
- **B:** scale 12 tags ×1.5. Layout: in the crowded test frame only
  RUNABOUT collided (with HOUSEBOAT), moved 40 px left; GALLEON, YACHT,
  RECENT fit. But that is one frame of the seven-word map (F2515–2615
  arrivals, held to ~F3671): every held layout needs the scripted
  ≥6 px box check, expect a handful of nudges. Leader lines re-attach
  to wider plaques. Whole-unit re-render ~16 min + assembly/QA.
- **C:** replace 12 tag geometries with Lora plaques via `kit/labels.py`.
  Plaques grow more than B in width (test frame: coracle +22%, trireme
  +28%, speedboat +49% wide; all +18% tall) and 4 labels needed nudges
  in that one frame (trireme, CARRACK — its leader lengthens — speedboat,
  HOVERCRAFT). Expect a real re-layout pass over the seven-word map, not
  just nudges; the test frame proves it fits, with ≥6 px separation.
  Same whole-unit re-render ~16 min. Photo inset (the "keep" picture)
  must be re-exposed from the new tags so the print matches the tray.

### Unit 4 v1 — A: none.
- **B:** 11 tags ×1.5, on screen from F564 to the dive in a 3D space —
  crowding is against arrow tips and leader lines in perspective, so
  layout checking is frame-sampled through the return groups
  (F564–623), the photo hold and the register section. Whole-unit
  re-render ~45–60 min (the dive dominates; tags shrink away into it,
  but the backdrop path re-renders regardless).
- **C:** same render; wider Lora plaques in 3D need the same sampled
  layout pass plus leader re-attachment. The photo taken on "keep"
  re-exposes from the new frame — and that still is also Unit 5's
  photo 02 texture, so Unit 4 must finish before Unit 5's photo swap.

### Unit 5 v1 — A: none.
- **B or C (same cost):** two live tags restyled/resized, render
  ~F380–560 and splice into v1 (proven seam), plus photo 02 texture
  regenerated from new Unit 4 and F538–706 re-rendered. ~330 frames at
  0.22 s ≈ 1–2 min render, ~6 min assembly, plus QA. Leader lines fade
  in with the grow (J4b behaviour, in `kit/labels.py`). No crowding risk:
  two tags, open space. The boatness/kind/darkness word cards later in
  the unit are a different label kind and do not change.

### Unit 6 — A: none. B: none as tested. C: small.
Labels are already lowercase. Under C the work is: confirm the font is
the film's Lora (inventory sampled sizes only), and enlarge "common
origin" (smallest label in the unit, ~2/3 the height of "boatness") to
the readable size — that one is already Hadi's call in the inventory.
Fold into the Unit 6 upgrade render (~9 min whole unit) at no extra
render cost if decided before that build locks; ~9 min + assembly if
done after.

## Knock-ons, all options B/C

- **Leader lines:** re-attach to new plaque edges; entrance behaviour
  unchanged (fade/grow with the tag, no pop-on — pixel-check first
  frames, per the Unit 5 lesson).
- **Exits/entrances:** grow-from-dot, bounces and 14-frame shrink curves
  are on the tag roots and carry over; neighbourhood check across the
  2→3, 3→4, 4→5 joins re-run (same asset, same exit).
- **Joins:** Unit 3's first tag frames and Unit 4's opening tray names
  change size/style, so both sides of the 2→3 and 3→4 joins must land
  in the same cut — this is one film-wide change, done once, together,
  exactly as taste item 2 says. It should **not** block Cut 17: publish
  Units 1–5 as locked, then do labels as their own cut, or Hadi holds
  the locks until labels are in. Either way it is hours, not minutes.
- **Photos:** Unit 3 print, Unit 4 print and Unit 5 photo 02 all show
  the tags; all three re-expose from the new look (Unit 5's swap also
  settles the sign-in-photo question).
- **QA per changed unit:** spelling (text objects), contrast ≥3:1 and
  eye-check at phone size, blink/overshoot/exit scans proven on Unit 2
  v1, join steps, loudness unchanged (audio untouched).

## Totals

| Option | Units touched | Render (one at a time) | Edit + layout + QA | Lock impact |
|---|---|---|---|---|
| A keep 16 px Oswald | none | 0 | 0 | none; style gap + sub-minimum size stay |
| B 24 px Oswald (as tested) | 3, 4, 5 | ~16 + ~45–60 + ~8 ≈ **1¼–1½ h** | layout checks U3/U4, photo re-exposures, QA: ~2–3 h worker time | Units 3–5 re-lock; Unit 2 style gap remains |
| C Lora lowercase readable | 3, 4, 5 (+6 fold-in) | same ≈ **1¼–1½ h** | more layout work in U3 seven-word map and U4 3D tags: ~3–4 h worker time | Units 3–5 re-lock; Unit 2 untouched, style consistent film-wide |
| B-variant Oswald everywhere | 2, 3, 4, 5, 6 | add U2 ~20–40 min + U6 ~9 min | add U2/U6 restyle + QA | breaks Unit 2 lock; not recommended |

Elapsed, with parallel edit workers and renders queued one at a time,
B or C is roughly a half day of pipeline time, dominated by Unit 4's
render and the Unit 3/4 layout passes — not by the geometry edit, which
`kit/labels.py` makes scripted.

## Plain summary for Hadi

Hadi, the choice is this. Keeping the small capital tags costs nothing,
but the boat names stay hard to read on a phone and still change style
between Unit 2 and Unit 3. Making the capitals bigger, or switching to
Unit 2's lowercase plaques at a readable size, costs about the same:
Units 3 and 4 re-render whole, Unit 5 is a short splice plus a new
photo, roughly an hour and a half of rendering and a few hours of layout
checking and QA, done once as its own cut so nothing changes style
mid-film. I recommend the lowercase plaques: the same money buys one
style for boat names across the whole film, capitals then mean only axis
titles, Unit 2 stays locked and untouched, and the test frame already
proves the wider plaques fit the most crowded shot.
