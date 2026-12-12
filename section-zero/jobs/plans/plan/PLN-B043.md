# PLN-B043 — cutter close to houseboat on size, history, speed (ARC-4)

PLAN only. No scene JSON, asset or branch write in this job
(`json_writes=0`, `GitHub=0`). EXECUTE runs these rows later on
`muse/sz-next` (staging), one writer at a time; Ravi fast-forwards live
(`muse/section-zero-polish`) only after phone + ear check.
Sources: `CONTEXT_HUB.md` (23:06), `PLAN_READY_RECIPE.md`,
`context/B043.md` (plan_ready computed **yes**, score 1.0,
needed_missing [] — re-run this job), walkthrough step 5
(`context/HADI_WALKTHROUGH_20261211-1352.md:13`: "find another two that
are similar which we pick cutter and houseboat and then we start to
argue with their similarities"), `context/B042.md` HANDOFF/AUDIO
(ring tail), `context/b041-045.style.md`.

Narration (final_script wording): "This cutter patrols the coast. On
our map, it comes close to the houseboat in size, history, and speed."
Teaches C041-045-2: close on all three measured axes, purpose
(patrol) planted with no axis — sets up B044 (home) and B046 (fourth
number). ARC-4 (3D above tabletop, before stepping into the computer).

## §0 Starting state (READ FIRST)

- Cut: voice 274.10→280.32 (level-checked, −35 dB scan), 24 syllables
  counted word by word, speech-only 4.89 s, **pace 4.91 syl/s — inside
  band 4.8–5.4** (`context/B043.md` ## AUDIO, CTX-AUD-B043). Internal
  pauses ≥0.2 s: after coast/map/size/history, 1.33 s total. Gaps:
  before 0.56 s, after 0.65 s (measured; timeline.py design .47/.48
  superseded).
- Staging skeleton already landed (SKEL-FIX-B043, sz-next `7840c14`):
  beat start / voice node 286.666, speech end 291.510, **gap before
  0.650 s**, Ravi TTS pace 5.16 syl/s at the heuristic 25 syl = 4.96
  at the true 24 — in band either way. EXECUTE does **not** re-time,
  re-voice or re-gap B043; it replaces caption-on-black with picture
  under the existing voice node. Clone voice swaps in one-for-one only
  once wording is approved final; ChatGPT `cutter.wav` is reference
  only, never shipped.
- S0 (first EXECUTE row): fetch current `muse/sz-next` head, find the
  fragment actually holding beat B043 (SKEL-FIX used `b040-045.json`),
  diff against this plan — rows already satisfied by a parallel
  B041/B042 picture layer do not re-run. One writer per fragment;
  sequence after / merge with the B041–B042 vertical on the same
  fragment. Measure the staging Ravi take's word onsets (level scan,
  −35 dB fixed) for cutter / houseboat / size / history / speed
  before placing any pulse or highlight: all timings below anchor to
  **spoken words in our take**, never to cut absolute times and never
  to ASR onsets (ASR put "speed" 0.14 s early in the cut).
- Clock rule: node = film − 2.1333, cue = film; cut → film by voice
  start. Word anchors make most rows clock-independent; state both
  film time and JSON value on every J row.

## §1 BEFORE / target (effectiveness metric)

BEFORE: skeleton = voice + caption on black, picture parity 0%.
TARGET AFTER ≥90% of 0.5 s voice-aligned sample pairs matching the cut
on 6 checks: (1) camera pose = settled B036 pose, static; (2) 13
arrows present, pair green, non-pair dimmed; (3) cutter = arrow +
label only, no hull picture; (4) name-tag rule (below) holds;
(5) strip present/absent per §4 timing; (6) highlighted strip word =
spoken word. Documented deliberate departures (§3) count as pass;
undocumented ones fail. The cut is the floor (Hadi 2026-12-11 09:00):
at least equal in camera, look and 3D, defects not copied.

## §2 Census (stated, with numbers)

PACING gaps 0.6–1.2 s (staging before-gap 0.650 ✓; after-gap owed by
SKEL-FIX-B044, §6) · DENSITY ≤3–4 new/beat, ≥0.5 s apart (one new
object: the strip) · CLUTTER ≤4 at a glance, ≤6 labels in focus (pair
tags + strip; other 11 tags dimmed to 30%) · ATTENTION 1 idea (close
on the three numbers) · MOTION camera static (Hadi 10:14, fixed
camera, only assets animate), fades ≥0.4 s, no pops · SYNC pulse peak
−40..0 ms at stressed onset (use −20 ms), ≥0.5 s apart, never two at
once · LEGIBILITY strip 30 px NotoSans at 720p = cut size, never
below cut; phone check in §5 · MUSIC one continuous bed, bar-line
joins, ducking (our route), no SFX in this beat (shutter is
B033/B040 only).

## §3 Decisions (objective; auto-run; each cites its source)

1. **Base picture = settled selected flower, held.** 13 arrows
   (thirteen-arrow rule, ARC file: every local space = 13 arrows,
   labels 13 early), houseboat + cutter rays green, other rays dimmed
   to ~26% alpha, other tags to ~30%, book top-left, tray below,
   static camera. No re-entry, re-grow, re-frame or re-blend at the
   B043 boundary — the focus blend completed inside B042.
   **Plate: window-plate.png is the ONLY raster plate** (1280×720,
   908,059 B, md5 75b5a7dd…); `stage.jpg` is a trap (material.py bg,
   contributes 0 at lift=1) — never ship or key it under the flower.
   [REVIEW-5433 fix] Src: B043 ASSETS plates row; B047
   asset.stage-jpg-trap; PLN-B045 decision (stage.jpg trap).
   Src: `context/B043.md` visual[0], PICTURE base/camera rows;
   HANDOFF handoff.in.settled-selected-still; ending.py:11-12,120-121.
2. **Kill the B042 ring-tail bleed.** The cutter tip ring (pair.py
   start 7.35, tail to start+1.06) would run cut ~273.57→274.63,
   crossing into B043, and both rings trail the names they highlight
   (outside the −40..0 ms sync band). Decided: rings belong to B042,
   re-timed there onto the spoken names (houseboat ~272.30, cutter
   ~273.31 cut anchors), and **ring alpha = 0 at and after the B043
   beat start** — no ring, ring tail or re-fired trace in B043. This
   also settles the two-emphasis-recipes OPEN for B043's opening
   frame: flower green+dim base, no workshop trace re-fire.
   Src: `context/B042.md` HANDOFF handoff.ring_tail_crosses_out_edge
   + proposed_ring_sync, AUDIO aud.pulse_sync; B043 HANDOFF
   handoff.open.two-emphasis-recipes.
3. **Cutter is label-only — do not invent a hull asset.** Hull renders
   exist only for speedboat + houseboat (`hulls` loads names[:2],
   190 px wide); no cutter picture exists anywhere in workshop/.
   Cutter = green arrow + green name tag + leader line, exactly as
   the cut. Any EXECUTE row adding a cutter sprite/model fails
   review. Src: `context/B043.md` ASSETS hull row (CTX-ASSET-B043,
   stage_render.py:36-39, material.py:9).
4. **Name tags out while pictures are on screen** (Hadi 2026-12-11
   10:15, no duplicate words). Rule, applied per frame: a vessel
   whose hull picture is on screen carries **no name tag** that
   frame; the tag returns only when the picture leaves. In B043 no
   ceramic hull is on screen (hull enters in the B044 home window),
   so the green houseboat + cutter tags stay — cutter's tag must
   stay, it is label-only (decision 3). If the inherited base shows
   any hull sprite (e.g. speedboat/houseboat at ray tips), that
   vessel's tag is opacity 0 for exactly those frames. At the
   out-edge the houseboat tag goes out as the B044 hull comes in
   (E9), never both at once. Src: B042 hadi_direction[2]
   no-dup-names + conflicts[0]; B043 open_questions[0], PICTURE
   no-ceramic-hull row (ending.py:124-128).
5. **Strip = JSON text prims, never a baked sprite.** "[ size,
   history, speed ]", cream plate (238,231,209,246), outline
   (154,145,118), 49 px tall, at (132,562) on 1280×720, neutral word
   (58,65,57), highlighted word rust (149,70,32), slotless width
   322 px. Per-word prims keep highlight/pulse animatable and the
   B045/B046 `?` slot a later JSON change. Src: B043 visual[3],
   PICTURE strip plate row, ASSETS strip row (ending.py:34-48).
6. **Strip highlights are ON TIME — keep the recipe, anchor to our
   words.** Cue-base size 278.43 vs level onset 278.39 (+0.04 s),
   speed 280.13 vs 280.13 (0.00); the earlier "≤0.25 s late" was an
   ASR artefact. Envelope per word: rise tm−0.12→tm+0.11, hold,
   fall tm+0.28→tm+0.69 (tm = spoken onset in our take). Pulse peak
   −20 ms at the same onset, on the strip word only. Cut anchors
   for reference: size 278.39, history 279.12, speed 280.13 —
   spacing 0.73 / 1.01 s, ≥0.5 s ✓, one at a time ✓, each fall
   completes before the next onset. Src: B043 AUDIO aud.pulse_sync
   + strip-word runs; PICTURE strip timing (ending.py:52-57).
7. **Strip in/out anchors.** Fade in word(size)−0.46 → −0.05 (0.41 s,
   no pop, no rise — code has fade only; the old PLN-B041-045 rise
   is dropped). Fade out before B044: T['home'].start−0.53 → −0.05,
   fully gone 0.05 s before B044 voice; strip absent all of B044,
   its B045 return is not continuity. Src: B043 visual[2], HANDOFF
   handoff.out.strip-absent-all-B044 (ending.py:131-133).
8. **No keepsake cards, no demonstrate(), no corner() in B043.**
   Cards depart before the pair; arrow-move demo is B045+, axes
   return B046+. Frame = selected flower + strip only.
   Src: B043 ASSETS asset.no_cards_in_B043, PICTURE not-in-B043 row.
9. **Audio untouched except bed continuity.** Keep staging voice,
   gap 0.650, pace (decision §0); one continuous score bed with
   ducking, no sting/click at either boundary, no SFX. Do not copy
   ChatGPT's no-duck mix or designed .47/.48 gaps. Src: B043 AUDIO
   aud.music/aud.gaps, HANDOFF one-bed-no-edge-sfx.
10. **Richer motion, useful not messy** (Hadi Doc comment 2026-12-07
    on this beat): the strip + word highlights are the motion, plus
    one subtle pulse each on the cutter ray/tag at "cutter" and the
    houseboat ray/tag at "houseboat" (peak −20 ms, no rings, no
    camera move). Deliberate departure from the cut's pure hold,
    counts as pass in §1. Src: B043 ## HADI 2026-12-07 04:07;
    pulse rule (one per spoken mention, ≥0.5 s apart).
11. **Wording stays "history"** in narration and strip (final_script
    + cut). B057's "age" drift is flagged OPEN (§6), not silently
    harmonised here; any change is an ALT-ADD A/B, never a silent
    replace. Src: B043 CONCEPTS gap row, PICTURE age-vs-history
    conflict.

## §4 Execution rows (film order; ≤5 min each; one owner file each)

Types: T = tool/measure, A = asset, J = JSON fragment, R1 = proxy
render. All J rows on the B043 fragment run strictly sequentially,
one writer; T/A rows may run in parallel. Every row: why + ARC-4 +
source. `_why` on every touched JSON node; decisions in JSON/assets
only, generic player abilities only in the player.
[REVIEW-5433 fix] Every J row's EXECUTE report states film time AND
JSON value (node = film − 2.1333, cue = film) for each key, computed
from the E0 word anchors measured in our staging take (voice-b043
node span [286.666, 291.7745] at sz-next 7840c14) — never from cut
absolutes; a J row without both numbers fails review.

- **E0 (T) Starting-state + word anchors.** Fetch sz-next head, diff
  fragment vs §3 (skip satisfied rows), level-scan the staging Ravi
  take for cutter/houseboat/size/history/speed onsets, write anchors
  into the EXECUTE report. Why: timings anchor to our spoken words,
  not ASR/cut absolutes. ARC-4. Src: §0; B043 CLOCK voice-level row,
  AUDIO strip-word runs. Verify: anchors listed, pace re-checked
  24 syl in band, gap-before still 0.650.
- **E1 (J) In-edge settled base.** At beat start: 13-arrow selected
  flower held static, pair rays green, non-pair rays ~26% / tags
  ~30%, fixed settled camera, no cards, **ring alpha 0 from beat
  start on** (decision 2), no blend re-run. If the B041/B042 layer
  already landed this base, E1 is a verify-only no-op. Why: B043
  argues similarities on the already-picked pair; nothing re-enters.
  ARC-4. Src: decisions 1, 2, 8. Verify: frame at voice start vs
  cut 274.5 same-second sheet; ring-pixel check = 0 yellow-ring
  pixels in every B043 frame.
- **E2 (J) Name-tag rule + cutter label-only.** Pair tags green
  (houseboat (371,478), cutter (583,494) cut anchors, leader lines
  width 2); cutter gets arrow + tag only, no hull node anywhere;
  any vessel with a hull picture on screen gets tag opacity 0 for
  exactly those frames (decision 4). **Tag chips must be Noto Sans
  Regular** (cut namefont, flower/scene/style.py:4): the F3-A2 chips
  are NotoSans-Bold → if the inherited B041/B042 base still keys Bold
  chips, PLN-B041 A1 (re-render 13 chips Regular, 2× RGBA, sha256,
  re-measured boxes/leader ends) lands first; E2 never keys Bold.
  [REVIEW-5433 fix] Why: no duplicate words, and
  the cutter has no picture to show. ARC-4. Src: decisions 3, 4;
  B042 PICTURE tags row. Verify: per-frame census — no frame holds
  both a hull picture and its name tag; grep fragment: no cutter
  asset reference; chip manifest font = NotoSans-Regular.
- **E3 (J) "This cutter patrols the coast." hold + cutter pulse.**
  Picture holds; one subtle pulse on cutter ray/tag, peak −20 ms at
  measured "cutter" onset; nothing on "coast" (no on-screen object).
  Voice/caption nodes untouched (skeleton caption replaced by
  picture; review captions are proxy-only). Why: purpose planted
  while the eye stays on the pair. ARC-4. Src: decision 10; B043
  story[0]. Verify: pulse sync in −40..0 ms band; no camera motion
  (frame-diff outside pulse region ≈ 0).
- **E4 (A) Font asset — face DECIDED Noto Sans Regular (not Bold); only the
  file is OPEN, see §6.** Ship/embed Noto Sans Regular
  as a generic player font asset (licence checked) so strip/label
  widths match the cut; until it lands, measure fallback width drift
  and record it, never silently accept a different strip width.
  Why: strip + labels hard-code a system font path in ChatGPT's
  code; no font file ships in workshop/. ARC-4. Src: B043 ASSETS
  asset.font_gap OPEN (ending.py:34, stage_render.py:8-9). Verify:
  rendered "[ size, history, speed ]" width 322 px ±2 at 30 px.
- **E5 (J) Strip build (hidden) + houseboat pulse.** Build strip as
  JSON text prims per decision 5, opacity 0; pulse houseboat
  ray/tag at measured "houseboat" onset (peak −20 ms). Why: bracket
  beneath the pair shows the existing features (Hadi Doc visual
  note) without a baked sprite. ARC-4. Src: decisions 5, 10; B043
  PROPOSED hadi-direction strip placement. Verify: strip geometry/
  colours match decision 5 values exactly; still invisible before
  E6.
- **E6 (J) Strip fade-in.** Opacity 0→1 over word(size)−0.46 →
  −0.05. Why: bracket arrives just before the three numbers are
  named, no pop. ARC-4. Src: decision 7. Verify: 30 fps frame-diff
  across the fade — no single-frame step; fully in before "size".
- **E7 (J) Highlight "size".** Rust envelope rise tm−0.12→tm+0.11,
  hold, fall tm+0.28→tm+0.69; pulse peak −20 ms at tm (measured
  onset). Why: first measured axis lights as spoken. ARC-4. Src:
  decision 6. Verify: highlight word = spoken word on 0.5 s sheet;
  sync in band.
- **E8 (J) Highlight "history", then "speed".** Same envelope per
  word, one at a time, falls complete before next onset (cut
  spacing 0.73 / 1.01 s). Why: closeness argued number by number.
  ARC-4. Src: decision 6. Verify: as E7 per word; never two words
  rust at once.
- **E9 (J) Out-edge hand-off.** Strip holds to voice end, fades out
  T['home'].start−0.53 → −0.05 (gone before B044 voice, absent all
  B044); houseboat tag opacity → 0 as the B044 hull mixes in across
  "But the houseboat" (hull itself is B044's row, anchored to the
  houseboat word, not beat start). Why: strip-out/hull-in crossfade
  straddling the boundary is where purpose enters. ARC-4. Src:
  decisions 4, 7; B043 HANDOFF handoff.out rows (ending.py:125-133).
  Verify: no frame with strip + B044 voice, no frame with houseboat
  hull + houseboat tag.
- **E10 (J) Bed continuity check.** Continuous score under the beat,
  ducking under voice, bar-line joins, no SFX/sting at boundaries;
  voice node, gap and pace byte-unchanged from SKEL-FIX-B043. Why:
  one bed, nothing punctuates the argument. ARC-4. Src: decision 9.
  Verify: ears + waveform — voice once, music continuous, gap-before
  still 0.650 s.
- **R1 (R1) Proxy render + same-second sheet.** Render B042 tail →
  B044 head at review proxy settings with captions + header; sheet
  ours|cut every 0.5 s voice-aligned, refuse missing frames. Why:
  parity is measured, not asserted. ARC-4. Src: PLAN_READY_RECIPE
  §4–§5. Verify: §5 list handed to a separate VERIFY agent.

Order: `E0 ‖ E4 → (B041/B042 base on fragment, incl. PLN-B041 A1 Regular chips) → E1 → E2 → E3 → E5
→ E6 → E7 → E8 → E9 → E10 → R1 → VERIFY → Ravi phone/ear → live push`.

## §5 Verification list (separate VERIFY agent)

1. Parity ≥90% on the §1 six checks, 0.5 s voice-aligned sheet,
   missing frames refused.
2. Ring check: 0 ring pixels / ring alpha 0 in all B043 frames
   (B042 tail killed, decision 2).
3. Tag census: no frame with a hull picture + its name tag; cutter
   label-only, no cutter asset in fragment or assets/.
4. 13 arrows every frame; pair green; non-pair dim ~26%/30%;
   camera static (pose diff ≈ 0 across the beat).
5. Strip: geometry/colours = decision 5, width 322 px ±2 (E4 font),
   fade-in/out anchors per decision 7, highlight word = spoken word,
   pulse peaks −40..0 ms, ≥0.5 s apart, never two at once.
6. Phone 390 px frames: strip words + pair tags legible, contrast
   ≥3:1; if strip highlight is not readable on phone, report it —
   do not shrink or restyle silently (§6).
7. Validator 0 errors; identity render (same frames twice, max diff
   0); earlier beats unchanged (B042 frames diff 0 except its own
   ring re-time); ears: voice once, pace in band, gap 0.650, bed
   continuous, no SFX.

## §6 Open gaps (flagged; none blocks EXECUTE except as stated)

- **OPEN font-gap (E4):** no Noto Sans Regular ships in workshop/;
  player must ship/embed it or strip width (322 px) and label plates
  drift from the cut. Blocks exact-parity sign-off, not EXECUTE
  start; drift measured and recorded until closed.
  Src: B043 ASSETS asset.font_gap.
- **OPEN age vs history:** B043/B045 say "history", B057 says "age"
  (also computer transcript L19). Taste/wording — Hadi's call, via
  ALT-ADD A/B if changed; this plan builds "history" (decision 11).
- **OPEN strip-extinguish A/B:** PROPOSED extinguishing strip words
  size→history→speed during the out-fade vs the cut's uniform fade.
  Default = uniform cut fade (E9); extinguish only as an A/B variant
  Hadi reviews in bulk, never blocking.
  Src: B043 HANDOFF handoff.proposed.strip-extinguish.
- **OPEN C-pass confirmation:** strip appear/highlight timing and
  phone visibility of the word highlight still want a fresh 0.5 s
  full-res cut-frame check (EVENTS rows are code/clock-derived).
  VERIFY §5.1/§5.6 is that check on our render; cut-side C pass can
  run in parallel and only tightens anchors.
- **OPEN after-gap owed:** B043→B044 gap on staging ~4.02 s, owed by
  SKEL-FIX-B044 — B043 EXECUTE must not absorb or hide it; E9 anchors
  to B044's eventual voice start, re-checked after that fix lands.
  Src: B043 SKEL-FIX-B043 skel.gap-after-owed.
- **OPEN duplicate beat41.py:** workshop/ and pair/ copies are
  byte-identical; ending.py imports the workshop copy — decided for
  this plan: workshop copy authoritative. Flagged so a future drift
  is caught, not resolved here. Src: B043 PICTURE conflicts row.
- **CEREMONY (not blocking):** Hadi's 2026-12-07 recall question on
  the later size/history/speed line; final C### ids at CPT-MERGE;
  Noema B043 rows raw/unreviewed in beat file.

---
Written by PLAN-B043 (row 5433), 2026-12-11 23:10 EST. PLAN only:
json_writes=0, GitHub=0, one jobcommit enqueue at end.
