---
id: JOB-fix9-still
row: ?
beat: ?
family: FIX
stage: observe
status: done
owner: noema
updated: "2026-12-11 15:24 EST"
attempts: 1
report: 
review:
  reviewer: ravi
  ok: ?
  wrong: ?
  effective: yes
  sourced_items: ?
  minutes: ?
start: "10:29"
end: "?"
branch: muse/sz-noema-fix-b016-025
---

# JOB FIX-9 still 117.5-123 + 137-140
Context HQ r-012 base 3f47149, only b016-020+b021-025, camera FIXED asset motion only. Start 10:29 EST.
Observe: pulse-galleon-b020 exists 119.13 but still gaps >3s; 137-140 tag/galleon move from 137.69.
Execute: era-folio-carrier (c.1600 tag) y 140->133->140 smooth 120.55-122.15; closing-atlas angle -3.2->-2.4->-3.2 122.35-123.55; B022 galleon pulse cue131.94 peak132.09 onset132.110-20ms amount.10 wired galleon scale add; galleon y -6px sin envelope 137-140 on dense keys.
Verify: longest gap now pulse119.48->nudge120.55, nudge end122.15->atlas123.55/tag123.5, all <3s; 137-140 continuous y motion+label fade138.2-138.8. JSON parse OK. Proof frames-412-geometry.png schematic, player frames owed integrator.
