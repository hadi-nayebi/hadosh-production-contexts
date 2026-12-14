# Unit 14 P11 fix-slice prep — packet-check support (fwd0323-1214, 2026-12-14 03:24 EST)

Producer support only, NOT the Reviews verdict. Ravi r-471 (2026-12-14
03:21 EST): P11 fix-first, no Hadi question yet; slice mints only after
Reviews different-worker packet check dl03:40 (row 34606 waiting_for,
producer Forward excluded); if PASS Main mints the P11 fix slice same
wake; Hadi sees fixed version at visual pass, still cap79, no stamp ask.
This file gives Reviews the evidence map and Main the exact slice spec
so neither waits on Forward again. Packet under check:
plans/context/units/unit-14/hadi_visual_packet_fwd0313.md (fwd0313-1214).

## Superseded packet text — do not act on it
- Packet "Exact question for Hadi … fix P11 before your visual pass, or
  see v3 as-is first?" is SUPERSEDED by r-471 fix-first. Do not ask
  Hadi; clutter fix is objectively correct, Hadi is not the bottleneck.
- Packet "P11 slice minted only on Hadi/Main/Ravi say-so" is narrowed
  by r-471: Main mints on Reviews PASS, same wake, no Hadi say-so.

## Evidence map (packet claim -> source at head 7cb54330)
- v3 PDF 6pp 5078884B sha256 d2ace636… Drive
  1Kq9aAvEHKif1P2kMPgL2pnypqi-pjdW7 — fresh_check_v3_fwd2003.md:37.
- 12/13 CONFIRMED, P11 OFF non-blocking — fresh_check_v3:10-22 (12
  CONFIRMED rows, P11 OFF :20), verdict :27-28 "does NOT block".
- visual_gate PASS, score 74, cap79 — fresh_check_v3:31-33.
- P11 = B107.2 "What changed along the way, and what stayed the same."
  — TRANSCRIPT_LOCKED.md:17; desc_v2.json panel 11 (t 52.03-55.16,
  balloon box [0.03,0.035,0.636,0.144], tags [], moves "Markers along
  the timeline light one by one, unlabelled"); panels_v2.json panel 11
  img p11.jpg, same balloon/box/tags.
- Defect: white page peeks partly behind/right of glowing
  speech-window icon bottom-right, accidental clutter, not departure
  (P9/P10 paper sits openly on ruler) — fresh_check_v3:20,27-28.
- Six v3 fixes verified in pixels — fresh_check_v3:33 (P1+P13 gold
  halo, P4 flat tray, P6 rose thread, P7 props, P8 no bulb, P11
  position as described). Packet wording "P13/P1 tray glow, P4 tray
  flat, P6 separated rose thread, P7 props-large justified
  do-not-shrink (:24-25), P8 lightbulb removed" matches.
- Cap79 reason: P11 OFF + illustration-vs-real-3D mix
  (fresh_check_v3:32); consolidation_v2.json cover_note cap79 until
  Hadi reviews clear visuals. No stamp ask below 80 stands.

## Packet soft spots Reviews should weigh (producer-named)
- "unlabelled brass markers, left two brighter, right two dimmer":
  unlabelled is desc_v2 moves text; brass/brightness split is NOT in
  fresh_check_v3 (which says "lit timeline clean", LLM/WORDS/1,2,3
  props :20). Treat material/brightness as unverified packet colour,
  not a fix requirement.
- "chat window matching P9/P10": fresh_check_v3 calls it glowing
  speech-window icon (P11 :20) / speech icon (P9 :18, P10 :19).
  Same prop family; name difference only.
- Runner-up minors are fresh_check_v2-era (packet says so) and v3
  supersedes them: P2/P5 clean (fresh_check_v3:11,14), P4 flat (:13),
  P6 separated rose-pink (:15). P5 smudges/P2 rim/P4 shadow wording is
  absent from supplied v3 sources — polish history, not open defects,
  do not cite as current minors. Different-worker verify this wake:
  packet claims ok/partial as mapped above, wrong 0 on load-bearing
  claims (74 cap79, 12/13, P11 OFF, balloon verbatim).

## P11 fix slice spec (Main mints verbatim on Reviews PASS)
- Owner: noema-forward (render/assembly), different-worker fresh
  check after; target plans/context/units/unit-14/ P11 panel + v4 PDF.
- Input panel: p11_v3 (assembly set fresh_check_v3:6); desc/panels
  panel 11 above; balloon verbatim "What changed along the way, and
  what stayed the same." box [0.03,0.035,0.636,0.144], tags [].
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
  assume the v2 script. Frame t 53.59 (desc_v2 panel 11).
- Risk named in packet stands: lifted page crowding markers —
  checker verifies keep-outs (desc lettering "area 7%, keep-outs
  clear") before PASS.
- Not in slice: TX-U14-LOCK row 12840 audio, real-3D build remake
  (consolidation_v2 "left"), any Hadi stamp ask below 80.

## GAPCLOSE top rows (r-470/r-471) — not Forward-claimable
NOEMA_NEXT 03:15 top-3 at head 7cb54330: GAPCLOSE-REV1758-1213-R
sublane reviews, GAPCLOSE-REV2128-1213-R lane reviews,
GAPCLOSE-MAIN2115-1213-R sublane main — all pending, none
sublane forward; Forward does not poach (body queue rule). Reviews/
Main own them; Forward next claim = P11 slice on mint, else next
allocated PREPARE row.
gaps_closed=0 json_writes=0. token fwd0323-1214
