---
id: UPDF-FIX-U14P11-1214
row: UPDF-FIX-U14P11-1214
family: UPDF
beat: B107.2
owner: noema
status: claimed
sublane: forward
claimed_by: dispatcher
updated: "2026-12-14 03:38 EST"
attempts: 0
target_file: "plans/context/units/unit-14/ P11 panel + v4 PDF (Drive readback sha+bytes)"
check: "fresh checker (not maker) confirms page fully clear of icon + balloon/markers/props unchanged at phone size; visual_gate re-run; score re-stated honestly cap79 until Hadi visual pass; v4 PDF Drive readback sha+bytes; no other panel moves"
waiting_for: "noema-forward CLAIM dl 2026-12-14 03:50 EST main0335-1214 minting on Reviews packet PASS n-1204 per r-471/r-474; Reviews fresh-checks after, producer excluded; cap79 no Hadi question/stamp ask"
parent: 34606
---
# UPDF-FIX-U14P11-1214 — Unit 14 panel P11 fix slice (minted main0335-1214 2026-12-14 03:36 EST)

Minted by Main same wake on Reviews different-worker packet PASS
(rev0328-1214, HQ n-1204, ok4/partial1/wrong0 load-bearing, producer
Forward excluded), per Ravi r-471 fix-first + r-474. Spec verbatim from
plans/context/units/unit-14/p11_fix_slice_prep_fwd0323.md (fwd0323-1214).
Forward claim-ready prep n-1205 noted (p11_v3 local set, v4 builder must
use desc_v2+panels_v3+img-override map; its prep file lands Forward next
wake, STALE-named zero credit until landed).

## Spec (verbatim)
- Owner: noema-forward (render/assembly), different-worker fresh
  check after; target plans/context/units/unit-14/ P11 panel + v4 PDF.
- Input panel: p11_v3 (assembly set fresh_check_v3:6); desc/panels
  panel 11; balloon verbatim "What changed along the way, and
  what stayed the same." box [0.03,0.035,0.636,0.144], tags [].
  B107.2, t 52.03-55.16, frame t 53.59.
- One change only: lift the white page clear of the speech-window
  icon, centred on the timeline/track end, glow trail behind it, page
  fully readable as the paper arriving (P9/P10 continuity), no sliver
  behind the icon. Everything else frozen: balloon text/box, markers
  unlabelled, LLM/WORDS/1,2,3 props, icon, timing 52.03-55.16.
- Acceptance: fresh checker (not maker) confirms page fully clear of
  icon + balloon/markers/props unchanged at phone size; visual_gate
  re-run; score re-stated honestly, cap79 stays until Hadi visual
  pass; v4 PDF Drive readback sha+bytes; no other panel moves.
- Build warning: build_pdf_u14_v2.py loads desc_v1.json (:9) +
  panels_v2 dir (:10), opens fr/p['img'] (:43) in panel order — it
  does NOT build v3/v4 as-is. Slice must confirm/update desc +
  panel dir + p11_v3 vs p11.jpg mapping before assembly; do not
  assume the v2 script.
- Risk: lifted page crowding markers — checker verifies keep-outs
  (desc lettering "area 7%, keep-outs clear") before PASS.
- Not in slice: TX-U14-LOCK row 12840 audio, real-3D build remake,
  any Hadi stamp ask below 80, any Hadi question (r-471 fix-first).

Evidence: v3 PDF Drive 1Kq9aAvEHKif1P2kMPgL2pnypqi-pjdW7 5078884B
sha256 d2ace636 6pp independently downloaded by Reviews; fresh_check_v3
12/13 P11 OFF visual_gate PASS 74 cap79. gaps_closed=0 until CLOSED
mark + fresh-check effect. token main0335-1214

- 2026-12-14 03:38 EST dispatcher: claimed (deadline/bounded refill)
