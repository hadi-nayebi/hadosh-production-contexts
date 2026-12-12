# PLN-B048 — "step inside the computer": atomic EXECUTE plan (PLAN-B048, row 5439)

PLAN only: json_writes=0, GitHub=0 in this job. EXECUTE works on staging
`muse/sz-next` (one writer, serialized); live `muse/section-zero-polish`
moves only after Ravi phone+ear check. Supersedes the B048 rows of
`plan/PLN-B048-051-v2.md` (PLAN-VERT-B048-B051, row 2454) where the
23:09–23:10 ASSET/AUD passes or this plan's OPEN flags say otherwise;
its B049–B051 rows stand except the dot hand-off in D9/J8.

Beat: "Let's step inside the computer and look at our map another way."
(17 syllables) — src: context/B048.md title; aud.syllables recount.
ARC-4 (3D) handing off to ARC-5 (computer · local space): the fourth
number cannot be drawn on the table, so we go to where it can be
computed — src: B048.md PROPOSED arc (CTX-ARC-TAG-1716); hadi-chat
2026-12-11 13:52 walkthrough step 6, HADI_WALKTHROUGH_20261211-1352.md:14
"When we want to show that difference to get the fourth number we step
inside the computer so we zoom in the point in the computer"; Hadi
2026-12-07 Doc: directions as the computer's mental model for words,
and "Make sure the camera move is perfect" — src: B048.md ## HADI.

## §0 Starting state (READ FIRST)

- B048 `plan_ready: yes` (front-matter, updated 2026-12-11 23:10);
  ## ASSETS (CTX-ASSET-B048 23:09), ## AUDIO (CTX-AUD-B048 23:10) and
  ## HANDOFF are the newest rows and override older raw rows where
  they conflict. The stale body line "plan_ready: no (computed
  18:56…)" predates those passes — do not act on it.
- S0 (EXECUTE first row): fetch the current `muse/sz-next` head and
  diff it before writing anything. Rows already satisfied by a landed
  chain do NOT re-run — in particular the music `gainKeys` dip (D10)
  and the skeleton voice/gaps below. One writer at a time per
  fragment/root; sequence after any in-flight B047/B049 vertical on
  the same files.
- Skeleton already landed on staging: SKEL-FIX-B048 (sz-next
  `b84ecffe`) — Ravi placeholder pace **5.14 syll/s** (band 4.8–5.4),
  B047→B048 gap fixed to **0.650 s**, and the SKEL-FIX-B049 chain
  shift left the B048→B049 seam in a 0.65 s voice gap — src:
  B048.md aud.pace/aud.gaps; jobs/ctx/5308.md, 5307.md. This plan adds
  the picture layer on that skeleton; it does NOT re-time the voice.
- Not live, no picture yet: live film ends at B039; B048 exists on
  staging as skeleton (voice+caption) only — src: B048.md ## STABLE.
  Staging assets hold NO mesh, NO room-extension, NO B048 voice, and
  no mesh/WebGL loader exists in system/compiler — src:
  B048.md asset.missing-for-execute. Copying/converting them in is an
  EXECUTE step (A1–A3/P1), never assumed present.
- Cut clock (audio level, use this): voice **300.93 → 303.94**
  (3.01 s span, one internal pause 302.38→302.70 = 0.32 s after
  "computer"), before-gap 0.74 s, B049 voice onset 308.19, picture
  runs to ~307.97 (6.0 s move + 0.90 s hold from onset 301.07) —
  src: B048.md ## AUDIO table, handoff.out.sequence. ASR/CLOCK.md
  times (300.86/303.88) and the HANDOFF/spec 4:57.55 master run
  early — never key picture to either.
- All EXECUTE timings anchor to OUR placed clip's measured word
  onsets (Ravi skeleton now; clone later), never to cut seconds. Cut
  seconds below are the parity reference only. Relative offsets move
  as one block (OPEN-1).

## §1 BEFORE / target (effectiveness metric)

BEFORE: skeleton only — voice+caption, 0 picture events of the cut's
(overlay-clear, rightward turn, CRT+keyboard entry, dolly, glass
portal, void, settled dot) present.
TARGET AFTER: every 0.5 s sample across cut 300.5–308.0 (B048.md
## EVENTS grid, word-aligned) matches the cut on: (1) camera pose/
turn progress, (2) flower map leaving left vs CRT+keyboard entering
right on the same tabletop, (3) overlays (bracket, corner strokes)
present/absent, (4) glass-portal alpha / void state, (5) dot present,
centred, radius, (6) no extra object/label/colour. ≥90% samples
pass; deliberate departures decided in §3 (pace, pulse, no identity
colours) count as pass. Cut is the floor (Hadi 2026-12-11 09:00): at
least equal to the cut in camera/look/3D before any polish;
objectively-wrong cut traits (6.32 syll/s pace) are fixed, never
copied. Hadi's bar for this beat is explicit: the camera move must
be perfect — one continuous move, no interior stop (D3).

## §2 Census (stated; run for real in VERIFY)

- PACING: skeleton gap-in 0.650 s, pace 5.14 — already in band,
  untouched. The 0.32 s breath after "computer" and the long void
  hold (cut after-gap 4.25 s, deliberate picture) are kept; PLAN
  never tightens the hold — src: aud.gaps/aud.proposed.
- DENSITY: new picture chunks = CRT+keyboard (one mesh chunk), glass
  portal/void, dot = 3, staggered by the move itself; overlay-clear
  is a removal. ≤4/beat.
- CLUTTER: flower + bracket at entry, then one CRT; no new labels,
  no boat identity colours — the pale-green dot is the only colour
  bridge to B049 — src: handoff.colour-bridge. The "?" motive is
  carried, never answered with a 4th axis graphic in B048 — src:
  handoff.in.question-carry.
- SYNC/pulses: exactly **one** pulse — CRT screen glow on the spoken
  word "computer", peak 20 ms before its stressed onset in OUR take,
  band −40..0 ms — src: handoff.proposed.screen-pulse, aud.pulse_sync.
  No pulse on "step"/"map"/"way"; the turn itself is the gesture.
- MOTION: one continuous 6.0 s camera move + 0.90 s hold, no interior
  stop, no cut, no repositioned map; fades ≥0.5 s except the portal
  ramp, which is the cut's own smooth(p,.45,.80) (D5).
- LEGIBILITY: no new text; the bracket strip leaves before the turn.
- MUSIC/SFX: no SFX in B048 (shutter is B033/B040 only; bed floors
  measured −48.3/−49.5/−47.7 dBFS, no ducking in the cut mix) — src:
  aud.music. Score stays the continuous track; the one score edit
  inside this beat is the landed-chain `gainKeys` dip (D10), never
  baked into the score asset.

## §3 Decisions (objective; auto-run; each cites its source)

Clock rule (recipe §4, added by REVIEW 23:22): **node = film − 2.1333,
cue = film (no conversion); cut → film by voice start.** Every J row
states film time AND the JSON value in that clock; space3d/camera keys
carry an explicit `clock` key, never a shifted key set. Any text kept
from B047 (bracket) stays Noto Sans Regular; B048 adds no text.

- D1 **The CRT+keyboard is a mesh, not a picture.** Intake
  `workshop/mesh.npz` (151,692 B): vertices 29184×3, triangles
  14348×3, normals 29184×3, colours 14348×3, **77 named parts**,
  glass parts masked; `entry.py` loads and rasterises it with the
  glass masked out — src: B048.md asset.crt-mesh; entry.py:45-53.
  `workshop/crt.blend` (124,974 B) is the editable source only
  (`extract.py` regenerates the mesh) — never loaded by the player —
  src: asset.crt-blend-source.
- D2 **PROPOSED (adopted as P1/A1): generic 3D mesh layer +
  player-loadable asset.** Convert `mesh.npz` once to a compact
  binary/glTF asset preserving all 77 part names + the glass mask,
  and add ONE generic, video-agnostic mesh layer to the player
  (anchor/ahead/width, camera, lighting, glass-portal mask all driven
  from JSON; `_why` on every node). The same layer then serves any
  later 3D prop; part names keep screen-pulse/glass logic
  addressable — src: asset.proposed-mesh-layer (ARC-4);
  asset.missing-for-execute. Rejected alternatives, recorded so a
  reviewer can flip in one step: (a) pre-rendered CRT video plate —
  bakes camera/lighting, breaks the JSON-decides rule; (b) B048-only
  player code — violates the generic-compiler split. Lighting in
  JSON from the code: shading `.69+.33·max(0,norm·light)+.095·spec^18`,
  light dir (−.5,.86,−.41) — src: B048.md PICTURE lighting row with
  REVIEW-corrected cites entry.py:107 (dir) / :109 (formula).
- D3 Camera: ONE rightward turn + dolly, continuous. Move starts at
  word "step" −0.10 s (cut onset 301.07, 0.14 s after measured voice
  onset), 6.0 s, then 0.90 s hold; level dolly, focal 1480, eye
  [0,2,0] → Bézier → approach (glass_mid + ahead·0.99) → end
  (glass_mid − ahead·0.09); travel `smooth(p,0,.975)`, look blend
  `smooth(p,0,.64)` tray-view → glass. Map leaves left, CRT+keyboard
  enter right on the SAME tabletop (cut 302.5–303.5), dolly to the
  screen (304.5) — src: B048.md PROPOSED move/camera rows;
  entry.py:12,17-18,33-42; timeline.py:27-29; beat_notes.py:24
  ("Begin one rightward turn and push on 'step.' … Pass through the
  glass, then hold one centered point in the dark volume."). First
  frame registers exactly on B047's settled flower — one turn, never
  a cut — src: handoff.in.camera-registration.
- D4 Room: `workshop/room-extension.jpg` is **3400×1070** RGB
  (424,404 B) — this corrects the PICTURE row's "1280×720 pano":
  entry.py pastes the live 1280×720 tabletop into `pano[:720,:1280]`
  and the extension supplies the rightward room the turn reveals —
  src: asset.room-extension; entry.py:43,93. JSON carries the paste
  rect + table-edge registration from `workshop/world.json`
  (eye/f/right/up/view — data for JSON, not a shipped asset) — src:
  asset.registration-data; entry.py:65-72. Contact shadow under
  chassis/keyboard is computed (two blurs), no shadow asset — src:
  asset.player-drawn-rest.
- D5 **Webp trap — never dolly the flat props.** Staging already
  holds `computer.webp` (449×427 RGBA) and `detached-keyboard.webp`
  (449×427 RGBA), byte-identical across copies — but entry.py never
  loads them: they are the flat opening/B041 tabletop props
  (beat41.py). Scaling/dollying them into B048 is forbidden; the
  entry CRT is the D1 mesh only — src:
  asset.computer-keyboard-webp-trap; beat41.py:18-19,70-80.
- D6 Glass portal + void are player-drawn, never plates. Void shows
  inside the screen through the glass mask; portal alpha =
  GaussianBlur(3×3, σ.48) × (1−.45·(1−smooth(p,.45,.80))), ramping
  cut 303.73→305.83; eye within .15 of glass → full void (~cut
  306.9) — src: PICTURE glass/full-void rows; entry.py:90,111-115.
  Void look is procedural (gradient/fog/sheen/beam, progress =
  smooth(p,.48,.98), blue-dominant dark teal) = generic layer + JSON
  params, no image asset — src: asset.void-player-drawn;
  void_scene.py:9-38. `Computer-void-start.png` is the B049 base
  plate, NOT a B048 asset; shipping it here bakes dot/void and
  breaks the portal blend — src: asset.void-player-drawn.
- D7 The dot: single pale-green dot, centre (640,360), radius
  2.3→4.95 px (r = 2.3+2.65·progress), disk RGB (195,221,193), glow
  RGB (142,174,123) — src: PICTURE dot row, REVIEW-corrected cites
  void_scene.py:37 (glow) / :38 (disk). It is its own layer from
  first appearance through the B049 switch (D9).
- D8 Overlays clear BEFORE the turn, together: B047 corner strokes
  fade to entry_start−0.15, coordinate bracket
  `[ size, history, speed, ? ]` fades entry_start−.75→−.13 (cut
  300.28→300.90), leaving the bare settled flower ~0.17–0.19 s
  before camera onset; neither overlay is cut at the beat boundary —
  src: handoff NEIGHBOURS overlay-clear; ending.py:131-133.
- D9 Hand-off out: hold, then voice, then picture — move+hold
  completes ~cut 307.97, B049 voice onsets 308.19, photo tile present
  by cut@308.5; sync the tile to neither exactly. The edge is a
  package switch: B049's void base has the centre dot inpainted OUT
  (r=23 mask), so the D7 dot layer carries OVER the B049 base or the
  handed-over point vanishes — src: handoff.out.sequence,
  NEIGHBOURS code-switch; B049.md:111. `computer/reveal.py` plays no
  part in B048 — src: PICTURE not-used row.
- D10 Music: the score-join jump inside this beat (+4.81 dB at film
  317.707, +4.18 dB after the B045–B049 chain) is fixed by the
  generic `music.gainKeys` bus ride, keys
  `[[313.7356,1.0],[314.618,0.7079],[321.6775,1.0]]` (−3.0 dB dip
  across the crossfade, recover over 2 bars), measured +1.90 dB PASS
  (≤3 dB); nothing baked, score asset untouched, player change is
  one generic line reusing `keyGain` — src: aud.music;
  jobs/ctx/5307.md RESULT/REVIEW/STAGE ENQUEUE (SKEL-FIX-MUSIC-B048:
  B049 landed first as staging batch `2cb34ade`, this package queued
  behind it 23:07 in the landed chain). EXECUTE S0 verifies the dip
  is present on the sz-next head: if landed, do NOT re-add keys or
  duplicate the player line; if not yet landed, land that package
  first, in chain order, before any B048 picture row. Either way,
  re-measure the join on the branch copy + ear check after landing;
  sibling MUSIC rows append keys, never a second player change.
  REVIEW 23:22 (PLAN-B048 reviewer): SKEL-FIX-MUSIC-B048 is no longer
  in hidden_files/stage/STAGE_QUEUE.jsonl (0 MUSIC entries) and the
  writer landed batches d241705 (23:11) and 5fd460d (23:16) on
  muse/sz-next after its 23:07 enqueue → treat the dip as LANDED; S0
  only confirms the root keys exist once. Its audio.js is head+patch
  (keeps `eng.setSpec` A/B timeline switch + `let dur`, adds one
  gainKeys line, blob dd94c75f) — EXECUTE must never copy audio-new.js
  over it or re-add the line — src: stage/LOG.md 23:11/23:16;
  jobs/ctx/5307.md:51-52.
- D11 Voice: Ravi skeleton (5.14 syll/s) plays while wording
  iterates. Clone `workshop/voice/entry.wav` (3.60 s, 24 kHz mono,
  text = cut line verbatim, words Let's .03 … way. 2.95–3.33) IS the
  cut take, unretimed — and at 17 syl / 2.68 s speech-only =
  **6.34 syll/s it is above the 4.8–5.4 band**, like the cut's 6.32:
  reference only, never shipped as-is, **never time-stretch**. At
  final wording only: slower clone re-take in band, swapped 1-for-1
  for the Ravi placeholder (same filename slot) — src:
  asset.voice-entry; aud.take/aud.pace. **voice48 trap:**
  `entry/voice48.wav` (6.12 s, older entry package) is a different,
  longer file — never substitute it for `entry.wav` without an
  ear/ASR check — src: asset.voice48-trap.

## §4 Execution rows (≤5 min each; one owner file each; film order)

Types: T = tool/check, A = asset, P = generic player ability,
J = JSON fragment/root, R1 = proxy render. All J rows on one fragment
run strictly sequentially; T/A/P rows run in parallel where deps allow.
Every row: why + ARC + source. Timings in OUR-clip word anchors;
cut seconds are parity reference only.

- **S0 (T)** Fetch sz-next head; verify skeleton voice/gaps (5.14,
  0.650), B049 chain seam, and D10 `gainKeys` presence; list which
  rows below are already satisfied. Why: never re-run a landed chain
  or duplicate the music player line. ARC-4→5. Src: §0; 5307/5308.
- **A1 (A)** Convert `mesh.npz` → player-loadable binary/glTF asset
  in staging assets, preserving 77 part names + glass mask; record
  sha256 + part list; keep `crt.blend` as source, unshipped. Why:
  the real 3D CRT+keyboard, addressable by part (D1/D2). ARC-4.
  Src: asset.crt-mesh, asset.proposed-mesh-layer.
- **A2 (A)** Copy `room-extension.jpg` (3400×1070) into staging
  assets; verify dimensions/md5 against intake. Why: the rightward
  room the turn reveals (D4). ARC-4. Src: asset.room-extension.
- **A3 (A)** Confirm B048 voice slot holds the Ravi placeholder take;
  do NOT copy `entry.wav` (too fast, D11) or `voice48.wav` (trap)
  into staging. Why: pace band + placeholder-until-final rule.
  ARC-4. Src: asset.voice-entry, asset.voice48-trap, aud.pace.
- **P1 (P)** Generic 3D mesh layer in the player: load A1 asset,
  per-part names + glass mask, JSON anchor/ahead/width/camera/
  lighting (D2 formula), contact-shadow blur, depth vs tabletop
  plate. No B048 constants in player code. Why: reusable ability,
  JSON decides (D2 PROPOSED). ARC-4→5. Src:
  asset.proposed-mesh-layer; entry.py:85-130.
- **P2 (P)** Generic portal/void layer: glass-mask alpha ramp,
  procedural void (gradient/fog/sheen/beam), centred dot with JSON
  radius/colour keys. Why: void/dot are computed, never plates (D6/
  D7). ARC-5 entry. Src: void_scene.py:9-38; entry.py:90,111-115.
- **J1 (J)** Entry state: first frame = B047 settled flower +
  bracket + corner strokes, registered exactly; 13-arrow flower
  state inherited, no reposition. Why: one continuous turn (D3/D8).
  ARC-4. Src: handoff.in.camera-registration.
- **J2 (J)** Overlay-clear keys: strokes out by entry_start−0.15,
  bracket fade entry_start−.75→−.13, bare flower held to onset.
  Why: question motive carried, stage cleared before the turn (D8).
  ARC-4. Src: handoff overlay-clear; ending.py:131-133.
- **J3 (J)** Camera keys: start at OUR "step" onset −0.10 s, 6.0 s
  Bézier (focal 1480, eye [0,2,0] → glass_mid+ahead·0.99 →
  glass_mid−ahead·0.09), travel smooth(p,0,.975), look
  smooth(p,0,.64), then 0.90 s hold. Why: Hadi's perfect single
  move (D3). ARC-4→5. Src: entry.py:12,17-18,33-42; timeline.py:27-29.
- **J4 (J)** Room + mesh placement: room-extension paste rect
  (tabletop into [:720,:1280]), world.json registration values,
  mesh anchor/ahead/width + lighting keys, contact shadow. The
  flat webps get NO keys in this beat. Why: CRT fixed in the
  workshop while the camera moves (D4/D5). ARC-4. Src:
  asset.room-extension, asset.registration-data,
  asset.computer-keyboard-webp-trap.
- **J5 (J)** Screen pulse: one glow pulse on the glass/screen part,
  peak = OUR "computer" stressed onset −0.02 s, single, ≥0.5 s from
  any neighbour pulse. Why: names the destination by ear+eye as it
  enters ( §2). ARC-4. Src: handoff.proposed.screen-pulse,
  aud.pulse_sync.
- **J6 (J)** Portal keys: alpha ramp smooth(p,.45,.80) through the
  glass mask (cut ref 303.73→305.83), full void when eye within .15
  of glass. Why: pass through the glass, no dissolve (D6). ARC-5.
  Src: entry.py:90,111-115.
- **J7 (J)** Void + dot keys: void progress smooth(p,.48,.98), dot
  centre (640,360), r 2.3→4.95, disk RGB (195,221,193), glow RGB
  (142,174,123), held through the 0.90 s hold. Why: one centred
  point in the dark volume (D7). ARC-5. Src: void_scene.py:29-38
  (cites :37/:38); beat_notes.py:24.
- **J8 (J)** Exit state frozen for B049: dot layer persists over the
  B049 void base (dot inpainted out there), no identity colours, no
  tile sync to hold-end or voice onset. Why: the handed-over point
  must not vanish (D9). ARC-5. Src: handoff code-switch/out.sequence.
- **R1 (R1)** Proxy render of B047-tail → B048 → B049-head with
  captions+header; 0.5 s ours|cut sheet, refusing missing frames.
  Why: parity evidence before VERIFY. ARC-4→5. Src: recipe §5.

Order: `S0 → (A1 ‖ A2 ‖ A3) → (P1 ‖ P2) → J1 → J2 → J3 → J4 → J5 →
J6 → J7 → J8 → R1 → VERIFY → Ravi phone+ear → live push`.
Music D10 lands/verifies inside S0, before J-rows touch the root.

## §5 Verification list (separate VERIFY agent; measured, not asserted)

- Same-second 0.5 s ours|cut sheet, word-aligned, cut 300.5–308.0;
  §1 six checks ≥90% pass, deliberate departures (pace/pulse) as pass.
- Camera: frame-diff proves one continuous move — no interior stop,
  no jump at J1 registration, map exits left / CRT enters right,
  glass crossing without dissolve; peak motion smooth (no pop).
- Mesh: 77 part names present in the shipped asset, glass mask
  matches intake, screen pulse lands on the glass part only; grep
  proves no `computer.webp`/`detached-keyboard.webp` key in B048.
- Portal/void/dot: alpha ramp sampled at p=.45/.80, full-void frame
  present, dot centre/radius/colour measured vs D7 (RGB within band).
- Audio by ear + scan: Ravi pace 5.14 unchanged, 0.32 s breath kept,
  pulse peak −40..0 ms vs "computer" onset, music join re-measured
  ≤3 dB with the D10 dip present exactly once, no SFX.
- Neighbours unchanged: B047 tail and B049 head frames pixel-diff 0
  outside the J8 dot layer; validator 0 errors; identity render
  (same frames twice, max diff 0); phone-width frames legible.

## §6 Open gaps (none blocks EXECUTE start; T0/S0 gates noted)

- OPEN-1 Anchor residual +0.31 s (flash-anchored entry take cut
  301.27 vs CLOCK.md 300.96): preserve ALL relative offsets
  (strokes entry_start−0.15, bracket −.75→−.13, turn "step"−0.10,
  hold 0.90 s) and re-anchor as one block to OUR clip onsets; never
  fix B047/B048/B049 absolute times independently — src:
  handoff.open.relative-offsets; B048.md GAPS OPEN-2.
- OPEN-2 B048/B049 picture boundary: narration ends 303.94, picture
  ~307.97; J8/D9 decide it on picture (settled dot), C pass still
  owed to measure dot-settle at 0.5 s — src: PROPOSED
  clock.picture-vs-narration; GAPS.
- OPEN-3 Mesh format (glTF vs compact binary) is P1's choice;
  constraint is fixed: 77 names + glass mask + JSON-driven pose/
  lighting survive conversion, verified in A1/P1 — src:
  asset.proposed-mesh-layer.
- OPEN-4 Final wording not locked: clone re-take (slower, in band)
  only then, 1-for-1 swap; `entry.wav` 6.34 syll/s never ships,
  `voice48.wav` never substitutes unchecked — src: D11.
- OPEN-5 No C### concept id for B048 yet (neighbours cite it via
  C001-005-5); CPT row owed — ceremony for this plan, does not block
  EXECUTE — src: B048.md CONCEPTS gap.
- OPEN-6 Music dip landed-state is verified at S0, not assumed:
  aud.music (23:10) still said "queued, not yet landed" while the
  23:07 stage enqueue put it in the landed chain behind B049 —
  branch copy + ear re-measure owed either way — src: D10; 5307.md.
  REVIEW 23:22: dequeued from STAGE_QUEUE (landed by 23:16 batch) —
  OPEN-6 reduces to the branch-copy re-measure + ear check only.

✅ Fixed: B048.md PICTURE called the room a "1280×720 pano" and older
rows listed the flat computer/keyboard webps as the beat's assets →
this plan fixes the room at measured 3400×1070 (D4) and forbids
dollying the webps, planning the 77-part mesh + generic mesh layer
instead (D1/D2/D5) (evidence: asset.room-extension PIL 3400×1070;
asset.computer-keyboard-webp-trap entry.py grep, no webp).
