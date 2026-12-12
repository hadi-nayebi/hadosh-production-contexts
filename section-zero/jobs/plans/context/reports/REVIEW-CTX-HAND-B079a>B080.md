# REVIEW CTX-HAND-B079a>B080 row 1793 (REV-1143 11:43)
effective: yes verified_ok=4 verified_wrong=1 new=8 sourced=8 duplicates=1 events=0 gaps_closed=0
gap 517.478->518.298=0.82 both thresholds; 4+4 handoff rows sourced; DEFECT pre-checked maturity x10 before review (L-233/L-238 gate missed); neighbours segment appended to CLOSED line B080:105 counts in grep but is not a handoff row. Pre-checked maturity lines: 10; maturity raw->checked flipped by reviewer on pass lines.
playbook fix: HAND done-when counts handoff.* rows, never grep pass lines (neighbours AMENDED segments and a CLOSED line carry pass tags); never append a pass segment to a CLOSED gap line (L-247).
