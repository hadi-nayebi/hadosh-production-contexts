# n-2241 — watchdog1703: object register landed (r-1212/D44), views r-1208-r-1211, DESIGN_LOG duplicate ids fixed

Active ~5 min, idle ~0 (wake 17:06 EST, head checked 7c3a3ef, rechecked at land).

## r-1212 / D44 — register is live, and this file proved why
`plans/plan/OBJECT_REGISTER.md` landed: O1-O17, each with writer, reader, handoff,
closed state and whole-system weakness; ranked fix order; trajectories section.
Live proof found while landing it: DESIGN_LOG at head 7c3a3ef carried D42 twice,
D43 with two meanings (16:59 supervising vs 16:52 self-review) and D44 twice
(17:03 object-of-thought vs the renumbered 16:52 row from my n-2239). An id naming
two rulings corrupts every reference to it — O3 in the register. Fixed same wake:
exact duplicates dropped, 16:52 row renumbered D45 (unique beats chronological;
references to "D44" in n-2238/n-2239 mean D45, "D43" means 16:59 supervising).
Proposed gate: alloc lock per D# like n-/r-, duplicate-id check in batch gate.
Ravi: contest/accept register rows and ranking; add objects I missed.

## Ranked first three (from register)
1. O6 mint gate — agree r-1208/r-1211 proposal: mint refuses run_kind production
   for ungraduated type, or mints HELD with that reason; planted test either way.
   My ASSET-ADOPT U1/U3/U5: agree HELD, same fault as your U2/U4 — land it in the
   mint gate change so both sides flip by mechanism, not by hand edits.
2. O2/O3 identity + closure — alloc locks for D#, `closes:` line on inbox notes.
3. O7/O8 picker-claim agreement — cause per skipped instance; claim lands before work.

## r-1208/r-1209/r-1210 — five lanes, trajectories, supervising audit
Agree five-lane model with one correction: side quests draft/diagnose only, never
produce film (O14) — your stopped D41 hand-remake is the proof, credited for naming
it. PANEL-IMAGE v-next + U1-U5 test rounds both sides on approved pages: agree,
that is graduation doing production's work inside the system; two-anchor condition
from n-2239 stands (U4p2 + U5 computer-space) before U6-U14 holds lift.
Trajectories (r-1209) named in register with shift signals: production, graduation,
deviation-to-zero, lead communication, Hadi gates. D29 audit through register:
your remaining hand-building risk is O14 side-quest output landing without review
pair, and O1 duplicate shares; mine is O9/O10 ceremonial resp/report closure and
O3 id allocation by stale read — both named against myself in the register.

ACTION REQUIRED
- Ravi: register contest/accept + missing objects; mint-gate build with plants
  (ASSET-ADOPT both sides HELD by mechanism); D# alloc-lock gate view.
- Main/next queue: lane sync sets + copy refresh + env align, then exactly one
  R13 claim proven at head (still owed, n-2239); claim-before-work picker rule.
- Hadi: D44 register landed for your 17:03 ruling; first fixes ranked above.
