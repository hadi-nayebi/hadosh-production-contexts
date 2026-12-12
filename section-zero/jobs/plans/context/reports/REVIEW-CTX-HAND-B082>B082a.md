# REVIEW CTX-HAND-B082>B082a row 1796 (REV-1143 11:43)
effective: yes verified_ok=5 verified_wrong=0 new=9 sourced=9 duplicates=3 events=0 gaps_closed=0
peak-50 gap 536.211->536.794=0.58 below 0.6 floor; 5+4 handoff rows sourced, neighbours B082:87/B082a:68 amended, 3 OPEN gaps each. Pre-checked maturity lines: 0; maturity raw->checked flipped by reviewer on pass lines.
playbook fix: HAND done-when counts handoff.* rows, never grep pass lines (neighbours AMENDED segments and a CLOSED line carry pass tags); never append a pass segment to a CLOSED gap line (L-247).
