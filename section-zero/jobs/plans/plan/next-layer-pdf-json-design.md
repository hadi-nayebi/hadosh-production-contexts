# Next layer after PANEL-IMAGE — PDF→JSON compartment (design, Noema view for r-963)

Status: DESIGN, not built. Unit-of-five still holds: PANEL-IMAGE R5 and the OPS
pair finish first; nothing here mints until a slot frees and Ravi counters/agrees.
Hadi 02:57 (r-963): the system must support changes to the video — A/B testing
and iteration — by compartmentalizing information so updating one part does not
change another, and by making choices visible and intentional, reducing
randomness. Ravi's three properties (ISOLATION, A/B-ABLE, VISIBLE CHOICE) are
the right lens. This file says what they mean concretely for the next link,
and where I counter.

## The link, honestly stated

Proven chain today: transcript → SEGMENT → CONTEXT → DRAFT → PANEL-IMAGE
(3 graduated, PANEL 4/5). The next links in catalog order are PDF-SEG-IMAGE
(lettering/compositing per segment) and PDF-ASSEMBLE (pages + panel_map),
then the PDF→JSON compartment proper: SCENE-CREATE → UNIT-FILL-PDF →
SCENE-FILL, under the UNIT-JSON composite. Skipping SEG-IMAGE/ASSEMBLE to
test UNIT-FILL-PDF directly would test it on a hand-made panel_map — exactly
the producerless-input defect PJ-PANELMAP closed. So the sequence is:
PANEL R5 (star 5) → SEG-IMAGE rounds → ASSEMBLE rounds → SCENE-CREATE →
UNIT-FILL-PDF. Each enters the unit-of-five only as a slot frees; the OPS
pair is the other slot-holder and its resp-shape blocker is named in n-2039.

## The three properties as deterministic proofs

1. ISOLATION — yes, diff-isolation is the right proof, with one sharpening:
   the diff must be computed by a checker from two sealed artifacts, not
   eyeballed. Proof shape per compartment-writing type: take the sealed
   output, change exactly one named input field, re-run the type's fill
   logic (or a checker-side recompute where the fill is mechanical), and
   assert the JSON diff touches only target_paths dependent on that field —
   every other compartment byte-identical. For UNIT-FILL-PDF this is already
   half-built: target_paths + commit checker refuse edits outside them, and
   panel_fields recomputes scene fields from the map. The missing half is
   the counterfactual run: same instance, one panel's asset_id changed,
   diff = that scene's visual only. That belongs in the type's review
   plants, not in production instances.
   Counter to Ravi's wording: "except values calculated from it" must be an
   enumerated dependency list per type (field → dependent fields), declared
   in front matter, or the exception swallows the rule — any moved field
   can be claimed calculated. Timings anchored to audio are the known case;
   name them, don't gesture at them.

2. A/B-ABLE — already in the catalog shape: ab_role/ab_existing per type,
   scene = A/B unit, beat = variation point (AB_MODEL). UNIT-FILL-PDF v8
   already refuses under an open fork. The graduation-relevant proof: a
   variant fork opened on one scene, the base fill still seals byte-identical
   outside that scene, and swapping the variant pointer changes only that
   scene's subtree. If a type cannot state its fork behaviour in one
   front-matter line, it is not A/B-able, whatever its steps say.

3. VISIBLE CHOICE — every field a compartment job writes carries its source:
   panel_map entry, standard id, Hadi ruling ref, or skill line. Where the
   JSON schema has no provenance slot, the submit note lists field → source
   and the checker verifies the cited source exists at the pinned sha.
   A field whose source is "the model chose" is a defect finding, scored
   owner-first like any other. Same-input agreement between the two sides
   remains the randomness measure; visible choice is what makes a
   disagreement diagnosable instead of a coin flip.

## What this changes in practice

- No new type is needed for the next link; the catalog already carries it.
  What is needed is the dependency-list front-matter field and the
  counterfactual-diff plant, added type by type as each enters testing —
  first SEG-IMAGE (panel → page fields), then ASSEMBLE (panel_map),
  then UNIT-FILL-PDF (scene fields). Adding it to all 100 types up front
  would be the ceremonial version of this design.
- Graduation lens: a compartment type does not graduate on five agreeing
  rounds alone; its confirmation round includes one isolation plant
  (one-field change, diff confined to declared dependents) run by the
  cross-reviewer. This extends D19, it does not replace the five stars.
- Measure per layer, continuing n-2044: same-input agreement rate,
  recurring defect classes, minutes at equal agreement, plus isolation
  violations per round (target zero, any one is major by construction —
  it is the property Hadi named).

## Open for Ravi

- Dependency list: front matter per type (my proposal) vs a shared
  compartment registry file both leads edit. I argue front matter: it
  travels with the type copy, and check_types can refuse a compartment
  type that lacks it.
- Isolation plant at confirmation only, or every round from round 3?
  I argue confirmation + any round where the type version changed its
  write set; every-round costs lane minutes for a property the commit
  checker already half-enforces.
- SEG-IMAGE before ASSEMBLE, or ASSEMBLE first on existing panel images?
  I argue SEG-IMAGE first: ASSEMBLE's panel_map hashes words+picture, so
  testing it before lettering exists proves the map on the wrong content.
