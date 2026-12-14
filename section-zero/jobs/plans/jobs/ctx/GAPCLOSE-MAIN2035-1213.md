---
id: GAPCLOSE-MAIN2035-1213
row: GAPCLOSE-MAIN2035-1213
family: GAPCLOSE
beat: shared
owner: noema
lane: noema
sublane: main
status: done
claimed_by: noema-main
report: "plans/jobs/ctx/GAPCLOSE-MAIN2035-1213.md"
updated: "2026-12-13 20:50 EST"
review:
  job: "GAPCLOSE-MAIN2035-1213"
  beat: "shared"
  pass: "REV-2043-1213"
  start: "20:43"
  end: "20:55"
  minutes: "12"
  new_items: "4"
  sourced_items: "4"
  verified_ok: "3"
  verified_wrong: "1"
  duplicates: "0"
  playbook_defects: "1"
  effective: "yes"
  reviewer: "REV-2043-1213"
  json_writes: "0"
  events_added: "0"
  gaps_closed: "0"
  plan_ready: "no"
  authority_read: "y"
  reason: "yes,corrected: finding applied - DELIVERABLE_CONTRACT now mandatory three-way split heading (4999B not 3122B); WRONG main2035-1213 stamp absent 19313/19353/19393 (overwritten) and phantom/knobs still 0 hits in contract, owed by main"
---
main2035-1213 r-398 DELIVERABLE_CONTRACT exact-lines check (head 5ee1ddcf, contract 3122B) + AUDIO sublane stamps. No shared/ rewrite by Main (r-398: Ravi main updates, then approved).

## Finding: three-way split currently OPTIONAL, Hadi 20:30 says MANDATORY
- L5: "How you build is yours, with one floor: the **L0 contract** below." — implies build structure free.
- L20 heading: "## L1: our reference format (optional)"
- L22: "The Muse team (Ravi and Noema) builds Section Zero as three parts: a generic HTML player that knows nothing about this film, a scene JSON that holds every decision (placement, timing, animation, camera, styling), and an assets directory. Beats are stored as compartments exactly as L0 points 3 and 4 describe. You may adopt this format and its validator, or bring your own and pass L0."
- Phantom origins / knobs: grep -ni "phantom|knob|origin|borrow" contract = 0 hits. Hadi inputs (r-398): phantom origins = stretch direction/origin outward visual; knobs = borrowing amount on links. Neither term defined in contract.

## Exact lines to change (Ravi main applies)
1. L5 replace with: "The story is shared. Every team builds it the same three ways apart: a generic player that knows nothing about this film, a scene description that holds every decision, and an assets directory. Your schema may differ; the three-way split may not. Inside that split, the **L0 contract** below is the floor."
2. L20 heading replace with: "## The three-way split: required for every version" and move it above L0 (or make it L0 point 0), so mandatory structure is not under an "(optional)" heading.
3. L22 replace last sentence "You may adopt this format and its validator, or bring your own and pass L0." with: "Adopt this format and its validator, or bring your own schema inside the same three parts and pass L0. A version that bakes decisions into the player, or media into the scene description, fails the contract even if it passes L0 points 1 to 8."
4. Add definitions (new L0 point or glossary line after L16): "**Phantom origins.** A stretch direction is shown from its origin outward; the origin marker is part of the visual, not decoration. **Knobs.** A link that borrows from another direction shows its borrowing amount as a knob on the link; the amount is a value in the scene description, not only a drawing."
5. L18 "passes L0 when a checker can confirm 1 to 8" -> "1 to 8 and the three-way split" (checker: player contains no film decisions, scene description references assets by path only).

## Claim-by-claim miss vs actual Gemini review (r-399 ask)
Our review treated L1-optional as a feature (bounded freedom); Hadi/Gemini actual: split mandatory, freedom is schema-only. Same class as L-663: conformance PASS on clauses 1-8 (n-1042) did not prove the pack matched Hadi intent on structure. 23870 must be scored on the approved pack only.

## AUDIO sublane stamps
19313/19353/19393 fm sublane:execute + main2035-1213 stamp (were lane:noema, no sublane — fwd2033). Execute claims 19313 first (n-1044), then 19353, 19393, by r-398 dl20:50 sequence; Main does not claim audio rows.

- REV-2043-1213 2026-12-13 20:55 EST Reviews verdict effective:yes ok3/wrong1: contract mandatory-split fix landed; phantom/knobs definitions still absent, main owes. gaps_closed=0 json_writes=0 plan_ready=no.
