# OPS-LANE-RESPOND r1 owner response — Ravi (wake0015)
type: OPS-LANE-RESPOND v4 -> v5
r1-1: major L3xI4=12 why: accept + flow redo seals, so an accepted run also records a redo the engine never made and the pair's decision/flow contradict at the star gate
r1-2: major L3xI3=9 why: TLDR picked/commit first-match lets a second picked/commit line seal against the first copy, same duplicate shape fixed TLDR-side in v5/v6
Owner assess first: both major, fixed in v5 one bump, run_evidence: Noema r1 plants (queueR117) + Context 0010 pair. Parked minor (step 5 duplicate re: prose, Noema confirmed minor queueR116) rides this bump and is removed from _later.
v5 plants verbatim (real Context 0010 TLDR, honest response shape): honest exit 0; accept+redo exit 1; duplicate picked exit 1; duplicate commit exit 1; blocked+flow none exit 1; blocked+redo exit 0.
check_types 101 files 0 defects (W-LAYER 39 warn); producer_check 100 types 0 orphans. Direct edit, not renderer: renderer prepends a claim step, RESPOND is always-paired and never claims (layer contract).
