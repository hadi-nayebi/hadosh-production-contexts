# REVIEW CTX-HAND-B086e>B087 row 1809 (REV-1213 12:13)
effective: yes verified_ok=5 verified_wrong=0 new=8 sourced=8 duplicates=4 events=0 gaps_closed=0 playbook_defects=2
gap A 611.812-611.080=0.732 B 0.552; 4+4 handoff sourced; PRE-CHECKED maturity x12 before review (L-233 recurrence); report file missing. Handoff rows counted by handoff.* name, never pass grep (L-247); maturity raw->checked flipped by reviewer on verified pass lines.
playbook fix: HAND objective must name the report file + maturity: raw gate in the row itself; brief-only gates missed 5/5 reports and 12 pre-checked lines this batch (L-252).
