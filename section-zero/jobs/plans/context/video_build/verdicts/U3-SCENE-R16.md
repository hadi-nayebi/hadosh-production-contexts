# Verdict U3-SCENE-R16 — PASS 84

- verdict_id: U3-SCENE-R16
- subject: SCENE · unit: U3 (U3-S1 B022–B023, U3-S2 B024–B026, U3-S3 B027–B030, U3-S4 B031–B033, U3-S5 B034–B035.1, U3-S6 B036 hinge)
- reviewer: independent non-maker build reviewer (session e7ea6c24-09f7-475b-92a1-18a4bd0378dd); built, captured, gated or fixed none of these beats
- reviewed_at: 2026-12-20 11:56 EST
- staging: muse/sz-next 2cbded27a130390b569ebfaf4f0811c40e96f381 (fresh fetch 11:52 EST; tree from `git archive`, stale local staging not used)
- references: approved v5 PDF (panels P1–P31; no unit-03 HADI_DESCRIPTION.md exists — the approved PDF is the description), locked transcript B022–B036; Hadi rulings 2026-12-20 04:10 (rich but intentional, stick to what was decided), 04:12 (grid/pulses), 04:24 (object continuity), 04:28 (arrows are Blender objects)
- capture: 20 frames from the real player (vb_slice + capture2.py), seam pairs end−0.3/start+0.3 at every scene joint plus one mid-frame per scene; evidence hidden_files/video_build/evidence/U3-UNIT/r16-20261220-<frame>.png, sheet r16-20261220-sheet.jpg; sha256 in U3-UNIT-R16.md

## Verdict: PASS

fixed_findings:
- U3-SCENE-SR3 FAIL (2026-12-20 05:30, reviewer 14c8b7bb): beats B026–B035 failed G8 as 2D size arrows / boat rays for registered objects u3-size-arrows and u3u4-boat-rays. Fixed: all 46 nodes are now Blender image nodes from the one source u3u4_arrows.py, landed sz-next 2cbded27a13, U3-ARROWS-BL review PASS 84; counter now 16/16 counted, g8_blocked {} (re-run 11:56 EST).
- U3-SCENE-SR FAIL (2026-12-19 21:28): U3-S3/B027 arrows arrived a beat late, near-empty plane at the P12 moment (film 182.53 s). Fixed: B027 re-reviewed PASS 83 (U3-B027-R15), arrows complete at P12; my S3 frames 05282/05300/06013 show the plane holding, then arrows drawn with projections, consistent with that verdict.
- U3-SCENE-SR3: exhaustive U3 problem audit (Hadi 04:10) had not run. Fixed: audit ran, first fix pass landed 431549d99b2e (added "value" animation removed), arrows conversion landed, B029/B030/B031/B035 re-reviewed PASS 84/82/84/83 (R15/R11).

## Per scene (frames looked at)
- U3-S1 PASS: 04229 B022 opens on the same tray/boats as U2 end 04211 ([8, −5] chip gone, readout faded); 04336 galleon isolated on the Size axis, history arc under it; 04668 both history labels landed, galleon in longer-history half.
- U3-S2 PASS: 04686 identical composition to S1 end; 04966 runabout entering small/modern; 05282 yacht + runabout + galleon held on the plane, no arrows yet — correct, arrows are B027's line.
- U3-S3 PASS: 05300 holds S2 end; 06013 kayak/canoe near-parallel arrows, older three dimmed (P16); 06459 loop around the pair, yacht arrow diverging (P19), amber halo gone.
- U3-S4 PASS: 06477 single fan mid-morph, tags arriving, no second fan; 06727 full twelve-tag fan legible; 07192 fan held home.
- U3-S5 PASS: 07210 identical fan to S4 end, houseboat/speedboat highlight starting; 07616 pair highlighted on the tray; 07972 fan held, highlight settled.
- U3-S6 PASS: 07990 fan clearing, labels gone; 08067 camera tilting to tray plane, [6, 2, …] readout; 08144 speed grid above tray, [6, 2, 0], houseboat on grid — hinge into U4 continuous (08162 same grid/boat/readout, camera still moving one way).

## Continuity (R-CONTINUITY / R-ARROWS-BLENDER)
- One tray, one camera path across all six scenes; no centre/scale/shape jump at any joint in the seam pairs.
- Arrows B026–B035 are one Blender object family (u3u4_arrows.py); B031 morph is one object changing shape, not a crossfade.
- Runabout is the reviewed Blender film asset throughout; only warn-level stand-in chips remain in G8 (pre-existing, named in beat verdicts).

## Minors (not blocking)
- Unit wash/vignette hard-starts at B022 instead of fading over B021 (known flag; visible as slightly darker edges at 04229 vs 04211).
- P12 panel axis bars vs dashed-only film (panel/text disagreement, recorded in U3-B027-R15 as a possible taste call).
- B035 speedboat tag ends on the dot rather than just under it (U3-B035-R11 minor).
