# Unit 3–6 rollout review briefs (prepared before renders land)

Prepared 2026-12-23 (review worker, preparation only; no renders run).
Authority: Hadi "all yes" 16:30 EST (`DECISIONS-HADI.md`) = every recommendation
in `PACKAGE.md` (items 1–37, 40, 41; 5b = Options 2+3; 6 = B; 17 = B;
34 = clean music B; 35 = no chimes). Yardstick:
`~/workspace/custom-skills/section_zero_standards/SKILL.md` (labels, arrows,
missing-animation, sound-structure sections) + `worker_review/SKILL.md` lessons.
Proof evidence: `proof/REVIEW.md` (incl. b1 v2 re-review), `labels/REVIEW.md`.

Each unit gets ONE review pass when its rollout render lands, before delivery
to Hadi for his lock. Review changes nothing; every check returns
**pass / fail / flag** with evidence (frame numbers, measured px/dB/s, strip
paths). A unit is not delivered while its review is still running
(worker_review lesson, Unit 6 08:45).

## Common protocol (all four units)

**Inputs.** Rollout movie + scene + build CHANGES log; baseline delivered
movie (U3 `unit3-ravi-v2/deliver/Unit-03-Ravi-v2.mp4`, U4
`unit4-ravi-v1/deliver/Unit-04-Ravi-v1.mp4`, U5
`unit5-ravi-v1/deliver/Unit-05-Ravi-v1.mp4`, U6
`unit6-ravi-v1/deliver/Unit-06-Ravi-v1.mp4` — clean-music Option B) and its
QA report. Times below are unit-local, 0:00 = first frame, 30 fps. Where a
pause insertion shifts later moments, both old and expected new times are
given; verify against the build log, and read moment frames from the scene /
changes log, never hardcoded numbers (Unit 3 v2 lesson).

**Frame count (hard gate).** ffprobe frame count of the rollout movie:
U3 **4084**, U4 **1962** (1928 + 28 + 6), U5 **3095** (3085 + 10),
U6 **2346**. Any other count = FAIL, stop and report before deeper checks.
Also 1280×720, 30 fps, kit encode preset.

**Nothing unapproved changed.**
- Frame-diff rollout vs baseline (yuv420p, no YUV→RGB→YUV round-trip;
  ~2 levels mean per-pixel diff = re-encode noise floor, not a fault).
  Outside the approved-change windows listed per unit, mean diff must stay at
  noise floor and mean luma within ~0.1 level of baseline. A visible change
  outside an approved window = FAIL.
- Inverse check: every approved-change range must actually differ from
  baseline. An edited range that comes out unchanged = FAIL (Unit 6 "house"
  lesson), and every rendered segment must appear in the assembly list.
- Narration word-for-word: transcript diff vs locked text = zero word
  changes; waveform-align voice vs baseline — only the approved pause
  silences may differ (U4 items 22/23, U5 item 27); no word cut, reordered,
  time-stretched or re-synthesised. Item 22's take split must fall inside
  silence (no click, no clipped breath; check sample-level join + clicks()).
- Curve scans on the rollout scene: blink scan (scale/alpha/visibility → 0
  then rising within 15 frames, all actions incl. materials/compositor),
  overshoot scan, exit-drift scan. Validate each scan first on the known
  Unit 2 v1 bugs (canoe 1101–1105, reader 2411–2421) before trusting a zero.
  Curve scans miss one-way pop-ons: add a pixel first-appearance check for
  every new/changed label, leader line and accent (Unit 5 v1 lesson).
- No black frames, flicker, stutter; kit `qa.py` checklist incl.
  exit-neighbourhood and look-match. Workshop look (light, shadows,
  materials, permanent LANGUAGE MODELS sign) matches Units 1–2 wherever the
  workshop appears.

**Arrows (items 1, 2, 5 — every unit).** Measure on extracted frames at full
1280×720 and downscaled to 400 px wide (phone). Pass rules:
- Head size: small heads ~2× old (length ratio vs baseline 1.7–2.3, measured
  against shaft; ~8.5× shaft length, base ~0.8× head length). Exceptions:
  overlap-shrunk pairs (below) and heads already at standard. Base ≤ ~30 px,
  head ≤ half its arrow's on-screen length, base ≥ ~11 px, shaft ≥ ~1.6 px.
- Tip fixed: tip screen position vs baseline within 2 px at matched frames
  (except where camera move was approved: U3 5b push-in, U5 bend retime,
  U6 items 17/32 — there, tip must stay on its data dot/ring instead).
- 3D where camera sees depth: round shaft + cone head, smooth shading (cone
  reads as cone, not triangle, not faceted); thickness from real distance —
  toward-camera arrows thicker toward tip, away arrows thinner. Flat-map
  arrows stay flat with doubled heads (U3 tray). U4 flat triangles (corner
  icon ×3, dashed trial arrow) must now be cones.
- End-on / away arrows (item 5, 14 px floor kept): check **every** arrow
  with facing < −0.6 (proof REVIEW instruction) at phone size: visible head
  length ≥ 14 px and ≥ ~1.0× base width, pointed silhouette (not a round
  dot/pin), back disc ~30% darker, same hue. Any arrow still reading as a
  dot = FLAG with unit/timestamp/words for a per-scene turn (item 5 Option
  3); do not demand a film-wide floor raise.
- Overlap: neighbouring heads separated by ≥ 1 phone px (≈3.3 px full
  frame); equal pairs shrink together; no merged blob at 400 px. Unresolved
  pairs below the 11 px base floor must be reported, not hidden.
- Glow cap: camera-facing heads keep visible cone shading (no glowing bulb,
  proof b2/b3 flag); colour unchanged. Bigger heads must not hide a boat/
  house icon while narration is about it (proof b3) — check in motion, not
  one frame.
- Colours/alpha unchanged from baseline except approved focus-colour
  remapping; every accent drawn on an arrow re-measured for contrast on its
  actual background (≥ 3:1) **and** looked at phone size (contrast numbers
  necessary, not sufficient — Unit 3 shimmer lesson).

**Labels (item 6 = B, item 11 — every unit).** Measure cap/x-height in px on
full frames; check at 400 px:
- Boat/item names: lowercase, Lora, **20 px** (18 px floor only in genuinely
  crowded frames, each instance listed), ink `#231A12` on cream `#F5E7C9`
  (contrast ~14:1). No capital boat names anywhere, incl. hidden/per-boat
  pills (U3 GALLEON/YACHT class).
- Axis names and axis end-words: CAPITALS, Oswald, **16 px**, axis colour
  only (SIZE teal `#00595B`, time navy `#132B39`), solid pill; SMALLER
  upright, not italic. Axis colour used for nothing else; no role shares a
  colour with another role (check per-boat colours near axis teal never
  reach a label or arrow).
- Focus boats (under discussion, incl. both boats in a comparison, item 11):
  card border + arrow deep honey `#B16D19`; context boats quiet grey
  `#857D70`. Honey/grey ≥ 3:1 on tray. Focus follows narration's existing
  colour keys — key times unchanged vs baseline.
- Labels ≥ 6 px clear of each other; all inside title-safe margin; spelling
  vs transcript exact; leader lines fade/grow with their tag (no pop-on).
- Readouts/date tags (neither axis nor boat): ≥ 24 px, ink/paper pill, no
  role colours.
- Hierarchy sanity (labels REVIEW flag): at phone size the eye lands on boat
  names before axis pills; if axis pills again dominate, FLAG.

**Gap animations (items 12–18).** Each must peak/land on its spoken word
(±1 frame sync; measure the **visible** peak from pixels, not the key —
Unit 4 flash lesson), reuse film motion (glow pulse / underline sweep /
three-bounce lift / shimmer), move no words, add no length. Question pauses
and deliberate stillness stay quiet.

**Pauses (measured from audio, not the edit list).** Voice-activity
measurement on the rollout mix: silence between the named words within
±0.05 s of target (U4: ~1.6 s item 22, ~1.1 s item 23; U5: ~1.1 s item 27;
kept pauses unchanged: U5 item 30 ~0.48 s, U6 item 31 ~2.5 s drum pause).
All other inter-sentence pauses identical to baseline within ±1 frame.

**Music and sound (items 34–36).**
- One continuous unedited run per unit: `kit/audio.py verify_music_run`
  sample-exact against the clean recording span (volume envelope only);
  no cut/loop/duplicate/stretch/crossfade inside a unit; nothing synced to
  music; pause edits moved voice only.
- Envelope never below under-voice level (−24.84 dB) except authored
  fade-out; raised-dip spots (item 36) present, no new dips.
- Sound effects separate from music: shutter is its own sound on the flash
  frame (U3 "keep" ~1:39.0, U4 "keep"); no shutter/chime baked into any bed.
  U6: **no chimes** (item 35) — onset/spectrogram check at the old chime
  moments (0:22.8, 0:24.7, 0:26.0, 0:55.3, 0:57.9, 1:02.0, 1:13.2 in the
  comparison file's timing) shows no bell tone; music = Option B clean run
  continuing from U5, present to the last frame, fade to exact silence on
  the final sample.
- Loudness: integrated −14.5 LUFS ±0.5, true peak ≤ −1 dBTP
  (`kit/audio.py loudness`), clicks() clean.

**Joins (2→3, 3→4, 4→5, 5→6).** Assemble neighbours in yuv420p (stream-copy
locked units; never round-trip). For each join: last/first frame mean-luma
step ≤ ~1 level and no visible brightness/origin-dot step; exit types of
same-kind assets consistent across the boundary; music level per 0.5 s
across ±4 s via `kit/qa.py join_music` — no stretch below −55 dB longer
than 1 s while voice continues (FAIL, not a note); join step ~0 dB;
voice pause across join matches baseline intent. 2→3 uses locked Unit 2
FINAL; 5→6 must show no dip and no music-free tail.

**Photo stills (re-exposed prints).** Order was U4 → U5 photo 02 → U3 print.
For each new still vs the old texture it replaces: framing identical —
landmark registration (tray corners, ring dots, sign position) within 3 px
at 1280×720, scale 1.00 ± 0.005, same crop/aspect, no stretch; content
differences only the approved ones (new arrows, B labels, LANGUAGE MODELS
sign where item 29 applies); print/photo treatment (paper, grain, vignette)
unchanged; photo-moment flash/shutter still on its word. A still that is
merely similar but reframed = FAIL (the live scene must match the photo).

**Report format per unit:** table of checks (item #, check, how measured,
result pass/fail/flag, evidence: timestamps/frames/px/dB/strip path);
timing table check (item 37: build log times each change, edit/check
separate from render — completeness only, Hadi judges the speed test);
anything for Hadi stated with full context (unit, timestamp, words, screen
now, options, recommendation), no shorthand.

---

## Unit 3 brief (baseline: Ravi v2, 4084 frames — length unchanged)

Approved items: 1, 2 (flat tray arrows doubled), 5b, 6B, 7, 11, 19, 20, 21
(no halo), 36. No gap animation (audit: none necessary), no pause change,
music untouched except item 36 raised dips already in v2.

1. **5b houseboat/speedboat pair.** At 1:48–1:52 ("Look at houseboat and
   speedboat. Their arrows point almost the same way."): slight camera
   push-in present, eased (no jump at either end; compare camera F-curves /
   frame-diff ramp), both heads at **full doubled size** (base ~27–30 px,
   ratio 1.7–2.3 vs v2), separated ≥ 3.3 px, tips on their ring dots, both
   read as separate directions at 400 px — incl. the 1:51 test frame.
   In wide shots (e.g. ~1:29 seven-word map, frame 2700): pair may shrink
   (~1.3×, base ~18 px) and canoe/kayak ~1.75× (~24.5 px) **only** where
   heads would collide; everywhere else full size. Head size changes between
   shots must not pop within a shot (one steady size per shot; check
   size-over-time per head). FAIL if the discussed pair is again the
   thinnest heads on screen at 1:48–1:52, or if push-in moves any word/
   label timing. No other camera move changed vs v2.
2. **Tray arrows generally.** All 14 heads doubled per common rules; tips on
   ring dots; overlap separation incl. canoe/kayak near-touch (proof a
   flag); colours unchanged except focus remap (canoe/kayak honey when
   discussed, grey otherwise; item 11 both-honey at 1:33.5 "Their arrows
   point almost opposite ways", canoe + hovercraft).
3. **Labels B on the crowded map** (frame 2700 + every labelled shot):
   boats lowercase 20 px dark ink, SIZE/EARLIER/RECENT caps 16 px axis
   colours, SMALLER upright caps 16 px teal; label nudges only where needed
   (proof needed longship/trireme/carrack moves), ≥ 6 px gaps, nothing
   clipped; hidden capital pills (GALLEON, YACHT, …) converted — grep scene
   text objects for any remaining capital boat name. Word-tag flights/arcs/
   grow/bounces and exits identical to v2 (frame-diff outside label/arrow
   pixels at noise floor).
4. **Item 7 readouts.** "[7, 4]" (~2:06) and "c. 1600" date tag (~0:12.6,
   wide shot): digits ≥ 24 px measured, ink/paper pill, no role colour,
   same position/timing (digits grow in place, not from CRT — Hadi 04:30);
   legible at 400 px. Other readouts (21–24 px in v2) not shrunk.
5. **Item 19 honey arrowheads on "both"** (1:36.4 "Yet both are boats."):
   canoe + hovercraft heads turn deep honey starting on "both" (±1 frame,
   visible peak ~1:36.8), back by ~1:37.4; contrast ≥ 3:1 on cream at peak
   on the bigger heads; no halo (item 21) here or at the 0:50 "direction"
   glow; both accents visible at phone size (recheck after arrow build, per
   package). FAIL if a halo/outline was added.
6. **Item 20 shimmer bead on "perpendicular"** (~2:11): bright bead runs
   along the speedboat arrow on the new shaft, visible at 400 px (not a
   faint tint); timing on the word ±1 frame.
7. **Kept quiet:** 1:49.6–1:55.5 still (question pause) unchanged; no new
   animation anywhere (frame-diff audit vs v2).
8. **Sound:** music one continuous clean run, sample-exact; shutter separate
   on "keep" (1:39.0, flash peak frame = shutter onset frame); item 36
   raised spots ~1:42 and ~2:12 at under-voice level, no dip; loudness/TP
   per common rules.
9. **Photo print:** new U3 print still (from upgraded scene, after U5 photo
   02 in the order) framing-identical to old texture per common photo rules;
   print moment in-unit shows new arrows/labels, flash/shutter unmoved.
10. **Joins:** 2→3 (locked U2 FINAL → U3 first frame: brightness, sign,
    music join_music, voice pause) and 3→4 (with rollout U4).

## Unit 4 brief (baseline: Ravi v1, 1928 → **1962** frames)

Approved items: 1, 2 (cones from the moment arrows rise off tray; corner-icon
triangles ×3 and dashed trial arrow → cones), 6B, 11, 12, 13, 14, 22A, 23,
24 (keep), 36. Timing shifts: +6 frames after 0:25.7 (item 23), +28 frames
after the 0:55.3 question (item 22); everything after both shifts +34
frames (+1.13 s). Verify each shifted moment against the build log.

1. **Arrows.** 20 heads: tray phase flat-doubled, risen phase round shaft +
   cone, real-distance thickness; three small corner-icon heads (size/
   history/speed icon by the houseboat) and the dashed orange trial arrow
   ("Where could its arrow go?") are cones, dashed pattern preserved, tip
   fixed. Overlap separation in the 3D star; end-on check facing < −0.6;
   amber glow on "close" (~0:35) re-measured ≥ 3:1 and visible at phone
   size on bigger heads; glow cap on camera-facing heads.
2. **Labels B.** Boat names lowercase 20 px dark ink (houseboat, cutter, …),
   SIZE/HISTORY/SPEED caps 16 px in axis colours; focus honey/context grey
   following existing keys; readout digits ≥ 24 px, land 100% on their
   words, no overshoot; photo-inset labels inside the still follow B too.
3. **Item 12 axis glows** (0:35.5–0:39.0 +6 f shift, "…close to the
   houseboat in size, history, and speed."): each axis line glows up and
   back in turn, visible peak on its own word ("size"/"history"/"speed",
   ±1 frame from pixels), in its axis colour, same glow character as
   "close"; no other motion added; stillness before/after preserved.
4. **Item 13 "home" bounce** (0:39.2–0:42.1 +6 f, "But the houseboat was
   designed to be a home. Where does that purpose show up?"): houseboat
   model lifts on "home" and settles with three shrinking bounces
   (contacts ≈ +0/+9/+15/+19 frames pattern, peaks shrinking ~10:4.5:2);
   label stays attached/readable; question pause after "show up?" still;
   item 24 kept: cutter shrink still starts during "up?" (~0:42.3 new
   time), not delayed.
5. **Item 14 underline sweep** (0:49.8–0:52.6 +6 f, "To give purpose a
   direction of its own, we'd need a fourth number."): on "purpose" the
   existing underline sweeps into the empty slot after SPEED; "?" then grows
   there on "fourth number" exactly as v1 (timing/size unchanged); sweep
   style matches size/history/speed underlines.
6. **Item 22 question pause** ("Where could its arrow go?" ~0:55.5 new time;
   answer "There's no direction left…" ~0:57.4): measured silence ~1.6 s
   (±0.05) from audio; take split inside silence — no click/clip, words
   identical; trial-arrow swing retimed so picture matches new pause (no
   freeze, no rushed swing); scene retime searched for hard-coded frames
   (renderer overlay) — every later moment lands on its word ±1 frame.
7. **Item 23 pause** ("…of this pattern, too." 0:24.5 → next sentence):
   measured ~1.1 s; photo held still through it; +6 frames only.
8. **Kept quiet:** 0:13.1 ring-mark stillness ("Its mark on the tray stays
   put.") unchanged, no glow added.
9. **Sound:** clean music one run over the new 1962-frame length (rebuilt
   bed, sample-exact, envelope floor held, item 36 spots raised); shutter
   separate, peak on "keep" (visible flash peak frame from pixels = shutter
   onset; v1 lesson: key ≠ peak); loudness/TP per common rules.
10. **Photo inset still:** first in the re-exposure order; framing identical
    to old inset texture; new arrows/labels/sign inside it; this still is
    also the source for U5's speed-arrows photo — record its frame/source
    for the U5 review.
11. **Joins:** 3→4 and 4→5 (brightness, music join_music across new length,
    exit neighbourhood; U4 last frame / 4→5 join was a v1 review fail —
    recheck explicitly).


## Unit 5 brief (baseline: Ravi v1, 3085 → **3095** frames)

Approved items: 1, 2 (all 3D cones), 5, 6B, 11, 15, 25, 26 (no glow), 27,
28 (no ghost), 29, 30 (keep), 36. Timing shift: +10 frames at item 27
(1:33.8); moments after it shift +0.33 s (photo-pattern hold 1:39.4→~1:39.7,
unit end 1:42.8→~1:43.2).

1. **Arrows.** 14 heads + bend system (430 objects, 33 arc pieces/boat):
   doubled heads, world-constant thickness (arcs/shafts/heads one factor, no
   seams or steps at piece joins — proof c), tips on dots, base ≤ ~30 px,
   head ≤ half arrow, overlap separation incl. proof-c clusters (right-hand
   blue/green pair, bottom-left cyan/green pair at the fork). Fresh converter
   run on the retimed scene (dark back discs, glow cap, overlap) — verify
   end-on arrows facing < −0.6 at phone size; any dot-reading arrow FLAGged
   for per-scene turn (item 5). Mean/average arrow included.
2. **Average-arrowhead end-on flag (1:39.4 → end, ~1:39.7→1:43.2 new
   time).** "…our second photograph comes back into view." The live arrows
   hold the photo-02 star pattern; the amber average (mean) arrow points
   near end-on at the camera in this hold. Check every frame of the hold at
   400 px: average head shows a pointed cone silhouette, visible length
   ≥ 14 px, darker back disc, reads as direction — not a round dot merged
   with the star centre; neighbouring heads separated, none merged into the
   average head. If it reads as a dot: FLAG with strip (per-scene turn is
   the approved remedy, item 5 Option 3), do not pass silently. Item 28
   kept: **no** photo ghost behind the live arrows at any opacity.
3. **Item 25 bend retime + camera speed** (0:52.0–1:06.2 window; words
   "…from the distant origin. Or bend them at the local origin. … We'll stay
   with the straight lines, and bring the local view back when we need
   it."): bend starts on "Or" (0:54.9), complete on "origin." (0:56.1) —
   ~1.3 s instead of ~2 s; straightening ends on "need it." (1:05.4); no
   bend motion before "Or" (frame-diff vs v1 shows stillness 0:52.0–0:54.9
   where v1 already bent). **Camera speed:** the camera move retimed with
   the 429 arc objects must stay smooth at the faster rate — per-frame
   camera angular/positional delta monotonic in ramp (no single-frame jump
   > 2× its neighbours), peak frame-to-frame mean picture diff in the bend
   window ≤ ~1.6× v1's peak in its window (motion compressed ~1.5×, not
   more), no overshoot past the bent pose, arcs and camera in step (tips
   stay on dots throughout, no lag/swim). Watch the window at phone size:
   FLAG if the faster bend+camera reads as a lurch rather than a move.
4. **Item 15 shimmer** (0:45.2–0:48.7, "From the side, most of each arrow
   runs together."): existing shimmer starts ~30 frames earlier than v1 so
   it is running on "runs together" (visible onset from pixels ≤ "runs",
   peak within the phrase); same shimmer character/contrast ≥ 3:1; the
   3.5 s still is gone, nothing else moves.
5. **Item 26 no glow** (0:07.4, "Together they gave each word a
   direction."): no accent added; bigger heads on the new photo carry it;
   2.6 s hold unchanged. FAIL if any glow/halo appears here or at 0:34.5.
6. **Item 27 pause** ("We'll come back to that." → "Now look back…",
   1:33.8): measured ~1.1 s from audio; card fade + camera turn retimed
   cleanly (+10 frames, no freeze); later moments shifted exactly +10.
   Item 30 kept: 0:17.6 crossfade pause still ~0.48 s, crossfade unretimed.
7. **Labels B.** SPEEDBOAT/HOUSEBOAT-class tags → lowercase 20 px dark ink,
   leader lines fade/grow with tags over the grow (v1 pop-on fix preserved —
   pixel first-appearance check); axis words caps 16 px; focus honey/context
   grey; "boatness" card and direction words unchanged in timing/exit.
8. **Photos (items 29 + re-exposure order).** Speed-arrows photo
   (0:17.9–0:23.5, "Here, each boat sits at the tip of its arrow."): new
   still from finished Unit 4 — LANGUAGE MODELS sign present, new arrows,
   B labels; framing identical to old texture (common photo rules). Photo
   02 texture likewise re-exposed (after U4 still, before U3 print):
   framing identical, content = new arrows/labels only. Photo boat tags
   (were 13–14 px) and axis word "smaller" (was ~11 px) now meet B sizes
   inside the stills; check legibility at 400 px in the moments shown.
9. **Sound:** clean music one run over 3095 frames (rebuilt bed,
   sample-exact); item 36 listening spots 0:42.5 and 1:24.5 at under-voice
   level; no shutter/chime in bed; loudness/TP per common rules.
10. **Joins:** 4→5 and 5→6 (join_music: no dip into U6, music continues;
    brightness step; exit neighbourhood).

## Unit 6 brief (baseline: Ravi v1 Option B, 2346 frames — length unchanged)

Approved items: 1, 2, 5, 6B, 8, 9, 11, 16, 17B, 18, 31 (keep), 32, 33,
34B, 35 (no chimes). No length change; no word moves.

1. **Arrows.** 28 heads: doubled, cones shaded, real-distance thickness,
   glow cap on camera-facing heads (proof b2 yellow bulb fixed — cone
   shading visible, colour same); bigger heads do not hide a house icon
   while narration is about it (proof b3, check in motion); overlap
   separation; end-on facing < −0.6 pointed ≥ 14 px at phone size; glow on
   "both" and step-arrow flare on "direction" (0:52.0) and glow on "live"
   (1:07.6) re-measured ≥ 3:1 and visible at 400 px; average glint peak on
   "average" (1:16.4, was 2 frames early — report actual offset).
2. **Labels B + item 8 group labels.** Boat names lowercase 20 px dark ink,
   uniform size ("cruise ship" = "houseboat" = "cutter"); axis caps 16 px;
   focus honey/context grey. Group labels transport/sport/patrol/"staying
   aboard": one matching size, grow from a dot with three bounces (not
   fade), landing on their words — "transport" on "goods" (0:36.2),
   "sport"/"patrol" ~0:39, "staying aboard" on its words ~0:43.5 (was
   appearing 0:40.7, ~3 s early; FAIL if still early). Leader lines attached
   at phone size, no pop-on.
3. **Item 9 safe margin.** "houseboat", "cutter", "boatness", "common
   origin" fully inside title-safe at their new B size in every frame shown
   (measure bounding boxes vs safe rect); no label clipped or touching edge.
4. **Item 16 axes glow** (0:16.9–0:21.1, "We chose three because we can
   picture three dimensions at once."): one glow pulse along the three
   dashed axes, visible peak on "three dimensions" (~0:18.6, ±1 frame from
   pixels), axis colours; axes start fading on "once." (not ~2 s later);
   the 2 s quiet is filled, nothing else moves.
5. **Item 17B both arrows readable** (0:58.9–1:01.1, "As the copy grows, it
   still points the same way."): camera holds framing where **both** the
   original step and its copy read as arrows through "points the same way"
   (original step ≥ ~14 px visible head/length at full frame, pointed at
   400 px — not the old 15–20 px tick / ~6 px phone); pull-back finishes
   inside the 1.2 s pause after, smoothly (no jump/lurch; per-frame delta
   ramp check as U5 bend); copy never clipped by frame edge while growing
   (the 1:00.5 test-frame question — verify in motion). If build fell back
   to Option C (flare both steps), that must be stated in the build log and
   the flare peak measured on "same way"; silent fallback = FAIL.
6. **Item 18 "common origin"** (copy arrives ~1:00.3–1:00.9): grows from a
   dot with bounces, landing as the copy arrives, size matching "boatness"
   (not smallest label in unit), inside safe margin (item 9), exit as v1
   (~1:02.4–1:03.1) unless build log says otherwise.
7. **Item 32 camera swing** (0:45.0–0:49.0, "Look at the houseboat." …
   "That little step…" 0:49.0): move starts ~0.6 s earlier, spread over
   ~5 s; peak per-frame picture change in 0:47.2–0:47.8 window measurably
   below v1's peak (report both numbers); no word moved, arrival framing
   identical to v1 by 0:49.0.
8. **Item 33 frozen turn** (~0:12.1, after "axes?"): boat turn continuous
   through the 1.6 s question pause — no 17-frame freeze (per-frame diff
   never ~0 for >3 frames in the turn, except true stills); pause length
   unchanged from audio.
9. **Item 31 kept:** drum pause after "So let's choose a different three."
   (0:22.4–0:25.0) still ~2.5 s, drums roll through it, "Try price…" not
   moved earlier; frame count proves no 30-frame cut.
10. **Sound (34B/35):** clean music Option B, one continuous run continuing
    from U5 (join_music 5→6 pass, no dip), present to last frame, fade to
    exact silence on final sample; **no chimes/ticks** at old moments
    (0:22.8, 0:24.7, 0:26.0, 0:55.3, 0:57.9, 1:02.0, 1:13.2); shutter is
    the film's only effect and does not appear in U6; loudness/TP per
    common rules (v1 B was −14.7 LUFS, −1.9 dBTP — rollout within target).
11. **Joins:** 5→6 (above) and unit end hold (1:16.1–1:18.1, "…was its
    average.") unchanged except approved arrow/label/glint items; last
    frame matches v1 composition (Unit 7 continues from it — no reframing).

## Cross-unit closing checks (after all four reviews)

- Joined Units 3–6 (and 2→3) assembled check: all four joins pass common
  join rules in one assembly; total frames = 4084 + 1962 + 3095 + 2346.
- Consistency sweep: label B sizes/colours identical across U3–U6 (and
  compatible with locked U2 plaques); arrow standard identical (head/shaft
  ratio, floors/ceilings, glow cap, overlap rule); same asset types exit
  the same way in nearby scenes and across joins; workshop look/sign
  consistent U3/U4 and inside photos.
- Item 37 table present: every approved change timed (edit, verify, render
  separately) in the four build logs — completeness check only.
- Report to Ravi per unit: pass/fail/flag counts, every FAIL/FLAG with
  unit + timestamp + words + screen-now + options + recommendation, ready
  for Hadi's lock decision. Nothing delivered to Hadi as locked; he locks
  each rollout version himself.
