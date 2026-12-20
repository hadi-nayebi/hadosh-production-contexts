# Verdict U1-UNIT-R8 — PASS (post-merge capture; S5 blockers cleared)

- verdict_id: U1-UNIT-R8
- scope: unit container U01 (B001–B008; hinge B009 nests in JSON U02), scene_nodes/U1.json `unit.visual.nodes` (u01-vignette, u01-desk-pool, u01-open-fade, u01-handover-dip) as merged into staging root (muse/sz-next f0808d1; all 4 u01-* nodes present in root)
- reviewer: R8 (independent non-maker Ravi worker, session 51b7d952; did not build U1, scene nodes, or the merge)
- reviewed_at: 2026-12-19 20:08 EST
- supersedes: U1-UNIT-S5 FAIL (not merged / not captured; opening stack ~0.47; handover step; warm wash ending early; B009 verdict missing) — all cleared: merged, captured (method + frames in U1-SCENE-R8, evidence/U1-R8/), opening stack ~0.164, seam means matched, B009 PASS U1-B009-R2.
- beat verdicts relied on: U1-B001-R1 … U1-B009-R2, all PASS

## Verdict: PASS

## Evidence
- Opening: frame 00001 `762e0391d952…` and 00009 `692a4a027660…` (pre-merge `2f4023e25015…`, frame mean 66.5→60.8 at +0.3 s) show the lit workshop of approved v9 P1 under a gentle fade-in — u01-open-fade 0.05 + u1-s1-fade-in 0.12, gone by 0.6 s. The S5 half-black opening is gone; the remaining dip is a normal film-open handle and does not fight P1.
- Container span: unit wash + desk pool run B001→B008 only; no unit node reaches into B009/U02 (node times in scene_nodes/U1.json, confirmed on frames: B009 wide shot 01204 `1f3e5a79174b…` carries scene warm holdover, not the unit wash). Hinge governance (PDF U1 ≠ JSON U01) holds on pixels, not just in the record.
- Mid-unit read: B003m 00390 `7cecca0290a9…`, B005m 00586 `63fe65ac65c7…`, B007m 00893 `0f53f2872ab4…` — combined unit+scene delta vs pre-merge verdict frames is mean |Δ| 3.3–3.5, frame mean −1.2 to −1.7, concentrated at edges (vignette) and the desk-pool ring; WORDS/ENGLISH/card/LANGUAGE MODELS lettering (P2–P12) fully legible. The unit layer grades, it does not cover: no opaque plate, no duplicated room/table, no ghosting in the diff sheet (evidence/U1-R8/sheet_diff.jpg).
- Carry: one desk pool under the scene pools for the whole unit, dimming through B008 (01118 `a1d84cdb7f1…` mean |Δ| 2.94, the unit's smallest mid delta) as the table clears to the P13 tray — hierarchy unit<scene reads as designed.
- Handover edge: B008z 01186 `16f970acdde3…` (cleared table, tray centre = P13) → seam 01193 `dc2211528282…` mean 59.03 → 01197 `c8721856de97…` mean 58.80 → B009a 01204 same wide workshop, push beginning (= P14). u01-handover-dip 0.05 + scene dip matched across the seam: no luminance step on the continuous push. B009 end 01412 `fa35afb32846…` (canoe/yacht/galleon over 2/4/8 = U2 v5 P3) hands to B010 with seam means 109.59 vs 109.66 — U1→U2 picture continuity proven post-merge (full frame table in U1-SCENE-R8).
- Continuity B001→B009 at unit level: one warm workshop family held under all four scenes, single timed warm→cool change inside the hinge scene; nothing in the container breaks the approved panel sequence P1–P14.

## Asset kind (Hadi 17:50 rule)
PASS. All 4 unit nodes are `path` overlays (wash vignette, pool glow, dip fills); no image asset, no flat rendering of a camera-moving element.

## Minors (not blocking)
- Coordinator: evidence gate.json + beat seals still cite pre-merge frame shas; refresh to the post-merge shas in U1-SCENE-R8 before citing beat PASSes against current pixels.
- Strongest darkening sits in the hinge (B009z frame mean −9.2 vs pre-merge), which is scene-layer (U1-S4), not this container; taste knob noted in U1-SCENE-R8.
