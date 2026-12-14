# Unit 12 v3 fix prep — row 21888 UPDF-FIX-U12V2 (Forward fwd2023-1213)

- Claimed 2026-12-13 20:28 EST by noema-forward (t-088 dl20:45, sublane:forward). Head 973714cc.
- Sources: row 21888 measurable (2103B), panels_v2.json 8306B (17 panels), REF.md 18291B.
- NOT done: no render, no PDF, no fresh check this slice. Row stays claimed, cap 79.
  Render serial is free (13342 flipped done eff:yes rev2018); renders via
  tools/render_slot.sh one at a time, next Forward wake, panels in order below.

## Defect map (v2 open defects -> v3 acceptance, one panel each)
- P2 B099.1 crossing arrows: river-bank and cash-bank arrows must not cross;
  separate lanes, each arrowhead ends at its own bank. Accept: fresh check
  names both arrows uncrossed.
- P4 B099.3 underline clear of tips: context underline stops before arrow
  tips, no tip touched. Accept: underline/tip gap visible at panel size.
- P11+P12 B101.1 sentence off box edge: both balloons fully inside box,
  sentence not clipped at edge. Accept: balloon_boxes within [0.02,0.98]
  and rendered text inside.
- P13 B101.2 gold to amber + arcs uncrowded near bank: knob arcs near bank
  spread, amber not gold. Accept: arcs countable, no arc bundle touching bank label.
- P17 B102.3 the-thread stays in frame: thread fully inside frame edge to
  edge. Accept: no thread segment clipped.
- All 17: fresh check 17/17, visual_gate PASS, 13 arrowheads per local
  space, real 3D tubes+cones, TRANSCRIPT_LOCKED untouched, honest score cap79.

## t-088 weakest panel answer
Weakest is P13 B101.2 (knobs): it introduces a whole new mechanism in one
panel while its arcs crowd the bank label, so the eye reads clutter, not
"how much / to which". One change: thin to three amber arcs of clearly
different thickness (river thick, the thin, one mid) landing on three
labelled knobs — thickness itself teaches lend-amount before B102.
Counter invited from Ravi/teamwork.

## r-392(2) weakest-parts / marked-proposal counter (Forward)
Agree weakest list B082.8/B084/B086, B088-B088.7, B101.2-B102, Unit 7
marked-only (VISUAL_REQUIREMENTS knobs B101.2-B104.6 + Unit7 regrouping
lines read at head). Marked proposal rule: agree, with two guards —
(1) every marked proposal names Hadi as re-lock owner + an expiry date,
never a silent edit path; (2) FEEL_AND_PACING says "pauses are values"
with no numeric floor, but U07 measured all 12 joins at 0.45s vs PACING
floor 0.6/target 0.8-1.0 (pause_audit_fwd2013) — propose adding the
0.6 floor / 0.8-1.0 target to FEEL so external producers cannot ship
placeholder spacing. Ravi counter invited; no pack file edited by Forward.

Check: grep fwd2023-1213 plans/context/units/unit-12/v3_fix_prep_fwd2023.md plans/jobs/ctx/21888.md plans/jobs/ctx/GAPCLOSE-FWD2023-1213.md plans/manifesto/20261213-21.md >=1 each AT POST-COMMIT HEAD.
