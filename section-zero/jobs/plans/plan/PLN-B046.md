# PLN-B046 — PLAN: open the fourth slot

Job PLAN-B046 (row 5435), 2026-12-11 23:11 EST. PLAN ONLY: `json_writes=0`,
GitHub=0 (one jobcommit enqueue at end, explicit `--files`).
Beat B046 `plan_ready: yes` (`context/B046.md` front matter, updated 23:09;
no `## STATE` section — gate cleared on CLOCK/EVENTS/PICTURE/CONCEPTS/HADI/
HANDOFF/ASSETS/AUDIO + style citation, so this plan condenses those directly).
ARC-4 (3D above tabletop) throughout; teaches C046-050-1 (purpose needs its
own direction — a fourth number), sets up B047 (C046-050-2, no perpendicular
direction left) and B048 entry. Narration: "To give purpose a direction of
its own, we'd need a fourth number." (17 syllables, manual recount).
Supersedes the B046 rows of `plan/PLN-B044-047-v2.md` §3.12 / A2 / J-rows
where they conflict below (slot timing anchor, strip colours, pace/gaps);
its B044/B045/B047 rows are untouched.

## §0 Starting state (READ FIRST)

- **Live:** B046 is NOT live (live ends B035/B039 film 278.907; B046.md
  STABLE). EXECUTE works on staging `muse/sz-next` only, serialized, one
  writer per fragment (`b046-050.json`); Ravi fast-forwards live after
  phone+ear check (CONTEXT_HUB branch model). No per-beat branch.
- **Staging skeleton:** caption-on-black only, Ravi placeholder take
  `placeholder-ravi/B046_ravi.wav` + `skeleton/captions/B046.png`, no picture
  layer yet (ASSETS asset.skeleton-in-staging). SKEL-FIX-B046 (local,
  ready-to-land chain [B045, B046]): pace **5.07 syl/s** (17 syl / 3.354 s,
  band 4.8–5.4), gap B045→B046 **0.650 s**, voice onset film 301.399583 in
  that chain. T0 re-reads the landed sz-next head and re-measures; numbers
  here are anchors, not assumptions — if the chain landed differently,
  word-relative keys below still hold.
- **Inherited picture (dependency):** B046 changes *one slot key* on the
  settled 13-ray flower + bracket B045 hands in — same `endframe()`, identity
  hand-off both edges, no scene cut, no re-frame, no restyle at the
  collection boundary 291.633 (HANDOFF NEIGHBOURS + collection-boundary row).
  If the B041–B045 picture LAYER has not landed when EXECUTE claims, J-rows
  wait; EXECUTE never re-grows or re-frames the flower at B046.
- **Clock rule:** every event placed by word time on *our placed Ravi clip*,
  never a global cut→film offset and never cut/cue onsets. Notation:
  **V** = our "To" onset, **F** = our *heard* "fourth" onset, both measured
  on the placed clip waveform (−35 dB, 10 ms RMS). Cut references (level
  scan, AUDIO): voice 291.64→294.74, "fourth" heard 294.14–294.32,
  "number." 294.41–294.74, one internal pause 293.30→293.63 (0.33 s).
  JSON keys state [F] film or [N] node (= film − 2.1333) per track type;
  EXECUTE dumps the tag per key in T0.

## §1 BEFORE / target (effectiveness metric)

Parity = share of 0.5 s sample pairs (cut 291.633…295.433 ↔ word-aligned
film times) matching the cut on 6 checks: (1) camera fixed/settled pose,
(2) 13 rays + 13 labels present, houseboat+cutter selected, rest dimmed,
(3) bracket state (closed `[ size, history, speed ]` → sliding → open
`[ size, history, speed, ? ]`), (4) left field of bracket pixel-stable,
only right edge moves, (5) no highlight alive in bracket, (6) nothing else
moves (freeze outside the slot window). Deliberate departures decided in
§3 (pace, slot re-key, Regular cap-34 strip) count as pass.
**BEFORE:** skeleton caption-on-black = 0/8 slots (picture absent).
**TARGET AFTER:** ≥90% = **8/8 slots**, validator 0 errors, sync census
clean. Anything less does not push toward live.

## §2 Census (stated, with numbers)

- PACING: cut pace **6.14 syl/s** (17 / 2.77 s speech-only) is ABOVE band
  4.8–5.4 — a cut defect, never copied or retimed (AUDIO aud.pace).
  Staging Ravi take **5.07 syl/s stands** untouched. Cut gaps 0.74 s in /
  0.71 s out are deliberate (designed .69/.65), inside 0.6–1.2; our gap-in
  0.650 s landed by SKEL-FIX chain, gap-out is B047 placement's job —
  B046 moves no voice, never tightens either gap.
- DENSITY: 1 new element (`?` slot); 1 grouped event in the beat. ✓
- CLUTTER: 13 rays + 13 labels at entry — THIRTEEN-ARROW rule (ARC-4,
  labels 13 early) outranks ≤6-label cap; 11 dimmed, 2 selected + bracket
  full-strength = within cap in effect.
- ATTENTION: 1 idea — purpose needs a fourth number (C046-050-1).
- MOTION: camera 0; one smoothstep slot slide F−0.15→F+0.32, no interior
  stop, no pop, no linear move; freeze everywhere else (EVENTS measured
  0 px change outside 294.133–294.633 in cut).
- SYNC: slot reveal is the cue for "fourth" — anticipation −0.15 s,
  complete F+0.32, `?` visible mid-slide; no second pulse on the same
  mention (see D6). One cue per mention, ≥0.5 s from any neighbour pulse.
- LEGIBILITY: strip cap **34 px @720p** (floor 27, target 34); cut
  Regular 30 px cap ≈22 px is below floor — deliberate departure (D4).
  Contrast ≥4.5:1 re-measured on rebuilt strip (A1).
- TRANSITIONS: slot slide 0.47 s smoothstep; no fades in/out inside B046
  (bracket vis=1 whole beat; fade-out belongs to B047→B048 edge).
- MUSIC: no voice retime → no `music_fill.py` re-run from B046; continuous
  bar-line score with ducking, never ChatGPT's unducked bed (aud.music).
  No SFX (shutter is B033/B040 only).

## §3 Decisions (objective; cite the clause; auto-run)

- **D1 Cut is the floor, defects are not.** Replicate: static settled
  flower, bracket closed→open at right edge only, rust `?`, held silence
  after "number.". Do NOT copy: 6.14 syl/s pace (D2), slot keyed ahead of
  the heard word (D3), sub-legibility strip size (D4), BGR-swapped colours
  (D5). (Hadi 2026-12-11 09:00 cut-floor; never copy objectively wrong.)
- **D2 Pace: staging 5.07 stands.** Cut take `fourth.wav` (6.14–6.18 syl/s,
  unretimed in cut) is reference only, never shipped and never time-stretched.
  Ravi placeholder stays while wording iterates; clone swaps one-for-one
  only after Hadi finalises wording (voice rule 2026-12-11). Internal
  0.33 s pause after "own," is NOT in the staging take (SKEL-FIX-B046: no silence ≥0.2 s; review re-scan −35 dB found none ≥0.1 s) — aud.proposed.slow-question adopted for pace only [REVIEW fix]:
  do not manufacture a pause by editing).
- **D3 Slot re-keyed to the heard "fourth".** Cut/code key
  `slot=smoothstep(word('fourth')−0.15, +0.32)` off the *cue* time
  (take 2.48 → cut 293.95) while the word is *heard* at 294.14, so the `?`
  slides in ~0.34 s before "fourth" is heard (aud.slot_sync; EVENTS `?`
  already visible 294.133). Decision: same shape, re-anchored —
  **slot 0→1 smoothstep F−0.15 → F+0.32** on our clip, F = heard onset
  measured in T0. `?` inked/visible mid-slide, complete by F+0.32, held
  through B047. Never copy cue 2.48.
- **D4 Bracket: REBUILD the strip sprite; player text rejected.**
  Trap: our F3-A2 `tag_shs.png`/`tag_shsq.png` are 2×, **NotoSans-Bold**,
  cap 34 (575×75 / 623.5×75 @720p) vs cut **NotoSans-Regular 30 px**,
  card ≈320×47 closed → 348 open (ASSETS asset.bracket-scale-trap);
  dropping them in as-is overshoots ~1.8× width with the wrong weight and
  wrong palette. Player-text route (generic text prim + font embed) was
  considered and rejected for this beat: it needs new generic player
  capability + NotoSans-Regular embed to reproduce what the sprite family
  already does for B043/B045, and at cut size it fails legibility anyway.
  Decision: rebuild one registered strip family in **Noto Sans Regular,
  cap 34 px @720p** (legibility target; deliberate departure from cut
  30 px, counts as pass §1), closed + open states on one canvas, left
  field byte-identical between states. Same family B043/B045 use — B046
  adds only the slot-4 state, never a second strip design. The Regular
  family must already be on screen at B045 exit (keyed from B043; if a
  sibling layer landed Bold/other, re-key it there first) — never swap
  weight/size at the B046 entry, which would break the identity
  hand-off (§5.5). Anchor = B045-exit left edge + baseline, recorded in
  T0; A1 manifest states the cap-34 canvas boxes. [REVIEW fix]
- **D5 Colours: `strip()` tuples are RGB as written — do NOT BGR-swap.**
  `strip()` draws with PIL `ImageDraw` RGB fills, converted RGBA2BGRA only
  for OpenCV compositing, so displayed colour = tuple as written
  (ASSETS asset.colour-trap; PLN-B044-047-v2 review fix). Key exactly:
  fill **(238,231,209,246)**, outline **(154,145,118)**, words
  **(58,65,57)**, brackets **(68,75,66)**, rust `?`/highlight
  **(147,67,30)**; the B045 word highlight is a distinct **(149,70,32)** (ending.py:38), never keyed in B046 [REVIEW fix]. The swapped values in B046.md PICTURE rows
  ((57,65,58), (30,67,147)) are wrong and must not reach JSON/assets.
  (Cv2 prims elsewhere — leader, corner — are BGR in code; that rule does
  not apply to `strip()`.)
- **D6 Two-part reveal, no crossfade, no extra pulse.** PROPOSED
  asset.proposed-clip-reveal adopted as the code actually does it
  (ending.py:60–67 `coords()`): stable left field of the open strip +
  the right-edge segment (24 px at cut scale, scaled with the strip,
  carrying `]` and the rounded corner) displaced by slot 0→1, so the
  left field stays pixel-stable, the closing bracket slides instead of
  being clipped off, and the `?` inks in mid-slide (cut 294.133).
  A single clip/mask of the whole open sprite is NOT equivalent (it
  truncates `]`/corner mid-slide) and is rejected, as is crossfading
  closed→open sprites, which would move/ghost every label. Player
  implementation may be a segment sprite or a two-region clip — T0
  picks whichever generic prim exists; shape above is fixed either
  way. [REVIEW fix] The slot opening IS the cue for
  "fourth number"; no additional scale pulse on "purpose"/"fourth"
  (one cue per mention; SKEL-FIX PROPOSED pulse superseded by D3+D6).
- **D7 Flower is generated, never a baked frame.** Base =
  `flower(1068)` over stage/window plates, arrows/labels drawn from
  `world.json` eye/origin/points (f=4047.93484) (ASSETS
  asset.flower-generated). EXECUTE keys those numbers as JSON prims +
  the two plates (or our B036–B045 equivalents if already landed);
  13 arrows + 13 labels (lettering NotoSans-Regular 26 in code; our
  chips per B042 D4), hull stamps names[:2] only, reused from
  B041–B045 — B046 introduces no new hull/model asset. A baked flower
  still is a shortcut and fails VERIFY.
- **D8 One continuous state B045→B046→B047.** Settled flower + bracket
  with a single slot key 0→1 on "fourth"; B045 hands in closed branch,
  B047 receives open branch permanently (HANDOFF slot-state row).
  No highlight key crosses either edge (highlight exists only inside
  B045 word windows, extinguished by construction). Held silence after
  "number." stays empty — no motion fills it. Walkthrough step 6
  ("step inside the computer", B046–B048) does NOT move the entry into
  B046: picture is static tray slot here, camera turn starts B048
  (HANDOFF/doc_walkthrough_conflict resolved by cut+code; entry is
  B047–B048's, B046 only poses the question the entry answers).
- **D9 Voice/caption/music untouched.** Keep staging Ravi take + gap-in
  exactly; skeleton caption-on-black replaced by picture (review proxies
  burn captions, final does not); score continuous, no SFX (§2).

## §4 Execution rows — atomic, film order (each ≤5 min; one owner file)

Pre-steps T0/A1 run first (parallel); J1→J4 then run in film order on
`b046-050.json`, strictly sequential, one writer. Every row: why · ARC-4 ·
source. All J rows carry `_why` in JSON and a [F]/[N] clock tag per key.

| # | type | step (film order) | why | source |
|---|---|---|---|---|
| T0 | T | Gate measurements, no writes: (a) dump landed sz-next `b046-050.json` B046 keys + clock tags; confirm B041–B045 picture layer + SKEL-FIX chain landed (else J-rows wait, §0); (b) measure V and heard F ("fourth" onset) on placed Ravi clip, −35 dB waveform; confirm pace 5.07 / gap-in; (c) confirm which generic prim (segment sprite / two-region clip) implements D6 two-part reveal; record B045-exit strip anchor + weight/size on screen | every key anchors to measured heard words, not cue/ASR/offset; D6 implementation + strip anchor decided before any write | B046.md AUDIO/HANDOFF/ASSETS; D3/D6 gates |
| A1 | A | Rebuild strip family: Noto Sans **Regular**, cap 34 @720p, closed `[ size, history, speed ]` + open `[ size, history, speed, ? ]` on one registered canvas, left field byte-identical, colours D5 exactly (RGB as written), 2× RGBA + manifest sha256 + measured boxes; contrast ≥4.5 | kills Bold/2×/palette trap; legibility floor; one family with B043/B045 | ending.py:34–47 strip(); ASSETS asset.bracket-scale-trap + asset.colour-trap; D4/D5 |
| J1 | J | Entry state at beat start (before V): inherited settled flower (world.json prims + plates, D7) + 13 rays/labels, houseboat+cutter selected, 11 dimmed, bracket closed vis=1, no highlight, skeleton caption/black removed, voice clip untouched | B046 opens on B045's settled picture by identity; slot is the only change | HANDOFF NEIGHBOURS B045>B046; D7/D8/D9 |
| J2 | J | Hold freeze V → F−0.15: nothing moves (camera, flower, labels, bracket all static) through "…we'd need a" | stillness makes the slot opening the event; cut measured 0 px change here | EVENTS freeze 292.133–293.633; D1/D8 |
| J3 | J | Slot reveal F−0.15 → F+0.32: slot smoothstep 0→1, D6 two-part reveal (stable left field + sliding right-edge segment with `]`) widens card by `?` slot width, left edge/field fixed, rust `?` (147,67,30) visible mid-slide, complete F+0.32 | purpose gets its slot as "fourth" is heard, not 0.34 s before it | ending.py:50,60–67; AUDIO aud.slot_sync; EVENTS 294.133/294.633; D3/D6 |
| J4 | J | Hold open state to beat end and across B047 edge: `[ size, history, speed, ? ]` held, no reset, no highlight, nothing keyed in B047 window; record V/F + end-state values in EXECUTE report for B047 | question lands in held silence; B047 inherits open branch | HANDOFF B046>B047 + voice-gap-out; D8 |
| R1 | R1 | Proxy render B045-end→B047-start window (review.py, captions+header burned, ≤2 min) + 0.5 s ours\|cut sheet | prove it on the real thing before VERIFY/live | recipe §5; review-proxy rule |

Order: `T0 ‖ A1 → (B041–B045 picture + SKEL-FIX chain landed) → J1 → J2 → J3 → J4 → R1 → VERIFY → Ravi phone/ear → live fast-forward (batch)`.

## §5 Verification list (separate VERIFY agent)

1. Same-second sheet 0.5 s, 8 slots (§1 checks 1–6): **8/8**; deliberate
   departures (5.07 pace, F-anchored slot, Regular cap-34) marked pass,
   undocumented = fail.
2. Slot sync: reveal start F−0.15±0.05, complete F+0.32±0.05 against
   waveform heard onset (not cue/ASR); `?` visible mid-slide frame;
   exactly 1 cue event in B046, no pulse pixels elsewhere.
3. Left-field stability: frame diff outside right-edge clip region = 0 px
   through J3; card left edge fixed, width gain = `?` slot width only;
   no crossfade ghosting of size/history/speed.
4. Colours sampled from render: fill/words/brackets/`?` = D5 RGB values
   ±6 per channel (a BGR-swapped `?` (30,67,147) is an automatic fail);
   strip Regular, cap 34±1 px, contrast ≥4.5 (A1 manifest).
5. Flower/camera: 13 rays + 13 labels every frame, tips = inherited
   world.json pins, camera pose identical entry→exit and to B045 exit /
   B047 entry (<2 px jump); no baked-still flower (prims in JSON).
6. Freeze: 0 px change outside slot window at 0.1 s diff; no highlight
   alive at any B046 frame; held silence after "number." empty.
7. Audio ears: Ravi take unchanged (pace 5.07, gap-in as landed),
   continuous score with ducking, no SFX, no clone/ghost voice.
8. Validator 0 errors; identity render (same frames twice, max diff 0);
   censuses §2 run for real, 0 defects or each named with its exception.
9. Phone frames 412×915 at V, F−0.15, mid-slide, F+0.32, beat end:
   bracket + `?` readable, selected pair readable, dimmed labels present.

## §6 Open gaps (none blocks writing this plan; T0 gates EXECUTE)

- **OPEN-1 (T0 gate):** which generic prim implements D6 two-part
  reveal (segment sprite vs two-region clip) — decided in T0, before
  J3; single-sprite clip and crossfade are never fallbacks.
- **OPEN-2 (dependency):** B041–B045 picture LAYER + SKEL-FIX [B045,B046]
  chain landing on sz-next — J-rows wait (§0); B046 keys slot/ratios,
  never absolute flower values that would fight the sibling layer.
- **OPEN-3 (not B046):** wording final/clone swap (`fourth.wav` held);
  B047 gap-out placement; Beat-42.pdf still unread (QC ref only, cut+code
  already agree); strip plate colour vs blended cut pixel (style sheet
  ⚠) — A1 keys code RGB, VERIFY samples render, T0 notes delta if >10/255.
- No taste question is left as a fork inside this plan; D1–D9 are
  objective (cut/code/standards-cited) and auto-run.

Sources read: CONTEXT_HUB.md · PLAN_READY_RECIPE.md §4 · context/B046.md
(CLOCK/EVENTS/PICTURE/CONCEPTS/HADI/HANDOFF/ASSETS/AUDIO; no STATE) ·
HADI_WALKTHROUGH step 6 (B046–B048, entry resolved to B047–B048) ·
context/b046-050.style.md · plan/PLN-B044-047-v2.md §3.12/A2 (superseded
above) · context/reports/SKEL-FIX-B046.md (pace 5.07, gap 0.650).
