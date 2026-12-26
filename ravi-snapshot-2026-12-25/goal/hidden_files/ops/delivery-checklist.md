# Units 1–6 final delivery checklist (prepared Dec 23, 2026, ~20:43 EST)

Sources: `watch-all/README.md`, `cut17-prep/CHECKLIST.md`,
`arrows-and-gaps/DECISIONS-HADI.md`, rollout `CHANGES.md` (Units 3–6),
`origin-grid/RESEARCH.md`, `origin-grid/REVIEW-proofs.md`,
`origin-grid/REVIEW-kit-fade2.md`, unit review reports, job queue to 20:44.
Nothing here is locked by Hadi's "all yes" (16:30): he locks each unit after
seeing its rollout version (DECISIONS-HADI.md). Items 38 (which videos he
watched) unanswered; 42 (10 s old Unit 7 listen) accepted, not done.

**Update Dec 23, 2026, 21:29 EST — grid/fade questions DECIDED, do not
re-ask.** Hadi said "Build as recommended" on the grid proof sheet: Unit 4
fade A/B/C adopted; **D** build all five grid moments (U5 A1/A2/B/C, U6 D2);
**E** accept faint edge-on U5 A1/A2; **F** shrink U5 C to ~85% so its ends
dissolve inside the picture; **G** dashed Z-ruler ticks stay blunt. The
delivery message confirms these in the film; it does not re-ask them.
Canonical record: `joined-film-check.md` §0/§5 (same folder).

## 1. Run order — grid proofs OK'd Dec 23, 2026, 21:29 EST

Gate DECIDED (was: "once Hadi OKs…"): (a) grid placements + fade look
(U5 A1/A2/B/C, U6 D2) — D build all five, E accept faint A1/A2, F shrink
C ~85%; (b) Unit 4 fade A/B/C adopted (width held, outer dimming, B040
re-expose + range re-render); (c) Z ruler ticks blunt, G (see §4.17).
Kit gates: soft-edge selftest on final `kit/origin_grid.py` re-run **PASS**
(worst step 1.75/255 vs 2 limit, worst end 0.03/255 vs 3). Live gates now:
`INNER_SEGS` 4→12 (worst label/head mask step 0.41→~0.14 of peak) and
`origin-grid/review-kit-final/check_masks.py` **≤0.15 step** on both baked
U5/U6 scenes before renders. Real builds use the final kit only; never
render U5 from the 20:44 bake.

| # | Step | Scene in → out | Script / route | Slot? | Time (measured basis) |
|---|---|---|---|---|---|
| 1 | **B040 re-exposure FIRST** (grid in photo; moved up from step 4, Dec 23) | Apply U4 fade to scene, capture f697 (peak−4) from faded U4; pack into U4 v4 inset + U5 photo 02 **before either renders** | opening/exposure.py method (B040 v2 took ~5 min Blender) | Yes | ~10–15 min incl. pack + proof |
| 2 | Unit 5 grid build (A1/A2 restyle z_axis=False, faint accepted E; B pulse on "local" ~f1648–1726; C ~2895–2990 **shrunk ~85%, F**) + full render | Direction-05-Ravi-v4 → v5; deliver/Unit-05-Ravi-v5.mp4 (3,095 fr) | `origin-grid/prep/apply_real.sh` (bake_u5, purge, compress, probe) then `unit5-ravi-v2/flicker/render_v4_full.sh <v5> <out>`; check_masks ≤0.15 before render | Yes, bake + render | Bake minutes; render 231.8 s measured v2 + mux/verify ≈ 7 min total |
| 3 | Unit 6 grid build (D2 ~f505–590, pulse on "dimensions", axes fade extended) + full render | Direction-06-Ravi-v3b → v4; deliver/Unit-06-Ravi-v4.mp4 (2,346 fr, length must not change) | apply_real.sh (bake_u6, probe) then `unit6-ravi-v2/flicker/render_v3_full.sh <v4> <out>`; check_masks ≤0.15 before render | Yes | Render 271 s + encode 183 s measured v2 ≈ 8 min |
| 4 | Unit 4 fade range render (fade adopted A/B/C) | Picture-04-Ravi-v3 → v4; range f77–1802 (1,726/1,962 fr), splice v3 1–76 + new + 1803–1962, audio stream-copy | `origin-grid/prep-u4/u4_v4_fade.sh PROJECT OUTDIR` (patches opening/fast with backup; rehearsed) | Yes | v3 full render was 26.5 min wall (backdrop segs 791 s + 700 s); range ≈ 20–27 min. Longest slot item |
| 5 | Reviews (parallel, no slot except proof frames) | U5 v5, U6 v4, U4 v4 | Review workers; one ffmpeg decode beside a render | Proof frames only | ~15–20 min each, parallel |
| 6 | Joined film | versions.json: U1–2 FINAL v2 (4,104), U3 v5 (4,084), U4 v4 (1,962), U5 v5 (3,095), U6 v4 (2,346) = 15,591 fr, 8:39.7 | Edit `watch-all/versions.json` file lines (U3 still says v4, U5 v2, U6 v2 — must update), `verify.py --dry-run`, `bash watch-all/assemble.sh`, `verify.py --full` | Yes (flock -w 60, exit 75 = rerun) | Encode ≈ 10 min + 3 min check (dry run passed 19:27) |
| 7 | Delivery to Hadi | One message: joined film + per-unit videos/phone strips + §3 timing table + §4 flags, voice note attached | — | No | — |
| 8 | Hadi locks Units 3, 4, 5, 6 | Record times + versions | — | No | His call |
| 9 | Cut 17 | See §5 | cut17-prep/CHECKLIST.md | Build/QA | ~60 min total (build 10, QA 15, publish ~25 + finalize/handoff) |

**Dependency (B040 first — table reordered Dec 23; originally step 4):**
B040 sits inside Unit 5 photo 02 (f538–706) and the Unit 4 inset. Capture
B040 from the faded U4 scene and pack it into U4 v4 and U5 v5 *before*
their renders, or both units need a photo-window range re-render + splice
afterwards (U5 169 fr ≈ 2 min + splice; U4 inset similar). Do not deliver
U5/U4 with the old B040 — fade is adopted (21:29), so the photo would show
hard grid ends the live scene no longer has. Also patch Cut 17 package `opening/fast`
(`cut17-prep/rollout/fast-patch-prep/APPLY.md`: after package step, before
sums; never patch work/cut16) or a package rebuild restores hard ends.

**Render-slot discipline:** one Blender/encode at a time on
`/home/hatch/workspace/projects/section-zero-blender/render-slot/blender.lock`,
`flock -w 60`, exit 75 = do other work and rerun, never wait-loop. Slot
queue by length: U4 range (~25 min) is the long pole; U5 (~7) and U6 (~8)
are short; watch-all encode (~13) last. Builds/reviews/code run parallel
(minimum three workers while parallel jobs exist).

**Review checklist per final unit:** grid look/pulse vs Unit 4 (fade to zero,
no oval contour, ends ≤3/255 — **U5 A1 exception, accepted under E
Dec 23:** blanket numbers FAIL, step 5.34 / end 9.0, from 8° edge-on
foreshortening; 3× crop shows lines dissolving, no cut, last pixel 0.0.
Recorded as FAIL; do not silently pass it, do not re-fail the unit on it —
Hadi's phone watch decides brightening. A2 end 3.48 marginal, same cause.
**U5 C check (F):** shrunk ~85%, ends dissolve inside frame (not cropped
at left edge ~13/255 as pre-shrink), fan + dashed ruler read at 400 px,
end hold and 5→6 join pixel-unchanged); no pulse in question pauses (quiet ranges
padded 14 fr); labels/arrows unobscured, phone 400 px; per-frame head-size
plot, zero jumps >8% (U5 f1961–1963 in the encode; U6 houseboat/cutter
steady); frame count, audio identity/loudness (−14.8 ±0.5 LUFS, TP ≤ −1);
joins 3→4, 4→5, 5→6 and U6 end → Unit 7 continuity; probe.py on grid scenes
(frames/markers/timing, plain baked keys, no kit import at render time).

## 2. What Hadi receives (one clean message)

1. Joined Units 1–6 film (chapters embedded) — the watch-through.
2. Per-unit videos: U3 v5, U4 v4, U5 v5, U6 v4 (+ phone strips).
3. Speed-test timing table (§3) — package item 37 verdict is his.
4. Flags/questions (§4), each with unit, timestamp, words, screen now,
   options, recommendation. Group minor flags; do not bury the real calls
   (5b, item 17, cream drum words, U5 head size). Grid/Z ruler is DECIDED
   (Dec 23, 21:29, D–G + U4 A/B/C): confirm in film only, do not re-ask.
5. Voice note covering everything important; short scannable text.

## 3. Speed test timing table (package item 37)

Hadi's test (Dec 22): each small feedback change under 5 minutes, render
reported separately. From rollout CHANGES.md entries (edit+verify, render
excluded unless stated). Honest read: single atomic changes land in seconds
to ~2 min of tool time; bundled passes (labels+roles, photo windows) run
5–15 min because they are many changes in one build, per his one-build rule.

| Unit | Change | Edit+verify | Render (separate) | <5 min? |
|---|---|---|---|---|
| 3 | 5b push-in test (measured, proved impossible) | ~7 min | proof f3331 | No — investigation |
| 3 | Arrows converter (14 heads) | 105 s + ~2 min verify | shared proofs | Yes |
| 3 | Labels B + roles | ~12 min | proofs | No — bundled |
| 3 | Readouts ≥24 px | ~4 min | proofs | Yes |
| 3 | Caption pills | ~5 min | proofs | Borderline |
| 3 | B033 print re-exposure + splice | 17:39–18:05 job | 72 fr, 66 s; encode 492 s | No |
| 3 | v4 fixes (names 20 px, ticket, pulse) | ~19 min (~6 slot wait) | full 7 min + encode 149 s | No — 3 fixes |
| 3 | v5 pulse shift onto "both" | ~6 min incl. slot wait | 31 fr range + splice | Borderline |
| 4 | Arrows (20 upgraded) | 16:38–16:44 (converter 30 s, keyed pass 163 s) | one-frame checks | Yes (tool) |
| 4 | Labels | 16:44–17:05 incl. slot waits + 2 sizing fixes | one-frame checks | No |
| 4 | Items 12–14 animations | 16:53–17:09 | one-frame checks | No — 3 items |
| 4 | Pauses 22–24 + audio | 17:09–17:13 | checks | Yes |
| 4 | SPEED violet + glow tint | ~6 min | proofs ~1.5 min | Borderline |
| 4 | Axis pills exact colours | ~6 min (edit ~1, proofs ~1.5, verify ~2) | proofs | Edit yes |
| 4 | v3 names 20 px + join | ~15 min + join/proofs ~7 min | full 26.5 min | No |
| 5 | Shimmer item 15 | 15 s tool | curve proof | Yes |
| 5 | Bend retime item 25 (485 objects) | 139 s tool | proof strip | Yes |
| 5 | Straightening retime | 138 s tool | proof | Yes |
| 5 | Pause item 27 | 65 s (+34 s refused attempt) | proof | Yes |
| 5 | Arrows converter | 38 s tool | log | Yes |
| 5 | Label pass B | ~5 min (2+2 min items) | proofs | Borderline |
| 5 | Axis size/SPEED colour/bend proof | ~12 min | bend clip 12 s | No — bundled |
| 5 | Photo-02 window (print, ghost, underlines) | ~9 min (est 30) | proofs | No — bundled |
| 5 | Final prep (B033 pack, ghost, underlines) | ~23 min job (~13 slot wait) | full 231.8 s | No |
| 5 | Boat names 15→20 px (v3) | ~6 min | 131 fr range, splice ~4 min job | Borderline |
| 5 | v4 flicker fix + f1962 | 13 min (19:29–19:42, est 25) | held for grid | No — diagnosis |
| 6 | Item 33 boat turn | ~10 s run | log | Yes |
| 6 | Item 32 camera swing | ~5 s | log | Yes |
| 6 | Item 16 axes glow | 3.0 s | proof f560 | Yes |
| 6 | Item 17 B test → C flare | test ~2 min, edit 2.8 s | proof f1830 | Yes |
| 6 | Labels 6/8/9/18 | 95 s + 3 s | pixel check | Yes |
| 6 | Arrows (28 groups) | 90 s | proofs | Yes |
| 6 | Drum words 16 px | probe 3 min, edit <1 s, verify 4.5 min | proofs 41 s | Edit yes |
| 6 | Flicker diagnose + fix (v3) | 19:15–19:28 (~13 min) | held for grid | No — diagnosis |
| 6 | v3b kit factors | ~2 min (est 15) | proof frames 26 s slot | Yes |
| 4–6 | **Tonight's rows — ADD ACTUALS before delivery** (Dec 23 grid/fade): U5 grid build (A1/A2/B/C-shrunk), U6 grid build D2, U4 fade apply + range render, B040 re-take + pack, check_masks gate | TBD from coordinator times | renders separate | TBD |
| 3–6 | Phone strips for final versions (U3 v5, U4 v4, U5 v5, U6 v4) — do not exist yet; regenerate, old strips show pre-grid frames | TBD | — | — |

Verdict line for Hadi: atomic changes are seconds-to-2-minutes; the over-5
rows are bundled builds, photo re-exposures, or fault diagnosis (flicker,
f1962, 5b), not slow editing. Renders: U5/U6 full ≈ 4–4.5 min + encode;
U3/U4 workshop units 7–27 min depending on backdrop cache.

## 4. Flags and questions for Hadi at delivery

Format per Hadi's rule: unit, timestamp, words, screen now, options,
recommendation. "Accept" = no work; alternatives cost a range/full render.

### Unit 3 (v5, 4,084 fr, 2:16.1)
1. **Item 5b heads.** 1:48–1:52, "Look at houseboat and speedboat. Their
   arrows point almost the same way." Now: both heads honey, separate,
   ~18 px wide vs neighbours 27–30 px (shrink ×0.612); push-in proved
   impossible (cones overlap in world space; dolly/angle all worse).
   A accept as-is. B thinner-but-full-length heads for this pair only.
   C nudge ring dots apart (moves data — not recommended).
   Recommend B if smallness bothers him on phone frame f3331, else A.
2. **Grey context borders.** Whole unit; boats grey-bordered until discussed,
   not honey (dark state = all boats at once = neutral). A accept.
   B honey for all (loses focus signal). Recommend A.
3. **Ticket over galleon sails.** ~0:18 (f540), date ticket "c. 1600" at
   24–25 px covers about half the galleon model's front sails (moved 29 px
   right to clear EARLIER). A accept (label in front of model is normal).
   B move ticket (risks EARLIER/pill crowding). Recommend A.
4. **Print cards 5% bigger.** ~1:39–1:41 print hold (f2976–3047): B033 print
   cards ~5% larger than live v4 cards. A accept, no retake.
   B re-expose print at live size (photo job + 72 fr splice). Recommend A.
   Minor, same unit: "both" pulse (0:36.3, f2893–2895) visible but subtle at
   phone size; uniform 3 px card border. No decision unless he objects.

### Unit 4 (v4 after fade, 1,962 fr, 1:05.4)
5. **Cards 20–26% wider.** Whole unit: one film-wide card style (Unit 3
   padding) makes U4 cards wider than v1. A accept (consistency).
   B per-unit padding (breaks one-style rule). Recommend A.
6. **Trireme disc.** ~0:38 (f1139), star section: trireme head points near
   camera, reads as small grey disc at phone size, not a direction
   (pre-existing). A accept. B turn that one arrow per scene (item 5 remedy).
   Recommend A unless it bothers him on the phone strip.
7. **Title-safe dip.** ~0:02.7 (f80): houseboat card 17 px under bottom
   title-safe line mid-transit, clear f97 and at every read frame.
   A accept. B re-time transit. Recommend A.
8. **Join 4→5 brightness.** Unit 4 end → Unit 5 start (film ~5:38): mean
   diff 1.49/255, luma step −1.33 on a dark frame, at the planned music
   restart. Judge in joined watch. A accept. B re-grade one side
   (touches locked-adjacent look). Recommend A if the cut reads as the
   planned restart.

### Unit 5 (v5 after grid, 3,095 fr, 1:43.2)
9. **End-on average arrow.** 1:39.4–end (f2983–3095), "Now look back down
   that arrow, toward the local origin": average head points straight at
   camera on the glowing hub, visible length <14 px (item 5 rule not met
   as written). Grid C now marks the hub as local origin before the hold.
   A leave end-on (line of sight is the arrow; turning breaks photo-02
   alignment). B turn arrow/camera. Recommend A.
10. **Bend speed.** 0:54.9–0:56.1, "Or bend them at the local origin":
    bend retimed ~2× (camera peak step 2.13× v1; frame step 1.58×, smooth,
    no jump). Judge clip `checks/bend-window.mp4` / joined film.
    A accept. B soften retime (range re-render). Recommend A.
11. **Photo tint.** 0:06.7–0:09.3 (f200–280), photo 01 hold: live arrows at
    ~16% over the print, faint coloured tint on grey cones, not visible as
    ghosts at phone size. A accept. B force alpha to zero (flash risk at
    lift-out). Recommend A.
12. **Star colours.** Whole unit: per-boat star colours film-wide, some near
    SIZE teal #00595B; axis pills dark-on-dark (lettering 6.5–11.7:1 reads;
    pill vs background 1.2–2.2:1). A accept for Units 1–6, revisit as
    standards call before Unit 7. B recolour star to role colours
    (big change, breaks continuity). Recommend A now, decide for Unit 7.
13. **Houseboat/cutter head size.** ~0:31–0:38 (f924–1142): flicker fix
    holds one shared shrink from closest overlap; heads 17.5/19.5 px long
    (~5–6 px phone) vs others 30–40 px; bases ≥11 px, read as arrowheads.
    Same situation as Unit 3 5b. A accept. B thinner full-length heads for
    this pair only. Recommend A; B if too small on his phone.

### Unit 6 (v4 after grid, 2,346 fr, 1:18.2)
14. **Item 17 fallback C.** 1:00–1:01, "As the copy grows, it still points
    the same way": option B framing cannot fit both steps (copy leaves
    frame); C applied — both steps flare on "same way", gold head large and
    readable at 400 px, nothing clipped. A accept C. B restage copy travel
    (bigger change). Recommend A.
15. **Cream drum words.** ~0:10 and ~0:30, SIZE/AGE/SPEED drums: glowing
    cream on dark glaze (~7:1); reserved SPEED violet #5B2A86 is ~0.8:1
    there, unreadable. A cream on dark space (axis colours on light
    surfaces). B bright axis tints film-wide. Recommend A.
16. **Minor:** f2190 (~1:13) end-on heads read as bulbs at 400 px; f1830
    (1:01) gold flare blown flat triangle ~10 frames; item 16 glow plateau;
    camera swing peak 1.30°/frame; full-size transport heads after flicker
    fix (checked separate, shafts cross them). No decision unless he objects.

### Grid (all units)
17. **Z ruler ticks — DECIDED Dec 23, 2026, 21:29 EST (G): A, ticks stay
    blunt.** Confirm in film only; do not re-ask. (Question as originally
    put, kept for history:) Unit 5 0:55–0:58 "Or bend them at the local origin"
    (again ~1:37 "toward the local origin"; Unit 6 ~0:18 "dimensions"):
    grid lines now dissolve to zero; dashed pale-yellow Z ruler ticks end
    bluntly like ruler marks, ruler ends at last tick, no arrowhead.
    A keep ticks blunt (ruler vocabulary, same dashed axes as Units 5–6
    computer space). B fade every tick end too (then fade existing dashed
    axes to match). C blunt ticks, dim far ticks so ruler dissolves at ends
    (differs from nearby axes). Recommend A. (Full text:
    origin-grid/REVIEW-kit-fade2.md §3.)
18. **Grid decisions — DECIDED Dec 23, 2026, 21:29 EST ("Build as
    recommended"), confirm in film only:** D build all five moments as
    shown; E accept faint edge-on U5 A1/A2 (brighten only if he objects
    after watching; A1 numbers FAIL by foreshortening, see §1 review
    checklist); F shrink U5 C ~85% so ends dissolve inside the picture;
    G blunt ruler ticks (§4.17); Unit 4 fade A width held through fade
    zone (outer grid slightly heavier), B outer lines dim twice (grid reads
    smaller/dimmer), C B040 re-expose + ~1,726 fr U4 re-render — all
    adopted. Earlier, still standing: event not permanent (opens, one
    pulse peaking 4 fr after naming word, fades); common origin glow only,
    no grid; house-map grid first at Unit 7 start ("local map again"), not
    Unit 6 "cluster". He judges the look in the joined film.
    Placements: U5 A1 0:10–0:18 pulse on "plane.", A2 0:23–0:29 pulse after
    "next." (quiet in "boats?" pause), B 0:55–0:58 pulse on "local",
    C 1:36–1:40 pulse on "local origin"; U6 D2 pulse on "dimensions",
    no pulse in "axes?" pause.

## 5. After his locks: Cut 17 (cut17-prep/CHECKLIST.md)

Gate: Units 3+4+5+6 locked (times/versions recorded); U6 clean music, no
chimes; grid renders delivered + reviewed; Units 1–2 untouched;
`rollout/dryrun_inputs.py inputs-final.json` PASS, no pending (fill
**U4 v4 / U5 v5 / U6 v4** video/scene/stem/scene_src lines, remove every
placeholder/TBD, re-hash — template still says U4 v3, U5 TBD v4, U6 TBD v3);
probe.py passes on final grid scenes; U6 stays
2,346 fr (music ending has zero margin — any length/fade change fails the
build gate). REHEARSAL.md hash table/stand-ins (U5 v3, U6 v2, U4 v3) are
rehearsal evidence only, never final inputs. Then: build (~10 min —
**do not use `run_cut17.sh` one-go for the final**: it has no
stop-after-step, so run steps split and patch package opening/fast after
package, before sums, per `rollout/fast-patch-prep/APPLY.md`; check whether
the in-package `fast.bak-pre-fade` backup is picked up by inventory before
sums, untested) → QA (~15 min, checklist
in full: framemd5, locked prefix, joins, loudness, music one run per unit,
shutter sync, sign present) → publish (~25 min: branch
`ravi/direction-cut-17` from cut-16, draft PR, read back head SHA; Drive
folder "Direction • Cut 17 • Units 01–06 • Production" created in root
1qoR2vO1fNHDNJN5RlnioHlBPbixDAeOv, create only, NO moves, read back SHA-256;
links + voice note to Hadi; update MEMORY.md + section-zero topic).
Unit 1 per-unit movie with new sound goes on the upload list.
Unit 7 narration/build only after six lock + his go.
