# REV-batch2 — FA-J22 + GATE-U2 (Dec 24, 2026, code/data only, no Blender, no renders)

## FA-J22 (Unit 2 gold SIZE arrow hold) — PASS, FLAG on script hardening
Correctness evidence:
- Voice measured: "larger" ends f1667, next onset f1701 (fixes-u12/REPORT.md). Old exit f1681 (0.47 s after word);
  new full size to f1697 = phrase end + 1.0 s at 30 fps, shrink f1697-1711, hidden f1712. Changed frames f1682-1711.
- run2.json: 38 F-curves moved (root scale x3, arrowhead/shaft/Clear-plate/pins color+hide), root world scale
  1.0 at f1660/1667/1681/1690/1697, 0.5 at f1704, 0 at f1711. Locked file untouched, new scene only.
- Exit mirrors entrance (shrink), consistent with Unit 1 precedent; Qualitative size card untouched.
Method: RIGHT. Retiming an exit by moving its keyframes (and Bézier handles, preserving interpolation) is the
standard animator operation (Dope Sheet/Graph Editor key move); doing it via the Python F-curve API on the whole
subtree, measured from the voice track, is professional production scripting.
Source: https://docs.blender.org/manual/en/4.3/editors/graph_editor/fcurves/editing.html
Flags (hole job FA-J35):
- fix_u12.py hard-codes SH=16/FROM=1679, walks only 3 parent levels, moves object actions only (no data/material
  actions, NLA, drivers), and has no precondition/idempotence assert: rerunning on Picture-02-FIX1.blend would
  shift the exit another +16. Proof samples root scale at 9 frames only; "keys before 1679 unchanged" is a
  comment, not an assert. REPORT.md says 34 moves, run2.json lists 38. Register verified_code wrongly cites the
  font coverage raster (that is FA-J23/J27 proof, not J22).

## GATE-U2 (gate pass, waivers) — PASS as a gate run, FLAG on scope
Evidence: gate-u2.json GATE RESULT PASS, 2748 frames step 1, G0 pass, G1-G7/W pass (837 objects, 0 violations),
G11 0 failing pairs. Waivers written with reasons in the u2 spec (motion_audit.py:599-614).
Method: RIGHT. Every-frame gate, scoped G11 subject with measured justification (74 decorative porcelain pins are
plaque rivets/carriage jaw mechanism; 24 first-run failing pairs were all plaque-vs-own-mechanism), documented
waivers with removal conditions. That is professional QA practice, not a shortcut.
Source: origin-grid/stability/GATE.md (gate + waiver rules); Blender Python API validation-script practice.
Flags (hole job GATE-U2-FRESH):
- Pass is partly vacuous: G8/G9/G10 have no subject in Unit 2 (no grid; G10 waived no_windows, reason sound).
- G11 effectively checks 1 of 3 covers: B013 Card yacht/galleon have no rect (old-reader dump) and are waived;
  register note "3 cards x 9 points" overstates it. GATE-READER-HIDE is done; waivers stay until a fresh dump
  (command + done-condition already in GATE.md) — that fresh dump has no job until now.
- Spec correction dropped the Ordinal/ID/Trade plaques from covers entirely; the written justification covers
  plaque-vs-own-rivet/jaw pins, not plaque-vs-arrowhead/stop-pins. Restore plaques as covers against the
  narrowed points (arrowhead + stop pins .049-.054) in the fresh-dump run, or document why they cannot cover them.
- Eval mode fcurve: constraints/drivers unevaluated (same caveat as GATE-U1 in REV-BATCH1).
