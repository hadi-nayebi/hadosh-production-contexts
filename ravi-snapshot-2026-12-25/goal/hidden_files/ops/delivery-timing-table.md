# Delivery timing table — speed test (package item 37)

Prepared Dec 23, 2026, ~22:04 EST. Sources: `delivery-checklist.md` §3
(rows through U6 v3b, verbatim) + `job-queue.md` tonight rows (19:20
grid standard onward). Hadi's test (Dec 22): each small feedback change
under 5 minutes, render reported separately. Edit+verify excludes render
unless stated. Rows marked **pending** are not measured yet — fill from
the coordinator's actual times before delivery; estimates are labelled
as estimates, never presented as measurements.

## Rollout rows (delivery-checklist §3)

| Unit | Change | Edit+verify | Render (separate) | <5 min? |
|---|---|---|---|---|
| 3 | 5b push-in test (measured, proved impossible) | ~7 min | proof f3331 | No — investigation |
| 3 | Arrows converter (14 heads) | 105 s + ~2 min verify | shared proofs | Yes |
| 3 | Labels B + roles | ~12 min | proofs | No — bundled |
| 3 | Readouts ≥24 px | ~4 min | proofs | Yes |
| 3 | Caption pills | ~5 min | proofs | Borderline |
| 3 | B033 print re-exposure + splice | 17:39–18:05 job | 72 fr, 66 s; encode 492 s | No |
| 3 | v4 fixes (names 20 px, ticket, pulse) | ~19 min (~6 slot wait) | full 7 min + encode 149 s | No — 3 fixes |
| 3 | v5 pulse shift onto "both" | ~6 min incl. slot wait | 31 fr range + splice | Borderline |
| 4 | Arrows (20 upgraded) | 16:38–16:44 (converter 30 s, keyed pass 163 s) | one-frame checks | Yes (tool) |
| 4 | Labels | 16:44–17:05 incl. slot waits + 2 sizing fixes | one-frame checks | No |
| 4 | Items 12–14 animations | 16:53–17:09 | one-frame checks | No — 3 items |
| 4 | Pauses 22–24 + audio | 17:09–17:13 | checks | Yes |
| 4 | SPEED violet + glow tint | ~6 min | proofs ~1.5 min | Borderline |
| 4 | Axis pills exact colours | ~6 min (edit ~1, proofs ~1.5, verify ~2) | proofs | Edit yes |
| 4 | v3 names 20 px + join | ~15 min + join/proofs ~7 min | full 26.5 min | No |
| 5 | Shimmer item 15 | 15 s tool | curve proof | Yes |
| 5 | Bend retime item 25 (485 objects) | 139 s tool | proof strip | Yes |
| 5 | Straightening retime | 138 s tool | proof | Yes |
| 5 | Pause item 27 | 65 s (+34 s refused attempt) | proof | Yes |
| 5 | Arrows converter | 38 s tool | log | Yes |
| 5 | Label pass B | ~5 min (2+2 min items) | proofs | Borderline |
| 5 | Axis size/SPEED colour/bend proof | ~12 min | bend clip 12 s | No — bundled |
| 5 | Photo-02 window (print, ghost, underlines) | ~9 min (est 30) | proofs | No — bundled |
| 5 | Final prep (B033 pack, ghost, underlines) | ~23 min job (~13 slot wait) | full 231.8 s | No |
| 5 | Boat names 15→20 px (v3) | ~6 min | 131 fr range, splice ~4 min job | Borderline |
| 5 | v4 flicker fix + f1962 | 13 min (19:29–19:42, est 25) | held for grid | No — diagnosis |
| 6 | Item 33 boat turn | ~10 s run | log | Yes |
| 6 | Item 32 camera swing | ~5 s | log | Yes |
| 6 | Item 16 axes glow | 3.0 s | proof f560 | Yes |
| 6 | Item 17 B test → C flare | test ~2 min, edit 2.8 s | proof f1830 | Yes |
| 6 | Labels 6/8/9/18 | 95 s + 3 s | pixel check | Yes |
| 6 | Arrows (28 groups) | 90 s | proofs | Yes |
| 6 | Drum words 16 px | probe 3 min, edit <1 s, verify 4.5 min | proofs 41 s | Edit yes |
| 6 | Flicker diagnose + fix (v3) | 19:15–19:28 (~13 min) | held for grid | No — diagnosis |
| 6 | v3b kit factors | ~2 min (est 15) | proof frames 26 s slot | Yes |

## Tonight's rows (grid standard 19:20 → builds; job-queue.md)

| Unit | Change | Edit+verify | Render (separate) | <5 min? |
|---|---|---|---|---|
| 5–7 | Grid research (source grid, placements U5 A1/A2/B/C, U6 D2) | 19:21–19:30 (~9 min, est 30) | proof frames | No — research |
| kit | arrows.py time-stable shrink fix + selftests | ~11 min (done 19:41, est 30) | — | No — kit fix |
| kit | origin_grid.py build + selftest | ~14 min (done 19:44, est 50) | selftest frames | No — new kit |
| 7 | Plan grid rewrite (text) | 19:37–19:45 (~8 min, est 15) | — | No — text |
| 4 | Grid soft-edge fade prep (scratch; ends 96–101 → ≤2.76/255) | 31 min (est 30, ~9 slot wait) | proof frames | No — renderer patch |
| 5/6 | Grid bake on scratch + in-place proofs (incl. C ×4.5 rescale, re-bakes) | 19:45–21:22 (~97 min wall, re-estimated 35→75→90→105) | proof frames | No — bake + proofs for Hadi's OK |
| kit | Fade reviews (profile, 96-piece staircase, mask flag) | 19:55–20:44, three review passes | — | No — review |
| kit | Final review: soft-edge PASS (1.75/0.03), mask step confirmed | 20:50–21:20 (~30 min) | selftest 414 s slot | No — review |
| 4/5/6 | Proof sheet for Hadi (U4 A–C, U5/U6 D–G) | done 21:27; Hadi "Build as recommended" 21:29 | — | No — decision sheet |
| 4/5 | B040 photo re-take from faded U4 + pack into U4 v4 inset + U5 photo 02 | **pending** (est ~10–15 min incl. pack + proof) | capture f697 | pending |
| 5 | v5 grid build (A1/A2 restyle, B, C shrunk ~85%; INNER_SEGS 12, check_masks ≤0.15) | **pending** | full 3,095 fr (est ~7 min incl. mux/verify) | pending |
| 6 | v4 grid build (D2, axes fade extended; 2,346 fr unchanged) | **pending** | full 2,346 fr (est ~8 min) | pending |
| 4 | v4 fade apply + range re-render f77–1802 + splice | scene exists 21:33 EST; apply time **pending** | ~1,726 fr (est 20–27 min) | pending |
| 1–6 | Joined film assemble + verify (15,591 fr) | **pending** | encode est ~10 min + ~3 min check | pending |
| 4/5/6 | Final reviews (grid, flicker plot, joins, audio) | **pending** (est ~15–20 min each, parallel) | proof frames | pending |

## Verdict line for Hadi (delivery-checklist §3, updated)

Atomic changes are seconds-to-2-minutes; the over-5 rows are bundled
builds, photo re-exposures, fault diagnosis (flicker, f1962, 5b), or
tonight's new-standard work (grid kit, bake/proofs, fade renderer patch)
done once so every later unit reuses it. Renders: U5/U6 full ≈ 4–4.5 min
+ encode; U3/U4 workshop units 7–27 min depending on backdrop cache.
Pending rows above must carry the coordinator's measured times at
delivery — do not send estimates as results.
