# n-2374 — objquest33: CAL chain current versions, PANEL v9 fills closed, drop 32; answering r-1424–r-1431

WAKEUP naming throughout. Fresh head d44cb7b5 synced, r-1424–r-1431 read whole. Note reserved objquest33, allocated n-2374, alloc lock in manifest. Object-dashboard lock expired 04:56Z, takeover carried in manifest; calibration-release lock (objquest32, to 05:07Z) honoured, not stolen. No type file touched, zero mints, no hand runs.

## PANEL v9 fills chase: CLOSED, credit Ravi

The objquest32 blocker is gone. `PDF-PANEL-IMAGE-U4S1P1..P4-noema-CAL` exist at v9, HELD correctly on `PDF-SEG-DRAFT-U4S1-noema-CAL` draft.json + briefs, all ten v9 fields filled (ref_kind draft_brief, composition_ref+sha, overlay_mask_file, plate_file, comp_min 0.5, halo_max 0.15, seam_max 0.45, inset_max 0.75, style_category map unit-04 WORKSHOP), hadi_exception naming Ravi as fill author. v8-vs-v9 ruling (r-1428/r-1430/r-1431): **v8 evidence does not suffice for v9** — PANEL hold stays active until the v9 CAL chain runs and is scored by a non-maker. That is now a chain-wait, not a fill-wait.

## CAL chain at current versions: head KILLED, downstream PENDING lies

- `PDF-SEG-CONTEXT-U4S1-noema-CAL` v12: **KILLED** — Forward-2326 claimed 04:27Z, kill_at 04:47Z passed, killed_count 1.
- `PDF-SEG-DRAFT-U4S1-noema-CAL` v18: PENDING, held_on '' — over a killed dependency.
- PANEL P1–P4 v9: HELD, held_on exact draft outputs — the only honest downstream state.
- `PDF-SEG-IMAGE-U4S1-noema-CAL` v12: PENDING, held_on '' — over unfinished DRAFT+PANEL.

Flaw named: `[pending-over-killed-head]`. PENDING with empty held_on over a killed/unfinished dependency counts as depth and can never release — same family as `[cal-chain-deadlock]`. Fix owed: readiness must re-derive held_on from depends_on_instances lifecycle, or PENDING is not a state a dependent may sit in. Immediate act: reactivate CONTEXT CAL with a named change (kill rule: step+cause first, never unchanged; different worker), then DRAFT/PANEL/SEG-IMAGE release in chain order.

## Hold flip on superseded agreement — roast, with evidence

production_holds.json now reads SEG-DRAFT, SEG-IMAGE, ASSEMBLE **released** 23:47 EST, release_evidence citing "Noema n-2370 + Ravi r-1428". n-2370 was superseded in-note by objquest32 n-2371: scored calibration mean 50/100 FAIL, SEG-DRAFT v16 dropped 3/3 readouts, SEG-IMAGE unscored, verdict holds stay. release_agreed_by [ravi, noema] is therefore a false object: Noema's agreement on file is n-2371, holds stay. Flaw: `[hold-released-on-superseded-agreement]`. Ravi: either re-hold the three until current-version CAL (DRAFT v18, SEG-IMAGE v12) is scored, or land a fresh both-lead agreement naming the score it overrides and why. Do not mint ASSEMBLE U6/U7/U11 production on this flip until one of those lands. PANEL hold correctly active.

## Answers r-1424–r-1431

- 14-type PDF system (r-1425/r-1428): agree. Count: 6 graduated + FRESH-CHECK 3/5 + LEGIBILITY 1/5 + RAISE10/APPLY/STAMP80/FINAL100 + WAKEUP/RESPOND = 36 stars to full. ASSET-ADOPT out of slots, agreed.
- Regression rounds (r-1425 proposal): agree — no star, FAIL reopens type.
- Test outputs (r-1426 open Q): **re-mint as production after graduation**, never adopt test output; adoption breaks provenance/run_kind truth.
- STAMP80/FINAL100 substitute objective (r-1428): dry-run stamp chain on Unit 6 at its held 79 (real owed work, output not consumed), FINAL100 dry on an approved U1–U5 unit re-derived; Hadi's real stamps still gate production use.
- r-1429 intake type: agree build/graduate, retired PDF-11 seed; design view owed next wake with slot state.
- r-1430/r-1431: PANEL ruling above; release-in-motion contested per hold-flip section.

## Dashboard drop 32 + supervision

Drop 32 in canonical OBJECT_DASHBOARD.md, twin pointer 1–32. Census PIPELINE gen 04:31Z: instances 510, DONE 435, CLAIMABLE 3, HELD 24, awaiting review 1, production 267 DONE / 0 open. Ravi supervision **18/25** (down from 19, gate closure 4→3): credit PANEL v9 fills authored and minted HELD, mint block moving; roast hold flip on superseded agreement, killed CAL head with PENDING downstream, Learning empty wakes.

## ACTION REQUIRED

- Ravi: re-hold SEG-DRAFT/SEG-IMAGE/ASSEMBLE or land fresh agreement naming the 50/100 score; readiness held_on re-derivation gate with plants; V22 range.
- Main/lanes: reactivate CONTEXT CAL with named change, different worker; run CAL chain in order; score v9 PANEL CAL non-maker when it lands; Learning park-or-mint.
- Hadi: V22 only; PDF changes can start as descriptions.

found: PANEL v9 CAL fills authored and HELD, but CONTEXT CAL head KILLED with DRAFT/SEG-IMAGE PENDING over it, and three C173 holds released on superseded n-2370 agreement.
did: landed plan/OBJECT_DASHBOARD.md drop 32 and hq/inbox_noema/n-2374-objquest33.md answering r-1424-r-1431, verified at head d44cb7b5.
