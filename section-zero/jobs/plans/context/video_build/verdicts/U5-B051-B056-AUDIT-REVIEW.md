# U5-B051-B056-AUDIT-REVIEW — independent non-maker check

- Reviewer: build-review worker e5681cec (non-maker; did not build U5, did not write the audit). Maker of U5 build: 557a2af4. Audit author: unit-fix worker bc967aae.
- Reviewed: 2026-12-20 17:59 EST. Level: audit review (B051–B056). reviewed_by_fallback: false.
- Inputs: `~/workspace/scratch/u5-extra-audit/AUDIT.md` + JSON snapshots `b051-055.json` (sha 8e77f2a7…) / `b056-060.json` (sha 8d515fae…) — same shas the audit names; `~/workspace/scratch/u5-fix/obj/gen_path.py` (CAM + STATE keys), `u05_cluster.py`; real-player entry frames `~/workspace/scratch/u5-extra-audit/frames/` (entry-sheet + full-res 10957, 12182 looked at); timing-trial review `~/workspace/scratch/timing-trial/REVIEW-nonmaker.md` (FAIL 58); approved U5 PDF v7 (sha cb3f9141…, Hadi 100) via `plans/context/units/unit-05/VISUAL_NARRATION_v7.md` + `CHOREOGRAPHY_v7.md` (panel text).
- R-DESC: no `HADI_DESCRIPTION.md` exists for unit-05; the approved v7 PDF + CHOREOGRAPHY_v7 persist list is the description used.
- No new capture (existing frames sufficient). No staging writes. Motion check not run: this reviews an audit, not a built move; checker R4 `77b46e01e37` still awaits its re-review.

## Verdict
**Audit CONFIRMED with 2 corrections and 1 added major.** The B051–B056 build as snapshotted is **FAIL** (many majors; owner must not submit it for PASS before the fix list below).

## Item-by-item (evidence checked myself)

| # | Audit claim | My check | Result |
|---|---|---|---|
| A1 | cluster `dim` 1→0.7 B051 6.6–8.6, back B052 0.1–1.0 | gen_path STATE l.68–69 has exactly these keys; P9 dims only **tags**, P122 "same arrows, same colours" | CONFIRMED — delete |
| A2 | B054 camera side→tray→side round trip is extra | CAM l.61: side 0.1 → tray 3.6/4.2 → side 7.95. But P113 ends B053.1 **in the far side shot** and P126 frame 1 starts B054 **at the tips**: an in-move is the only way to join them without a cut (R-CHOREO) | **CORRECTED** — not an extra. Keep one short in-leg, then one pull-back: reach `tray` by ~1.8 s (tips framed as "tips looked far apart" lands), hold with tray ghost, pull back to `side` starting on "They've been pointing" (~5.4, P19/P20 split) |
| A3 | B056 avg+dim removed 0.1–1.2 | STATE l.74 confirmed; frame 427.47 s shows average already gone; persist list: average + stream leave together, boatness tag no fade | CONFIRMED — delete; average leaves with stream/tag |
| A4 | wire boats piled at tips, group fade 6.9–7.3, no top stream | JSON: 13 `b055-boat-*` nodes parked x≈1067, y 255–422 (not top band), box 110×55, opacity 2.4→3.0 in, 6.9→7.3 out; full-res frame 12182 (406.08 s): boats stacked on the arrowheads, illegible, no row. P131: right→left top-band stream, camera still | CONFIRMED — major |
| A5 | latent boat x jump t0→0.167 | canoe x 851.6→1067.3 at 0.167 confirmed | CONFIRMED — clip tracks |
| A6 | B055 camera side→avg→tips keep | CAM l.62 matches P23/P133/P135 windows | CONFIRMED keep |
| B1 | no boat word tags B051–B056 | JSON: no tag nodes any beat; only B051 axis labels; frames 346–432 s show no tags | CONFIRMED — major |
| B2 | B052 ghost print frame + fourth shaft missing | no ghost/frame state in u05_cluster.py (0 "ghost"); frame 360.90 none | CONFIRMED — major |
| B3 | B053 zoom out then IN missing; B053.1 marker glide/collapse | CAM l.58: p14 → side only; `side_tips` key (P106) defined l.45 but **never used**; frames 374.16/375.40 both far. Marker: bend opens in place (frame 385.24 local fan + dashed run OK for P112) | CONFIRMED — major; note continuity: if B053 ends at tips (P106), B053.1 must pull back to `side` in 0.1–2.5 (P110 starts 2.5) |
| B4 | B054 tray ghost missing | no ghost state; frame 396.96 none | CONFIRMED |
| B5 | boatness tag, leader, "made-up word", ·ness column, pulse missing | JSON B055 has void + atlas + 13 boats only; frames 411–420 s none | CONFIRMED — major (the payoff of reveal 1 of 4) |
| B6 | B056 marker + second-print ghost missing | STATE: last marker key B053.1 16.8 =0, none in B056 | CONFIRMED |
| B7 | `b051-axis-speed` off-screen | y track −179.2…−56.9 with box h 22 → never on screen; frame 348.19 shows size/history only | CONFIRMED — major (entry-frame catch) |

### Added major (audit left it as "check")
**B8 — B052.1 P123 hub is visible.** Full-res frame 10957 (365.24 s = B052.1 +5.16, inside P123 window 3.7–6.8): all 13 shafts meet at one bright point mid-frame with arrows radiating both ways — exactly the F10 hub P13 flagged and P123 removes ("solid just behind tips, then fade into the dark… no meeting point and no glow"). Mechanism: `recede` 0→1 runs 1.5–10.3 s (STATE l.70), so at +5.2 s the tails are still near the local origin while camera is already at/after `p123` (4.0–4.3). Fix: complete enough recede (or fade the tail section) before 3.7 s so no meeting point is in frame during P123.

### Timing-trial FAIL 58 list (yacht swap, B055)
All three items CONFIRMED and pre-existing, not caused by the swap: boats piled on tips (= A4), mast/sail unreadable (box 110×55 < the ~120 px phone-readable width; frame 12182), boatness tag absent (= B5). The sloop asset itself can stay.

## Ordered fix list for the U5 owner (after stretch 1 B049–B050; each = gen_path/build_staging edit + beat re-render + vb_gate incl. G8 + real-player entry frames + motion plot for moves)
1. **Pure removals:** A1 dim keys (B051/B052), A3 avg/dim removal at B056 0.1–1.2, A5 clip boat x/y tracks to node window. Re-render B051/B052/B056 atlases.
2. **B7:** bring `speed` label on screen beside its cone; entry frame B051 +3.0.
3. **B8:** recede/fade timing so P123 shows no meeting point 3.7–6.8 s; entry frame B052.1 +5.0.
4. **Camera continuity, one edit across B053–B054 (A2-corrected + B3):** B053 p14→side by 1.7, side→`side_tips` 1.7–3.0; B053.1 side_tips→side 0.1–2.5, marker split/glide in held far shot, collapse after camera is back in `side` (P113); B054 short in-leg side→tray by ~1.8, hold, pull back from ~5.4 to the same `side`. Seam frames B052.1→B053→B053.1→B054→B055; motion check on the span.
5. **B1 tags:** emit `tag_nodes()` B051 (full → dim at end), B054, B055 (dim 17.9+), B056; cutter untagged.
6. **A4 + B5 (fixes FAIL 58):** wire boats as a right→left top-band stream (steady speed, staggered, each ≥~120 px wide at 1280, yacht last), boatness tag landing under the last boat with dashed leader to average tip (P132), "a made-up word" (P23), ·ness column (P133), steady glow + one pulse (P135); stream + average + tag carry into B056 and leave together; tag no fade.
7. **B2/B4/B6:** B052 print-frame ghost + warm fourth shaft (P124); B054 first-print ghost (P126); B056 marker re-key + second-print ghost ~20% ~1 s (P114/P141). Reuse existing print assets (2D ghost planes face-on are fine; marker stays the Blender cluster state).
8. Then non-maker build review citing this verdict + PDF panels; publish live only after PASS (live-all-the-time rule).

## Kind-by-need / R-SYSTEM
All fixes stay inside PDF → assets → JSON → generic compiler: tags/boats/notes are face-on 2D cards (correct kind), cluster/marker/camera are the one Blender object + camera. No plates or baked frames proposed.
