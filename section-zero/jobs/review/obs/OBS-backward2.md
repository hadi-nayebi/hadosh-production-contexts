# OBS-backward2 — backward review pass 2 (J0173, P094) · live v65 bb8c755
Scope: film 1:20–4:57 (B014–B045) + B082a–d. JSON-first; 30/30 fast-lane frames used. Pass-1 items (J0109 FINDINGS) not repeated. Locked: P051-M2 (root, b026-030) timing not reviewed.
Clock: fragment node = film − 2.1333 s — **pixel-confirmed** (b38-mark absent f7635 254.50, present f7653 255.10). This contradicts P124 ("B036–045 visuals 2.133 s early"): check P124 against frames before executing it.

## Phone-check answers (Ravi 05:39)
1. **B038 ring — draws, slightly later than 4:14.5.** Fades in 254.75–255.10 (4:14.75–4:15.1), holds to 263.3. Inner ellipse 56×38 px @720p (minor ≥34 ✓); amber/tray 1.42:1 but dark keyline 6.25:1 ✓; ≈18×12 px on a 412-wide phone. Real defect: no pulse on "mark" — and **b036-040 has zero pulses** → P123.
2. **B022 galleon loop — confirmed defect.** 44×22 px @720p (≈14×7 phone px) in 1.0 s (film 134.78–135.78); ring (76×27 radii) is centred on the rest spot, so the boat swings out of it rather than orbiting → P122.

## Defects
| # | Timecode (film) | Beat | Measured | Standard | Job |
|---|---|---|---|---|---|
| 1 | 2:14.8–2:15.8 | B022 | galleon loop 44×22 px @720p, 1.0 s, not around ring | visible ≥30 phone px (~95 @720p), 1.6–2.0 s | P122 |
| 2 | 4:00–4:31 | B036–B040 | 0 pulses (speedboat, houseboat, grid, mark, axis named) | pulse per spoken on-screen mention | P123 |
| 3 | 3:26.0–3:30.2 | B032 | still 4.2 s (diff 0.0) | ≤3 s | P126 |
| 4 | 3:32.2–3:40.2 | B033 | still 8.0 s (only print inset moves) | ≤3 s | P126 |
| 5 | 3:49.7–3:55.7 | B035 | still 6.0 s (diff 0.0) | ≤3 s | P126 |
| 6 | 3:20.3–3:23.7 / 3:44.5–3:48.1 | B032 / B034–35 | still 3.4 / 3.6 s (JSON only) | ≤3 s | P126 |
| 7 | 3:38.7→3:40.2 | B033b→B034 | speech gap 1.50 s | 0.6–1.0 (≤1.2) s | P127 |
| 8 | 9:14.9→9:17.6 | B082→B082a | speech gap 2.71 s (from insert) | 0.6–1.0 (≤1.2) s | P127 |
| 9 | 9:42.8+ | B083–B086a | stale B036–B040 tray + prints visible (b036-040 layer to 1e9; b083 nodes empty) | slate for unbuilt beats; no leftovers | P128 |

## Checked, OK
scene_motion 72–298 s: smoothness 0 (no stop-start/kink/jump/pop/grade step). b041-045 stills: not real (frame diffs 2.6–7.0, spaces camera moving). b041-045 pulses 0.65 s min spacing. B082a–d internal gaps 0.84–0.85 s. Shutter ends exactly at B040 speech start (touching).

## Known / not repeated
P102 canoe/kayak 0.36 s; B034 houseboat/speedboat 0.81 s OK; B040→B041 gap 2.38 s = P105; b082a–d no pulses = P119; pass-1 stills B004/B007/B013–015; P120/P124/P125 (review 0552) cover b041-045 pulse lateness, clock claim, shutter length.

## Caveats
JSON still detector ignores pulses, views pose and space3d cameras — confirm with frame diffs (done). Label cap heights and captions=narration not re-audited this pass (V041/P117 already covers chip sizes). P-number collision risk: Noema was told P≥120; P122–P128 here.
