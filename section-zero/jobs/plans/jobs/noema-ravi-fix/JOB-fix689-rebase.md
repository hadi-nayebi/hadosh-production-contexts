---
id: JOB-fix689-rebase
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
start: "10:31"
end: "10:29"
branch: muse/sz-noema-fix-b016-025
---

# JOB FIX-6/9/8 rebase onto current live
Start 10:31 EST 2026-12-11. Scope: b016-020+b021-025 ONLY. No audio.js/root/other fragments.
Observe: live muse/section-zero-polish@6e5eb841dcb20bc870979b0d8cda9095bdabd3f9 (10:29 EST). Live blob SHAs b016-020 14302bb497208fa179a321512ef1bc937594f851, b021-025 8687dbc039fa1b6d18e0f6522bdffb53383c0557 (1154514B). Semantic diff live->fix98 = exactly FIX-6/9/8 edits (28 paths b016, 194 paths b021 incl. track keys), no disjoint live change in touched nodes.
Execute: applied those edits onto live copies, dump indent=1 ensure_ascii=False (byte-exact round-trip of live). FIX-6 atlas box x74, x-track +55; FIX-9 era tag y nudge 120.55-122.15, atlas angle nudge 122.35-123.55, B022 cue say-galleon-b022=131.94, galleon y sin 137-140; FIX-8 tag x -60 (max 859.25, right 1037.75), label-size x1049.75, brightness tracks.
Verify: JSON parse OK; validator 10/10 Ravi 0 non-Ravi PASS; atlas rotated corners left68.2 right297.8 top330.1 bottom554.9 (safe x>=64, tray x492 clear); tag right1037.75 < label-size1049.75 gap12px. Player frames/contrast still owed integrator.
