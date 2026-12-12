# PLN-B042 — PLAN: name the closest pair (houseboat + cutter)

Job PLAN-B042 (row 5432), 2026-12-11 23:09 EST. PLAN ONLY: `json_writes=0`, GitHub=0
(one jobcommit enqueue at end). Beat B042 plan_ready=yes, 9/9 passes
(`context/B042.md` front matter, updated 23:05; note: B042 has **no `## STATE`
section** — the gate cleared on PICTURE/CLOCK/EVENTS/CONCEPTS/HADI/HANDOFF/AUDIO/
ASSETS + style citation, so this plan condenses those sections directly).
ARC-4 (3D above tabletop) throughout; walkthrough step 5 (B041–B045):
"find another two that are similar which we pick cutter and houseboat and then we
start to argue with their similarities" (HADI_WALKTHROUGH_20261211-1352.md:13).
Narration: "Look at the houseboat and the cutter." (9 syllables — final_script
`syl=10` overcounts by 1, AUDIO aud.syllables).
Supersedes the B042 rows of `plan/PLN-B041-045.md` (F3-J3) and `plan/PLN-B040-043-v2.md`
§7 J4 / D5 where they conflict below (rings + scale pulses, Bold chips, pair.py dim
window); B040/B041/B043 rows of those plans are untouched.

## §0 Starting state (READ FIRST)

- **Live:** B042 is NOT live (live ends B035; B042.md STABLE). EXECUTE works on
  staging `muse/sz-next` only, serialized, one writer per fragment
  (`b041-045.json`); Ravi fast-forwards live after phone+ear check (CONTEXT_HUB
  branch model). No per-beat branch.
- **Staging skeleton (landed):** SKEL-FIX-B042 (sz-next `a70474b`): Ravi TTS take,
  pace **4.96 syl/s** (band 4.8–5.4), leading/trailing silence 0.00, −20.2 LUFS,
  beat/voice/caption start film **284.000**, gap B041→B042 **0.652 s**. Picture =
  caption on black; no flower, no rings, no dim yet (ASSETS asset.gap_picture).
  Held BA-B042 `port_b042.py` is prep only (teal flash, no dim, no rings,
  validator 2 errors) — below the cut, do not port as-is (conflicts[1]).
- **Inherited picture (dependency):** B042 changes *selection state only* on the
  settled 13-ray flower B041 hands in — fixed camera `camera(1)`, same pins,
  plates, ray weights (HANDOFF NEIGHBOURS B041→B042). If the B041 picture LAYER
  has not landed on sz-next when EXECUTE claims, J-steps below wait for it;
  EXECUTE never re-enters, re-grows or re-frames the flower at the B042 boundary.
- **Clock rule:** every event is placed by word time on *our placed Ravi clip*,
  never by a global cut→film offset (cut voice 271.87→273.52, 1.65 s, 5.45 syl/s;
  our take is longer at 4.96 syl/s, so offsets are non-constant — CLOCK
  cut→film delta row). Notation: **V** = our "Look" onset, **H** = our
  "houseboat" stressed onset, **C** = our "cutter" stressed onset, all measured
  on the placed clip waveform (−35 dB, 10 ms RMS; SYNC onset method, never ASR
  word starts — CLOCK.md B042 start is 0.33 s early, final_clock 271.833 is the
  right cut anchor). Cut references (relative to cut V=271.87): H≈+0.43
  (272.30), C≈+1.44 (273.31), voice end +1.65 (273.52), B043 "this" 274.10.
  JSON clock tags: prim/cue keys state [F] film or [N] node (= film − 2.1333)
  per track type (PLN-B040-043-v2 r2.1); EXECUTE dumps the tag per key in T0.

## §1 BEFORE / target (effectiveness metric)

Parity = share of 0.5 s sample pairs (cut 271.87, 272.37, 272.87, 273.37, 273.87 ↔
word-aligned film times) matching the cut on 6 checks: (1) camera pose fixed/
settled, (2) 13 rays + 13 tags present, (3) dim state of non-pair (full → 26%),
(4) pair green/teal state, (5) ring state (none / houseboat / cutter / none),
(6) no boat picture + name tag co-visible. Deliberate departures decided in §3
(ring re-time, Regular-at-cap-34 chips) count as pass.
**BEFORE:** skeleton caption-on-black = 0/5 slots (picture absent).
**TARGET AFTER:** ≥90% = **5/5 slots**, plus sync census 0 pulses outside
−40..0 ms and validator 0 errors. Anything less does not push toward live.

## §2 Census (stated, with numbers)

- PACING: gap in 0.652 s (landed, in 0.6–1.2 band; below 0.8–1.0 target on
  purpose — the cut's 1.65 s search silence is already tightened; do not move
  the clip, tag the `why`). Gap out is B043 placement's job (cut 0.58 s; SKEL
  row owed 2.305 s to SKEL-FIX-B043) — B042 moves no voice. Pace 4.96 ✓.
- DENSITY: new elements 0 (selection state change on existing flower); events:
  dim/green ease (1 grouped event) + 2 rings, peaks ≥0.5 s apart (H→C ≈1.0 s
  cut, longer on our take) ✓.
- CLUTTER: 13 tags at entry — accepted, THIRTEEN-ARROW rule (ARC-4, labels 13
  early) outranks the ≤6-label cap; after dim, 2 full-strength tags + 11 at
  30% = within cap in effect.
- ATTENTION: 1 idea — these two point almost the same way (C041-045-2).
- MOTION: camera 0; one smoothstep ease (focus), no interior stop, no pop;
  rings expand r 4→11 px. No linear move >0.3 s.
- SYNC: ring peak = name onset −20 ms, band −40..0 ms, one pulse per mention,
  peaks ≥0.5 s apart (knowledge/SYNC.md rules 1, 9). Entry lead: dim/green
  starts at V, pair readable before H (SYNC rule 6).
- LEGIBILITY: name chips cap 34 px @720p (floor 27, target 34), contrast
  ≥4.5:1 (F3-A2 measured 10.25 — re-measure after font re-render, A1).
- TRANSITIONS: focus ease ≥0.5 s; chip colour crossfade rides the same ease
  (no 0.2 s chip pop); ring attack 0.15 / release 0.20 (house pulse shape).
- MUSIC: no voice retime in this beat → no `music_fill.py` re-run from B042;
  score stays bar-line extension, never ChatGPT's butt-concatenated loop at
  gain 0.10 (AUDIO aud.music). No SFX (shutter is B033/B040 only).

## §3 Decisions (objective; cite the clause; auto-run)

- **D1 Cut is the floor, defects are not.** Replicate dim + green pair + tip
  rings + fixed camera; do NOT copy the cut/code defects: rings trailing the
  names (D2), cutter ring tail bleeding into B043 (D2), 5.45 syl/s pace
  (already fixed, 4.96), CLOCK.md's 0.33 s-early start. (Hadi 2026-12-11
  09:00 cut-floor; never copy objectively wrong.)
- **D2 Rings ARE the pulses, re-timed onto the names.** Cut/code: houseboat
  ring starts ≈272.42, alpha peak ≈272.84 — 0.54 s *after* the "houseboat"
  onset 272.30; cutter ring starts ≈273.57, after "cutter" ends (273.52),
  tail to ≈274.63 crossing B043 onset 274.10 (AUDIO aud.pulse_sync, HANDOFF
  ring_tail OPEN). Decision: peak at H−0.02 and C−0.02, attack 0.15, release
  0.20, outline (255,231,151) w3, radius 4+7α px at the ray tips (houseboat
  pin [782.80,571.86] off −1.14; cutter [789,569] off −1.11) — cut look,
  house envelope. Cutter ring then ends ≈C+0.18, **killing the B043 bleed**
  by construction. No additional chip scale pulse (one pulse per mention;
  supersedes PLN-B040-043-v2 D5/J4 double-cue). (SYNC.md rules 1/9;
  HANDOFF proposed_ring_sync; SKEL-FIX-B042 PROPOSED.)
- **D3 Dim/green window follows the cut renderer, not the older export.**
  pair.py focus E(5.85,6.70) = V+0.20→V+1.05 (plates active ≈V+0.65, after H);
  workshop/ending.py:120 focus=s(pair.start−0.25, word(houseboat)+0.29) and cut
  pixels start ≈V+0.03, saturate ≈272.5 = H+0.20 (PLN-B040-043-v2 J4 review
  fix). Decision: one smoothstep ease **V → H+0.29** on our clip; non-pair
  rays alpha 1→0.26 (`1−.74·focus`, flower.py:40), non-pair tags 1→0.30
  (flower.py:47), pair rays → green (32,95,77) at 1.5× base width
  (flower.py:32,34-37), pair plates → active teal (25,77,76)/cream text
  (252,247,231) (flower.py:19-24) — all interpolated by the same ease, no
  threshold pop at focus>.55/.6. Entry colours ease, never snap: cutter
  amber→green, houseboat green (40,128,85)→pair green, speedboat keeps burnt
  orange hue and dims with the 11 (B041 NEIGHBOURS entry colours).
  T0 re-measures the cut dim at 0.1 s; if it contradicts V→H+0.29 by >0.25 s,
  EXECUTE stops and re-plans J3 only (gaps[3] C-pass, now a gate, not a guess).
- **D4 Font: cut weight, house size.** Cut name tags = **Noto Sans Regular 32**
  (flower/scene/style.py:4 namefont; axis labels Bold 28 are a different
  element, inherited, untouched). Our 16 F3-A2 chips are **NotoSans-Bold** —
  a weight mismatch (ASSETS asset.font). Decision: re-render all **16 chips**
  (13 cream + houseboat_green + cutter_green + question) in Noto Sans
  **Regular** at cap **34 px @720p** (legibility target; cut cap ≈22 px is
  below the 27 floor — deliberate departure, counts as pass in §1). Regular
  widths differ from Bold → chip boxes/leader endpoints are re-measured in
  A1, never reused blindly. Plate colours per flower.py:19-24 (cream
  (246,235,210)/dark (39,59,51); active teal/cream); the style sheet's
  lighter-green cut sample @272.5 was taken mid-blend — T0 samples the plate
  at full focus (cut ≈273.5) and A1 keys the measured value if it differs
  from code by >10/255 per channel.
- **D5 Boat name tags OUT while boat pictures are on screen.** B042 is
  labels-only: no boat image/model layer in this beat (ASSETS asset.no_new_plate;
  houseboat model first matters B044), so the 13 name tags stand (Hadi
  2026-12-11 10:15 no-dup rule; B042.md conflicts[0] resolved: no houseboat
  image in cut B042 → tag is legal). The B040 keepsake cards must be gone
  before the tags are read as the picture: cards depart V−0.66→V−0.13
  (workshop/ending.py:26-30; PLN-B040-043-v2 J3). If T0/VERIFY finds any
  frame with a boat picture and its name tag co-visible, that frame fails —
  fix is cards/picture out earlier (B041 edge), never tags over pictures.
- **D6 13 arrows, whole beat.** All 13 rays + 13 tags present from entry to
  exit; dimming is alpha, never removal (THIRTEEN-ARROW rule, ARC-4;
  flower.py:16 names). Pair ≈2.20° apart is the teaching point — no ray is
  moved, re-aimed or re-spaced in B042.
- **D7 Voice/caption/music untouched.** Keep SKEL-FIX-B042 Ravi take (4.96,
  gap-in 0.652) exactly; Ravi-only while wording iterates, clone swaps
  one-for-one only after Hadi finalises wording; ChatGPT 39-pair.wav is
  reference, never shipped (AUDIO aud.voice_mode). Skeleton caption-on-black
  is replaced by the picture (review proxies burn captions, final does not).
  No SFX, no music retime (§2 MUSIC).
- **D8 End state hands to B043 unbroken.** Green pair + dimmed rest persist
  across the boundary into B043's selected-still base; no reset, no ring
  alive at B043 entry, first B043 addition is its `[ size, history, speed ]`
  strip (HANDOFF NEIGHBOURS B042→B043). B042 keys nothing in B043's window.

## §4 Execution rows — atomic, film order (each ≤5 min; one owner file)

Pre-steps T0/A1 run first (parallel); J1→J6 then run in film order on
`b041-045.json`, strictly sequential, one writer. Every row: why · ARC-4 ·
source. All J rows carry `_why` in JSON and a [F]/[N] clock tag per key.

| # | type | step (film order) | why | source |
|---|---|---|---|---|
| T0 | T | Gate measurements, no writes: (a) dump current sz-next `b041-045.json` B042 keys + clock tags; confirm B041 flower layer landed (else J rows wait, §0); (b) measure V/H/C onsets on placed Ravi clip (−35 dB waveform); (c) cut checks at 0.1 s: dim start/saturate, keepsake cards gone by ≈271.7, active plate colour at ≈273.5 full focus | every later key anchors to measured words, not ASR/offset; closes gaps[3] + keepsake/plate OPENs before any write | B042.md CLOCK/AUDIO/HANDOFF; SYNC onset method; D3/D4/D5 gates |
| A1 | A | Re-render 16 chips Noto Sans **Regular**, cap 34 px @720p, plate colours D4 (T0-sampled), 2× RGBA + manifest sha256 + re-measured boxes; contrast ≥4.5 | cut weight (Regular 32) vs our Bold mismatch; legibility floor | style.py:4; ASSETS asset.font + F3-A2 inventory (16 chips); D4 |
| J1 | J | Entry state at beat start (before V): inherited fixed camera + 13 rays/tags full strength, entry colours (cutter amber, houseboat green, speedboat orange), cards already departed (verify V−0.13), skeleton caption/black removed, voice clip untouched at film 284.000 | B042 opens on B041's settled picture; selection is the only change; no tag over a boat picture | HANDOFF B041→B042; D5/D6/D7; SKEL-FIX-B042 |
| J2 | J | Focus ease V → H+0.29 (smoothstep): non-pair rays alpha→0.26, non-pair tags→0.30, speedboat dims keeping orange | eye is led to the pair before/as "houseboat" lands; cut dim, not pair.py's late window | ending.py:120; flower.py:40,47; D3 |
| J3 | J | Same ease, pair state: houseboat+cutter rays→green (32,95,77) at 1.5× width, plates cream→teal (25,77,76)/cream text (A1 green chips crossfade on the ease) | the two named arrows become the selected pair; no threshold pop | flower.py:19-24,32,34-37; D3 |
| J4 | J | Houseboat tip ring: start H−0.17, **peak H−0.02**, end H+0.18; (255,231,151) w3, r=4+7α at houseboat tip | pulse lands on the spoken name (cut peak was +0.54 s late) | pair.py:8-15 look; AUDIO aud.pulse_sync; D2 |
| J5 | J | Cutter tip ring: start C−0.17, **peak C−0.02**, end C+0.18; same look at cutter tip | pulse on "cutter" (cut ring started after the word ended); ends well before B043 — bleed killed | pair.py:8-15; HANDOFF ring_tail; D2 |
| J6 | J | Hold end state to beat end: green pair + dimmed 11 held, no ring alive, no reset, nothing keyed in B043 window; record V/H/C + end-state values in the EXECUTE report for B043 | argument continues unbroken into B043 strip | HANDOFF B042→B043; D8 |
| R1 | R1 | Proxy render B041-end→B043-start window (review.py, captions+header burned, ≤2 min) + 0.5 s ours\|cut sheet | prove it on the real thing before VERIFY/live | recipe §5; review-proxy rule |

Order: `T0 ‖ A1 → (B041 picture layer landed) → J1 → J2 → J3 → J4 → J5 → J6 → R1 → VERIFY → Ravi phone/ear → live fast-forward (batch)`.
J2+J3 are one ease with two owner concerns (dim vs pair state) — if the player
needs a single focus track, EXECUTE merges them into one row and says so;
never two eases with different windows.

## §5 Verification list (separate VERIFY agent)

1. Same-second sheet 0.5 s, 5 slots (§1 checks 1–6): **5/5**; deliberate
   departures (ring timing, Regular cap-34) marked pass, undocumented = fail.
2. Sync census: ring peaks H−0.02 / C−0.02 within −40..0 ms of waveform
   onsets; peaks ≥0.5 s apart; exactly 2 pulses in B042; no ring pixels at
   or after B043 voice onset (bleed check, frame at B043 V−0.05 and V).
3. Dim/green: non-pair ray alpha 0.26±0.03 and tag alpha 0.30±0.03 at H+0.29;
   pair ray colour (32,95,77)±6, width ratio 1.5×±0.1; ease has no 1-frame
   pop (0.1 s frame diff).
4. Tags/pictures: 13 tags present every frame; 0 frames with boat picture +
   name tag co-visible; cards absent from V−0.13 on; chips Regular, cap
   34±1 px, contrast ≥4.5 (A1 manifest).
5. Camera: pose identical entry→exit and to B041 exit / B043 entry (<2 px
   prop jump); 13 rays unmoved (tip positions = inherited pins).
6. Audio ears: Ravi take unchanged (pace 4.96, gap-in 0.652), continuous
   score, no SFX, no ghost/clone voice.
7. Validator 0 errors; identity render (same frames twice, max diff 0);
   censuses §2 run for real (pacing/density/clutter/motion/sync/legibility/
   transitions/music/attention), 0 defects or each named with its exception.
8. Phone frames 412×915 at V, H−0.02, H+0.29, C−0.02, beat end: pair readable,
   dimmed tags still legible as present-but-quiet.

## §6 Open gaps (none blocks writing this plan; T0 gates EXECUTE)

- **OPEN-1 (T0 gate):** exact cut dim timing at 0.1 s (gaps[3]) — D3 keys
  V→H+0.29 from ending.py + cut pixels; T0 confirms or J2/J3 re-plan.
- **OPEN-2 (T0 gate):** keepsake cards in cut 271.5–273.0 (W-pass thumbnails
  vs ending.py depart-by-pair-start) — D5 keys depart V−0.66→V−0.13; T0
  cut frames decide, tag-over-picture frames fail regardless.
- **OPEN-3 (T0/A1 gate):** active plate colour code-teal vs style-sheet
  light-green sample — sample at full focus (D4), key measured.
- **OPEN-4 (dependency):** B041 picture LAYER + inherited ray weight/chip
  positions on sz-next — J rows wait for it (§0); B042 keys ratios/alphas,
  never absolute weights that would fight the sibling layer.
- **OPEN-5 (not B042):** wording final/clone swap; B043 out-gap placement;
  similarity-argument beat boundary (B043–B045, OPEN-2 in PICTURE) — named
  so EXECUTE does not absorb them.
- No taste question is left as a fork inside this plan; D1–D8 are objective
  (cut/code/standards-cited) and auto-run.

Sources read: CONTEXT_HUB.md · PLAN_READY_RECIPE.md §4 · context/B042.md
(PICTURE/CLOCK/EVENTS/CONCEPTS/HADI/HANDOFF/SKEL-FIX/AUDIO/ASSETS; no STATE) ·
HADI_WALKTHROUGH step 5 · context/b041-045.style.md · knowledge/SYNC.md +
PACING.md · plan/PLN-B040-043-v2.md (J4/D5, superseded above) ·
assets-intake/workshop/ending.py:120, flower/scene/style.py:4 (grep).
