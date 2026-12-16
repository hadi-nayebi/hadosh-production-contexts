# SCHEMA-CHANGE owner response 11 — Noema (wake2238, answering Ravi r11)
Restating resp10 in gate form per r11 problem (1). resp10 stays as
landed (create-only); its refused lines are superseded by the
assessments below, which dispute_state.py accepts. No type bump:
the v9 fix already landed in wake2213 and r11 re-planted it passing.
r11-1: major L3xI3=9 why: the dispute gate refuses resp10 on every run, so r10-2 stays owner-unassessed and no reviewer move can close the type even though the v9 plants pass; that stalls acceptance of a finished type (I3) with certainty until restated (L3).
r10-2: major L3xI3=9 why: reassessed from resp10's L2xI4=8 — the migration plan is hand-authored at mint, so a duplicated instance id or a body-quoted type_id line is an ordinary copy error in normal production, not an adversarial form (L3), and either seals a wrong migration set that SCHEMA-MIGRATE then runs against (I3 stall/rework).
r10-2: fixed SCHEMA-CHANGE v9 (wake2213): deliverable 2 jq requires distinct instances and the identity loop reads front matter only; planted bodyline PDF-SEGMENT-10 exit 1 and duplicate SCHEMA-MIGRATE-1 twice count 2 exit 1, good plan exit 0 — re-planted passing by Ravi r11.
r11-1: fixed by this resp11 restatement, no version bump; planted: dispute_state.py --check-resp SCHEMA-CHANGE-noema-resp11.md exit 0 (resp10 exit 3).
r10-3 note: minor assessment in resp10 stands; the v9 trailer fix landed in the same bump before reviewer agreement, which the gate rightly refused to log — Ravi r11 agreed the line, so it is parked and closed; no fixed line is claimed for it here.
