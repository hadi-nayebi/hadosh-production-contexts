# Section Zero — CROSS-PLAN REVIEW (v1)

- stage: PLAN (cross-review) · agent 7e0dc1ee · 2026-12-11 00:00:10–00:08:44 EST · read-only (no plan, JSON, asset, GitHub, HQ or Doc edits; no renders)
- read: BRIEF (+ADDITION, ADDITION 2), STANDARDS v1.1a, CONTEXT, INDEX, ~/AGENTS.md, observe/OBS_stretches, all plans on disk at 00:06: B016-020 PLAN (b016-020/PLAN.md, already executed + REVIEW pass J0008), B021-025 v2.1, B026-030 v2.1, B031-035 v2.1, B036-040 v3, B041-045 v3, B046-050 v3, B051-055 v3, B056-060 v2.2, B061-065 v2.2, B066-070 v2, B071-075 v2, B076-080 v2.1, B081-086 v2, B087-107 v2, PLN-PULSE-RETIME v1, MUSIC-EXT v2, TOOL-3DLINE v1.2 + REQS_B046-055; MEMORY 23:57/00:03 arc note (P023, not final).
- Plans are proposals. Nothing here is approved. Short version for the drive: **the plans agree on almost every standard. Ten small lines need fixing, four things need one decision from the orchestrator, and Hadi's new arc (P023) reshapes everything after B080.**

---

## 1. Consistency table (decisions every plan must share)

Legend: ✔ follows · ✘ fix the line named below · n/a not in this stretch · ~ followed, stale wording left.

Shared decisions:
- **L** labels cap ≥ 34 px at 720p (floor 27), ≥ 7:1 on solid plate (floor 4.5:1), plate edge ≥ 3:1
- **CP** computer-space label = #F2EEF6 NotoSans-Bold, no plate only while keep-out holds, else void plate α ≥ 0.9
- **PU** pulse rule (`at` = waveform stressed onset − 0.17, 0.15/0.20/0.10, ≥ 0.5 s, none on moving/entering, rest ≥ 0.83 s to `at`) + two clocks (signals/cues/audio_runs = scene; node keys = film-local, scene − 2.133)
- **CA** camera ≤ 6 px/frame peak, settle ≥ 1 s both sides, camera moves in **easeInOutSine** (peak 1.57×, B046-050 v3 §0v3.10)
- **1E** one primary event at a time
- **CO** colours: sport #D679A8, patrol #5EB7E6, staying aboard #EAC56F, transport #73D3A7, house #D8B986; void identities houseboat #79E0DC, speedboat #EFA17E, cutter #BBD180
- **H** one axis name "History"
- **BGR** reverse every ChatGPT .py tuple before writing hex
- **MU** music only via MUSIC-EXT (pass line "voice over music ≥ 10 LU, report median"; no "duck 10–14 LU")
- **SF** no SFX except shutter B033 / B040
- **GAP** sentence gaps ≥ 0.6 s by splitting takes at silence midpoints (no time-stretch) — the majority rule, see §10

| plan | L | CP | PU | CA | 1E | CO | H | BGR | MU | SF | GAP |
|---|---|---|---|---|---|---|---|---|---|---|---|
| B016-020 (done) | ✔ | n/a | ✔ (P2 values) | ✔ | ✔ | n/a | n/a | n/a | ✔ | ✔ | n/a |
| B021-025 v2.1 | ✔ | n/a | ✔ | ✔ | ✘a | n/a | ✔ | n/a | ✔ | ✔ | ✔ |
| B026-030 v2.1 | ✔ (via B021 #5) | n/a | ✔ | n/a | ✔ | n/a | ✔ | n/a | ✘b | ✔ | ✘c |
| B031-035 v2.1 | ✔ | n/a | ✔ | n/a | ✔ | n/a | ✔ | n/a | ✘b | ✔ | ✔ |
| B036-040 v3 | ✔ | n/a | ✔ | ✘d | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ | ✘c |
| B041-045 v3 | ✔ | n/a | ✔ | n/a | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ |
| B046-050 v3 | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ |
| B051-055 v3 | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ | n/a | ✔ |
| B056-060 v2.2 | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ (B057 re-take) | ✔ | ✔ | n/a | ✔ |
| B061-065 v2.2 | ✔ | ✔ | ✔ | ~e | ✔ | ✘f | n/a | ✔ | ✔ | n/a | ✔ |
| B066-070 v2 | ✔ | ✔ | ✔ | ✘g | ✔ | ~h | ✔ (B066 re-take) | ✔ | ✔ | n/a | ✔ |
| B071-075 v2 | ✔ | ✔ | ✔ | ✘g | ✔ | ~h | ✔ | ✔ | ✔ | n/a | ✔ |
| B076-080 v2.1 | ✔ | ✔ | ✔ | ✘g | ✔ | ✔ | ✔ (B078 re-take) | ✔ | ✔ | n/a | ✔ |
| B081-086 v2 | ✔ | ✔ | ✔ | ✘g | ✔ | ✔ (neutral brackets) | ✔ | ✔ | ✔ | n/a | ✘i |
| B087-107 v2 | ✔ | ✔ | ✔ | ✔ (rule stated) | ✔ | — | — | — | ✔ | ✔ | — |
| PLN-PULSE-RETIME v1 | — | — | ✔ (local = scene − 2.1333) | — | — | — | — | — | — | — | — |
| MUSIC-EXT v2 | — | — | — | — | — | — | — | — | ✔ | ✔ (duck.source follow-up) | — |

Exact lines to fix (owner edits; this review edits nothing):
- **a. B021-025 §4(b)** still says "Option A — Peel and rise (recommended)" and job 7 says "only if Hadi defers #10", job 2 "depends 1, 8, 10 or 7". F10 (v2.1 a2) decided the rise **with the camera** (= Option B). Replace §4(b) with "none — F10 decided"; delete job 7; job 2 depends on 1, 8, 10. §7 total "≈17:10 with Option A" → drop.
- **b. B026-030 §6 row "Ducked music 10–14 LU"** and **B031-035 STANDARDS row "ducked music 10–14 LU"** → "voice over music ≥ 10 LU, report median (≈ 25 expected)" (MUSIC-EXT v2 §0.6).
- **c. B026-030 §6 "Sentence gaps … fail inside takes … unchanged (no new takes)"** and **B036-040 checklist row "sentence gaps FAIL-accepted … no splitting of cloned-voice takes"** → split at silence midpoints like B041–B086 (AUD-V split + JSON-1, no time-stretch). B036-040 has 5 internal gaps 0.36–0.44 s; B026-030 has 0.25–0.49 s in B026/B029. (Decision for the orchestrator, §10.)
- **d. B036-040 §0.2** says "standard in-out or trapezoid with 25 % ramps" for the B036 orbit → easeInOutSine (or trapezoid); preview still measures ≤ 6 px/frame.
- **e. B061-065** O1 and flight F were computed with (0.4,0,0.2,1); v2.2 only says "re-check at dispatch". Fine as written; JSON-M recomputes (gains headroom).
- **f. B061-065 §0.4 line "House colour #D8B986 (216,200,156) = the dominant shaft pixel of the cut"** → "#D8B986 (216,185,134) = `home_space.py` data tuple (BGR (134,185,216)); the cut's (213,200,156) is the glow-lifted sample". **Job 11 row** "(house colour sampled from the cut, v2 §0.4)" → "(house data tuple)".
- **g. B066-070 / B071-075 / B076-080 / B081-086 camera rows say "standard ease"** (B081-086 §0.6 computes with the 2.73 factor) → camera moves in easeInOutSine; object moves and entries keep Material easings. Times can stay; REVIEW measures.
- **h. B066-070 §0.6 and B071-075 §0.8** still say "b061-065 writes #D8C89C … flagged". Done in B061-065 v2.1 → strike the flag sentence. Also **B066-070 §0.10**: "defaults to wire to match, and builds with the ceramic PNGs only until he answers" contradicts itself → "builds wire (material rule); ceramics only if Hadi picks them".
- **i. B081-086** D16 gaps (0.50 s B084→B085, 0.46 s inside B086): the plan lists the measure but no split row → add to job 1/2 (AUD-V split, JSON-1).
- **Also:** B031-035 fix 9 (snapshot re-capture) → capture at `--scale 2`; B046-050 v3 §0v3.7 shows print #1 ≥ 1,150 px wide at B049, so 1× would be upscaled.
- **Also:** TOOL-3DLINE R13 row still cites "B048 ≈ 8 px/frame" (stale, B046-050 v3 §0v3.12).

---

## 2. Motifs: setup → recall → payoff

| motif | set up | recalled | paid off | chain status |
|---|---|---|---|---|
| Tray (teal) | B009 push to tray | B021 lift, B036 orbit (tray origin fixed) | B087-107 v2: calculator = tray redrawn in wire; real tray in the B106–B107 exit shot | ✔ if Hadi keeps the calculator decision (§0.2 there). P023 doesn't mention the tray, so check it survives |
| Material: 1D stickers → 3D → refined → wire | B009–B020 stickers | B021 rise with camera (F10); B036 stage-3 glaze ramp inside the orbit (§0.2); B048 into CRT | B049 print → lines; B053 13 wire boats; B061 wire cruise ship; B066 wire houses (taste) | ✔ One open link: forms inside the computer (wire vs ceramic) is Hadi's reserved call (§9 #3). Refined = **glazed ceramic, not glass** (B041-045 §4a; Hadi said "maybe glass"). Hadi can say "bring it back" |
| Print #1 (B033) | B033 flash + shutter | B040 (re-enters beside print #2 on "too") | B049 grows from the dot → lines | ✔ needs the 2× capture (§1 Also) |
| Print #2 (B040) | B040 flash in the speech gap + shutter | B050 registered behind the fan | B056 second entry of the same node `print-b050` | ✔ one asset `print2-b040` |
| "?" slot | B046 4th slot `tag-q` (+ comma) | B059 row of 4 `chip-q` | B087+ none | ~ chain ends at B059. That's fine: B059 is "we could choose many" |
| Size / History / Speed plaques | B021–B023 tray (`label-size`, Longer history / More recent) · Speed B036 | B043 tag slots, B047 axes, B049–B050 void plaques, B051 group pulse/exit, B057 re-entry, B066 house axes (Floor area / History / Price) | B078 property rays (+ Location) → B081 "Properties" family | ✔ one asset set. B079 shows "History" twice on purpose (REVIEW gate, §10) |
| Boatness average | B055 `avg-b055` (R29 mean of 13) | B056 look-back; exits 372.8 | B062 `avg-b062` (mean of 14 purpose tips) → B076 fold → B081 "Things we make" → B087 "boat points toward boatness" | ✔ two nodes, one definition (R29), one label asset |
| House average | B063 copy of the step → B064 house arrow `copy-b063` | B065 cluster → B066 local map → B071 re-base → B072 "comes back into view" | B076–B077 materials → B081 made family; B086a casa (gated) | ✔ |
| Purpose directions | B057–B060 regroup (group colours) | B061 staying aboard; B073–B075 carried steps patrol/sport/transport | B082 "things people do" family | ✔ colours one meaning, one colour |
| Language sheets | B083 (route S, objective fix) | B084–B086 boat→barco | B086a translation step (gated) → P023 "text calculator = translation" | ⚠ P023 puts the SPHERE before language space and renames concepts TOKEN SPACE afterwards. The sheet route still fits; its place in the order may move (§10) |
| Wire tray calculator | B087-107 v2 §0.2 (decided there) | — | B106–B107 real tray | ⚠ not in Hadi's P023 wording. Re-check when P023 is written |
| Shutter | B033 | B040 | — | ✔ only SFX |
| 12,288 dims | B087-107 moved it to the sphere (b078-082, gated) | — | — | ✘ P023 puts ~12,288 in TOKEN SPACE (after language space), not on the sphere → §10 |

**Broken chain found:** none inside B001–B086 after the v3 fixes. The only breaks are in the gated part (12,288, wire calculator, Attention) and they come from P023.

---

## 3. Pacing per unit (from the plans' own numbers)

| stretch | s | pulses (after) | pulses/min | events per beat (after) | longest static hold after fixes | sentence gaps < 0.6 s after |
|---|---|---|---|---|---|---|
| b016-020 | 40.2 | 2 | 3.0 | — | flat (grade unchanged) | n/a |
| b021-025 | 36.5 | 3 | 4.9 | F11 enriches B022 hold | not stated | 0 |
| b026-030 | 35.8 | 1 | 1.7 | — | not stated | ✘ 0.25–0.49 inside takes (fix c) |
| b031-035 | 44.3 | 2 | 2.7 | sequential (§5) | not stated | 0 (B032 re-placed) |
| b036-040 | 29.7 | 2 | 4.0 | ≤ 1 primary | ≈ 0.9 s map rest before flash | ✘ 5 inside takes (fix c) |
| b041-045 | 24.0 | 10 | **25** | 3 / 6 / 2 / 9 (B042–B045) | 1.5 s (deliberate search hold) | 0 |
| b046-050 | 33.2 | 7 | 12.7 | B047 2 groups, B049 3 | B048 4.25 s narration gap (music cue) | 0 |
| b051-055 | 38.0 | 6 | 9.5 | — | ≤ 2.6 s (was 5.2) | 0 (was 3) |
| b056-060 | 34.8 | 9 | 15.5 | 4 / 6 / 4 / 5 / 5 | ≤ 2.4 s (was 10.8) | 0 (was 6) |
| b061-065 | 36.8 | 11 | 17.9 | 7 / 4 / 5 / 5 / 2 | 1.63 s turn hold | 0 (was 5) |
| b066-070 (3 live) | 19.2 | 2 | 6.3 | — | not stated (B067 was 5.7 s; tilt + "?" planned) | 0 |
| b071-075 | 33.2 | 7 | 12.7 | — | ≤ 3.0 s (was 5.5) | 0 |
| b076-080 | 36.2 | 5 | 8.3 | 4 / 5 / 5 / 4 / 3 | 2.2 s (was 15.7) | 0 |
| b081-086 | 40.8 | 4 | 5.9 | 6 / 3 / 4 / 6 / 2 / 2 | 2.65 s (was 7.5) | ✘ 2 (fix i) |
| B087-107 (cut) | 172 | — | — | — | 15 s now → target ≤ 3 s | — |

Per unit (rounded): U02 (B009–B020, 85 s) ≈ 3/min · U03 (B021–B033, 96 s) ≈ 3–4/min · U04 (B034–B048, 90 s) ≈ 12/min (B041–B045 heavy) · U05 (B049–B077, 193 s) ≈ 12–18/min · U06 (B078–B086, 63 s) ≈ 7/min.

**Pacing finding:** the workshop half runs 2–5 pulses/min, the computer half 9–25. Every plan follows the rule. The difference comes from narration that names on-screen objects more often after B041. b041-045 (10 pulses in 24 s) is the outlier: within the rule, but at the Cowan limit (B045 9 events / 4 new). Recommendation: one PLN-PULSE audit of B041–B075 applying "keep the one the sentence is about" (PLN-PULSE-RETIME §1), which is an objective check, not a taste question.

---

## 4. Repeated defects across stretches → one shared fix each

| defect class | where (cut) | one shared fix |
|---|---|---|
| Small labels (5–16 px cap, ≈ 5 CSS px on phone) | every stretch B021→B086 | STANDARDS §6 one number: cap ≥ 34 px, ≥ 7:1 plate. Workshop = cream plaques (b021-025 #5, b031-035 chips, b036-040 job 7 set). Void = CP style + keep-out probe (TOOL-3DLINE T9b/R30) |
| Ghost fades / dims of labels | B030, B039 ghosts, B066 legend, B081 526–528 | no partial opacity outside 195–290 ms entries/exits. VERIFY "no label below full opacity while meant to be read" |
| Doubled labels | B045 guide chips, B051 second axis set, B079 key | one object = one node, re-entered by id (B046-050 §0.2 rule). B079 "History" ×2 is intentional with a REVIEW gate |
| Splices / brightness steps | B021 tilt dissolve, 443.3, 449.5, 451.7, 455.5, 530.6, 538.9, cut 7:27.4 | no grade keys inside the void; tightened luma metric B066-070 §0.7 (void ≤ 0.5 grey; ≤ 1.0/frame and ≤ 1.0 per 6 frames; monotone in events; 0 dips) — use it in every REVIEW from B036 on |
| Whip / stop-start cameras | B036 slam, B048 16 px/f, B050, B065 flight, B071 22 px/f, B081 swing | one eased path, easeInOutSine, ≤ 6 px/frame measured by R32, settle ≥ 1 s; log-space zoom for multi-scale (R31) |
| Late labels / entries on the word | B046 slot, B062 step, B074 carries | entry ends ≥ 0.2 s before its word; rest ≥ 0.83 s to `at` |
| BGR colours | purpose_return.py, home_space.py, cv lines | reverse every .py tuple; REVIEW ΔE < 5 vs cut hue (patrol must read blue) |
| Identity hue swap at B049 | houseboat teal→salmon, speedboat amber→cyan | swap the two hexes in the void (B046-050 v3 §0v3.4): houseboat #79E0DC, speedboat #EFA17E |
| Score loops / off-bar joins | 121.5, 169.5, 191.6, 212.2, after 4:00 | MUSIC-EXT v2: one score, whole-bar edits, unit cues via T-MUS-CUE |
| Sentence gaps < 0.6 s | B026, B029, B032, B036–B039, B041, B051, B056–B065, B066, B084–B086 | split at silence midpoint, re-place, no stretch (fix c) |
| Low-res / wrong-stage assets | canoe crop, yacht static crop, wireframes 210×105, ceramic props inside computer | re-render from .blend (scripts off) at 2× display; wire forms inside the computer |

---

## 5. Shared assets / nodes (made once)

| item | owner (job) | exact asset path / node id | consumers | name check |
|---|---|---|---|---|
| Yacht turntable | b021-025 #3/#4 | `assets/opening/muse/b021-025/<J3>-motor-yacht/NNN.webp` (69 views); node `motor-yacht` (`views` on `tilt-pose`) | b026-030 (#1/#2 re-applied to same id), b031-035 | ✔ same node id expected; B026-030 REVIEW 3 checks |
| Runabout model | b021-025 #18/#19 | `b021-025/<J18>-runabout.webp`, `-runabout-shadow.webp` | b026-030 arrow end; b051-055 job 5 wire (runabout ≠ speedboat hull) | ✔ |
| Tray label set | b021-025 #5 | asset ids `label-size`, `label-longer-history`, `label-more-recent(-designs)` | b026-030, b031-035 wordmap copy, b036-040 (Size reused), b046-050 `plaque-size-void` | ✘ **file says `-label-more-recent-designs.webp`, F7/node text says `label-more-recent`** → owner picks one id (`label-more-recent`) at job 5 |
| Axis-word set | b036-040 job 7 | `label-history`, `label-speed`, `chip-q` (ink #8B1A1A), `tag-glyph-*`, `chip-cutter` | b041-045 tag slots, b046-050 `plaque-*-void` + `tag-q`, b056-060 `slots-b059`, b066-070 History plaque, b076-080 props | ✔ |
| Location plaque | b076-080 job 3 | `b076-080/J-plaque-location.webp` (job 7 spec) | b081-086 "Properties" family | ✔ (b081-086 calls it via props-b078) |
| Refined boats | b036-040 job 4 | `<J4>-refined-boats.blend`, `<J4>-render_refined.py`; `boat-speedboat-refined`, `boat-houseboat-refined` | b041-045 job 4 → `houseboat-b044-off/-home`; b051-055 wire export (mesh, modifiers off) | ✔ ("refined glaze boats" = these) |
| Map chips (13/16) | b031-035 job 6 | `b031-035/<J6>-chip-<word>.webp` | b036-040 `chip-<vessel>-b039`, b041-045 | ✔ |
| Print #1 | b031-035 fix 9 | `snapshot` (`snapshot-6322`) | b036-040 B040 re-entry, b046-050 `print-b049` | ~ capture at 2× (§1) |
| Print #2 | b036-040 job 15 | asset id `print2-b040` (2560×1440 capture, no border) | b046-050 `print-b050`, b056-060 job 7 (same node, second entry) | ✔ B056-060 body text still says `<J>-print2.webp` — same thing, B036-040 §0.1 fixed the name |
| Shutter | root | `camera-shutter` (`assets/audio/sfx/camera-shutter.wav`); runs `sfx-shutter-b033`, `sfx-shutter-b040` | — | ✔ |
| Camera | b036-040 job 9 (root) | root `cameras` id `cam-b036` | b041-045 projection, b046-050 B048 start pose | ✔ (v3) |
| Void stage | b046-050 → fragment b049 | `space-void`, `cam-void` (key `b050-end` 321.80), `void-origin`, `void-halo`, `ray-<boat>`/`tip-<boat>`, `axis-*`, `plane-grid`, `plaque-*-void`, `label-houseboat-void` | b051-065, b071-080 | ✔ exported list B046-050 §0v3.2 |
| Void label style + houseboat label | b046-050 job 3 | `b046-050/J-void-houseboat(.plate).webp` | b056-060 `label-houseboat-b057` | ✔ |
| Boatness label | b051-055 job 3 | `b051-055/J-label-boatness(.plate).webp`; nodes `label-boatness`, `label-boatness-b062` | b056-060, b061-065, b071-086 | ✔ |
| Wire boats | b051-055 jobs 4/5 | `b051-055/J-wire-mesh.json`, `J-wire-fleet.json`; node `wirefleet-b053` | b056-060 (B058 houseboat + cutter wire), b061-065 `wire-houseboat-b061` | ✔ |
| Wire cruise ship | b061-065 job 4 | `b061-065/J-wire-cruise.json` | — | ✔ |
| Average arrows | b051-055 / b061-065 | `avg-b055` (13 tips), `avg-b062` (14 tips), both R29 | b071-086 use `avg-b062` only | ✔ |
| House label / arrow / cluster | b061-065 jobs 3, 10–13 | `b061-065/J-void-house(.plate).webp` → node `label-house`; `copy-b063`, `house-cluster-b065` | b066-070, b071-075, b076-080 | ✔ ("label-house" everywhere) |
| House-map plaques + material labels | b066-070 job 4 | Floor area / History / Price plaques, material labels | b071-075 exit, b076-080 key + recolour | ✔ |
| Family titles, boat/barco plates | b081-086 job 3 | 8 plates (void style) | P016/P023 islands may reuse | ✔ |
| Score | MUSIC-EXT (root) | root `music` edit list E1–E11 | all | ✔ |

---

## 6. Ownership, merge order, final grouping

**Lock chain (merge in this order):** b021-025 (label set, root assets/tilt-pose) → b026-030 → b031-035 (prints, chips) → **b036-040** (its job 13 cross-edit 239.45 locks b021/b026/b031; job 9 root `cameras`) → b041-044 → b045-048 → **b049-052** (void stage) → b053-056 → b057-061 → b062-065 → b066-072 → b073-077 → b078-082 → b083-086.

**SHARED FILE jobs (root lock, one at a time):** P017 stretch integration (FIRST, before any B041+ execution) · b016-020 step 15 · shutter (ebe6255d) · MUSIC-EXT X3 (E1–E3 + temp fadeOut), then regenerate per growth · b021-025 #5b/#16 · b026-030 #8 ASSET-REMOVE · b036-040 job 9 `cam-b036` · b061-065 root palette `house` · b081-086 job 19 (inserts, gated, with P017 tool).
**HQ requests:** only the orchestrator posts them (§8).
**Tool jobs:** TOOL-3DLINE (lock `player`/`tools`; route decision before b036-040 job 12; required from B048 on) · **T-MUS-CUE** (new: cue edits for U05 310.078 and U07 565.978; before MUSIC-EXT E4+) · validator "music asset as clip = error" · player `music.duck.source` (so the shutter doesn't duck the score) · keep-out probe T9b, speed probe T9c.
**Render queue (one slot):** RQ-LONG B048 CRT sequence (Eevee, frame 1 ≤ 20 s or stop, 4×60-frame chunks, ≤ 80 min) · b036-040 job 5 camseq (preview first) · b021-025 #3 yacht 69 views · b021-025 #18, b036-040 #4, b041-045 #4 BL-S stills · b051-055 #4 Blender export · print #1/#2 2× captures · MUSIC-EXT V2 beat test · every REVIEW 30 fps window.

**Final grouping (4–6 beats by talking point):**

| old plan file(s) | new stretch | beats | n | talking point |
|---|---|---|---|---|
| unchanged | b001-005 … b031-035 | B001–B035 | 5 each | (as built) |
| B036-040 | b036-040 | B036–B040 | 5 | a third direction: speed |
| B041-045 | **b041-044** | B041–B044 | 4 | houseboat and cutter: close on the map, different purpose |
| B041-045 (B045) + B046-050 (B046–B048) | **b045-048** | B045–B048 | 4 | no direction left in the room → into the computer |
| B046-050 (B049–B050) + B051-055 (B051–B052) | **b049-052** | B049–B052 | 4 | recap in concept space |
| B051-055 (B053–B055) + B056-060 (B056) | **b053-056** | B053–B056 | 4 | boatness: the shared direction |
| B056-060 (B057–B060) + B061-065 (B061) | **b057-061** | B057–B061 | 5 | purpose: regroup by purpose |
| B061-065 (B062–B065) | **b062-065** | B062–B065 | 4 | the houseboat's step points to house |
| B066-070 + B071-075 (B071–B072) | **b066-072** | B066–B068, B071–B072 (B069/B070 zero-length ids kept) | 5 live | house local map → back to the origin |
| B071-075 (B073–B075) + B076-080 (B076–B077) | **b073-077** | B073–B077 | 5 | small steps give kinds: purpose, material |
| B076-080 (B078–B080) + B081-086 (B081–B082) | **b078-082** | B078–B082 | 5 | concept space: properties, learned from text, families |
| B081-086 (B083–B086) | **b083-086** | B083–B086 (+ B086a/b if approved) | 4–6 | same idea, another language |
| B087-107 | gated on P023 | see §9/§10 | — | — |

All plans agree on this table (B041-045 v3, B046-050/B051-055 v3, B056-060 v2.1, B061-065 v2, B066-070/B071-075 v2, B076-080/B081-086 v2, OBS_stretches). No boundary cuts a continuous camera move. (B050 orbit → B051 static, B065 flight → B066 static, B072 M2 end pose = handoff.)

---

## 7. Totals (measured estimates from the plans, STATS medians)

| stretch | measured | not measured |
|---|---|---|
| b016-020 | 11:50 (executed, REVIEW pass) | — |
| B021-025 | 15:40 | BL-SEQ yacht, IMG-T |
| B026-030 | 18:56 | ASSET-REMOVE, webp conversion |
| B031-035 | 36:22 | IMG-T 16 chips, render waits |
| B036-040 | 39:25 | JSON-P alignment, BL-S setup, BL-SEQ camseq, IMG-T ×12, MERGE |
| B041-045 | 25:52 | alignment, MERGE, waits |
| B046-050 | 23:29 (+2:56 per-row pushes) | IMG-T, BL-SEQ (≤ 80 min) |
| B051-055 | 29:37 | IMG-T, wire generator |
| B056-060 | 26:41 (+1:17 conditional re-take) | IMG-T, REQ, Codex turnaround |
| B061-065 | 27:55 | IMG-T, wire cruise |
| B066-070 | 24:13 | IMG-T, take |
| B071-075 | 27:57 | — (T1 taste extra) |
| B076-080 | 28:51 | IMG-T, B078 take |
| B081-086 | 18:34 (+7:35 gated inserts) | IMG-T, voice |
| **B021–B086 sum** | **≈ 5 h 43 min** (13 stretches) | |
| PLN-PULSE-RETIME | ≈ 21:30 serial (P3–P5 overlap the stretch plans) | — |
| MUSIC-EXT | ≈ 16:20 | T-MUS-CUE, MERGE |
| TOOL-3DLINE | ≈ 23:13 | T1–T9 coding (no TOOL category) |
| B087-107 | b086c-086h 23:47; T1–T5 outlines 19–28 min each | IMG-T, voice, tooling R39–R42 — and all gated on P023 |

Caveats: n < 5 medians (JSON-1, JSON-P, BL-S, AUD-V, AUD-M, IMG-C) are provisional. The wall clock is set by the single render slot and the lock chain, not by the sum. **No measurement at all:** IMG-T, BL-SEQ, TOOL coding, MERGE, Codex turnaround.

---

## 8. Items for the orchestrator

1. **HQ requests to post (ids assigned by you; m-muse-006 and 007 are taken):**
   - B057 "age" → "history" re-take (b056-060 job 3 text)
   - B066 "age" → "history" re-take (b066-070 job 3)
   - B078: "Size and history can have directions too. So can location, or speed, the third number we gave each boat." (b076-080 job 13)
   - optional Codex: lossless WAV / stems of `workshop-score.mp3` (MUSIC-EXT §9; nothing waits on it)
   - later, only if Hadi says yes: B027 "word" take, #19 B032–B034 takes, B075 rung-1 line, B086a/b takes.
2. **B033-02 "Now, back to the tray."** has been delivered (Codex message `section-zero-codex-m-muse-005-final-scene-4d6bbd0`, Drive Section Zero/working, 1.910 s). Place it as b031-035 fix 11. Hadi's ear check of B032/B033 takes is still open.
3. **Integrate P017 stretches** (root lock) before any B041+ EXECUTE. Lock names then follow the new ids (e.g. "lock b046-050" = "lock b049-052").
4. **Tool-number scheme:** only TOOL-3DLINE assigns R numbers. Fold in the aliases: B071-075 X1–X4, B081-Y1..Y3 (arc, plane fill, opacity group), B056-060 additions (colour track = R21, fill polygon, end ring = R23). Map from B087-107 v2 §0.6: CL-R21..23 → R36–R38, P016-R24..27 → R39–R42. New separate tool job: **T-MUS-CUE**.
5. **Beat-id scheme:** ids never change; inserts get letters (B086a…); retired ids go in the fragment `_readme`; new units after B107 use B108+. Add the B108+ line to OBS_stretches §3 + split config.
6. **P016/P023 palette check:** island / sphere / tree colours must clear the 12 ray colours + group + identity colours (OKLab ΔE ≥ 0.05). Don't adopt ChatGPT's family hues (B081-086 §0.4).
7. **Fix list in §1 (a–i + Also)** → hand each to its plan owner (small text edits, no new review needed).
8. **PLN-PULSE audit B041–B075** (density, §3), objective.
9. **Visuals for Hadi:** anything shown to him from these plans (story options §9, P023 frames, before/after) must be an artistic infographic (picture carries the idea, minimal text placed in the image, one art style + colour theme), never text-box posters (AGENTS 23:57). The §9 questions should go to him as picture frames, not tables.

---

## 9. Story-direction items for Hadi (consolidated, ≤ 8)

1. **Arrows vs words (B027 "to each boat"; #19 "arrows" in B032–B034):** *Rec: keep "boat" / "arrows" as recorded.* The picture shows arrows to boats on the tray; "word" lands better once we're inside the computer (B049 already uses it). No re-takes.
2. **B075 extra line** "Inside the boat family, smaller directions sort boats into kinds.": *Rec: add.* It says the mapping out loud and sets up B081 families.
3. **Forms inside the computer (cruise ship B061, cabin/manor B066, recall B076):** *Rec: wire* (material rule stage 4, matches the 13 wire boats). Hadi reserved this call.
4. **Where the sphere goes (P023):** Hadi now wants it right after the boats/house graph (≈ after B080) and BEFORE the language sheets (B083). *Rec: confirm "after B080, before B083".* Then B076-080 T1 (faint sphere-preview rays) is **absorbed** (the real sphere follows) and drops as a separate question.
5. **Translation inserts B086a/B086b + framing line** ("A calculator takes numbers and gives a number. This one takes words and gives a direction."): P023 says text calculator = translation in language space. *Rec: yes to both.* They add new takes in the fixed part, so it's his call.
6. **Token space + the exploding tree vs B087-107 v2's U07/U08** (ness dive, dictionary, sentence → book, bank/river): *Rec: rebuild the B087+ map from P023 when it's written.* Keep from v2: covered headword, dictionary lands on the same direction, ness tokens small/quick/new, book = average (chapter dropped), cut B100/B101/B103/B104, keep B102 "borrow".
7. **Attention / Prediction:** P023 says "Prediction later" and doesn't name an Attention unit. The tree's "boatness borrows from many parents" covers the borrowing idea. *Rec: no separate Attention unit; the tree carries it. Prediction = next video, unless he says "in this one".*
8. **Exit: river shot, bank question at the computer** (B106–B107): *Rec: keep* — but only if the ending still runs through the bank after P023; ask together with #7.

(Dropped as standard choices: label sizes, colours, History, camera speed, sheets route S, neutral brackets, no token ids on screen, 12,288 wording.)

---

## 10. Contradictions not resolved here (who decides)

| # | contradiction | where | who |
|---|---|---|---|
| 1 | **12,288 placement:** B076-080 v2.1 §0.13 + B081-086 §0.11 move it to the sphere in b078-082; P023 puts "~12,288 dims" in TOKEN SPACE (after language space) | B076-086, B087-107 §0.1 Q4 | orchestrator after P023 write-up |
| 2 | **Order after B080:** P023 = graph → sphere (fly around, groups, men/women glimpse, reduce to a handful) → language space (sheets B083–B086 + translation) → token space (dictionary) → sphere explodes into a 3D tree. B087-107 v2 = translation → boat+ness dive (B086c–h) → dictionary → sentence/book → bank; no sphere, no tree. The B086c–h dive and the U07/U08 stretch map are probably superseded | B081-086 §0.10, B087-107 §0.6–0.7 | orchestrator re-plan (P023), then Hadi #4–#8 |
| 3 | **Attention unit:** B087-107 v2 Q1 recommends Attention + Prediction in this video (+126 s); P023 has no Attention unit and puts Prediction "later" | B087-107 §0.1 | Hadi (§9 #7) |
| 4 | **Sentence-gap rule:** B026-030 / B036-040 refuse to split cloned-voice takes; B031-035 and B041–B086 split at silence midpoints. Recommend splitting everywhere (same take, same voice, no stretch; STANDARDS §2) | fix c | orchestrator (standard, not Hadi) |
| 5 | **Pulse density:** 2–5/min workshop vs 9–25/min computer, all inside the rule | §3 | orchestrator audit |
| 6 | **B079 "History" shown twice** (property ray + house key): intended per B076-080 §0.5 vs the doubled-label class | b078-082 REVIEW (gate + fallback written) | REVIEW |
| 7 | **Refined material = glazed ceramic** (B041-045) vs Hadi's "maybe glass-like" | b036-040 job 4 | decided by plan; Hadi may "bring it back" |
| 8 | **Wire calculator tray** (B087-107 decided) not in P023's words | B087-107 §0.2 | orchestrator when P023 is written (keep unless P023 replaces it) |
| 9 | **Label id `label-more-recent` vs `label-more-recent-designs`** | b021-025 job 5 | b021-025 owner (§5) |

---

Changelog
- v1, 2026-12-11 00:00:10–00:08:44 EST, cross-plan reviewer 7e0dc1ee: first version. Read every plan on disk at 00:06, including the v3/v2.2 updates (identity swap, easeInOutSine, T-MUS-CUE, lock b049-052) and the P023 arc note (MEMORY 23:57/00:03).
