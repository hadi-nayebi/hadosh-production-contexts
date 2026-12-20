# Verdict U3-UNIT-R16 — PASS 84

- verdict_id: U3-UNIT-R16
- subject: UNIT · unit: U3 (B022–B036, film 140.658–271.766 s)
- reviewer: independent non-maker build reviewer (session e7ea6c24-09f7-475b-92a1-18a4bd0378dd); built, captured, gated or fixed none of these beats
- reviewed_at: 2026-12-20 11:56 EST
- staging: muse/sz-next 2cbded27a130390b569ebfaf4f0811c40e96f381 (fresh fetch 11:52 EST; tree from `git archive`, stale local staging not used)
- scene verdict: U3-SCENE-R16 PASS 84 (same reviewer, same capture set)
- references: approved v5 PDF panels P1–P31 (no unit-03 HADI_DESCRIPTION.md exists — the approved PDF is the description), locked transcript B022–B036; Hadi rulings 2026-12-20 04:10, 04:12, 04:24, 04:28
- beats counted: 16/16 (counter re-run 11:56 EST, g8_blocked {}); latest beat verdicts B027 R15 PASS 83, B029 R15 PASS 84, B030 R15 PASS 82, B031 R11 PASS 84, B035 R11 PASS 83, rest earlier PASS
- capture frames checked (real player, opened and looked at; evidence hidden_files/video_build/evidence/U3-UNIT/, sheet r16-20261220-sheet.jpg):
  - r16-20261220-04211.png sha256:6757eee6ce3146764dd9f9e413f2bd4ae864aa7d1b36555d9928c248ec958666 (U2 end−0.3)
  - r16-20261220-04229.png sha256:770f9327c6111d050dd6c898301dd74edab2f37662dec5dc91db8847e1714ddb (B022 +0.3)
  - r16-20261220-04336.png sha256:67cb7c2b43eddda5eac81f7e3e6618905c15f1291283ccf5b25cd07c30a9cea3 (S1 mid)
  - r16-20261220-04668.png sha256:4ecd3edbc342962683c790e70b5b1e56b164d75440efe5df993e543032b0dbda (S1 end)
  - r16-20261220-04686.png sha256:c17c44920599e7d0df02f08c0e8a6307d68b78a35e847c6fc0e203f8d808b5a9 (B024 +0.3)
  - r16-20261220-04966.png sha256:0424ec30f04921a1d32810daa9f63ec15b2bf71ed26110b61b4349f8efbbc88b (S2 mid)
  - r16-20261220-05282.png sha256:005ebf82f0bb5ec3e237788da4c5f615441ea5a2950c801ae8fd1fcac0c21133 (S2 end)
  - r16-20261220-05300.png sha256:d83233e50b525f82d3839a16dc0158d898196b15a3d9bd4a44fa31a98035fc73 (B027 +0.3)
  - r16-20261220-06013.png sha256:fa27ae7b6941a904772c368b0bb4e94920702ee43da231519b5bc3c0dc7d9261 (S3 mid)
  - r16-20261220-06459.png sha256:bbfb1c890adf4bb74392d250e3921331cc0815340f7f707e5387c0f5a3f99104 (S3 end)
  - r16-20261220-06477.png sha256:359fa553a9fd35b3f5a6b9ef0d2ea0f25ee70e79c63e0e8abd9117f35d449a23 (B031 +0.3)
  - r16-20261220-06727.png sha256:3aa30e062105e3d3fb0d0b5157e27d5c06b44bd12e2250aa39de74ce1c9428d2 (S4 mid)
  - r16-20261220-07192.png sha256:b85719580e4838e74c5ada8ee2bdadd5b04cf92ff7b96f8f0b40bd23f05bfa89 (S4 end)
  - r16-20261220-07210.png sha256:4bcf35f6118692ff8e034a7226d5b1f1fd25df25435179080ecf0af525b0cf1c (B034 +0.3)
  - r16-20261220-07616.png sha256:4c5b15008491c9bf1a495004cda5f1e80b3e4a51a0cb070457f6c80bf1c32135 (S5 mid)
  - r16-20261220-07972.png sha256:fa4dfe75e49621d7d889dfff853ee28bb4fd8f28114cddc1da8477f13e34ef79 (S5 end)
  - r16-20261220-07990.png sha256:d712f9a70a0f74c18564faa2a853a7a4b90bb8678d4767a82ed3253c5afcffc3 (B036 +0.3)
  - r16-20261220-08067.png sha256:cd8e33f8e6b6e9fc9ed2037be67a3bd3bafbb5149e94b8f4174da03a38734329 (S6 mid)
  - r16-20261220-08144.png sha256:3d06ddf4dc0ea3b33f2542c0bde11edaba7435ca39aa128f16cdfd38c69077f1 (U3 end−0.3)
  - r16-20261220-08162.png sha256:8ff3744487fa47c1efd662d9560e285b86661fd5c9c461a4c4f6eb14cb2675bb (U4 B037 +0.3)

## Verdict: PASS

fixed_findings:
- U3-UNIT-SR3 FAIL (2026-12-20 05:30, reviewer 14c8b7bb): U3-SCENE-SR3 FAIL, 10 beats failed G8, B027 fault not in sz-next. Fixed: Blender arrow conversion landed sz-next 2cbded27a13 (one source u3u4_arrows.py, 46 nodes, U3-ARROWS-BL PASS 84); B027 PASS 83 (R15); scene re-reviewed PASS 84 (U3-SCENE-R16); counter 16/16, g8_blocked {}.
- U3-UNIT-SR FAIL (2026-12-19 21:28): unit failed on B027 arrows arriving a beat late. Fixed as above; arrows complete at the P12 moment.
- U3-UNIT-SR2 PASS (22:25) was uncited and counted as nothing; this verdict supersedes it with the citations above.

## Unit as a whole
- One continuous tray picture from the U2 handover (04211→04229: same tray, same boats, readout fades) through history plane, arrow fan, keepsake and pair highlight to the [6, 2, 0] speed-grid hinge into U4 (08144→08162: same grid, houseboat and readout, camera tilting one way). No seam jump in centre, scale or shape at any of the seven joints captured.
- Object continuity holds: runabout is one reviewed Blender asset; size arrows and boat rays B026–B035 are one Blender object family, morphing as one object at B031 — no look-alike swap, no two-fan crossfade (R-CONTINUITY, R-ARROWS-BLENDER).
- Animation is rich but intentional: word-matched pulses kept, added "value" animation and amber halo removed in the fix passes; nothing moves without a line to land on (Hadi 04:10/04:12).
- Lettering legible at phone size in the fan frames; overlays never cover labels.

## Minors (not blocking, named in beat/scene verdicts)
- Wash/vignette hard-starts at B022 instead of fading over B021.
- P12 axis bars: panel shows solid bars, film dashed only, PDF text asks dashed — possible taste call.
- B035 tag ends on the dot, not just under it. G8 warn-only runabout stand-in chips remain.

## Publishable?
- Per verdict_rules.py: beats 16/16 latest PASS, scene PASS (U3-SCENE-R16), unit PASS (this file) — publishable once these verdict files land on muse/sz-jobs via jobcommit/pusher (they are local-only now, same as the U4/B027 verdicts) and Hadi approves the publish.
- Remaining outside this unit: U4-side boat rays B039–B048 are still space3d prims (conversion owned, camera proof first) — the U3→U4 seam frame itself is continuous, but the ray object changes kind inside U4; verdict-file landing; live publish pixel/browser verification per R-LIVE.
