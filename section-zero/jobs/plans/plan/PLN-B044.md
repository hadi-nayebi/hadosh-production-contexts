# PLN-B044 — "designed to be a home": atomic EXECUTE plan (PLAN-B044, row 5434)

PLAN only: json_writes=0, GitHub=0 in this job. EXECUTE works on staging
`muse/sz-next` (one writer, serialized); live `muse/section-zero-polish`
moves only after Ravi phone+ear check. Supersedes the B044 rows of
`plan/PLN-B044-047-v2.md` (row 2450) where the 23:05–23:06 AUD/ASSET
passes or this plan's OPEN flags say otherwise; its B045–B047 rows stand.

Beat: "But the houseboat was designed to be a home. Where does that show
up?" (16 syllables) — src: context/B044.md narration[0], final_script B044.
ARC-4 (3D above the tabletop): cutter+houseboat close on size/history/
speed, but purpose ("home") is on none of the three axes; sets up B045
(three moves) and B046 (fourth number) — src: context/B044.md CONCEPTS
C041-045-3; hadi-chat 2026-12-11 13:52 step 5 (HADI_WALKTHROUGH…1352.md:13
"find another two that are similar which we pick cutter and houseboat and
then we start to argue with their similarities"); ARC-4 tag CTX-ARC-TAG-1716.

## §0 Starting state (READ FIRST)

- B044 `plan_ready: yes` (front-matter, updated 2026-12-11 23:06);
  ## AUDIO (CTX-AUD-B044 23:05) and ## ASSETS (CTX-ASSET-B044 23:06) are
  the newest rows and override older raw rows where they conflict
  (notably clone pace: 5.93 syll/s waveform, not 4.97 ASR-span).
- Skeleton already landed on staging: SKEL-FIX-B044 (row 5304, reviewed
  effective; sz-next 08cc7072) — Ravi placeholder pace **5.01 syll/s**
  (band 4.8–5.4), B043→B044 gap **0.651 s**, lead/trail 0.000. This plan
  adds the picture layer on that skeleton; it does NOT re-time the voice.
  (The 5.90 syll/s Ravi figure in ## AUDIO is the OLD placeholder take.)
- Not live: live head ends B035 (09:02 reset) — src: B044.md clock.live.
  B044 exists on staging as skeleton (voice+caption) only; no picture.
- Hull + clone are **absent from staging assets** (find under
  polish/push/…/assets/: 0 hits for houseboat18 / B044 voice;
  chip-houseboat.webp is the B031–035 stand-in, a different asset) —
  src: B044.md asset.not-in-staging. Copying them in is an EXECUTE step
  (A1/A2 below), never assumed present.
- Cut clock (audio level, use this): voice **280.96 → 283.94** (2.98 s),
  mid-pause 282.79→283.19, before-gap 0.64 s, after-gap 1.24 s to B045
  onset 285.19 — src: B044.md CLOCK (CTX-CLK-B044, checked). ASR/CLOCK.md
  start 280.74 runs 0.22 s early; spec.json 277.567 is 3.39 s early —
  never key picture to either.
- All EXECUTE timings anchor to OUR placed clip's measured word onsets
  (Ravi skeleton now; clone later), never to cut seconds. Cut seconds
  below are the parity reference only.

## §1 BEFORE / target (effectiveness metric)

BEFORE: skeleton only — voice+caption, 0 picture events of the cut's
(strip-out, hull-in, leader, trace, cabin glow, hull-out) present.
TARGET AFTER: every 0.5 s sample across B044 (word-aligned to cut
280.74–284.02 grid, B044.md EVENTS) matches the cut on: (1) camera pose
unchanged, (2) 13 arrows present, houseboat+cutter selected, (3) strip
state, (4) hull present/absent + leader, (5) cabin glow state,
(6) no extra object/label. ≥90% samples pass; deliberate departures
decided in §3 (pace, pulses, no cabin-light pulse) count as pass.
Cut is the floor (Hadi 2026-12-11 09:00): at least equal to the cut in
camera/look/3D before any polish; objectively-wrong cut traits (clipped
0 dB clone, 6.18 syll/s cut pace) are fixed, never copied.

## §2 Census (stated; run for real in VERIFY)

- PACING: skeleton gap 0.651 s in, pace 5.01 — already in band, untouched.
  B044→B045 gap (~3.82 s at SKEL-FIX-B044) is owed by SKEL-FIX-B045,
  not this plan; hull-exit timing (J7) re-checks against the gap as
  landed when EXECUTE runs.
- DENSITY: new picture elements = hull+leader (one chunk), trace, cabin
  glow = 3 chunks, staggered; strip-out is a removal. ≤4/beat, ≥0.5 s
  apart except hull+leader together.
- CLUTTER: 13 arrows held (13-arrow rule), 11 dimmed, houseboat+cutter
  selected green; full-strength items = 2 plates + hull (+ strip only
  until it leaves). No new labels.
- SYNC/pulses: exactly **two** pulses — "houseboat" and "home", peak
  20 ms before stressed onset, ≥0.5 s apart, one at a time. The cabin
  light is **not a third pulse** (neither its rise during "Where does
  that show up?" nor a hold-pulse in the after-silence; the HANDOFF
  cabin-light-hold-pulse PROPOSED row is rejected by this plan).
- MOTION: camera locked (static tabletop plate); only fades + trace +
  glow move; no interior stops, no pop (fades ≥0.33 s).
- LEGIBILITY: no new text; existing plates/strip keep their sizes.
- MUSIC/SFX: no SFX in B044 (shutter-only rule; measured: none in cut,
  after-gap floor −56.3 dBFS) — src: B044.md aud.no_sfx_music_floor.
  Score stays the continuous track; no B044 music edit.

## §3 Decisions (objective; auto-run; each cites its source)

- D1 Camera locked at the B043 end pose through B044 into B045; no
  re-frame at beat boundaries, no CRT dissolve (pair/beat41.py:97-101
  dissolve is NOT the cut; computer entry is B046–B048) — src: B044.md
  picture.camera, OPEN-2, HANDOFF camera-continuity; walkthrough step 6.
- D2 **13 arrows always**: all 13 rays stay, houseboat (tip 371,478) +
  cutter (583,494) green/selected, other 11 dim — src: B044.md
  picture.flower positions; THIRTEEN-ARROW rule (Hadi 2026-12-11 16:47).
  Labels: no new labels added in B044.
- D3 Hull asset coordinates — the trap, stated once: intake
  `pair/beat41-assets/houseboat18.png` is 420×280 and **NOT
  tight-cropped**; alpha bbox (45,51)–(376,188) = 331×137 content;
  beat41.py tight() crops at load (beat41.py:15-17). Porthole centre
  **(162,59), r≈14×13.5 is in tight-crop coordinates**; on the raw
  420×280 file it sits at **(207,110)**. Using (162,59) on the raw
  asset lights the wrong spot — src: B044.md asset.hull-not-tight,
  asset.porthole-coords, picture.cabin window.
- D4 **PROPOSED: ship the tight-cropped hull** (331×137) as the staging
  asset, so porthole (162,59), 174 px display width, centre (356,399)
  and leader anchor all stay in one coordinate frame, matching
  beat41.py exactly — src: B044.md asset.proposed-tight-ship. Adopted
  as A1 below pending review; the rejected alternative (ship raw
  420×280 + carry the (45,51) offset and porthole (207,110) in JSON)
  is recorded here so a reviewer can flip it in one step.
- D5 Cabin glow timing by formula, not fixed cut second: with
  t1 = t − ("houseboat" onset − 0.25) and
  param = clip(t1 + 0.52, 0, 2.15) + 0.95·smooth(t, "home"−0.22,
  "home"+0.35) (ending.py:128), glow = smooth(param, 2.37, 2.82), so
  the light rises on "home" (≈cut 282.53–282.74, home−0.05→+0.16),
  NOT the derived 283.11–283.56 pair-clock figure in B044.md
  EVENTS/HANDOFF — src: PLN-B044-047-v2 §3.5 [REVIEW fix];
  pair/beat41.py:79,32-41 (warm light, strength u·.94·(1−.76·bright),
  glaze reflections preserved). The same t1/param clock drives J3
  (hull mix smooth(t1,0,0.37), vis=smooth(param,.30,1.12)) and J4
  (trace pulse on param). EXECUTE evaluates the formula on OUR
  "houseboat"/"home" onsets; VERIFY checks onset against cut frames
  (see OPEN-3).
- D6 Voice: Ravi skeleton (5.01 syll/s) plays while wording iterates.
  Clone `workshop/voice/home.wav` is the cut voice (corr 0.99973) but
  is **clipped at 0 dB** (21 samples in the 0 dB bin) and **5.93
  syll/s, above the 4.8–5.4 band** — do not ship it as-is, do not gain
  it up, **never time-stretch**. At final wording only: slower clone
  re-take at 4.8–5.4 syll/s (speech-only 2.96–3.33 s) with headroom
  below 0 dB; extra 0.37–0.74 s eats into the after-silence — src:
  B044.md aud.clone_take_measured, aud.proposed_slow_retake; Hadi voice
  rule 2026-12-11 (clone only for approved-final wording). Anchor cues
  to waveform/ending-cues word times, never takes.json ASR starts
  (0.17 s early) — src: aud.word_time_offsets.
- D7 Pulses on "houseboat" + "home" only (cut ≈281.06 / ≈282.44 peaks,
  1.38 s apart); cabin-light rise must not double as a third pulse —
  src: B044.md aud.pulses; MEMORY pulses rule. Pulse targets: houseboat
  plate/arrow tip, then hull/cabin referent for "home".
- D8 Hull never floats free: green leader line hull underside → ray tip
  + tip ring, from code — src: pair/beat41.py:79-87; PLN-B044-047-v2 D3.
  Reflected green trace origin→houseboat tip,
  pulse=smooth(t,.21,.55)·(1−smooth(t,.92,1.58)) on the hull clock —
  src: beat41.py:88-93. Leader/trace/glow/strip are player-drawn;
  no image assets for them — src: B044.md asset.no-asset-needed.
- D9 Hull exit completes in the after-silence (cut ≈284.47→285.05,
  inside 283.94→285.19), never under B045's "Move it this way"; B044
  hands over the houseboat arrow undisplaced at its original tip,
  cutter fixed, no hull/trail carried across — src: B044.md HANDOFF
  out.hull-exit-in-silence, out.arrow-original-cutter-fixed.
- D10 Everything specific lives in JSON/assets; player gains only
  generic abilities if missing (timed overlay fade, leader line, glow
  disc, pulse) — no B044 code in the HTML compiler (Hadi three-way
  split, 2026-12-09).

## §4 Execution rows (film order; ≤5 min each; one owner file each)

Order: T0 → A1 ‖ A2(gated) → J1 → J2 → J3 → J4 → J5 → J6 → J7 → R1 →
VERIFY (separate agent). All J rows: same staging fragment holding
B044 (T0 confirms its name — SKEL-FIX-B044 wrote b040-045), strictly
sequential, one writer. Each row: why · ARC · source · verify.

| # | type | owns | step (why · ARC · source) | verify |
|---|---|---|---|---|
| T0 | T | report only | Measure before keying: (a) staging head + B044 fragment name + placed Ravi word onsets (houseboat/home) by waveform; (b) cut frames ≈280.9–281.5 for strip visibility (OPEN-1) and cabin-glow onset vs "home" (OPEN-3); (c) B044→B045 gap as landed. Why: strip-at-But and glow onset are the two unverified timings; keying either from the wrong clock repeats the ASR-early error. ARC-4. Src: B044.md HANDOFF open.strip-at-but-conflict, CLOCK, aud.word_time_offsets. | numbers written in EXECUTE report; no JSON touched |
| A1 | A | staging `assets/` hull file | Copy hull from intake `pair/beat41-assets/houseboat18.png` into staging assets **tight-cropped to alpha bbox (45,51)–(376,188) = 331×137** (D4 PROPOSED), sha256 recorded; JSON will reference it with porthole (162,59). Why: hull absent from staging; one coordinate frame prevents the (162,59)-on-raw wrong-spot bug. ARC-4. Src: B044.md ASSETS (hull-file/not-tight/porthole-coords/proposed-tight-ship/not-in-staging). | file 331×137, alpha bbox = full frame, sha in report; porthole pixel at (162,59) is cabin window by eye |
| A2 | A | staging `assets/` voice file | **Gated on final wording**: copy the slower clone re-take (D6) into staging assets and swap 1-for-1 for the Ravi take; until then this row does not run and the clipped 5.93 syll/s `home.wav` is NOT copied/wired. Why: clone absent from staging, but shipping the clipped/fast take copies a cut defect. ARC-4. Src: B044.md aud.clone_take_measured, asset.not-in-staging. | re-take pace 4.8–5.4 speech-only, peak < 0 dB, ASR = exact line; or row explicitly deferred with cause |
| J1 | J | B044 fragment | Hold the 13-arrow selected-pair state + locked camera across the whole beat (houseboat+cutter green, 11 dim, no camera keys). Why: purpose argument needs the close pair held still; 13-arrow rule. ARC-4. Src: D1/D2; B044.md picture.flower positions/camera. | 13 rays in every sampled frame; camera pose = B043 end, jump <2 px |
| J2 | J | B044 fragment | Coordinate strip `[ size, history, speed ]` (132,562, 49 px, cream (238,231,209)) fades out per T0's cut check; default code timing = line-start −0.53→−0.05 (cut ≈280.43–280.91), so B044 plays strip-less once the hull is in. Why: the three numbers visibly leave as purpose enters. ARC-4. Src: B044.md HANDOFF in.strip-out-hull-in-crossfade, picture.coordinate strip (ending.py:36-57); OPEN-1 governs if T0 disagrees. | strip state matches T0 cut frames at "But"/"houseboat"; no strip under hull-held frames |
| J3 | J | B044 fragment | Hull (A1) fades in anchored to "houseboat": mix smooth(t1,0,0.37) = "houseboat"−0.25→+0.12, vis=smooth(param,.30,1.12) on the D5 t1/param clock (full at "houseboat"+0.35); 174 px wide, centre (356,399) at 1280-wide reference, scaled by JSON), + green leader line tip→hull underside + tip ring. Why: lit-cabin hull is the cut's visual referent for "home" — copy it, don't redesign (cut floor). ARC-4. Src: pair/beat41.py:79-87; B044.md picture houseboat image, HADI home referent. | hull fully in by "houseboat"+~0.35 s; leader visible every hull frame; hull never without leader |
| J4 | J | B044 fragment | Reflected green trace origin→houseboat tip, pulse=smooth(param,.21,.55)·(1−smooth(param,.92,1.58)) on the D5 param clock. Why: ties the referent back to its direction — the arrow is the word. ARC-4. Src: pair/beat41.py:88-93. | trace rises/falls once, gone before "home"; no second trace |
| J5 | J | B044 fragment | Two pulses only: "houseboat" (plate/tip, scaled about tip (371,478)) and "home" (hull, scaled about hull centre (356,399)), peak = stressed onset −20 ms on OUR clip, house shape +10% scale / 0.15 in / 0.20 out, scale-only. Why: pulse only when narration names an on-screen object. ARC-4. Src: D7; B044.md aud.pulses. | exactly 2 pulses in beat; peaks in −40..0 ms band; ≥0.5 s apart |
| J6 | J | B044 fragment | Cabin glow overlay on porthole **(162,59) r≈14×13.5 in tight-crop coords** (raw-file equivalent (207,110) recorded in JSON `_why`), warm colour/strength per beat41.py:32-41, timing by D5 formula on OUR word onsets. Explicitly **not a pulse**: no scale/brightness pulse keyed to the glow, nothing in the after-silence. Why: light lands on the spoken "home". ARC-4. Src: beat41.py:32-41,79; ending.py:128. | glow onset/full vs "home" matches D5 formula ±0.05 s; glow centred on porthole, not offset by (45,51) |
| J7 | J | B044 fragment | Hull+leader+glow fade out inside the after-silence (default B045-start −0.70→−0.12, re-anchored to landed gap from T0); end state = 13 arrows, houseboat arrow undisplaced, cutter fixed, no strip (its return is B045's). Why: B045's moves must start clean from the registered tip. ARC-4. Src: D9; B044.md HANDOFF out.*. | hull gone before B045 first word; end frame = J1 state; no trail/displacement carried |
| R1 | R | proxy render | Low-res proxy of B043→B045 (context both sides) with captions+header, ≤2 min; same-second sheet vs cut. Why: Hadi judges by result on the phone; edges are where this beat can break. ARC-4. Src: recipe §5; two-minute iteration rule. | sheet + clip exist; missing frames refused, not blank-filled |

## §5 Verification list (separate VERIFY agent; measured, not machine-only)

1. Same-second sheet ours vs cut every 0.5 s, word-aligned: §1 six
   checks ≥90%; camera jump at both edges <2 px; 13 arrows throughout.
2. Phone frames: "But", "houseboat"+0.4, "home"−0.2/+0.4, "up?" end,
   after-silence mid, B045 first word (hull gone, strip returning is
   B045's check).
3. Strip state at "But"/"houseboat" = T0 cut measurement (OPEN-1);
   glow centre on porthole (162,59 tight) and onset = D5 formula.
4. Pulse census: exactly 2 (houseboat/home), −40..0 ms, ≥0.5 s apart;
   cabin light carries no pulse. Fade census: no pop, fades ≥0.33 s.
5. Ears: Ravi skeleton pace/gap unchanged (5.01 / 0.651) or, if A2 ran,
   clone re-take in band with headroom; continuous score, no SFX.
6. Validator 0 errors; identity render (same frames twice, max diff 0);
   earlier beats unchanged.

## §6 OPEN questions (explicit; flag, don't silently decide)

- OPEN-1 **Strip at "But"** — B044.md EVENTS claims strip present at
  cut 280.74/281.24, but code rows say strip gone by ≈280.88 and those
  EVENTS rows reuse mislabelled B043 frames. Unverified until T0 checks
  cut ≈280.9–281.5. J2 keys from T0, defaulting to code timing. Blocks
  J2 keying only, not the rest of EXECUTE. Src: HANDOFF
  open.strip-at-but-conflict.
- OPEN-2 **Hull + "houseboat" tag together** — cut 281.5 shows both,
  against Hadi's no-duplicate-names rule (2026-12-11 10:15). Plan
  default: keep the plate (selected-pair continuity; B045 restamps it),
  reversible by plate alpha in J3; Hadi decides from the video. Src:
  B044.md open_questions[1], HADI image-plus-tag conflict;
  PLN-B044-047-v2 G-H1.
- OPEN-3 **Glow onset in the cut** — formula (D5, on "home") vs derived
  pair-clock 283.11; T0 cut-frame check settles which the cut shows.
  If the cut truly lights at ≈283.11, that is a cut-vs-code conflict to
  flag back, not silently key. Src: B044.md gaps[4]; PLN-B044-047-v2 G-C1.
- OPEN-4 **Tight-crop ship (D4) is PROPOSED**, not approved: reviewer/
  Hadi may flip to raw+offset; A1/J6 coordinates above state both
  frames so the flip is one step. Src: B044.md asset.proposed-tight-ship.
- OPEN-5 **Final wording / clone re-take** — A2 waits on wording being
  declared final; until then Ravi voice only, whole beat, never mixed
  with clone. Src: D6; Hadi voice rules 2026-12-11.
- OPEN-6 **B044→B045 gap** owed by SKEL-FIX-B045 (~3.82 s at row 5304):
  J7's exit window depends on the landed gap; if EXECUTE runs first,
  hull exit still completes before B045's first word as placed then.

## Sources read for this plan

CONTEXT_HUB.md · PLAN_READY_RECIPE.md (§4 plan shape) · context/B044.md
(PICTURE/CLOCK/EVENTS/CONCEPTS/HADI/HANDOFF/ASSETS/AUDIO) ·
context/HADI_WALKTHROUGH_20261211-1352.md step 5 · plan/PLN-B044-047-v2.md
(B044 rows, review fixes) · jobs/ctx/5304.md (SKEL-FIX-B044 landed
5.01/0.651) · plans/AGENTS.md, context/AGENTS.md, jobs/AGENTS.md.
json_writes=0, GitHub=0 in this PLAN job; one jobcommit enqueue at end
with explicit --files.
