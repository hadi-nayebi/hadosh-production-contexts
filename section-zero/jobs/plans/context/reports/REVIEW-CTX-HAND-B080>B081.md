# REVIEW CTX-HAND-B080>B081 row 1794 (REV-1143 11:43)
effective: yes verified_ok=5 verified_wrong=0 new=8 sourced=8 duplicates=1 events=0 gaps_closed=0
cut gap 2.21/2.18 vs staging 0.96/0.72/0.64; 4+4 handoff rows sourced, neighbours B080:751 added/B081:126 amended, transition-slot + onset-clip OPEN gaps. Pre-checked maturity lines: 0; maturity raw->checked flipped by reviewer on pass lines.
playbook fix: HAND done-when counts handoff.* rows, never grep pass lines (neighbours AMENDED segments and a CLOSED line carry pass tags); never append a pass segment to a CLOSED gap line (L-247).
