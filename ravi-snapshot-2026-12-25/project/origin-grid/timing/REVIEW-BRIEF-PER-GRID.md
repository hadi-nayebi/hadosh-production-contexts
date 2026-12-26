# Review brief R5 — grid grammar, per scene (Hadi, Dec 24 2026 11:55–12:15)

Hadi's corrections, his words: *"the grid is a concept… some parts of it are
general across all grids, but some aspects are different from one grid to
another grid"* (11:55); grids must look *"completely normal and natural, not
slanted"*; *"there's no absolute grid geometry or timing, everything is case
by case"*; he decides when he sees the whole joined film. Then the redesign
(12:09): *"the grid line appears while the distant origin is in the view.
Which only has to happen when we are looking at it in the local space… when
you show the whole cluster of boat arrows with a distant origin maybe you can
have a grid image on that scale but as you are moving and sliding the camera
toward the tip of these boats then while you still have the straight lines you
can start to show the curved lines and the local origin and then when we
essentially land in the perfect view then the grid line from the back
disappears… you are trying to show that we can look at these arrows in
another dimension which they are similar, or we can look at them in their own
local dimensions which they are different… Its contrast changing so it
becomes dimmer in some parts… if the contrast is still talking about it it
should stay. If it becomes a distraction then it should go."* And (12:14):
*"Think about the grid as a visual grammar not visual word it is a structure
it has multiple different variations in it and those define how it fits in
each scene… as the arrows bunch up, you can still keep the straight line but
make it like dashed… all those dashed lines… coming from the common origin
going into the local origin… all disappears behind the curved lines that now
become straight lines… if you need to adjust the timing create pauses or even
adjust the transcript in that part you are allowed to do it."* And (12:15):
*"you are very rushing through the two-way representation… you don't need to
over explain what it is. You want to show it visually… later we are going to
add more details every time we are visiting the bent space."*

This brief reviews the build against `../grammar/GRAMMAR-PLAN.md` (beats
#1–17, variations G-REF…G-LANDING) and `../grammar/PACING-TWO-WAY.md`
(pauses P1–P5). The frames in `TIMING-TABLE.md` §4 are starting points, not
pass marks. Kit constants (`OPEN_TO_FULL 36, MIN_HOLD 60, SETTLE_AFTER 20`,
edited 11:58) are **not criteria**: if an event's timing was forced by a kit
constant rather than chosen for its moment, that is a FLAG naming the
constant, however clean the render.

## Shared vs per-scene

Shared across all grids (checked the same way everywhere): fading XY grid +
Z axis at its origin; one line style and pulse look; smooth dissolve to
nothing inside the frame (brightness and width, no visible end or boundary,
including at the frame edge); **constant contrast while on** (check 3);
quiet question pauses get no pulse.

Decided per scene (reviewer checks the *choice fits that moment*, never a
number): which origin carries a grid, variation code, scale, angle, solid or
dashed arrow lines, duration, pulses and their words, open/leave timing. A
grid at the common/distant origin is now allowed where the plan calls for it
(G-COMMON, G-HANDOVER, G-RETURN); "common origin glow only" is no longer a
universal check — it applies only where the plan declares no common grid.

## Before review: builder's spec sheet (required)

For each beat/event the builder declares, in the rollout notes, before R5
starts: beat # and variation code; which space the view is in (shared /
local / moving, with frames); origin role (distant/local); appear / full /
each pulse (word + frame) / leave frames; size and orientation; for
transitions, the choreography frames (dash start, curves start, landing,
distant-grid dissolve start/end); one sentence of why that fits this moment.
**No spec sheet = review cannot pass the event**; verdict is FLAG
"undeclared choice" and the missing declaration is listed. The reviewer then
verifies the film against the declaration and the declaration against the
narration — two separate checks.

## Verdict shape

Two verdicts per event, never merged:

1. **Objective**: PASS / FLAG / FAIL on the measurable checks below.
2. **Hadi's eye**: "ready to judge in the joined film" plus the exact phone
   frames/clip range he will judge it on. The reviewer never passes
   naturalness, size, or pacing taste on Hadi's behalf.

FAIL = an objective fault (below). FLAG = measured and working, but a
trade-off or taste call only Hadi settles. Every verdict carries its
evidence: frame numbers, measured values, and image paths. "Looks fine" is
not evidence. Beats the plan marks **TASTE** (U5 #2 leave, #3, #10, U5 B
size, #12 bend-line reuse, U6 #15–16, distant grid's look) are reported as
Hadi's-eye with evidence, never passed or failed on taste; their objective
checks still run.

## Checks applied to every event

1. **Grid only in its origin's space.** Evidence: the space map for the
   beat (camera/view frames vs grid strength per frame). FAIL if a local
   grid is visible while the view is in shared space, during a pull-back
   (U5 #4, f1240–1336), or before the slide toward the tips begins (U5 #11,
   f2841–2905 — the delivered C defect); FAIL if a distant grid remains
   after landing past its declared dissolve, or a local grid is missing
   once landed in local space (U5 #13, U6 #14/#17). Grid strength measured
   as grid-only light (new minus previous version, or grid mask) sampled at
   least every 6 frames across the beat, stated against the words.
2. **Transition choreography (G-HANDOVER / G-RETURN / G-LANDING).**
   Evidence: 400 px frames at wide cluster, mid-slide, landing, landed;
   measured frames for each step. PASS requires the declared order: distant
   grid present at cluster scale in the wide view; straight lines still
   present and turning **dashed** as the camera moves toward the tips and
   arrows bunch; curved lines and local grid coming in during the slide;
   on landing the dashed lines from the common origin disappearing **behind**
   the curved lines (occlusion order visible in a crop — dashed segments
   end at curve crossings, no dashed line drawn over a curve); distant grid
   dissolving on landing, gone by the declared frame. FAIL on: dashed stage
   missing or instantaneous (solid one frame, gone the next); dashed lines
   drawn over curves; local grid popping in at landing instead of building
   during the slide; distant grid vanishing in one frame. For G-RETURN
   (U5 #4, #8): local grid leaves with the unbend/pull-back, distant grid
   returns as the view widens — same evidence, mirrored.
3. **Constant contrast while on.** Evidence: grid-only light at mid-hold
   samples (at least 5, spread across the hold, incl. any light sweep or
   camera move inside it — U5 B sweep, U4 hold). PASS if samples vary by
   encode noise only (state the numbers; the old defect was the kit capping
   grid brightness to the dimmest shaft frame by frame). FAIL on a visible
   step or trend in hold brightness, or a whole-grid dim used to fix edges
   (U4: centre columns must keep ~100% of v4 light, not the v4b 76–77%;
   edge fade is screen-space, outer band only). Build/exit fades and pulse
   rings are exempt; label/arrowhead masks are local and exempt if shown
   local.
4. **Stays while narration is about that space; leaves when it would
   distract.** Evidence: sentence(s) served with spoken frame span from the
   *delivered* unit's word times (never an older cut; U5 word frames shift
   after P1–P5 — use the new unit's times), grid strength at sentence
   start, naming word, sentence end, leave; held-at-full seconds and the
   narration they cover, stated. FAIL if: grid not yet readable when the
   naming word starts; exit starts inside a word; grid leaves while the
   narration is still about that space (the U5 #7 defect: exit 1804 while
   "other three." runs to 1848); grid still leaving across a hard boundary
   (photo, origin change, unit end/join) unless declared and the join check
   (8) passes; a pulse falls in a question pause. Held time near zero
   (arrives and immediately leaves, the Dec 24 01:31 defect) is a FAIL
   because it contradicts the moment, not because it breaks a threshold.
   Leave timing the plan marks TASTE (U5 #2, #10) is FLAG/Hadi's-eye with
   the distraction evidence (what else enters the frame), not a fail.
5. **Two-way pacing (U5 passage, PACING-TWO-WAY.md).** Evidence: phase
   table measured on the new unit — global hold, slide+dash, bend, landing,
   still landed beat, local view, unbend, return settled, look-back slide
   and landed hold — each with frames, seconds, and words covered; pause
   gaps P1–P5 measured in the delivered audio (gap frames before/after).
   FAIL if: the slide+bend is again one burst (camera speed vs authored —
   old defect 2.13×, 66 f total); zero still frames between landing and
   "Their fourth coordinate…"; the look-back handover lands while narration
   is talking (old: landing f2998 on "the pattern…"); any pause cut audible
   (click, room-tone jump) or any word changed (check 9). The P1 long
   silence (5.2 s gap) is a listening FLAG for Hadi with the fallback
   (+75 f) named, not a fail. No new labels/text in the passage (show, not
   over-explain): any added label = FLAG naming it.
6. **Natural / not slanted; pulses on their words.** Evidence: 400 px frame
   at pulse peak and mid-hold, plus full-size peak. Objective part: plane
   reads as a plane (both line families visible, Z axis distinct), no hard
   line end, no oval boundary, no double grid. FAIL on hard end / boundary
   / double grid. Whether it reads *natural* is Hadi's-eye; attach the
   phone frame either way. Per pulse: word, word start (delivered audio),
   ring peak frame, offset. FAIL if the peak lands on a different word than
   declared, or the ring is invisible at 400 px *and* declared as the
   accent (declared secondary = FLAG with phone frame). Extra undeclared
   pulses = FAIL. Beats declared pulse-free (U5 A1/A2, C) FAIL if a ring
   appears.
7. **Dissolve inside frame; no pops; nothing covered.** Evidence: worst
   border excess (new minus previous version, outer 2 px, every frame of
   the event window, per edge) ≤ 3/255 on every edge, 4× crops of line ends
   nearest each edge; frame-to-frame diff scan vs previous version, largest
   transitions listed with causes. FAIL on lit edge, visible lit end at
   400 px, isolated single-frame spike, grid/axes/dashes appearing or
   vanishing in one frame, mask-boundary step visible at 400 px (4×-only =
   FLAG with crop), grid covering a label/card/arrowhead or sitting over a
   baked photo. Non-grid edge light (shaft crossing the edge) identified
   with frame/row, not silently passed or failed.
8. **Joins, lengths, untouched film.** Lengths now move by design: U4 1962
   (unchanged), U5 3095 → ~3330 (+235 f, P1–P5; exact declared count), U6
   2346 (unchanged). Evidence: exact frame counts vs declaration; first/last
   frames vs previous version (encode noise only, except U6 #17 house grid
   at the end frame — declared change, and it becomes Unit 7's start);
   5→6 join: U5 end grid continues into U6 #14 with no restart (join frames
   compared, grid strength continuous); frames outside declared windows
   unchanged (mean ≤2.5 spot checks incl. photo windows). Any real change
   outside a declared window = FAIL.
9. **Audio: words identical, pauses clean, music one run.** U5 voice: every
   word bit-identical to v5b, only room-tone gaps P1–P5 inserted (word
   waveform comparison + gap measurements); transcript unchanged (any word
   change = FAIL — Hadi allowed transcript edits, but the plan needs none,
   so a change is undeclared). Music: U5 bed is one longer continuous run
   from the clean source (+7.83 s, no cut/loop/stretch — correlation against
   source at the declared in-point); U6 in-point shifted +7.83 s so the
   5→6 join is seamless, U6 voice untouched; U6 music end ≤250 s target
   (plan: 248.57 s) stated. Loudness within ±0.3 LUFS of −14.77 (U5) /
   −14.76 (U6), TP ≤ −1. Clicks at pause cuts or joins = FAIL.

Method (from `REVIEW.md`, reuse it): ffprobe; one decode pass, ffmpeg
`-threads 1`, one ffmpeg beside any render; new-vs-previous diff per frame
(label regions masked if burnt in); border excess outer 2 px; audio decoded
48 kHz PCM compared sample-wise. Do not render, do not touch scenes.
`build-final/review-prep/review_check.py` covers format/audio/unchanged
frames for U5/U6; extend or hand-measure the rest, and say which.

## Per beat (GRAMMAR-PLAN.md #1–17)

- **U4 G-REF (~140–520):** timing/pulses as delivered (2 pulses: "grid"
  f155, "without touching…" ~f470 — verify unmoved). Checks 3 (hold
  contrast steady; centre light ~100% of v4), 7 (edges ≤3/255 every frame;
  v4 right edge was 33–53/255 at f176/f491). The v4b whole-grid dim
  (71–74% kept) shipping as-is = FAIL under check 3, not a flag.
- **U5 #1–2 G-MAP (A1 303–537, A2 694–880):** local grid, **no pulse**
  (rings edge-on/invisible). Checks 1, 4 (A1 exit before photo crossfade
  530; A2 leaves as 4th direction asked, no pulse in question pause), 6
  (faint edge-on read = FLAG/Hadi's-eye, phone frames; mask spots f345/
  f744 4× crops), 7.
- **U5 #3 (880–1166):** no grid declared (TASTE). FAIL only if a grid
  appears undeclared.
- **U5 #4 G-RETURN (1166–1336):** check 1 — no local grid during pull-back
  1240–1336; distant grid full by "farther away" (~1336). Check 2 mirrored.
- **U5 #5 G-COMMON (1336–1650):** new distant grid held through "distant
  origin" (1584). Checks 1, 3, 4; its look/scale = Hadi's-eye (his
  suggestion). Global hold is already long (9.8 s) — no pacing fail for
  length; missing-animation glow on "straight lines…" is a noted TASTE
  item, not a review requirement.
- **U5 #6 G-HANDOVER (bend):** check 2 in full (dash stage in P1 silence,
  curves on "bend", pulse on "local", dashed behind curves on landing,
  distant grid dissolves ~landing) + check 5 phases.
- **U5 #7 G-LOCAL-ANGLE (1700–1895):** check 4 — holds through "other
  three." (1848 in old frames; new frames per declaration); early exit =
  FAIL. Small-patch size = Hadi's-eye. Check 3 across the light sweep.
- **U5 #8 G-RETURN (unbend ~1895–1930):** local grid leaves with bend,
  distant returns as view widens. Checks 1, 2, 5 (return settled, P4).
- **U5 #9 G-COMMON (1962–2202):** distant grid holds through the
  shared-vs-local comparison. Checks 1, 3, 4.
- **U5 #10 (2202–2840):** distant grid leaves ~2210–2240 before boats/word
  cards — TASTE/distraction: FLAG/Hadi's-eye with frames of what enters;
  FAIL only if it covers cards/labels (check 7) or leaves in one frame.
- **U5 #11 G-COMMON (2841–2905):** check 1 — **no local grid yet** (the
  delivered C defect); distant grid back at cluster scale.
- **U5 #12 G-HANDOVER (2905–2985 +P5):** check 2 (straight lines stay,
  curves + local grid fade in at hub during slide, dashed behind curves,
  distant dissolves on landing ~2985) + check 5 (handover lands before
  "As the shafts line up", not spoken over). Bend-line reuse = TASTE note.
- **U5 #13 G-MAP (2985–end):** local grid holds to unit end, carries across
  5→6 join. Checks 1, 4, 8.
- **U6 #14 G-MAP (1–653):** same grid continues, no restart; pulse on
  delivered "dimensions" f555 (stale 543 = FAIL); grid + axes leave
  together ~653, no one-frame pop; no pulse in "axes?" pause 358–428.
  Checks 1, 4, 6, 7, 8.
- **U6 #15–16:** no grid declared (TASTE). FAIL only on undeclared grid.
- **U6 #17 G-LANDING (2079–2346):** house local grid builds on landing
  (~2220–2290), holds to end frame (Unit 7 start — declared end-frame
  change). Checks 1, 2, 8. Supersedes the Dec 23 "house grid at Unit 7
  start" note; reviewer states that, does not flag it as a defect.

Carried flags (cream drum words, steep axis-fade tail, U5 B left-edge
shaft-glow ~f1733) re-stated only if the rebuild changed them.

## What the reviewer hands back

Per beat: spec-sheet declaration vs measured (space, variation, appear/
full/pulse/leave, choreography frames, held seconds, covered narration),
objective verdict with evidence paths, flags with phone frames, and the
joined-film timestamp range where Hadi judges it. Plus: the two-way phase
table (check 5), pause-gap and music measurements (check 9), format/audio/
join numbers per unit, any kit constant that forced a choice, and any
change found outside declared windows. The joined Units 1–6 film is the
deliverable Hadi judges; unit verdicts support it, they do not replace his
viewing.
