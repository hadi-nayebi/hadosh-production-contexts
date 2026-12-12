# REVIEW CTX-HAND-B081>B082 row 1795 (REV-1143 11:43)
effective: yes verified_ok=5 verified_wrong=0 new=14 sourced=14 duplicates=1 events=0 gaps_closed=0
cut gap 529.34->530.85=1.51 staging 530.56->531.30=0.74; 8+6 handoff rows sourced, neighbours amended in place both files (stacked AMENDED segments B081:126/B082:87), 1 OPEN gap each. Pre-checked maturity lines: 0; maturity raw->checked flipped by reviewer on pass lines.
playbook fix: HAND done-when counts handoff.* rows, never grep pass lines (neighbours AMENDED segments and a CLOSED line carry pass tags); never append a pass segment to a CLOSED gap line (L-247).
