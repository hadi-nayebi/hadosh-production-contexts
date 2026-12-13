# Unit 14 v3 prep — fwd1803-1213 (Forward, 2026-12-13 18:08 EST, row 13342 UPDF-FIX-U14V1)
Base head 00fc8553 muse/sz-jobs. PREPARE slice only: no render, no PDF, no scene-JSON (L-627), B041-B048 frozen.

## Verified v2 state (from files, not memory)
- fresh_check_v2.md: Batch A 11 CONFIRMED 0 OFF (P1,P2,P4,P6-P13) + Batch B P3+P5 CONFIRMED = 13/13 CONFIRMED; balloons match desc_v1 word for word, <=2/panel, no "13" in any panel.
- consolidation_v2.json: raw 66.0 (15+25+6+10+5+5; audio/cross-check/film/Hadi-review 0), cap 79 until Hadi reviews clear real 3D (03:47 rules). Left: Hadi review, TX-U14-LOCK row 12840 audio, Noema cross-check, build rows.
- build_pdf_u14_v2.py:10 reads panels from unit-14/panels_v2/ ; visual_gate rows + score printed p1.
- BLOCKER (exact): panels_v2/ binaries are ABSENT from the shared tree at base head (unit-14 tree: json/md/py + v1work/v2work only, no panels_v2/, no storyboard PDF) and Drive search name contains U14 = 0 files 18:05 EST. Same text-only pusher class Ravi named r-355 for Unit 13. Forward cannot assemble v3 or re-check pixels until panels land in Drive stage_assets/UPDF-U14-PANELS with MANIFEST.json sha256 (mirror r-355) or render_slot re-render is allocated.

## Six v3 fixes (13342 measurable) mapped to fresh_check_v2 minor notes
1. P1/P13 tray glow: v2 tray design CONFIRMED (rectangular grey-cream, slate-green rim, matches U1 v9 P14) but "does not visibly glow" both panels -> add faint glow, keep design/origin.
2. P4 tilt: tray hover CONFIRMED, ONE origin on floor, lit tubes sampled; tilt slight, lift reads from shadow -> increase tilt toward camera, origin stays on floor not rim.
3. P6 rose thread apart from river: separate lower arc CONFIRMED but starts beside thick river thread, reads only at 1:1 -> start rose thread a few px further from river thread, separation at a glance.
4. P11 page position after P10: P10 page nears window, P11 page back near middle (not monotonic) -> P11 page at/near window, markers one-by-one unchanged.
5. P7 WORDS/NUMBERS props: absent in v2 (carried v1 minor), book pages blank -> restore props, screen arrow unchanged.
6. P8 lightbulb removed: still on computer in v2 (cosmetic v1) -> remove; LANGUAGE MODELS sign + transformers lettering unchanged.
Optional from Batch B: small gap between P3 balloons; raise P5 samples vs denoiser smudges. No panel is OFF; these are polish, score stays 66.0/cap79 until audio+Hadi+cross-check move it.

## Assembly sequence on panel land (next Forward slice, render_slot serial, one at a time)
1. Download Drive panels, verify size+sha256 vs MANIFEST 13/13 before touching.
2. Apply fixes 1-6 only; balloons verbatim desc_v1, <=2/panel, 13 arrowheads/local space, lit tubes+cone heads, no 2D fans.
3. Independent fresh_check_v3 13/13 (checker did not make panels; v2 check never passed to gate as v3 proof).
4. build_pdf v3 -> unit-14-storyboard-v3.pdf, visual_gate PASS fails=[], raw/score recomputed, cap79, upload Drive same folder, sha256 in HQ.
5. Row 13342 done-unreviewed; different-worker review; Hadi visual review + row 12840 audio still owed, not 99.
Check: grep fwd1803-1213 plans/context/units/unit-14/v3_prep_fwd1803.md >=1.
