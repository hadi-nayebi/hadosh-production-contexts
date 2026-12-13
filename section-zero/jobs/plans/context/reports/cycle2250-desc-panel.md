# CYCLE2250-DESC — weakest panel vs TRANSCRIPT_LOCKED

Sources: `plans/context/units/unit-05/desc_noema_v1.json` (11 panels, B049–B056) checked line-by-line against `plans/context/units/unit-05/TRANSCRIPT_LOCKED.md:47-57`. Transcripts match locked wording on all 11 panels; the weakness is visual timing, not wording.

## Weakest panel: Panel 6, B052a — the ~3 s "Look closer" hold carries no reveal

Locked intent: "Look closer. (hold ~3 s: slow reveal begins, camera pulls back along the arrows) Keep the tips where they are, and follow the arrows back. They don't start here. Their origin is much, much farther away." — `plans/context/units/unit-05/TRANSCRIPT_LOCKED.md:52`. The hold is where the reveal *begins and moves*; the distant origin is disclosed inside/after it.

What the description does instead, in `plans/context/units/unit-05/desc_noema_v1.json`:

- Panel 5 (B052) `visual_move` already spends the payoff: "shared origin recedes back along the new direction, shafts lengthen and swing into a fan. The payoff move of the unit." Locked B052 only promises the direction ("In here, there is.") — `plans/context/units/unit-05/TRANSCRIPT_LOCKED.md:51`.
- Panel 6 (B052a) `visual_move` then demotes the hold to stillness: "Reveal after the origin recedes: camera/view settles on the fan and holds about 3s on 'Look closer.' so the shared direction can be inspected." That contradicts its own `hold_annotation` ("slow reveal begins, camera pulls back along the arrows") in the same panel object.
- Result: by "Look closer." the fan is already formed and settled, so the ~3 s hold is dead weight — three seconds inspecting a finished picture — and "follow the arrows back… much, much farther away" narrates a move the viewer has already seen. The panel that should land hardest in the unit is the one with nothing left to happen in it.

Runner-up (not weakest, fix in same pass if free): Panel 4 (B051) `visual_move` ends 'Stillness on "in common?"' but locked B051 asks "But what makes them all boats?" — `plans/context/units/unit-05/TRANSCRIPT_LOCKED.md:50`. Stale phrase; retime the stillness to "all boats?".

## One concrete change (field-level, no transcript change)

Move the origin-recede out of Panel 5 and into Panel 6's hold, so the hold *is* the reveal:

- Panel 5 (B052) `visual_move` → "Tips lock in place (visible freeze) as the perpendicular direction opens; origin does not yet recede and no fan forms — end on the promise, 'In here, there is.'" Add to Panel 5 `keepout`: "No origin recede, no fan, no shaft lengthening yet — that reveal is reserved for B052a."
- Panel 6 (B052a) `visual_move` → "On 'Look closer.' the ~3 s hold is motion, not stillness: camera pulls back slowly along the shafts with tips pinned in screen space, shafts lengthening as the shared origin recedes; pull-back continues through 'follow the arrows back' and the fan completes only on 'much, much farther away.'" Keep `hold_annotation` as-is — it now agrees with `visual_move`. Panel 6 `keepout` unchanged ("Reveal only; no boatness/concept-space naming yet, tips do not move.").
- Why it lands harder: the viewer discovers the distant origin during the exact words that ask them to look closer and follow the arrows back, instead of being shown the finished fan one beat early and then asked to inspect it. Timing anchor stays locked: `plans/context/units/unit-05/TRANSCRIPT_LOCKED.md:52`.

## Draft Applied-by rows — L-395, L-396

Check: grep for L-395 / L-396 in the lessons file returns no matches; newest lesson present is L-391. Both lessons are **not yet present**, so these rows are drafts only — do not land them until the lesson text exists and the bracketed clause is matched to it.

| L-395 | DRAFT, pending lesson text: applied in CYCLE2250-DESC — [match to L-395 as landed]; this pass checked all 11 panels of `plans/context/units/unit-05/desc_noema_v1.json` against `plans/context/units/unit-05/TRANSCRIPT_LOCKED.md:47-57` and cited canonical paths only | 22:51 |
| L-396 | DRAFT, pending lesson text: applied in CYCLE2250-DESC — [match to L-396 as landed]; this pass named Panel 6 (B052a) weakest on measured panel weight (reveal spent in Panel 5, ~3 s hold left static) rather than claiming the hold lands, per `plans/context/units/unit-05/TRANSCRIPT_LOCKED.md:52` | 22:51 |
