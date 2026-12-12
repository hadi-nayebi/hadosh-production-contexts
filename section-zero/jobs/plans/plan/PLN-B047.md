# PLN-B047 — "no direction left in this room": atomic EXECUTE plan (PLAN-B047, row 5437)

PLAN only: json_writes=0, GitHub=0 in this job. EXECUTE works on staging
`muse/sz-next` (one writer, serialized); live `muse/section-zero-polish`
moves only after Ravi phone+ear check. Supersedes the B047 rows of
`plan/PLN-B044-047-v2.md` (row 2450) where the 23:09 AUD/ASSET/HANDOFF
passes or this plan's decisions say otherwise (notably its D7/J0
re-placement to 0.9 s gaps — see §0, the skeleton timing now stands).

Beat: "Where could its arrow go? There's no direction left in this room
that's perpendicular to all three." (24 syllables, counted word by word)
— src: context/B047.md ## AUDIO aud.syllables.
ARC-4 (3D above the tabletop), concept C046-050-2: no fourth
perpendicular direction exists in this room, so the fourth number cannot
be drawn here; sets up B048 stepping inside the computer (ARC-5) and the
ARC-6 fan payoff — src: context/B047.md CONCEPTS; hadi-chat 2026-12-11
13:52 walkthrough step 6 (HADI_WALKTHROUGH_20261211-1352.md:14 "When we
want to show that difference to get the fourth number we step inside the
computer"); ARC-4 tag CTX-ARC-TAG-1716. "Room" (tabletop 3D) vs "inside
the computer" must stay explicit in picture and `_why` keys, or the later
fan contradicts this beat — src: B047.md CONCEPTS gap row.

✅ Fixed: PLN-B044-047-v2 D7/J0 would re-place B047 voice to 0.9 s gaps
and its asset rows predate the plate/font traps → this plan keeps the
landed skeleton timing (pace 5.15, gap-in 0.650) and keys every picture
event to OUR placed word onsets (evidence: context/reports/
SKEL-FIX-B047.md; B047.md asset.stage-jpg-trap, asset.font-trap).
Check: EXECUTE diff touches no voice placement key.

## §0 Starting state (READ FIRST)

- B047 `plan_ready: yes`, computed score 1.0, `needed_missing: []`
  (re-run this job, completeness.py `score_beat('B047')`); front-matter
  updated 2026-12-11 23:10. Newest rows: ## AUDIO (CTX-AUD-B047 23:09),
  ## ASSETS (CTX-ASSET-B047 23:09, reviewed 23:10), ## HANDOFF
  (CTX-HANDOFF-B047) — these override older raw rows on conflict.
- Skeleton timing **stands, do not re-time**: SKEL-FIX-B047 (row 5427)
  Ravi placeholder pace **5.15 syll/s** (band 4.8–5.4; 5.33 excluding
  ≥0.05 s internal pauses), B046→B047 gap **0.650 s**, take sha256
  82e38adc… unchanged — src: context/reports/SKEL-FIX-B047.md. T0
  confirms its landing state/head and the `b046-050.json` fragment on
  staging before any J row; this plan adds the picture layer only.
- Cut clock (audio level, parity reference only): voice
  **295.45 → 300.19**, one internal pause 296.51→297.20 (0.69 s, the
  deliberate question pause), gaps 0.71 s in / 0.74 s out — src:
  B047.md ## AUDIO table (10 ms RMS, −35 dBFS). CLOCK/ASR times run
  ~0.1–0.2 s early; spec/HANDOFF ~3.37 s early — never key to either.
  All EXECUTE timings anchor to OUR placed clip's measured word onsets.
- **Cut pace is a defect, not a target**: 24 syl / 4.05 s speech-only =
  **5.93 syll/s, above the 4.8–5.4 band**; the ChatGPT take
  `workshop/voice/perpendicular.wav` measures 5.99 syll/s and the cut
  uses it unretimed — src: B047.md aud.pace, aud.take. Never
  time-stretch it, never ship it as Hadi's voice; staging 5.15 stands
  (D6).
- Not live, no picture yet: live ends at B039/B035 reset head; B047 is
  skeleton (voice+caption) only — src: B047.md STABLE. Neither
  `window-plate.png` nor the clone take is in staging assets (find: 0
  hits) — copying/declaring them is EXECUTE work (A1–A3), never assumed.

## §1 BEFORE / target (effectiveness metric)

BEFORE: skeleton only — 0 of the cut's picture events present (settled
flower hold, bracket with `?`, corner strokes, right-angle marks, exit
fades).
TARGET AFTER: every 0.5 s sample across B047 (word-aligned to the cut
295.5–301.0 grid, B047.md EVENTS) matches the cut on: (1) camera pose
unchanged, (2) 13 arrows present, houseboat+cutter selected, (3) bracket
`[ size, history, speed, ? ]` state, (4) corner strokes present/absent
+ draw state, (5) right-angle marks state, (6) no extra object/label/
highlight. ≥90% samples pass; deliberate departures decided in §3
(pace 5.15 vs cut 5.93, pulses) count as pass. Cut is the floor (Hadi
2026-12-11 09:00): at least equal in camera/look/3D; objectively-wrong
cut traits (5.93 pace) are fixed, never copied.

## §2 Census (stated; run for real in VERIFY)

- PACING: pace 5.15, gap-in 0.650 — in band, untouched. The 0.69 s
  question pause and the static hold are deliberate (question lands,
  then the answer) — keep both, fill neither with motion. Gap-out
  (~5.745 s at SKEL-FIX-B047) is owed by SKEL-FIX-B048, not this plan;
  J6 re-checks against the gap as landed.
- DENSITY: one new picture chunk in the whole beat — corner strokes +
  right-angle marks, staggered 0.15 s by design (one gesture, D5).
  Everything else is a hold or a removal.
- CLUTTER: 13 arrows held (13-arrow rule), houseboat+cutter green,
  others dimmed; full-strength items = 2 selected plates + bracket
  (+ corner group while it lives). No new labels.
- SYNC/pulses: exactly **two** pulses — "arrow" (houseboat arrow, the
  named referent of "its arrow") and "perpendicular" (corner/axes
  group), peak 20 ms before stressed onset (−40..0 ms band), ≥0.5 s
  apart, one at a time. The corner **strokes are not the pulse**: they
  anticipate the word by design (D5) and must not be re-timed onto it.
- MOTION: camera locked, no move, no zoom, no CRT (that is B048);
  only stroke draw-on + fades move; no interior stops, no pop.
- LEGIBILITY: bracket 30 px Noto Sans Regular, 49 px plate at (132,562)
  (1280-wide reference); name plates per D4 — sizes from code/style,
  verified in T0, never shrunk to fit.
- MUSIC/SFX: no SFX in B047 (shutter is B033/B040 only); score is the
  one continuous track with ducking, no per-beat music file, no edit
  here — src: B047.md aud.music, asset.score-continuous.

## §3 Decisions (objective; auto-run; each cites its source)

- D1 **No scene cut at either edge.** B047 opens on B046's exact closing
  picture (settled selected flower + bracket) and hands B048 the same
  frame bare: corner strokes end at `entry_start−0.15`, bracket
  visibility 0 at `entry_start−0.13`, so `enter()` receives clean
  flower with no annotations — src: B047.md HANDOFF NEIGHBOURS rows,
  clean-frame row; workshop/ending.py:88,97-99,130-135. Neither layer
  is carried into B048; no highlight key leaks in from B045/B046
  (bracket all-grey, only rust `?` coloured).
- D2 **The flower is computed, not an asset.** `flower(1068)` = 13
  mesh-arrow shafts/cones + leader lines + name plaques drawn at render
  from `world.json` (eye/right/up/view/f/origin + **13 boat points**)
  over the plate + computed grid. EXECUTE transcribes world.json camera
  + 13 points into the scene JSON as registration data; it does not
  ship world.json, a flower image, the hull PNGs (loaded but never
  stamped by flower(); they belong to B041/B044), or photo2
  (Radial-map-snapshot, memories() only) — src: B047.md
  asset.flower-is-computed, asset.hulls-not-needed,
  asset.photo2-not-needed.
- D3 **window-plate.png is the ONLY plate; stage.jpg is a trap.**
  The settled base is `window-plate.png` (1280×720, md5 75b5a7ddc80e),
  weighted fully at lift=1 (`base(1)`, ramp(1)=1). `stage.jpg`
  (md5 4b1984232dc0) is loaded as `bg` but contributes **weight 0** at
  lift=1 — shipping it as "the background" puts the wrong plate under
  the flower. Do not copy it for B047 — src: B047.md asset.base-plate,
  asset.stage-jpg-trap; workshop/material.py newbg,
  workshop/stage_render.py base().
- D4 **Bundle/declare Noto Sans; never reference the system font.**
  Bracket (30 px) and plaques hard-code
  `/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf`, a path that
  will not exist in the player; bracket widths are getlength-based and
  will drift under any substitute. EXECUTE bundles a Noto Sans Regular
  font asset (or a JSON-declared font family resolving to it) and all
  text prims name it in JSON — src: B047.md asset.font-trap;
  workshop/ending.py:34; context/b046-050.style.md (Noto Sans Regular
  30 strip). Plaque size is 28 px in the ASSET row vs 32 px in the
  style sheet — T0 settles it from code before J1 keys plates (OPEN-3).
- D5 **Corner strokes anticipate "perpendicular" by design — keep the
  anticipation.** `corner()` start = word('perpendicular') − 0.16
  (cut 298.58, ~0.11 s before the ~298.69 onset), end =
  `entry_start − 0.15`; three strokes, one per existing axis, lengths
  .63/.76/.50, draw 0.45 s each staggered 0.15 s (axis 0 first), from
  the common origin (a[2]=2.20977); fade in 0.25 s, out over the last
  0.65 s. Colour: **one muted green RGB (78,120,112), width 3, for all
  three** — the cut recalls the axes in a single colour; do NOT repaint
  them in the coloured History/Size/Speed axis colours (style sheet:
  "copy the faint look, NOT the coloured axes"). Right-angle marks for
  axes 0 and 1 only, size .16, start+.40 → start+.92, RGB (94,141,135)
  width 2 — src: B047.md PICTURE corner rows, OPEN-1;
  workshop/ending.py:94-113; b046-050.style.md corner row;
  aud.pulse_sync. The pulse on "perpendicular" peaks at onset−20 ms,
  distinct from the stroke draw; a reviewer must not "fix" the −0.16 s
  anticipation into a sync error.
- D6 Voice: Ravi skeleton (5.15 syll/s) plays while wording iterates,
  whole beat, never mixed with clone. Clone only at approved-final
  wording, and then a **slower re-take in band** (24 syl → speech-only
  4.44–5.00 s), never the 5.99 syll/s `perpendicular.wav` as-is and
  never time-stretched; the extra speech time lands in the question
  pause/hold, where "no direction left in this room" needs it — src:
  B047.md aud.pace, aud.take, aud.proposed; Hadi voice rules
  2026-12-11. Anchor cues to measured onsets on OUR clip, never
  takes.json ASR or cut seconds.
- D7 Exit is **one `entry_start`-keyed envelope** (PROPOSED in HANDOFF,
  adopted here): bracket fade `entry_start−.75 → −.13` and corner fade
  `entry_start−.80 → −.15` run almost coincident, leaving a ~0.15 s
  clean-flower hold before B048's turn — annotations empty together,
  then the camera leaves for the computer as one gesture into ARC-5.
  `entry_start` = B048 word "step" onset − 0.10 s on OUR placed clip
  as landed (T0/J6; NOT "Let's" onset, ~0.21 s earlier in the cut),
  not to cut 301.03 — src: context/B048.md:23 (timeline.py:27-29),
  B047.md HANDOFF overlapping
  exit fades + hadi.proposed.one-entry-envelope; ending.py:98,114,132.
- D8 Everything specific lives in JSON/assets; the player gains only
  generic abilities if missing (line draw-on, right-angle mark,
  bracket/text prim, plaque, mesh arrow, grid) — no B047 code in the
  HTML compiler (Hadi three-way split, 2026-12-09) — src: B047.md
  asset.player-drawn.

## §4 Execution rows (film order; ≤5 min each; one owner file each)

Order: T0 → A1 ‖ A2 ‖ A3(gated) → P1(if needed) → J1 → J2 → J3 → J4 →
J5 → J6 → R1 → VERIFY (separate agent). All J rows: the staging
fragment holding B047 (`b046-050.json`, T0 confirms), strictly
sequential, one writer. Each row: why · ARC · source · verify.

| # | type | owns | step (why · ARC · source) | verify |
|---|---|---|---|---|
| T0 | T | report only | Measure before keying: (a) staging head + fragment + SKEL-FIX-B047 landing state + placed Ravi word onsets (arrow/perpendicular) and B048 entry anchor by waveform; (b) **PROPOSED plate check**: diff `window-plate.png` against the cut's settled B047 background at cut@296.0 — if the plate already carries grid/boats baked in, the drawn flower would double them; the plate must be room-only for the hold to read clean; (c) plaque font size 28 vs 32 from code (OPEN-3); (d) first visible stroke frame vs code start cut 298.58 (OPEN-2). Why: plate doubling and font drift are invisible until rendered; keying from the wrong clock repeats the ASR-early error. ARC-4. Src: B047.md asset.proposed-plate-check, asset.font-trap, OPEN-2; SKEL-FIX-B047 landing note. | numbers + plate-diff verdict in EXECUTE report; no JSON touched; A1 blocked if plate is not room-only |
| A1 | A | staging `assets/` plate file | Copy **`window-plate.png` only** (1280×720, md5 75b5a7ddc80e) from intake `workshop/` into staging assets, sha256 recorded. Explicitly do NOT copy `stage.jpg` (weight-0 trap, D3), hull PNGs, or Radial-map-snapshot. Why: the one photographic plate EXECUTE needs; everything else in frame is computed. ARC-4. Src: D2/D3; B047.md ASSETS base-plate/stage-jpg-trap/hulls/photo2/not-in-staging. | file 1280×720, sha in report, T0 diff verdict = room-only; no stage.jpg in the B047 asset list |
| A2 | A | staging `assets/` font file | **Bundle Noto Sans Regular** as a staging font asset and declare the family for JSON text prims (bracket 30 px, plaques per T0). Why: the hard-coded system path will not exist in the player and getlength-based bracket widths drift under a substitute font. ARC-4. Src: D4; B047.md asset.font-trap; ending.py:34. | font file present + family resolves in player; bracket `[ size, history, speed, ? ]` measured width = code width ±2 px at 1280 reference |
| A3 | A | staging `assets/` voice file | **Gated on final wording**: copy the slower clone re-take (D6, 4.8–5.4 syll/s speech-only) into staging and swap 1-for-1 for the Ravi take; until then this row does not run and `perpendicular.wav` (5.99 syll/s) is NOT copied/wired as Hadi's voice. Why: shipping the fast take copies the cut's 5.93 pace defect. ARC-4. Src: D6; B047.md aud.pace/aud.take, asset.clone-take-file. | re-take pace in band, ASR = exact line; or row explicitly deferred with cause |
| P1 | T | player (generic only) | Confirm/add generic player abilities: timed line draw-on with stagger + fade envelope, right-angle mark, bracket/text prim with declared font, name plaque, mesh arrow + leader, computed grid. No B047 values in the compiler; every number below lives in JSON. Why: strokes/bracket/plaques/arrows/grid are all player-drawn in the cut — zero image assets for them. ARC-4. Src: D8; B047.md asset.player-drawn; ending.py:34,41-71,94-113, art.py plaque(), material.py grid()/mesh_arrow(). | abilities exercised by J1–J6 keys only; grep of player diff shows no B047/beat-specific constants |
| J1 | J | B047 fragment | Base + computed flower: window-plate (A1) as base layer; transcribe `world.json` eye/right/up/view/f/origin + **13 boat points** into JSON; draw 13 mesh arrows + leader lines + name plaques (Noto Sans, A2) + computed grid, houseboat+cutter selected green, others dimmed, camera fixed at the B046 end pose, no camera keys. Why: the room and its 13 directions are the argument — the limit only reads if the full flower is held. ARC-4. Src: D1/D2; B047.md PICTURE base/camera rows, asset.flower-is-computed; ending.py:10-11,114-135. | 13 arrows + 13 plaques in every sampled frame; camera jump at in-edge <2 px vs B046 end frame; no hull/photo asset referenced |
| J2 | J | B047 fragment | Bracket `[ size, history, speed, ? ]` held all beat: plate at (132,562), 49 px, Noto Sans Regular 30, words grey, `?` rust (147,67,30), **no word highlight** (none leaks in). Why: the empty fourth slot is the question made visible while the voice asks where its arrow could go. ARC-4. Src: B047.md PICTURE bracket row, HANDOFF no-highlight row; ending.py:41-71. | bracket present + `?` coloured in every pre-exit frame; no highlight state keyed in B047 |
| J3 | J | B047 fragment | Hold + two pulses: static hold through sentence 1 and the 0.69 s question pause (no filler motion); pulse houseboat arrow on "arrow" (scaled about its tip), pulse corner/axes group on "perpendicular" (scaled about the common origin), peak = stressed onset −20 ms on OUR clip, house shape +10% scale / 0.15 in / 0.20 out, scale-only. Why: pulse only when narration names an on-screen object; the stillness is the room running out of directions. ARC-4. Src: §2 SYNC; B047.md aud.gaps, aud.pulse_sync; PLN-B044-047-v2 D8 (arrow pulse). | exactly 2 pulses; peaks in −40..0 ms band, ≥0.5 s apart; frame diff ≈0 outside pulse/stroke windows |
| J4 | J | B047 fragment | Corner strokes: three axis strokes from the common origin (a[2]=2.20977 in JSON world coords), lengths .63/.76/.50, draw 0.45 s staggered 0.15 s axis-0-first, **start = "perpendicular" onset − 0.16 s on OUR clip (anticipation by design, D5)**, single muted green RGB (78,120,112) w3, fade in 0.25 s. Why: recalling the three existing directions at their origin is the proof that no fourth fits. ARC-4. Src: D5; ending.py:94-107; B047.md PICTURE corner rows. | stroke start = onset−0.16 ±0.05 s (not onset−0.02 — that is the pulse); all three one colour; draw order 0,1,2 |
| J5 | J | B047 fragment | Right-angle marks, axes 0 and 1 only: size .16, drawn start+.40 → start+.92, RGB (94,141,135) w2, same fade envelope as J4. Why: the marks name the property — perpendicular — that the room cannot extend to a fourth axis. ARC-4. Src: D5; ending.py:108-113. | exactly 2 marks, on axes 0/1, none on axis 2; marks complete before fade-out begins |
| J6 | J | B047 fragment | Exit envelope (D7): corner fade out over its last 0.65 s ending `entry_start−0.15`, bracket fade `entry_start−.75 → −.13`, both keyed to the B048 entry anchor as landed (T0); end state = bare settled flower, 13 arrows, no bracket, no strokes, ~0.15 s clean hold before B048's turn. Why: annotations leave together so stepping inside the computer (ARC-5) starts from the clean map. ARC-4→5 hand-off. Src: D1/D7; ending.py:98,114,131-135; B047.md HANDOFF clean-frame row. | bracket + strokes both gone ≥0.13 s before entry; end frame = J1 flower with no annotations; nothing keyed into B048 |
| R1 | R | proxy render | Low-res proxy of B046→B048 (context both sides) with captions+header, ≤2 min; same-second sheet vs cut. Why: Hadi judges by result on the phone; both edges are no-cut hand-offs where this beat can break. ARC-4. Src: recipe §5; two-minute iteration rule. | sheet + clip exist; missing frames refused, not blank-filled |

## §5 Verification list (separate VERIFY agent; measured, not machine-only)

1. Same-second sheet ours vs cut every 0.5 s, word-aligned: §1 six
   checks ≥90%; camera jump at both edges <2 px; 13 arrows throughout.
2. Phone frames: "Where", "go?" + pause mid, "perpendicular" −0.2/+0.5/
   +1.0, "three." end, exit-fade mid, B048 first frame (clean flower).
3. Plate check: background = window-plate (T0 diff), no doubled grid/
   boats, no stage.jpg anywhere in the asset list; bracket width with
   bundled Noto Sans = code width ±2 px.
4. Stroke census: start onset−0.16 ±0.05 s, lengths/stagger/colours per
   D5, exactly 2 right-angle marks; pulse census exactly 2, −40..0 ms,
   ≥0.5 s apart; anticipation not "corrected" into the pulse.
5. Ears: Ravi skeleton pace/gap unchanged (5.15 / 0.650) or, if A3 ran,
   clone re-take in band; question pause intact; continuous score, no
   SFX.
6. Validator 0 errors; identity render (same frames twice, max diff 0);
   earlier beats unchanged; B048 receives no bracket/stroke layer.

## §6 OPEN questions (explicit; flag, don't silently decide)

- OPEN-1 **Plate diff (PROPOSED, T0 gate)** — window-plate vs cut@296.0
  background not yet diffed; if grid/boats are baked in, A1/J1 must
  change (mask or re-plate) before EXECUTE proceeds. Src: B047.md
  asset.proposed-plate-check.
- OPEN-2 **First visible stroke frame** — code start cut 298.58 vs
  W-pass first sighting cut@299.0, consistent within sampling; T0's
  0.5 s C-pass confirms. J4 keys from the −0.16 formula regardless.
  Src: B047.md OPEN-2.
- OPEN-3 **Plaque font size 28 vs 32 px** — ASSET row (28, code) vs
  b046-050 style sheet (32); T0 settles from code, J1 keys the winner.
  Src: B047.md asset.font-trap; b046-050.style.md labels row.
- OPEN-4 **Single-green corner vs coloured axes** — plan follows the
  cut/style sheet (one muted green, D5); if Hadi wants axis identity
  colours at review, it is a JSON colour change in J4, not a rebuild.
  Src: B047.md OPEN-1.
- OPEN-5 **Final wording / clone re-take** — A3 waits on wording being
  declared final; until then Ravi voice only. Src: D6.
- OPEN-6 **B047→B048 gap** owed by SKEL-FIX-B048 (~5.745 s at row
  5427): J6's envelope anchors to the entry as landed; if EXECUTE runs
  first, annotations still extinguish before B048's first word/turn as
  placed then. Src: SKEL-FIX-B047 report.

## Sources read for this plan

CONTEXT_HUB.md · PLAN_READY_RECIPE.md (§4 plan shape) · context/B047.md
(STABLE/EVENTS/PICTURE/CONCEPTS/HADI/AUDIO/ASSETS/HANDOFF) ·
context/HADI_WALKTHROUGH_20261211-1352.md step 6 ·
context/b046-050.style.md · plan/PLN-B044-047-v2.md (B047 rows) ·
context/reports/SKEL-FIX-B047.md (pace 5.15, gap 0.650) ·
context/B046.md / B048.md heads (neighbours) · plans/AGENTS.md,
context/AGENTS.md. json_writes=0, GitHub=0 in this PLAN job; one
jobcommit enqueue at end with explicit --files.
