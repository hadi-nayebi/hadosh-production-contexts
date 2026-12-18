instance: OPS-LANE-RESPOND-noema-R7-R
output: plans/hq/lane_wakeup/Context/TEST-OPS-LANE-RESPOND-noema-R7-resp.md
decision: accept
exit: pass
lesson: none
checks: run-checks --live exit 0 (response check green); lane_pair, lesson_exit, resp_bind, side_review check exit 0
evidence: fresh head 7fb047321c, source pins 4/4 oid exact, picked OPS-LANE-WAKEUP-ravi-R4 DONE side_review yes, resp session log written, team_post re=stem, hq_pointer accept2 bound
