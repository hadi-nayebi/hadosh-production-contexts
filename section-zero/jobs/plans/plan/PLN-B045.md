# PLN-B045 — the three moves: size, history, speed (ARC-4)

PLAN only. No scene JSON, asset or branch write in this job
(`json_writes=0`, `GitHub=0`). EXECUTE runs these rows later on
`muse/sz-next` (staging), one writer at a time per fragment; Ravi
fast-forwards live (`muse/section-zero-polish`) only after phone + ear
check. Sources: `CONTEXT_HUB.md` (23:06), `PLAN_READY_RECIPE.md`,
`context/B045.md` (plan_ready computed **yes**, score 1.0,
needed_missing [] — re-run this job 23:11; ASSETS 23:08, AUDIO 23:09,
HANDOFF, CLOCK, PICTURE), walkthrough step 5
(`context/HADI_WALKTHROUGH_20261211-1352.md:13`: "find another two
that are similar which we pick cutter and houseboat and then we start
to argue with their similarities"), `context/b041-045.style.md`,
`context/reports/SKEL-FIX-B045.md`.

Narration: "Move it this way, and its size changes. This way changes
its history. Lift it, and its speed changes." Teaches C041-045-4:
one direction, one property — moving along each of the three axes
changes only its own value; none of them is purpose. Sets up B046
"we'd need a fourth number" (the plant stays tagged at B046, not
here). ARC-4 (3D above tabletop, before stepping into the computer).

## §0 Starting state (READ FIRST)

- Cut: voice 285.18→290.90 (−35 dB scan), 24 syllables counted word
  by word (9+8+7; SKEL heuristic 21 undercounts "changes" ×3),
  speech-only 4.34 s, **pace 5.53 syl/s — ABOVE band 4.8–5.4**
  (sensitivity: excluding the borderline 0.20 s pre-"speed" dip,
  5.29 in band; under the pause ≥0.2 s rule it counts and the cut
  delivery is fast). Internal pauses 0.66 / 0.52 / 0.20 s. Gaps:
  before 1.24 s (deliberate, §3.6), after 0.74 s.
  Src: `context/B045.md` ## AUDIO (CTX-AUD-B045), ## CLOCK.
- Staging skeleton: SKEL-FIX-B045 Ravi take (speed 160) 4.545 s,
  48 kHz mono s24, sha256 `b199f715…a4236a7`, voice node
  296.205→300.750 in the ready-to-land fragment, gap before 0.650 s.
  **Caveat (must not be lost): its true pace is 5.54 syl/s** (24 syl),
  0.14 over band — it only "passes" at the wrong 21-syl heuristic
  (4.84). No take passes both counts (bands disjoint). The speed-145
  alternate measured **5.28 syl/s true, in band — PROPOSED** (§3.2),
  not landed. EXECUTE does not silently re-voice; it builds picture
  under whichever take §3.2's decision leaves in place, anchored to
  that take's measured word onsets.
- S0 (first EXECUTE row): fetch current `muse/sz-next` head, find the
  fragment actually holding beat B045 (`b040-045.json` per SKEL-FIX),
  diff against this plan — rows already satisfied by the B041–B044
  picture layer do not re-run. One writer per fragment; sequence
  after / merge with the B041–B044 vertical. Measure the staging
  take's word onsets (level scan, −35 dB fixed) for move / this /
  size / this(2) / history / lift / speed before placing any gesture,
  highlight or pulse: all timings anchor to **spoken words in our
  take**, never to cut absolute times, never to ASR onsets (ASR put
  cut "Move" 0.35 s early, "lift" 0.12 s late, "speed" 0.21 s early).
- Clock rule: node = film − 2.1333, cue = film; cut → film by voice
  start. Word anchors make most rows clock-independent; state both
  film time and JSON value on every J row.

## §1 BEFORE / target (effectiveness metric)

BEFORE: skeleton = voice + caption on black, picture parity 0%.
TARGET AFTER ≥90% of 0.5 s voice-aligned sample pairs matching the
cut on 6 checks: (1) camera pose = settled flower pose, static;
(2) 13 arrows present, houseboat+cutter green, other 11 dimmed;
(3) hull image absent from voice start −0.12 on, boat image never
moves — only the houseboat arrow displaces; (4) bracket present
from voice −0.04, highlighted word = spoken feature word;
(5) arrow displacement axis matches the spoken word (size/history/
speed) with ghost dashed line + dot while displaced; (6) arrow home
and bracket all grey before B046 voice. Documented deliberate
departures (§3) count as pass; undocumented ones fail. The cut is
the floor (Hadi 2026-12-11 09:00): at least equal in camera, look
and 3D; defects (fast pace) not copied.

## §2 Census (stated, with numbers)

PACING gaps 0.6–1.2 s (staging before-gap 0.650 ✓; cut 1.24
deliberate-tagged or trimmed, §3.6; after-gap owed by SKEL-FIX-B046
chain) · DENSITY ≤3–4 new/beat, ≥0.5 s apart (one returning object:
the bracket; three gestures are one repeated idea) · CLUTTER ≤4 at
a glance, ≤6 labels in focus (pair tags + bracket; other 11 tags
dimmed) · ATTENTION 1 idea (only three moves exist) · MOTION camera
static (Hadi 10:14/10:21, cut's moves only), one smoothstep spline
per gesture, no interior stop, fades ≥0.4 s, no pops · SYNC pulse
peak −40..0 ms at stressed onset (use −20 ms), ≥0.5 s apart, never
two at once (feature onsets 2.15 / 1.82 s apart in cut ✓) ·
LEGIBILITY bracket 30 px NotoSans at 720p = cut size, never below
cut; phone check in §5 · MUSIC one continuous bed, bar-line joins,
ducking (our route; ChatGPT mix had none — not copied), no SFX in
this beat (shutter is B033/B040 only).

## §3 Decisions (objective; auto-run; each cites its source)

1. **Only the houseboat ARROW moves; the boat image never moves.**
   Held BA-B045 keys moving the hull image +x with teal trail are
   wrong and are rebuilt from `demonstrate()`: green mesh arrow
   (74,103,29) displaces, dashed ghost line (100,117,91) + dot
   (107,122,94) at the original tip, thin leader (89,107,70) to the
   tag, tag restamped teal. Cut wins (Hadi 09:00 floor, 10:21
   camera/motion = cut's). Src: `context/B045.md` conflicts[0],
   PICTURE gestures/ghost rows; workshop/ending.py:78-92.
2. **Pace: neither cut nor staging take is in band — fix by re-take,
   never time-stretch.** Cut 5.53, staging Ravi (speed 160) true
   5.54, both above 4.8–5.4. PROPOSED (ARC-4): adopt the measured
   speed-145 alternate (true 5.28, in band) as the Ravi placeholder,
   or re-take at final wording to speech-only 4.44–5.00 s; let the
   extra time eat the before-gap, keeping gesture returns on their
   sentence pauses. Until Hadi/ear decides, EXECUTE anchors to the
   take actually in staging and records its sha + true pace in the
   fragment `_why` — the 4.84 heuristic number must never be quoted
   as the pace. Src: B045 AUDIO aud.pace + aud.proposed_slower_take;
   SKEL-FIX-B045 caveat; PACING.md:16.
3. **Verify the Ravi take by sha/duration, never filename.** Two
   different files share `B045_ravi.wav`: F5 shell copy 908,824 B,
   6.310 s, md5 `a364f3c1…` (old, 1.77 s longer) vs SKEL-FIX/alt-wt
   copy 654,522 B, 4.545 s, 48 kHz s24, md5 `41ff1e19…`, sha256
   `b199f715…a4236a7` (re-verified in alt-wt this job). EXECUTE
   asserts sha256 + duration before anchoring; a mismatch stops the
   row — the old take must not silently return. Src: B045 ASSETS
   asset.ravi-two-versions.
4. **Clone take `moves.wav`: place by take ORIGIN, add no gaps
   inside it.** 6.310 s, 24 kHz mono, md5 `19ac50f7…`, sha256
   `4ea4daa4…69e0a`, exact cut wording, seed 8661 — but post-processed
   with **baked-in inserted silences 0.20 s at 2.31 + 0.31 s at
   3.83** (sentence boundaries, 6 ms feather) and 0.16 s pre-roll
   (origin 20.80 vs speech start 20.96 workshop time). Placing by
   speech start shrinks both neighbouring pauses by 0.16 s;
   re-adding designed gaps inside double-counts the pauses. Clone
   swaps in one-for-one only once wording is approved final (Ravi
   placeholder until then); ChatGPT take is reference, never shipped
   as Hadi voice before that. Its own pace 5.58 is also above band —
   §3.2's slower re-take applies at final wording. Src: B045 ASSETS
   asset.clone-take, HANDOFF handoff.audio.origin-preroll-gaps,
   AUDIO aud.take; workshop/voice/takes.json.
5. **Raster inventory: `window-plate.png` is the ONLY raster input;
   `stage.jpg` is a trap.** The flower is generated (13 mesh arrows
   + plaques over base(1)); at lift=1 base blends fully to the
   gridplate, so `stage.jpg` (material.py:44 bg) is **not in the
   B045 frame** and must not be imported. Only raster to copy into
   staging assets: `window-plate.png` 1280×720 RGB, 908,059 B, md5
   `75b5a7dd…` (material.py:46 newbg). Arrows/plaques/grid/bracket
   are JSON/player prims — never a baked flower frame. `mesh.npz`
   is CRT-entry only, not B045; `world.json` is registration data
   (eye/right/up/f=4047.93484/origin/points), copied as numbers into
   JSON, not shipped as an asset. Src: B045 ASSETS
   asset.flower-generated, asset.world-data, asset.missing-for-execute.
6. **Hull: reuse B044's copy already in staging; fade-out tail
   only.** `houseboat18.png` 420×280 RGBA, 128,589 B, md5
   `1ed7d018…` already exists at
   `alt-wt/system/scenes/assets/cut-parity/b036-040/houseboat18.png`
   (identical to intake; verified this job) — do **not** copy a
   second hull. In B045 it appears only in the pre-line fade-out:
   mix `1−s(t, voice−0.70, voice−0.12)`, fully gone 0.12 s before
   "Move", then a 0.08 s clean selected-plate hold, then bracket
   fades in over the first word — never overlap hull-out with
   bracket-in. The 1.24 s cut before-gap is deliberate (this
   sequencing); tag it deliberate in JSON `_why` per PACING rule 6
   or trim to ≤1.2 s — staging's 0.650 s gap must still fit the
   0.70 s hull fade, so EXECUTE either starts the fade inside
   B044's tail (continuous unit, §3.8) or records the compression.
   Src: B045 ASSETS asset.hull-exit-only + asset.missing-for-execute
   (review correction 23:10), HANDOFF handoff.in.hull-out-clean-hold,
   AUDIO aud.gaps_deliberate_vs_defect; ending.py:125-133.
7. **Font: NotoSans-Regular wins; Bold chips are a look
   substitution, rejected for parity.** Cut plaques (art.py:14,
   Regular 28, 3× supersampled) and bracket (ending.py strip(),
   Regular 30) are Regular teal/grey; our F3-A2 chips
   (chip_houseboat_green / chip_cutter_green) are NotoSans-**Bold**
   2×. Decided: bracket and plaques are JSON text prims in
   NotoSans-Regular at cut sizes/colours (bracket 322×49 px at
   x=132,y=562 in 1280×720, cream (238,231,209,246), outline
   (154,145,118), words (58,65,57), highlight rust (149,70,32));
   Bold chips are not used in B045. If a later beat wants chips,
   re-render them Regular first — weight change is a deliberate
   departure needing its own decision, never silent. Text prims
   (not 4 baked bracket sprites) keep B046's slot opening
   (322→350 px) and highlight envelopes editable in JSON.
   Src: B045 ASSETS asset.chips-vs-plaque, asset.player-drawn,
   asset.proposed-bracket-prim; style sheet strip rows.
8. **One continuous unit across both edges.** B044-end → B045 →
   B046-start share one registered flower plate + bracket visibility
   envelope + demonstrate state; beats slice only narration/
   captions. Bracket is absent through B044 (gone by B044 voice
   start) and re-introduced at B045 voice−0.04 — do not hold it
   through B044 to "save" the fade. At the out-edge the speed
   gesture is home 0.22 s after voice end / 0.46 s before B046
   voice, bracket all grey by voice end; B046 opens the fourth
   slot in the same bracket — no state reset at B046. One
   origin/projection for plate, ghost and redrawn arrow
   (a[2]=2.20977 = flower origin z at lift 1) or every gesture
   start/end pops. Src: B045 HANDOFF (all rows); ending.py:69-92,
   115-136.
9. **Pulses: one per feature word — size, history, speed — on the
   bracket word, peak at onset −20 ms.** The cut's rust highlight
   envelope (rise tm−0.12→tm+0.11, fall tm+0.28→tm+0.69) is the
   floor and stays; the pulse (Hadi 2026-12-10: pulse what the
   narration names, peak at stressed onset, ≥0.5 s apart, never
   two at once) rides the same bracket word so emphasis lands on
   the word being spoken, while the arrow gesture arrives at
   feature word +0.08 (cut recipe). No second pulse on the arrow,
   tag or hull in the same instant; no pulse on "move/this/lift"
   (invitation words launch gestures, they are not the named
   property). Anchors from our take's measured onsets (cut
   reference: size 286.40, history 288.55, speed 290.37).
   Src: B045 AUDIO aud.pulse_sync, PICTURE bracket rows;
   ending.py:48-66; SKEL-FIX-B045 PROPOSED pulse row.

## §4 Execution rows (≤5 min each; one owner file each; film order)

Types: T = tool/check, A = asset, J = JSON fragment, R1 = proxy
render. All J rows on one fragment run strictly sequentially; T/A
rows run in parallel. Every row: why + ARC + source. Relative times
are to our take's voice start / measured word onsets (S0).

- **T0 — staging census.** Fetch sz-next head, locate B045 fragment
  + voice node, diff vs this plan, list rows already satisfied by
  B041–B044 layer. Why: no double-build, one writer. ARC-4.
  Src: §0 S0; recipe §4.
- **T1 — take identity + word onsets.** Assert staging
  `B045_ravi.wav` sha256 `b199f715…a4236a7` / 4.545 s (stop on the
  6.310 s F5 copy); level-scan (−35 dB) onsets for move/this/size/
  this(2)/history/lift/speed; record true pace (24 syl) in `_why`.
  Why: every gesture/pulse anchors here; filename lies. ARC-4.
  Src: §3.2, §3.3; B045 ASSETS/AUDIO.
- **A1 — copy `window-plate.png` into staging assets** (md5
  `75b5a7dd…` asserted); explicitly do **not** copy `stage.jpg`,
  `mesh.npz`, a second hull, or `moves.wav` (clone only at final
  wording, §3.4). Why: only raster the frame needs. ARC-4.
  Src: §3.5, §3.6; B045 ASSETS.
- **J1 — base plate held.** Selected flower: 13 arrows, houseboat+
  cutter green full strength, other 11 dimmed to 0.45, static
  camera, window-plate + computed grid, registration numbers from
  `world.json` in JSON. No re-entry/re-grow at beat start. Why:
  seamless B044→B045 edge, delta=0 at launch. ARC-4.
  Src: §3.8; B045 HANDOFF handoff.in.seamless-selected-plate.
- **J2 — hull fade-out tail.** Reused B044 `houseboat18.png`, mix
  `1−s(t, voice−0.70, voice−0.12)`, gone before "Move"; tag
  invisible while hull on screen (no duplicate words), teal tag
  after. Why: cut sequencing + clean-plate hold. ARC-4.
  Src: §3.6; ending.py:125-129.
- **J3 — bracket in.** JSON text prim `[ size, history, speed ]`,
  Regular 30, 322×49 at x=132,y=562 (1280×720 frame), cream plate,
  fade voice−0.04→voice+0.42. Why: re-introduced, not held through
  B044. ARC-4. Src: §3.7, §3.8; ending.py:36-66,131-132.
- **J4 — size gesture.** Launch at "move" onset, arrive size+0.08,
  amp 0.52 axis 0, smoothstep, hold, return by next launch−0.01;
  ghost dashed line + dot + leader + teal tag while displaced;
  bracket "size" rust envelope + pulse peak size−0.02. Why: first
  of the three moves; purpose has no axis. ARC-4.
  Src: §3.1, §3.9; ending.py:78-92.
- **J5 — history gesture.** Launch at second "this", arrive
  history+0.08, amp 0.52 axis 1, return by "lift" launch−0.01;
  ghost set as J4; bracket "history" rust + pulse peak
  history−0.02. Why: second move, same recipe, returns home.
  ARC-4. Src: §3.1, §3.9; ending.py:78-92. (Bracket word stays
  "history" — no age rename leak, Noema n-083 noted in B045.md.)
- **J6 — speed gesture.** Launch at "lift", arrive speed+0.08,
  amp 0.43 axis 2 (up), return by voice_end+0.23 (home before B046
  voice); bracket "speed" rust + pulse peak speed−0.02, all grey
  by voice end. Why: third move exhausts the space → B046 fourth
  number. ARC-4. Src: §3.1, §3.8, §3.9; ending.py:83-88.
- **J7 — music + gaps.** Continuous bed under beat, ducking, no
  SFX; before-gap deliberate-tagged or ≤1.2 s (§3.6), after-gap
  left to B046 chain; if clone ever swaps in, place by origin with
  baked silences intact (§3.4). Why: pacing/music census. ARC-4.
  Src: §2; B045 AUDIO aud.music_duck, aud.gaps.
- **R1 — proxy render** of B044-tail→B045→B046-head (continuous
  unit) with captions + header, ≤2 min iteration rule. Why: verify
  edges, not just the beat. ARC-4. Src: recipe §5; AGENTS review
  rules.

Order: `T0 ‖ T1 ‖ A1 → (B041–B044 picture layer) → J1 → J2 → J3 →
J4 → J5 → J6 → J7 → R1 → VERIFY → Ravi phone/ear → live push`.

## §5 Verification list (separate VERIFY agent)

- Same-second sheet ours|cut every 0.5 s, voice-aligned; parity
  ≥90% on §1 six checks; sheet refuses missing frames.
- Edges: hull gone by voice−0.12, 0.08 s clean hold, bracket in
  over "Move"; arrow home + bracket grey before B046; no pop at
  gesture start/end (one origin/projection).
- Motion: three smoothstep gestures, amps 0.52/0.52/0.43, arrive
  feature+0.08, returns before next launch; boat image never moves;
  camera static.
- Sync: pulses size/history/speed peak −40..0 ms at measured
  onsets, ≥0.5 s apart, one at a time; rust envelopes match §3.9.
- Assets/fonts: window-plate md5 asserted, no stage.jpg/mesh.npz/
  second hull in fragment; bracket+plaques NotoSans-Regular, no
  Bold chips; Ravi take sha256/duration asserted, true pace quoted.
- Phone 390 px frames, bracket legible; validator 0 errors;
  identity render match; ears: voice + continuous ducked music,
  no stray effects. Earlier beats unchanged (B044 frames diff 0
  outside the shared tail).

## §6 Open gaps

None blocks EXECUTE. Recorded, not blocking: (a) speed-145 adoption
vs speed-160 staging take — ear/Hadi decision, PROPOSED §3.2,
EXECUTE anchors to whichever is in staging and says so; (b) clone
re-take at final wording (pace + origin placement, §3.4); (c) exact
axis-0/1/2 projection mapping is inherited from the B041–B044
flower layer (world.json registration) — if that layer's mapping
differs, J4–J6 follow it, not a B045-local remap; (d) C-pass frame
confirmation of EVENTS rows still owed (cut frames partly derived
from ending-cues) — VERIFY sheet closes it.

---
Written by PLAN-B045 (row 5436), 2026-12-11 23:11 EST.
json_writes=0, GitHub=0.
