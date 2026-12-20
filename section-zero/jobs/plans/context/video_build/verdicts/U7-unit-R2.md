# Verdict U7-UNIT-R2 — PASS

- verdict_id: U7-UNIT-R2
- scope: PDF unit U7 (B066-B079) re-review after FIX-B079-ORBIT
- reviewer: independent non-maker Ravi worker (session 0fae593a; did not build the fix or its inputs)
- reviewed_at: 2026-12-19 22:24 EST
- prior verdict: U7-UNIT-SR FAIL solely on U7-S5/B079 exit (tagged P108 handover not held); S1-S4 and 12/13 beats passed there
- beat verdict: U7-B079-R2 PASS; scene verdict: U7-SCENE-R2 PASS (5/5)
- references: U7 v17 accepted PDF sha256 `b9b91e981e420c1c3e021e1c129ce268b75adb7c58b014c8c4fda1f680420248`; locked transcript B066-B079
- checker (run by reviewer): build_gate.py staging unit-07.json --registry plans/context/assets/registry.json PASS exit 0; music_fill.py --check root exit 0, root duration 1205.13869
- capture frames checked (sha256 recomputed):
  - `evidence/B079/17327.png` sha256 `f2157458078dbf7b69f7fe96a018d568c628d9b4039e6a50f88ccc72060b7a26`
  - `evidence/B079/17429.png` sha256 `c02f41a7500def3b96844cac030418c62758cd083c65669af00c890ae14e3134`
  - `evidence/B079/17531.png` sha256 `123b6b3a8f4443d7b673738529c25ab1863f88f032e7588c8cac30d094b4e3d8`

## Verdict: PASS

House local map → material axis → pull-back → boat/house steps → one origin → size/age/speed → families → concept space reads continuous against U7 v17 (per prior review, unchanged in S1-S4), and the unit now exits correctly: B079 plays the P106 orbit after the last line and holds the tagged P108 handover frame 0.492 s (17531, end-0.3) for U8 to open on. The sole prior unit FAIL cause is closed; no other beat, scene, or compartment content changed beyond B079's pause/nodes and the derived +2.50 s shift (U8 beat objects semantically identical vs pre-fix copy; compartment mirrors both pause_after_s 2.85).

Explicit non-waiver: U7 picture is flat plates of Blender renders / accepted-PDF stills, including the B079 orbit — a pre-existing unit-level asset-kind gap (camera-moving elements should be one Blender asset per WORKER_BRIEF 17:50), recorded in the seals. It does not block this fix/unit-container re-review because the fix introduced no new kind and the gap was already the accepted first-build state for all of U7; it remains owed before U7 lock/final asset pass. This PASS is the beat→scene→unit container review against the accepted PDF, not a lock verdict. Minor: doubled tags in B079 start dissolve (pre-existing seam).
