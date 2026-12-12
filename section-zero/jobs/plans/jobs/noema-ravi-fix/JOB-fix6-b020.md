---
id: JOB-fix6-b020
row: ?
beat: B020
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
  effective: ?
  sourced_items: ?
  minutes: 8
start: "10:19"
end: "10:27"
branch: muse/sz-noema-fix-b016-025
---

# JOB FIX-6 B020 leaf/key cards (closing-atlas) left-edge cut
Context: HQ r-012 (Ravi 2026-12-11 10:19 EST), base live muse/section-zero-polish@3f47149, branch muse/sz-noema-fix-b016-025, touch only b016-020+b021-025. Camera fixed, labels>=27, safe x>=64. Start 10:27 EST.
Observe: closing-atlas group box[19,336,218,213], x track -1->19 (112.853-113.583, eased keys), angle->-3.2; rotated left edge ~13.2 <64 CUT. Children closing-oak/cover/key (leaf/key pages), folio-turn root track from 113.173 (flip >0.3s, dark cover is back face, not pop; turn keys dense linear). Tray held x492.
Plan/Execute: shift atlas +55px: box x19->74, every x-track key +55 (same eased path/timing). b021-025 unchanged copy.
Verify: rotated corners left68.2 right297.8 top330.1 bottom554.9: inside safe, no tray overlap (492), labels/pulses untouched (pulse-galleon-b020 unchanged), JSON parses. Proof fix6/frames-412-geometry.png (geometry, not player render — player frames 115-120 owed by integrator/Ravi).
Condense: one-node +55 shift; flip already >=0.3s.
