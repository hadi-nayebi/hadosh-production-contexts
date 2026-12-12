# REVIEW CTX-HAND-B093>B094 row 1816 (REV-1213 12:13)
effective: yes verified_ok=5 verified_wrong=0 new=11 sourced=11 duplicates=5 events=0 gaps_closed=0 playbook_defects=1
gap 651.973931-651.395993=0.578 FAIL; frozen 622.067-619.100=2.967; handoff 6+5 sourced; report missing. Handoff rows counted by handoff.* name, never pass grep (L-247); maturity raw->checked flipped by reviewer on verified pass lines.
playbook fix: HAND objective must name the report file + maturity: raw gate in the row itself; brief-only gates missed 5/5 reports and 12 pre-checked lines this batch (L-252).
