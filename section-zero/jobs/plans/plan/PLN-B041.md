# PLN-B041 — search question: atomic EXECUTE plan (PLAN-B041, row 5431)

Written 2026-12-11 23:09 EST. PLAN ONLY: `json_writes=0`, GitHub=0 in this job.
Beat: B041 "Which two arrows still point almost the same way?" — ARC-4 (3D above
tabletop). `plan_ready` computed True 23:09 (AUD + ASSET reviewed effective;
`context/B041.md` front matter `plan_ready: yes`, updated 23:04).
Supersedes for B041: PLN-B040-043-v2 §3.5/D4/J3 (glint sweep) and §7 J6 gap
arithmetic — see D2/D6 below. B040/B042/B043 rows of that plan are untouched.

## §0 Starting state (READ FIRST)

- **Cut (the floor):** voice 267.69→270.23 (level scan, −35 dB; CLOCK 267.66→
  270.24), 11 syllables, pace 4.33 syl/s (below band — do NOT copy), gap before
  1.16 s, gap after 1.64 s to B042 "Look" 271.87. Picture is a **pure still**:
  settled 13-ray flower, fixed camera, both keepsake cards opaque, no sweep,
  no glint, no fade, no pair rings, no new element, boundaries noise-identical
  (6 in-beat 0.5 s grabs, diff mean 0.011–0.034, 0 px >10).
  Src: `context/B041.md` CLOCK / EVENTS / AUDIO / PROPOSED c-* (CTX-C-B041,
  CTX-AUD-B041).
- **Staging skeleton (already fixed — do not re-fix):** `muse/sz-next`
  3bff580 (SKEL-FIX-B041): Ravi take pace **5.06 syl/s**, gap before **0.65 s**,
  clip film 281.173–283.609, speech ends 283.348, caption-on-black placeholder,
  beat window 281.173–284.967. Validator's 1 error there pre-exists
  (B039/B040 contiguity), not B041's. Src: `context/reports/SKEL-FIX-B041.md`.
- **Live:** B041 not live (live ends B035). EXECUTE works on `muse/sz-next`
  only, serialized single writer; Ravi fast-forwards live after phone/ear.
- **S0 (first EXECUTE step):** read current sz-next head + the b040-045
  fragment; diff B041 keys against this plan. Rows already satisfied by a
  landed layer job do NOT re-run. Confirm the B039/B040 picture layer state:
  B041 **extends** the settled-flower nodes across the collection boundary
  (b036-040 → b041-045) — it never re-enters, re-grows, re-frames or duplicates
  the flower, camera or cards. If the B040 exit picture is not yet on sz-next,
  B041 EXECUTE waits for it (dependency, not a redesign).
- **Clock rule (state on every key):** space3d points/camera and cues/audio =
  film time `[F]`; prim tracks (cards, overlays, pulse scale) = node time
  `[N] = film − 2.1333`. A key on the wrong clock is off by 2.133 s
  (PLN-B040-043-v2 r2.1). Word-anchored events are placed from measured onsets
  on OUR placed Ravi clip, never from cut times or one global offset.

## §1 BEFORE / target (effectiveness metric)

BEFORE (staging): voice + caption on black — 0/6 picture checks at every 0.5 s
slot. TARGET AFTER: ≥90% of 0.5 s slots (voice-aligned, cut 267.66–270.16 +
silence to B042 onset) match the cut on 6 checks: (1) camera pose fixed =
B040 exit, (2) 13 rays present, entry colours (houseboat green, cutter amber,
speedboat orange, rest ink), (3) 13 name plates present, Regular weight,
(4) both cards opaque in B040 slots, (5) no rings/dim/green-pair/sweep,
(6) voice pace/gaps as §3 D6. Deliberate departures decided in §3 (arrows
group pulse D5; label cap D4; score under silence D7) count as pass.

## §2 Census (stated; run for real in VERIFY)

PACING gap before 0.65 (done) · gap after 1.64 deliberate (D6) · pace 5.06
(done). DENSITY ≤1 new event in-beat (the D5 pulse; everything else inherited).
CLUTTER 13 labels > ≤6 cap — accepted exception, THIRTEEN-ARROW rule (D3);
no other text. ATTENTION 1 idea (find the closest pair). MOTION camera 0;
no element moves except D5 pulse scale. SYNC pulse peak onset −20 ms
(band −40..0), ≥0.5 s from any other pulse. LEGIBILITY label cap target
34 px @720p, floor 27 (D4). TRANSITIONS none in-beat (still hold); card
depart and focus blend belong to B042. MUSIC continuous score, bar-line join,
ducked under voice, audible under the search silence (D7); no SFX (shutter
is B033/B040 only).

## §3 Decisions (objective; auto-run; each cites its source)

- **D1 Still hold, no sweep.** No glint sweep, dim, fade or camera move in
  B041. Why: cut is floor (Hadi 2026-12-11 09:00) and CTX-C-B041 proved a
  pure still; PLN-B040-043-v2 D4's sweep predates that measurement and is
  superseded. The beat's job is the viewer's own search (walkthrough step 5:
  "find another two that are similar which we pick cutter and houseboat",
  HADI_WALKTHROUGH_20261211-1352.md:13; flower/README "full pattern stays
  visible while the viewer searches"). ARC-4.
- **D2 Entry colours frozen.** Houseboat ray green (40,128,85), cutter ray
  **amber (193,131,36)** (not green, not ink), speedboat orange (147,70,31)
  (flower.py code value, B041 PICTURE colours; cut shaft sample (132,79,28)
  at B040 is the shaded render of it), other 10 ink
  (39,83,91); cream underlay (248,231,198) under colour line; focus=0 all
  beat, so no pair-green (needs focus>.6, flower.py:32) and no dim.
  Src: B041 HANDOFF NEIGHBOURS B040→B041; PICTURE colours (flower.py:18,32-37).
  Ray weight = whatever B039/B040 layer landed (unchanged across the boundary;
  PLN-B040-043-v2 D10) — B041 keys no weight change. ARC-4.
- **D3 Thirteen arrows, thirteen plates.** All 13 rays from one origin
  (z=2.20977, origin dot (35,78,73) r5) to vessels.json pins (houseboat
  [782.8,571.9] speed −1.14, cutter [789,569] −1.11; pair ≈2.20° apart,
  closest of all), leader lines w2 to plates at flower.py:17 locations
  (houseboat (371,478), cutter (583,494)). Why: THIRTEEN-ARROW rule
  (HADI_ARC_20261211-1635.md:47) outranks the clutter cap; the search needs
  every candidate visible. Src: B041 PICTURE/ASSETS. ARC-4.
- **D4 Name tags: present, Regular weight, no boat pictures.** The 13 plates
  stay ON for the whole beat: no ceramic boat image is on screen in B041
  (boats faded in B039; only arrows, plates and the two map-photo cards), so
  Hadi's no-duplicate-words rule (2026-12-11 10:14/10:15, no boat-name words
  while boat *images* show) does not remove them — and the cut shows all 13.
  Conversely any inherited boat sprite/ghost layer must be opacity 0 before
  B041 entry (tags and boat pictures never coexist). Font: **Noto Sans
  Regular** for name plates (cut namefont Regular 32, scene/style.py:2-4);
  the existing F3-A2 chips are NotoSans-Bold — a weight mismatch, so they are
  re-made Regular (A1) and the Regular set is the set already on screen at
  the B040 exit (the B039/B040 layer keys A1 plates; if it landed Bold, that
  layer re-keys before B041 — never a plate swap at the B041 boundary, which
  would break entry identity §5.2), cap target 34 px @720p (floor 27), inactive fill
  cream (246,235,210), text (39,59,51), outline (91,95,78), r5. Axis labels
  keep Bold 28 (cut) and are inherited, not re-keyed. ARC-4.
- **D5 Pulses: "arrows" yes (group), "same" no.** One pulse on the stressed
  onset of "arrows" (cut rel +0.47 s; measure ours), peak **20 ms before
  onset**, shape +10% scale / 0.15 in / 0.20 out, applied to the 13-ray group
  as ONE named object (rays+origin; plates do not pulse), scaled **about the
  origin dot** so rays lengthen radially and the origin stays pinned. No pulse on
  "same": the only candidate object is the houseboat/cutter pair, and
  pulsing it would leak the answer before the search silence — the question
  must stay open until B042. No other pulses; no SFX. Why: pulse rule (one
  per spoken mention of an on-screen object, ≥0.5 s apart) + D1 search
  design. Src: B041 AUDIO aud.pulses (candidates 268.16/269.78, 1.62 s apart).
  This is the one deliberate departure from the cut's still; it is small,
  scale-only, and counted as pass in §1. ARC-4.
- **D6 Timing frozen + deliberate silence.** Voice, pace 5.06 and gap-before
  0.65 are already correct on staging (SKEL-FIX-B041) — EXECUTE does not
  re-take, re-place or time-stretch. Gap after = **1.64 s deliberate search
  silence** (cut-measured 270.23→271.87), so B042 "Look" onset target =
  B041 speech end + 1.64 = film ≈284.99 on current staging (recompute from
  the placed clip at S0). The B041 beat/unit node and the voice node carry
  `_why: "deliberate 1.64s search silence after the question — viewer finds
  the closest pair before B042 names it (cut 270.23→271.87, PACING deliberate
  hold)"` so the pacing census reads it as intentional, not a defect. This
  overrides any generic ≤0.8 s gap compression (SKEL-FIX-B042 chain) at this
  edge: SKEL-FIX-B042 shifts B042 to THIS target, not closer. Src: B041
  AUDIO aud.gaps; HANDOFF corrected exit silence. ARC-4.
- **D7 Music carries the silence.** Continuous score (bar-line join, ducked
  under voice) stays audible through the 1.64 s hold so it reads intentional;
  do not copy ChatGPT's per-segment score restart at 0.10 gain / no duck
  (flower.py:57-59, inaudible in cut). A/B vs cut-level silence is allowed
  later (PROPOSED aud.idea_search_silence); default = audible score, no
  waiting on Hadi. ARC-4.
- **D8 Cards hold; depart is B042's.** Both keepsake cards enter at full
  opacity in B040 slots (2D radial 176×86 @(26,594); 3D tail_still 200×112
  @(210,580)) and stay opaque through B041 and the silence. Their depart
  fade (ending.py:26-30, pair.start−0.66→−0.13) is keyed by the B042 plan,
  never inside B041. Src: B041 HANDOFF handoff.cards_in, ASSETS cards. ARC-4.
- **D9 Exit state = B042 ring hand-off.** B041 ends on the identical frame it
  started (pair.py returns image38(7.28) unchanged while focus=0): focus 0,
  ring alpha 0, houseboat/cutter tips at vessels.json pins, plates inactive
  cream. B042 then owns, in order: card depart, focus blend 0.20–1.05 s into
  its line (dim non-pair rays→26%, tags→30%, pair green + active teal
  plates), tip rings houseboat then cutter (r=4+7α, outline (255,231,151)
  w3). Nothing of that starts early in B041 — in particular no ring, glow or
  green anticipates "way?". Src: B041 HANDOFF handoff.same_frame_out;
  B042 PICTURE focus/rings (pair.py:5-16). ARC-4.

## §4 Execution rows (film order; ≤5 min each; one owner file each)

Types: T tool · A asset · J JSON fragment (b040-045 on sz-next) · P player
(generic only) · R render. All J rows strictly sequential, one writer.
Every row: why + ARC-4 + source in its `_why`/manifest note.

| # | type | owns | step (film order) | depends | done when |
|---|---|---|---|---|---|
| S0 | T | — | Read sz-next head + b040-045 fragment; list B041 keys with clock tags [F]/[N]; confirm B040 exit picture present (flower, camera, cards) and B041 voice/caption skeleton times; measure "arrows" onset on placed Ravi clip (ASR/align). Why: never re-run landed rows; word-anchored keys need our onsets. Src: §0. | — | key table + arrows onset written to EXEC report; dependency state named |
| A1 | A | `assets/cut-parity/b041-045/chip_*.png` (13) | Re-make 13 name chips in **Noto Sans Regular** (not F3-A2 Bold), cream (246,235,210)/text (39,59,51)/outline (91,95,78), cap 34 px @720p (floor 27 if a plate would collide at flower.py:17 locations — record any shrink), sha256 manifest. Why: D4 cut weight + legibility. Src: style.py:2-4; B042 ASSETS asset.font. | — | 13 PNGs + manifest; cap/contrast measured (≥27, ≥4.5:1); no Bold glyphs |
| A2 | A | card stills (only if missing) | Confirm/capture the two card assets: 2D radial (workshop/Radial-map-snapshot.png framed) and 3D tail_still (generated frame, no PNG exists — capture from B040 exit render, never a baked B041 frame). Why: D8 identity across boundary. Src: B041 ASSETS cards. | S0 | both assets exist with shas, or "inherited from B040 layer, sha …" recorded |
| P1 | P | player (generic) | Verify generic abilities exist: space3d 13-ray group pulse (scale on a named group), plate/leader prims, card prims. Add ONLY a generic group-pulse ability if missing — no B041 code in HTML. Why: decisions in JSON, compiler agnostic. Src: D5. | S0 | ability present (cite player file:line) or generic patch + identity render |
| J1 | J | b040-045.json B041 unit | Extend settled-flower + fixed-camera nodes across B041 window + silence (no new camera keys, no re-grow); remove/replace skeleton caption-on-black for B041 (review captions are proxy-only). `_why` cites D1/D3. [F] | S0 | frame at voice start = B040 exit frame (diff ≈0 outside pulse); no black/caption card |
| J2 | J | b040-045.json ray/plate keys | Key entry state exactly: 13 rays one origin, D2 colours (cutter amber), D3 pins/leaders, 13 Regular plates (A1) at flower.py:17 spots, focus=0, boat-sprite layers opacity 0. No colour/opacity keys inside the beat. [F] points / [N] prims per track type. Why: D2/D3/D4. | J1, A1 | 13 rays + 13 plates in frame; sampled colours ±6; 0 boat pictures; cutter amber not green |
| J3 | J | b040-045.json card prims | Hold both cards opaque in D8 slots through beat + silence; no depart keys in B041. [N] Why: D8. | J1, A2 | cards opaque at start/mid/end frames, boxes ±4 px |
| J4 | J | b040-045.json pulse key | "arrows" group pulse: peak = measured onset −0.020 s [N], +10%/0.15/0.20, rays+origin only. No "same" pulse, no sweep/dim/ring keys. Why: D5/D1. | J2, P1, S0 onset | pulse peak −40..0 ms vs onset; frame diff outside pulse window ≈0 |
| J5 | J | b040-045.json B041/B042 boundary | Write deliberate-silence `_why` (D6 text) on B041 unit + voice node; set B041 end = B042 start so B042 onset = speech end +1.64 (coordinate the B042 shift with SKEL-FIX-B042 — one writer, this row owns the target value). Voice clip itself untouched. [F] Why: D6. | J1 | gap after measured 1.64±0.05 s on rendered waveform; why tag present; pace still 5.06, gap before 0.65 |
| J6 | J | root score keys | Confirm score continuous + ducked through B041 and the silence, bar-line join; no restart, no SFX cue. Why: D7. | J5 | music census pass; ears: bed audible in silence, no click/shutter |
| R1 | R | review proxy | Render B040-end→B042-start window 2 fps (+phone 412 px frames at voice start, "arrows", "same", silence mid, B042 onset) with burned captions/header; same-second sheet vs cut. Why: §1/§5. | J1–J6 | sheet + frames in EXEC report; §1 score computed |
| V1 | verify | — | §5 list, separate VERIFY agent. | R1 | all checks pass or named defects |

Order: `S0 → (A1 ‖ A2 ‖ P1) → J1 → J2 → J3 → J4 → J5 → J6 → R1 → V1`.
No parity branch is created (three-branch model): EXECUTE commits to
`muse/sz-next` serialized; live only via Ravi fast-forward after phone/ear.

## §5 Verification list (separate VERIFY agent; measured, not machine-only)

1. Same-second sheet vs cut every 0.5 s, voice-aligned (cut 267.66–271.87 ↔
   ours): §1 six checks ≥90%; stillness: frame diff ≈0 outside D5 pulse.
2. Entry/exit identity: B041 first frame vs B040 exit, B041 last frame vs
   B042 first frame — no reset, jump, relight or card move.
3. Colours sampled: cutter amber, houseboat green, speedboat orange, ink,
   cream plates (±6 RGB); 13 rays, 13 Regular plates, cap ≥27 px, contrast
   ≥4.5:1; 0 boat pictures, 0 rings, 0 dim, focus 0 throughout.
4. Audio measured (−35 dB): pace 5.06 (band 4.8–5.4), gap before 0.65,
   gap after 1.64±0.05 with deliberate why tag; pulse peak −40..0 ms vs
   "arrows" onset; no SFX; score continuous (ears).
5. Validator 0 new errors (pre-existing B039/B040 contiguity named, not
   B041's); identity render twice pixel-identical; phone frames legible.
6. Hand-off ready for B042: tips/pins, inactive plates, opaque cards and
   focus=0 exactly as D9, so B042 rings/focus start from this frame.

## §6 OPEN questions (explicit; none blocks B041 EXECUTE)

- **OPEN-1 (B042 edge, cards):** ending.py departs cards before the pair
  line, but cut rows show thumbnails at 271.5 fading ~273.04 (B042 HANDOFF
  handoff.keepsake_cards_in_edge). B041 holds cards opaque either way (D8);
  B042 PLAN resolves depart timing from cut frames 271.5–273.0.
- **OPEN-2 (B042 edge, rings):** pair.py cutter-ring tail crosses into B043
  and rings trail the spoken names (B042 HANDOFF ring rows). B041 keys no
  ring state beyond alpha 0 (D9); re-timing is B042 PLAN's decision.
- **OPEN-3 (taste, A/B later):** score level under the 1.64 s silence
  (D7 default audible) and card fade during silence vs at pair start
  (PROPOSED handoff.idea_card_fade_ab) — build defaults now, Hadi reviews
  in bulk; neither waits.
- **OPEN-4 (dependency):** if B039/B040 picture layer has not landed on
  sz-next at EXECUTE claim, J1 waits (S0 names it); B041 never builds a
  duplicate flower to work around it.
- Ceremony (not blocking): final C### concept ids (C041-045-1 temporary),
  clone-voice swap when wording is final (Ravi take stays until then,
  one-for-one filename), H2 chat re-read.

## Sources read for this plan

CONTEXT_HUB.md (23:06) · PLAN_READY_RECIPE.md §4 · context/B041.md all
sections (CLOCK/STABLE/PROPOSED/EVENTS/CONCEPTS/PICTURE/HADI/HANDOFF/AUDIO/
ASSETS; no ## STATE section exists — front matter + HANDOFF/AUDIO/ASSETS
carry the decided state) · HADI_WALKTHROUGH_20261211-1352.md step 5 ·
context/B042.md PICTURE/CLOCK/HANDOFF/ASSETS (ring hand-off) ·
plan/PLN-B040-043-v2.md (+r2 clock rule) · context/reports/SKEL-FIX-B041.md ·
context/b041-045.style.md · jobs/F3-A2/MANIFEST.json (Bold chips).
