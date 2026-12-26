# Review checklists — J06 (Unit 5 v7), J09 (Unit 6 v5), J13 (joined 1–6)

Written Dec 24, 2026 (J53, prep only). Yardstick: `section_zero_standards`
(grid grammar Dec 24 12:09/12:14, pause ceiling 12:40) and `worker_review`
lessons. Reviewers change nothing; every check returns **pass / fail / flag**
with measured evidence (frame numbers, numbers, method).

**Verdicts.** *Fail* = a stated rule or number is broken; blocks delivery.
*Flag* = measurable but a taste/judgement call for Hadi on the joined film;
does not block, must be carried into the delivery note with full context
(unit, timestamp, words spoken, what is on screen, options, recommendation).
*Pass* = measured inside the bound. "Looks fine" is never evidence.

**Method rules (all three reviews).**
- Extract every review frame in **one decode pass per film**; never decode a
  whole film once per frame beside a running encode.
- Isolate the element before measuring it (grid-only delta vs grid-off frame,
  aqua/high-pass metric as in U4-CONTRAST); prove each check passes a
  known-good and fails a known-bad case before trusting it.
- Measure the **visible** peak frame from pixels, not the key that should
  cause it. State any crop zoom factor and divide.
- Read moment frames from the scene/changes log, not hardcoded numbers; if a
  timing change moved a moment, say which scripts were updated or bypassed.
- Phone size = 400 px wide. Contrast numbers are necessary, not sufficient:
  look at the strip at phone size too.
- An edited range unchanged from the old cut is a **fail**, not noise.
- Do not deliver while a launched review of the same film is still running.

**Shared bounds.**
- Format: 1280×720, 30 fps, yuv420p; no YUV→RGB→YUV round-trip (mean luma
  of assembled vs source within ~0.1 level).
- Grid edge: grid contribution in the outer 3 px band **≤ 3/255** at every
  sampled frame (peak, hold, exit). Lines dissolve in brightness and width;
  no visible line end or boundary anywhere in frame.
- Constant contrast: while a grid is on, its measured strength stays in its
  hold band — no partway dimming before its dissolve. Report hold mean/sd/
  range and the largest single-frame step; a step >8% of hold strength
  outside build/dissolve is a fail, 5–8% a flag.
- Grid only in its space: a local grid never shows while the distant/shared
  origin is the view, and vice versa; the common origin in shared view may
  carry the large distant grid only where the grammar plan puts it.
- Pacing: every silence inside its researched range — sentence 0.70–0.95 s,
  idea/section 1.1–1.5 s, rhetorical question ~1.6 s. Above the upper bound
  is a fail; below the lower bound is a flag unless PACING-v2 sets it there.
  No arbitrary numbers; cite the type for each measured gap.
- Loudness: integrated ≈ −14.8 LUFS ±0.5, true peak ≤ −1 dBTP; no clicks
  (sample-level check at every splice/join); voice words bit-identical to the
  approved take except Hadi-approved additions.
- Music: one continuous clean run per unit, only volume changes; no effect
  baked into the bed; at every join, music level per 0.5 s on the separated
  bed (`kit/qa.py join_music`) — below ~−55 dB for >1 s while voice continues
  is a fail.
- Blink/overshoot/exit-drift curve scans + frame-diff blink check, each scan
  first proven on Unit 2 v1 (canoe 1101–1105, reader 2411–2421).
- Arrowheads: size plotted per frame through every overlap episode; no
  frame step >8% beyond the unshrunk arrow; heads read as directions at
  phone size; labels per sizes B (axis CAPS 16 px reserved colours, boat
  names lowercase 20 px ink on cream, readouts ≥24 px); no two roles share
  a colour.

---

## J06 — Unit 5 v7 (3,236 frames)

Deliverable `unit5-ravi-v2/deliver/Unit-05-Ravi-v7.mp4`. Timing basis:
PACING-v2 audio 3,236 f, 149 f line slot, picture re-timed (J50,
`u5-timemap-v7.json`); J05 first re-ran `u5_timemap.py` for the base.

1. **Frame count / format.** Exactly 3,236 frames decoded, 1280×720, 30 fps.
   Any other count = fail (voice/picture drift).
2. **Chosen line.** The A/B/C line Hadi chose is present word-for-word at the
   slot; gaps each side inside 0.70–0.95 s (expected A 0.938 / B 0.933 /
   C 0.888 s); line loudness within −14.2…−12.8 LUFS, true peak ≤ −2.1 dBTP
   at the insert. If C: the "buries with sets" word flag is resolved
   (listening check passed or reworded with Hadi's yes) — unresolved = fail.
   Added prose explains meaning, does not narrate the visual.
3. **All pacing gaps.** Every silence measured and typed; sentence gaps
   0.70–0.95 s, section 1.1–1.5 s; the old 1.80 s gap before "Or bend them"
   is gone; longest silence ≤1.5 s. Moving-picture pauses are smooth
   time-warps, never freezes (frame-diff: no held frame >2 f in a warp).
4. **Grid events (grammar).** Each event checked against GRAMMAR-PLAN:
   early local grids; pull-back builds distant grid; shared side view holds
   large distant grid; bend keeps straight lines, local pulse on "local",
   distant dissolves; local bend holds through "other three"; unbend to
   shared; busy shared distant leaves (taste — flag, don't fail); look-back
   wide shared distant grid, no local yet; slide to local: curved + local
   grid in, straight stay, distant dissolves; landed local holds to end.
   Grid in the wrong space at any sampled frame = fail.
5. **Dashed transition (bent space).** Global view: whole straight lines to
   common origin. Sliding to tips: arrows bunch, straight lines turn dashed
   and are kept. Local view: dashed common-origin lines disappear behind the
   curved lines, which read straight. Dashes vanishing early/late vs the
   plan frames, or dashed lines visible through curves on landing = fail.
   One glow run along straight shafts from common origin on "straight lines
   from the distant origin" — present once, not repeated.
6. **Edge-on sliver.** Common-grid dissolve starts ~10 f earlier than the
   J01b proof; no faint diagonal streak reading as a line at full size or
   400 px during the look-back dissolve. Visible streak = flag with frames
   (taste), bright streak = fail.
7. **Constant contrast + edge.** Per event: hold mean/sd/range, no partway
   dim; outer-3px grid contribution ≤3/255 at peak/hold/exit frames.
   Landed grid: floor 0.108, median line ≈14/255, max ≈49/255, edge ≤3.
8. **Stays/leaves with narration.** Each grid present while narration talks
   about its space, gone when it would distract; pulse words match the
   narration word (±1 frame sync); no ring/pulse on pulse-free beats.
9. **Last frame = Unit 6 opening.** Vs Unit 6 v5 f1: grid origin (640,360),
   alignment shift 0,0 px, ≥98% grid-pixel overlap, median/max within
   1/255, edge ≤3/255; **dashed axes carried** — hub dashed-axis pixels
   present at matching brightness (the ~2,970 px pop-on must be gone);
   full-frame pixels differing >8/255 ≤ ~1%. Any pop element = fail.
10. **B040 print.** Photo 02 carries the v4c re-exposure (sha
    `ffe08bea…`, build log `B040 SWAPPED (J44)`); cream cards unchanged;
    underlines still fit. Old print = fail.
11. **Audio/music.** Voice bit-identical except chosen line + room-tone
    inserts; music one continuous run, duck held through inserts, only
    volume changed; integrated ≈−14.8 ±0.5 LUFS; Unit 6 in-point shift
    +4.7 s consistent (music margin to 250 s target ≈4.56 s).
12. **Phone size.** Key frames (each grid event peak, transition mid-slide,
    landed) at 400 px: grid reads as grid, dashed bunching and curve fan
    read, labels legible, no confusing element unflagged.
13. **Carried flags.** Event-B grid size (k=0.425 in v5b; re-measure in v7:
    largest size passing edge ≤3/255) reported for Hadi's joined-film call.

## J09 — Unit 6 v5 (2,346 frames)

Deliverable `unit6-ravi-v2/deliver/Unit-06-Ravi-v5.mp4` (v4b untouched).
Scene after J40 #17 re-bake; mix per J52 (+4.7 s music in-point).

1. **Frame count / format.** Exactly 2,346 frames, 1280×720, 30 fps;
   end frame matches Unit 7 start frame (bit-identical or ≤ re-encode noise,
   mean |diff| reported).
2. **#14 boat-map grid unchanged.** Re-keyed frozen in J40: probes f1/f555
   grid max 49.6, f640 max 43.0, edge 0 — reproduce within ±1/255; full at
   f1, steady through f630, pulse ring f551–605 peak f559 on "dimensions"
   (word f558–568), exit f630–672 with axes leaving together, flat-on to
   camera, not slanted. Any change vs v5-prep probes = fail.
3. **#17 house grid (the J40 fix).** Builds ~f2220, full by ~f2256, holds to
   end; scale ≈0.42 fit-inside-frame; **edge band ≤3/255 at f2290 and
   f2346** (was 79.9); grid max ≤ dimmest house shaft delta ×1.15 (was 148,
   ~3× #14); lines dissolve before all four edges; X/Y at 90.0°, equal
   lengths, not slanted. `REBAKE17 PASS` in log and probes re-measured
   independently — log alone is not proof.
4. **Middle: no grid** (#15/#16) — grid contribution ≈0 at sampled middle
   frames; taste item, absence confirmed, presence = fail.
5. **Constant contrast + stays/leaves.** #14 and #17 hold bands reported;
   no partway dim; #14 leaves with axes ~f653–672 over "So let's choose a
   different three" (not mid-word); #17 stays while narration is in house
   space and carries to Unit 7 start.
6. **Join in (5→6).** f1 grid+dashed axes match Unit 5 v7 last frame (same
   measures as J06 check 9, from this side); no restart/pulse at f1;
   music seamless: bed level per 0.5 s across join, no drop >1 s below
   −55 dB, no click; in-point shift +4.7 s present in mix QA.
7. **Audio.** Voice bit-identical to v4b; music one continuous clean run,
   only volume; loudness −14.76 LUFS ±0.5 (v4b reference), true peak
   ≤ −1 dBTP; recording margin after unit end ≈16.59 s.
8. **Carried Unit 6 flags — re-measure, report, don't silently pass:**
   step-arrow flare overlap ~1:00–1:01; cream drum words on dark glass;
   steep axis fade tail f585–586 (invisible at 400 px = accept); minor gold
   flare / end-on bulbs / glow plateau / camera swing. Each: still present?
   worse/better/unchanged vs v4b, with frames.
9. **Phone size.** f1, f555, f640, f2290, f2346 at 400 px: grid visible as
   grid, labels legible, #17 not overpowering house arrows.

## J13 — Joined Units 1–6 (15,732 frames, 8:44.4)

Assembly per J51: U1–2 FINAL v2 (4,104 f), U3 v5 (4,084), U4 v4c (1,962),
U5 v7 (3,236), U6 v5 (2,346); `bash assemble.sh --upto 6` with the draft
versions file copied to `versions-upto.json` (never plain `assemble.sh`).

1. **Frame count / chapters.** Exactly 15,732 frames; chapters 0:00,
   0:45.200, 2:16.800, 4:32.933, 5:38.333, 7:26.200 (±1 frame). Stream-copy
   route: join frames bit-identical to unit files; verify JSON clean.
2. **Every join (1→2, 2→3, 3→4, 4→5, 5→6).** Last/first frame brightness
   and origin-dot size compared; no luma step >~0.1 level mean (round-trip
   check); no black frame, freeze, or duplicated frame at any join;
   audio butt-join exact (frames×1600 samples), no gap/click (sample-level).
3. **Music at every join.** Bed level per 0.5 s, ±4 s window
   (`join_music`): no drop below ~−55 dB for >1 s while voice continues;
   restarts only at joins; nothing synced to music; whole-film replacement
   still pending after 14 units (not a defect here).
4. **5→6 grid continuity in the joined film.** Landed local grid + dashed
   axes carry across with no pop, restart, brightness step, or angle/size
   jump (measures as J06.9/J09.6, now on joined frames either side).
5. **Grid grammar across the film.** Spot-check every grid event in Units
   4–6 in sequence: same look/line style/pulse vocabulary everywhere;
   per-grid duration/pulses/size differ only as planned; no slanted grid;
   LANGUAGE MODELS sign present in every workshop unit from Unit 1 on.
6. **Loudness.** Integrated −14.8 ±0.5 LUFS whole film and per unit; no unit
   steps audibly against its neighbours; true peak ≤ −1 dBTP.
7. **Carried flags for Hadi's verdict (report each with timestamp + words):**
   - Unit 4 early settle: peak contrast f176 46.0 → f184 38.7 (−15.9% over
     8 f, v4 was −22.6%), recovering to 40.6 by f188 — reads as a dim?
   - Unit 5 event-B grid size; busy-shared distant-grid leave; edge-on
     sliver if any remains; landed-grid brightness floor 0.108 (faint).
   - Unit 6 flags (J09 check 8 list).
   - Unit 3 flags: houseboat/speedboat heads small (overlap), grey context
     borders, uniform card border, ticket over galleon sails, print cards
     ~5% bigger, "both" pulse subtle at phone size.
   Each flag: still present in joined film, measured, options + recommendation.
8. **Phone-size pass.** One frame per unit + every join frame at 400 px:
   labels, arrows, grids legible; nothing reads as a different element.
9. **No lock language.** Report ends with flags and measurements only;
   Units 3–6 lock only after Hadi watches this joined film. Cut 17 publish
   waits on his locks + these reviews passing.
