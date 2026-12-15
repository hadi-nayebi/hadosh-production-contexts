# Unit 8 — Visual Story Narration v2

Written 2026-12-14 for row 58144 UPDF-NARR-U08-1843, to satisfy
`plans/context/units/VISUAL_NARRATION_STANDARD.md` (Hadi 2026-12-13 21:41/21:48:
every frame/panel gets its written visual description beside it — what moves,
how, camera move, timing within the beat — plus a Visual Storytelling section
on how the picture supports and complements the transcript; a PDF without both
cannot score ≥80).

**Sources, and only these:** `desc_v2.json` (17 panels, unit-relative clock,
motion design per panel), `CHOREOGRAPHY_INTENT.md` (80% core / 20% freedom),
`fresh_check_v2.md` (independent panel check), `TRANSCRIPT_LOCKED.md` (locked
by Hadi 2026-12-13 02:18 EST), `consolidation_v2.json`. Every claim below cites
its source file. Where camera, position or motion is not in those sources it is
marked **"not specified in desc_v2 — builder to confirm"** rather than invented.

**Clock.** Times are unit-relative seconds from B079.1 start, from the
TX-U08-LOCK row 11021 take plan (real Ravi TTS takes); the live absolute offset
shifts with audio-layer pauses, and the B079.3 split (P3/P4 at 62%) and B080.1
split (P9/P10 at 36%) are sentence-proportion estimates [desc_v2.json `clock`;
consolidation_v2.json `description`/`clock`]. The unit runs 0.0–85.987 s over
15 beats (B079.1–B082.8) in 17 panels [desc_v2.json `panels`/`beats`].

**State of the visuals.** All 17 panels are NEW VISUAL, code-rendered real 3D,
not yet in the film; there are no player frames for Unit 8 yet
[desc_v2.json every panel `visual: "new"`; consolidation_v2.json `frames`].
So this narration describes the designed motion, not a built render.

**Fresh-check honesty.** Final tally 17/17 CONFIRMED, 0 OFF — but only after
fixes: round 1 was 6 CONFIRMED / 11 OFF, round 2 was 13 CONFIRMED / 4 OFF
(P3 tag read before first balloon and tile grid partly hidden behind sphere;
P6 inward path not faint, interior maps spiky; P13 cone arrows floating
detached from sphere; P17 grey arrow into balloon, English tag detached, grey
arrows competing), and those four were re-rendered and confirmed in round 3
[fresh_check_v2.md]. The narration below describes the post-fix design; the
round-2 OFF items are the failure modes a builder must not reintroduce.

**North star** [CHOREOGRAPHY_INTENT.md]: every concept we know adds one more
direction until the directions themselves shape a hypersphere we can only read
from its surface — neighbourhoods on that surface repeat the same small steps,
and from far enough away all the concepts lean one shared way: English.

---

## 1. Visual story narration, panel by panel

### P1 · B079.1 · 0.0–4.355 s — "Now add every concept we know, each with a direction of its own."

- **Camera:** not specified in desc_v2 — builder to confirm. The shot opens on
  Unit 7's regrouped concept-space fan [desc_v2 P1; CHOREOGRAPHY_INTENT.md
  "the fan becomes a crowd"].
- **Assets and frame position:** the regrouped fan's existing arrows and their
  common origin, then dozens of new thin arrows. Exact frame positions of the
  origin and fan are not specified in desc_v2 — builder to confirm. The fresh
  check confirms many lit 3D cone-headed arrows radiating in distinct
  directions, one exact balloon in clear space [fresh_check_v2.md P1].
- **Movement:** the new thin arrows sprout from the common origin in every
  direction, one after another, the newest faintest [desc_v2 P1]. Nothing else
  changes yet — every concept adds a direction [CHOREOGRAPHY_INTENT.md].
- **Transition in:** continuation of Unit 7's end state, the regrouped fan
  [desc_v2 P1]. **Transition out:** the multiplying arrows carry into P2,
  where they settle [desc_v2 P2].

### P2 · B079.2 · 4.355–9.41 s — "Together, they shape a ball. Not an ordinary ball: a hypersphere."

- **Camera:** not specified in desc_v2 — builder to confirm.
- **Assets and frame position:** the same arrows, now settled to one length;
  their ends outline a faint shimmering shell, the hypersphere. Stems end in
  surface points; there are no arrowheads on the sphere — the tips stay hidden
  [desc_v2 P2]. The shell's frame position/size is not specified in desc_v2 —
  builder to confirm.
- **Movement:** the arrows settle to one length and the shell appears from
  their ends; the sphere is made of the concepts, not placed around them
  [desc_v2 P2; CHOREOGRAPHY_INTENT.md "the directions shape the ball"]. The
  fresh check confirms stems converging while dot ends define the
  ball/hypersphere [fresh_check_v2.md P2].
- **Transition:** the sprouting of P1 resolves into the settled shell; the
  shell persists into P3, turning [desc_v2 P2→P3].

### P3 · B079.3 (first part) · 9.41–19.83 s — "Remember giving every word one number? Language models like GPT, the model behind ChatGPT, give every word, or piece of a word, about twelve thousand."

- **Camera:** not specified in desc_v2 — builder to confirm.
- **Assets and frame position:** the sphere turns slowly **on the right**; **on
  the left** a tall column of number slots climbs out of view (~12,000 numbers
  per word); a counter idea, no digits drawn [desc_v2 P3]. The fresh check
  (round 3, after the round-2 OFF fix) confirms balloons top-first, an ≈12,000
  tag after the first balloon, and lit 3D tubes ending in surface points with
  no arrowheads [fresh_check_v2.md P3].
- **Movement:** slow sphere rotation on the right while the slot column climbs
  out of view on the left [desc_v2 P3]. How the column's climb is timed against
  "one number" → "about twelve thousand" is not specified in desc_v2 — builder
  to confirm. The choreography intent is a scale-up of Unit 2's
  one-number-per-word recall [CHOREOGRAPHY_INTENT.md].
- **Transition:** P3/P4 split is a sentence-proportion estimate at 62% of
  B079.3 [desc_v2.json `clock`]; the sphere/column view gives way to the
  origin close-up of P4 [desc_v2 P4].

### P4 · B079.3 (second part) · 19.83–26.213 s — "Each number is its own direction, and almost all of them are perpendicular."

- **Camera:** close on the origin [desc_v2 P4]. Whether this is a push-in or a
  cut from P3 is not specified in desc_v2 — builder to confirm.
- **Assets and frame position:** a few axes at the origin flashing at clean
  right angles, square ticks at the corners, more axes fading out of sight
  [desc_v2 P4]. The fresh check confirms three lit cone-headed axes at one
  origin with a right-angle marker [fresh_check_v2.md P4] (round 1 had extra
  heads; fixed to six axes only in the panel code [fresh_check_v2.md round 1
  fixes]).
- **Movement:** the axes flash at right angles while further axes fade out of
  sight [desc_v2 P4] — perpendicularity reads at a glance, then the crowd of
  axes exceeds what can be shown [CHOREOGRAPHY_INTENT.md].
- **Transition out:** from the origin close-up back outside the sphere for P5;
  the camera move for that return is not specified in desc_v2 — builder to
  confirm.

### P5 · B079.4 · 26.213–31.066 s — "From out here, each arrow shows up as a single point, where it reaches the surface."

- **Camera:** outside the sphere ("from out here") [desc_v2 P5;
  TRANSCRIPT_LOCKED.md B079.4]. Exact framing/distance not specified in
  desc_v2 — builder to confirm.
- **Assets and frame position:** thousands of coloured points on the shell,
  one where each arrow meets the surface [desc_v2 P5]. The fresh check
  confirms arrows reduced to single coloured points over the sphere surface
  [fresh_check_v2.md P5].
- **Movement:** the stems shrink away until only the surface points remain
  [desc_v2 P5]. From outside, each arrow is only a point on the surface
  [CHOREOGRAPHY_INTENT.md].
- **Transition:** the point-covered shell is the held picture P6 teases into
  and P7 descends toward [desc_v2 P6, P7].

### P6 · B079.5 · 31.066–39.851 s — "But every arrow is a whole path through those twelve thousand dimensions. Where it begins, and the local maps it passes through on the way, stay hidden."

- **Camera:** not specified in desc_v2 — builder to confirm (the panel is the
  outside view of the point shell with one point glowing [desc_v2 P6]).
- **Assets and frame position:** one glowing point on the shell; a single
  faint path running inward from it, two faint local-map patches along the
  path; the interior otherwise dark [desc_v2 P6]. Which point, and where in
  frame, is not specified in desc_v2 — builder to confirm.
- **Movement:** the point glows, the faint path runs inward and fades before
  the middle, then the inside goes dark again — a tease only: no origin, no
  other paths [desc_v2 P6]. The fresh check confirms, after the round-2 OFF
  fix (path not faint, interior maps spiky), only one faint inward path with
  the interior hidden [fresh_check_v2.md P6]. No multi-origin reveal
  [CHOREOGRAPHY_INTENT.md; fresh_check_v2.md criteria].
- **Transition:** the interior re-darkens, returning to the surface-only view
  that P7 then approaches [desc_v2 P6→P7].

### P7 · B079.6 · 39.851–45.968 s — "Seeing inside takes a new way of looking, and we'll build it later. For now, let's stay on the surface."

- **Camera:** hold, then the camera turns and glides down toward the dotted
  surface until the curved horizon fills the lower frame [desc_v2 P7]. The
  choreography intent is one continuous move: the promise to return inside is
  made, then deliberately not kept yet [CHOREOGRAPHY_INTENT.md].
- **Assets and frame position:** the dotted surface, ending as a curved
  horizon filling the **lower frame** [desc_v2 P7]. The fresh check confirms a
  close surface view, point ends only [fresh_check_v2.md P7].
- **Movement:** stillness first (the hold), then the turning glide down
  [desc_v2 P7]. How the hold/glide split aligns with the two sentences is not
  specified in desc_v2 — builder to confirm.
- **Transition:** the descent hands directly into the low surface flight of
  P8 [desc_v2 P8].

### P8 · B080 · 45.968–49.128 s — "Some neighborhoods up here, we can already read."

- **Camera:** low over the surface [desc_v2 P8]. The fly-over is one
  continuous eased path with settles, never stop-start cuts
  [CHOREOGRAPHY_INTENT.md "one concept per fly-over"].
- **Assets and frame position:** in three far-apart places, points resolve
  into small flat local maps, lit like towns at night [desc_v2 P8]. The fresh
  check confirms three unlabelled local-map neighbourhoods on the dotted
  surface [fresh_check_v2.md P8]. At most six readable labels at once
  [CHOREOGRAPHY_INTENT.md]; here none are labelled yet [fresh_check_v2.md P8].
- **Movement:** the points in those three places resolve into the local maps
  as the camera runs low over the surface [desc_v2 P8;
  CHOREOGRAPHY_INTENT.md].
- **Transition:** the flight continues into the first neighbourhood in P9
  [desc_v2 P9].

### P9 · B080.1 (first part) · 49.128–51.62 s — "In one, a small step takes man to woman."

- **Camera:** flies in to one local map [desc_v2 P9], settling before the step
  lights [CHOREOGRAPHY_INTENT.md].
- **Assets and frame position:** two short arrows in the map, tagged **man**
  and **woman**; the short white step between their tips; 13 bending
  arrowheads in the local map [desc_v2 P9]. One concept lit and labelled
  (2 labels) [desc_v2 P9; fresh_check_v2.md P9]. The map's frame position is
  not specified in desc_v2 — builder to confirm.
- **Movement:** the white step between the tips lights as it is named
  [desc_v2 P9].
- **Transition:** P9/P10 split is a sentence-proportion estimate at 36% of
  B080.1 [desc_v2.json `clock`]; the camera rises out of this map for P10
  [desc_v2 P10].

### P10 · B080.1 (second part) · 51.62–56.038 s — "Far across the sphere, brother to sister. Somewhere else, king to queen."

- **Camera:** rises and glides — far across the sphere to a second map, then
  elsewhere to a third [desc_v2 P10]; one continuous path with settles, each
  pick getting camera travel, a settled beat, then its step lighting as named
  [CHOREOGRAPHY_INTENT.md].
- **Assets and frame position:** the brother→sister map, the king→queen map,
  and the first (man/woman) map still visible far away [desc_v2 P10]. The
  fresh check confirms brother→sister lit and labelled **centre**, the other
  maps dim and unlabelled [fresh_check_v2.md P10]. One concept lit and
  labelled at a time (brother/sister, 2 labels); man and king maps dim and
  unlabelled — king→queen lights on its own moment in the film, never all
  pairs lit together (≤6 labels, one concept per fly-over) [desc_v2 P10].
- **Movement:** each step lights as it is named; earlier maps dim unlabelled
  in the distance [desc_v2 P10; CHOREOGRAPHY_INTENT.md]. The distance between
  the maps is the argument [CHOREOGRAPHY_INTENT.md].
- **Transition:** the three lit-in-turn steps are what P11 lifts off their
  maps [desc_v2 P11].

### P11 · B082.1 · 56.038–60.766 s — "Different places, the same step. Each one points toward the idea of gender."

- **Camera:** not specified in desc_v2 — builder to confirm.
- **Assets and frame position:** the three white steps (man→woman,
  brother→sister, king→queen) and dotted trails back to where each came from
  [desc_v2 P11]. The fresh check confirms three white gender steps parallel,
  same way, one gender tag [fresh_check_v2.md P11].
- **Movement:** the three steps lift off their maps and slide into a parallel
  row, dotted trails behind them [desc_v2 P11]. Man→woman, brother→sister and
  king→queen share one step, and that step is gender
  [CHOREOGRAPHY_INTENT.md].
- **Transition:** from the gender row the camera glides to known maps for the
  second repeated step [desc_v2 P12].

### P12 · B082.2 · 60.766–66.789 s — "Other steps repeat too. Boat to boats, house to houses: one direction, toward plurality."

- **Camera:** glides to the boat map and the house map [desc_v2 P12]
  (transcript visual note: glide to the boat map, then the house map
  [TRANSCRIPT_LOCKED.md B082.2]).
- **Assets and frame position:** the boat map and house map, familiar from
  Units 5 and 7; the same orange step joining boat→boats and house→houses,
  parallel [desc_v2 P12]. The fresh check confirms both steps the same
  direction with labels clear [fresh_check_v2.md P12] (round 1 had the steps
  pointing different ways; fixed to an identical plurality step
  [fresh_check_v2.md round 1 fixes]).
- **Movement:** the glide between the two known maps; the orange step is the
  same in both [desc_v2 P12]. Whether the steps light in turn as named is not
  specified in desc_v2 — builder to confirm.
- **Transition:** leaving the surface begins in silent P13, with boat kept
  lit through the rise [CHOREOGRAPHY_INTENT.md].

### P13 · B082.4 · 66.789–68.789 s — (silent)

- **Camera:** rises off the surface; the sphere shrinks below [desc_v2 P13].
  The rise gets its full floor (≥2.5 s including settle), never crammed
  [CHOREOGRAPHY_INTENT.md] — note desc_v2 times this beat at 2.0 s
  (66.789–68.789), so builder to confirm the rise floor against the clock.
- **Assets and frame position:** the shrinking sphere below; boat kept lit
  through the rise so the viewer's anchor survives leaving the surface
  [CHOREOGRAPHY_INTENT.md]. The fresh check confirms, after the round-2 OFF
  fix (cone arrows floating detached), lit tube-and-cone arrows rising off
  the point-covered sphere, silent, no balloon or labels
  [fresh_check_v2.md P13].
- **Movement:** the rise itself; no speech [desc_v2 P13;
  TRANSCRIPT_LOCKED.md B082.4].
- **Transition:** the risen view sets up the "look back" of P14 [desc_v2 P14].

### P14 · B082.5 · 68.789–73.707 s — "Look back at a few of these concepts. Up close, each seems to point its own way."

- **Camera:** up close on the arrows [TRANSCRIPT_LOCKED.md B082.5; desc_v2
  P14]. Exact framing not specified in desc_v2 — builder to confirm.
- **Assets and frame position:** a handful of familiar arrows from one origin,
  scattered every which way, calm; the sphere a faint ring behind; 13 familiar
  arrows, no labels (≤6 cap) [desc_v2 P14]. The word "thirteen" is never
  spoken or shown [CHOREOGRAPHY_INTENT.md]. The fresh check confirms bending
  cone-headed arrows scattered [fresh_check_v2.md P14].
- **Movement:** calm — the arrows lie scattered; no motion is specified beyond
  that in desc_v2 — builder to confirm any drift.
- **Transition:** the scattered close view is held into P15's stillness
  [desc_v2 P15].

### P15 · B082.6 · 73.707–78.985 s — "But just like our boats, from far enough away, they've been leaning the same way all along."

- **Camera:** stillness [desc_v2 P15] (transcript visual note: stillness, then
  begin [TRANSCRIPT_LOCKED.md B082.6] — the pullback itself is P16).
- **Assets and frame position:** the scattered arrows plus a faint ghost of
  the Unit 5 boat bundle — long, nearly parallel arrows — recalling "same way
  all along" [desc_v2 P15]. The fresh check confirms coloured arrows leaning
  one way with a parallel grey bundle [fresh_check_v2.md P15]. Where the ghost
  bundle sits in frame relative to the arrows is not specified in desc_v2 —
  builder to confirm.
- **Movement:** the ghost recall appears over the still picture; the recall is
  seen, not just said [desc_v2 P15; CHOREOGRAPHY_INTENT.md]. Its fade-in
  timing within the beat is not specified in desc_v2 — builder to confirm.
- **Transition:** stillness breaks into the silent pullback of P16
  [desc_v2 P16].

### P16 · B082.7 · 78.985–81.985 s — (silent, ~3 s)

- **Camera:** slow pullback into a higher view [desc_v2 P16]. The ~3 s is the
  hold after the move (total ~4.5–5 s), never the whole beat
  [CHOREOGRAPHY_INTENT.md] — desc_v2 times the beat at 3.0 s
  (78.985–81.985), so builder to confirm move-plus-hold against the clock.
- **Assets and frame position:** the scattered arrows, now seen from far
  leaning together along one long shared beam [desc_v2 P16]. The fresh check
  confirms clustered arrows plus a long gold arrow sharing a direction above
  the sphere [fresh_check_v2.md P16].
- **Movement:** the pullback reveals the shared lean — the surprise reveal
  [desc_v2 P16]. Close they pointed their own ways; far they lean the same
  way [CHOREOGRAPHY_INTENT.md].
- **Transition:** the revealed beam is held and named in P17 [desc_v2 P17].

### P17 · B082.8 · 81.985–85.987 s — "What they share is English. And English is only one language."

- **Camera:** hold [desc_v2 P17].
- **Assets and frame position:** the shared beam tagged **English**; far out,
  faint other beams hinting at other directions (other languages), never named
  [desc_v2 P17]. The fresh check confirms, after the round-2 OFF fix (grey
  arrow into balloon, English tag detached, grey arrows competing), the shared
  direction tagged English with faint others neither competing nor touching
  balloons [fresh_check_v2.md P17].
- **Movement:** the held picture; the other-language beams are a hint only
  [desc_v2 P17; CHOREOGRAPHY_INTENT.md]. Any slow drift during the hold is not
  specified in desc_v2 — builder to confirm.
- **Transition out:** the unit ends on the held picture and hands straight to
  Unit 9's B083, boat carried out of English [desc_v2 P17;
  CHOREOGRAPHY_INTENT.md].

---

## 2. Why it works — how the picture complements the transcript

**The sphere is built, not shown (P1–P2).** The words say "add every concept"
and "they shape a ball"; the picture makes the viewer watch the ball come into
existence out of the directions themselves — arrows sprouting one by one from
Unit 7's fan, then settling so their ends outline the shell. The transcript
never has to explain that the hypersphere is made of concepts, because the
construction is the explanation [desc_v2 P1, P2; CHOREOGRAPHY_INTENT.md
north star]. Hiding the arrowheads on the shell plants, visually, that what we
can see from outside is not the whole arrow [desc_v2 P2].

**Scale is shown, not counted (P3–P4).** "About twelve thousand" is a number
words cannot make felt; the slot column climbing out of view beside the turning
sphere, then axes flashing at right angles and fading beyond sight, carries the
scale and the perpendicularity while the narration only names them. The Unit 2
recall ("remember giving every word one number?") is answered by the picture
growing from one to uncountable [desc_v2 P3, P4; CHOREOGRAPHY_INTENT.md].

**The hidden interior is a planted mystery (P5–P7).** The transcript says the
paths "stay hidden" and "we'll build it later"; the picture enacts the hiding —
stems shrink to points, one faint path teases inward and dies before the
middle, the inside re-darkens, and the camera deliberately turns away to the
surface. The viewer feels the limit of the current way of looking instead of
being told about it, which is what makes the later return (Unit 10) a payoff
rather than new information [desc_v2 P5–P7; CHOREOGRAPHY_INTENT.md "the hidden
path, planted"].

**Distance is the argument (P8–P11).** The words list three pairs; only the
picture can prove they are the *same* step in *different* places. The
continuous fly-over — one concept lit and labelled at a time, earlier maps
dimming far away — makes the viewer travel the distance between neighbourhoods,
and the steps lifting off into a parallel row with dotted trails back to their
maps turns "different places, the same step" into something seen. The
transcript then only has to name what the row points toward: gender
[desc_v2 P8–P11; CHOREOGRAPHY_INTENT.md].

**Proof in familiar territory (P12).** A second repeated step could have needed
a new region and new explanation; instead the glide goes to the boat and house
maps the viewer already knows from Units 5 and 7, and the identical orange step
in both carries "other steps repeat too" with no new visual vocabulary. The
words supply only the name: plurality [desc_v2 P12; CHOREOGRAPHY_INTENT.md;
TRANSCRIPT_LOCKED.md decisions].

**The reveal is a camera move, prepared by a recall (P13–P17).** The ending
repeats Unit 5's boat reveal at the scale of the whole sphere: scattered arrows
up close, a faint ghost of the boat bundle so the recall is seen before it is
said, then silence while the pullback — not a sentence — reveals the shared
lean. Because the picture does the revealing in the silent beat, the final
lines only name it ("What they share is English") and immediately open the next
question with the faint unnamed beams ("English is only one language"),
handing to Unit 9. The two silent beats (P13 rise, P16 pullback) are where the
picture carries meaning the transcript deliberately leaves empty
[desc_v2 P13–P17; CHOREOGRAPHY_INTENT.md; TRANSCRIPT_LOCKED.md B082.6–B082.8].

---

## Coverage and open items for the builder

- Coverage: 17/17 panels (P1–P17), 15/15 beats (B079.1–B082.8), 0.0–85.987 s
  unit-relative [desc_v2.json].
- Fresh check: 17/17 CONFIRMED final, 0 OFF; round-2 OFF items (P3, P6, P13,
  P17) fixed and re-confirmed in round 3 [fresh_check_v2.md].
- Not specified in desc_v2 — builder to confirm: camera framing/moves for
  P1–P6, P11, P14 (beyond "close"/"outside"/"up close" where noted); exact
  frame positions except P3 (sphere right, column left), P7 (horizon lower
  frame), P10 (brother/sister centre); P3 climb timing, P7 hold/glide split,
  P12 step-lighting order, P14 drift, P15 ghost fade-in, P17 hold drift;
  P13 rise floor ≥2.5 s vs 2.0 s beat and P16 move-plus-hold ~4.5–5 s vs
  3.0 s beat [desc_v2.json; CHOREOGRAPHY_INTENT.md].
- Consolidation state when written: transcript locked, fresh check complete,
  Noema cross-check and Hadi visual stamp still open; visuals not yet built in
  the film [consolidation_v2.json].
