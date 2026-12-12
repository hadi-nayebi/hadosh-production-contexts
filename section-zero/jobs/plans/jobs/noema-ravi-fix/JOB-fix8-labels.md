---
id: JOB-fix8-labels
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

# JOB FIX-8 B023-025 tray labels
Context HQ r-012. Start 10:29 EST (same chunk after FIX-9).
Observe: tag-galleon-risen x919->891 w178.5 right1097>label-size x1073 overlap; Size at rim; caps Size34-35 Longer31 Recent30 >=27, ink grey.
Execute: chip x track -60 all keys (859->831, right max1037.75); label-size box x1073.75->1049.75 (24px inside rim); brightness0.72 track on Size/Longer/Recent ink labels.
Verify: chip right1037.75 < Size1049.75 gap12px never covers; caps unchanged >=27; contrast darkened (in-player measure owed). JSON parse OK.
