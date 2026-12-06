# r4 batch check (hourly run, independent of the live session)

The live session owns the fixes and `r4-problems.md`. This file checks each batch's claims against the film as rendered, so a
"fixed" in the problem log is backed by a frame or a measurement (video-review-gate Step 3: "a plan to fix it doesn't count").
Nothing here changes the film.

## Check 1: batches 1 and 2 (head f505907 = 33bf063 + ded053d + 74b3011), 2026-11-30 05:34–06:05Z

Method: `node tools/validate.mjs`; `node tools/audit.mjs --from 0 --to 154.4 --step 0.5 --contrast` (309 samples); full-size
stills from `tools/render.mjs stills` at every claimed problem's timecode plus the transitions (0.5–152 s, 52 frames), read at
full size; pixel measurements with PIL where noted. Evidence in `reviews/r4/verify-1/`.

### Measured

| Check | Result |
|---|---|
| validate | 0 errors, 0 warnings |
| audit, whole film @ 0.5 s with contrast | **FAIL ×3**, all new in batches 1–2 (see V1–V3) |
| I13 hero | 160 draws: core 4.00–6.32 u, field 25.3–53.7 u, pass |

### New failures (each introduced by a batch change)

V1–V3 come from the whole-film audit at 0.5 s; V4 from the 0.25 s audit of Unit 1's radio shot.

| # | t (s) | Finding | Rule | Suggested fix |
|---|---|---|---|---|
| V1 | 18.0–20.0 | `l-google` ("Google alone · by Google's own count") at 4.49:1 as seen (bare 2.18:1). It became 30 u in #17, and the halo no longer covers it. | T6 (≥ 4.5:1) | A slightly stronger halo, or darker text, on `l-google`; re-run the audit with `--contrast` over 17–21 s. |
| V2 | 21.5–23.5 | `knot-ring` (the #18 ring round the 2024 knot) is a 2.2 u stroke. As a mark that points at a subject, it's a primary stroke. | L2 (≥ 3 u) | 3 u or more, or mark it `strokeRole: secondary` with a reason (L3 then requires ≤ 0.7 × a primary beside it). |
| V3 | 57.5 | `v1` (the voice wave from the phone, #35) covers 4.8% of a text box ("Pick up milk", #36, now placed where the wave ends). | I3 | End the wave short of the note's box, or bring the note in after the wave has drawn and faded. |
| V4 | 7.3 | `A3-w0` ("Both") is outside title-safe: box top at 11 u while the camera still holds close (CAM_START). The line is at world y 262 since r4 #7, and the 0.5 s whole-film grid missed it; the 0.25 s audit of 0–12.2 s catches it. | T5 | Bring A3's line in after the pull-back has started, or set it lower (about y 276). Then re-capture `plan/handoff/u1-room-birds.json`, because the words' birds start from the text pixels. Tried in a scratch worktree (y 274, birds re-captured): T5 passes and the handoff is continuous, but A2's birds, born from its lines at y 288/311 just below, cross "bids" as they lift (I3 2.5%, 7.4–7.5 s @ 1/30 s). So moving the line alone trades T5 for I3. The likelier fix is timing: start the pull-back about 0.3 s before "Both" (the camera is at CAM_START until A3s − 0.5), which is the owner's call (A3/A4 framing, P2). |

### Claims checked in the frames

| r4 # | Claim | Seen | Evidence |
|---|---|---|---|
| 1, 2 | radio rectified, both feet on the sill | **verified**: base, stripes and dial level; both feet on the sill's lit top at 1.0 and 3.0 s | `radio-6-13s.jpg` |
| 3, 6 | radio about half the opening; window and radio framed together | **verified** | same |
| 7, 8 | captions inside the window's sky, one baseline per line | **verified** at 3.0, 6.0, 9.5, 10.0 s | same |
| 9, 10 | dark starlings, clipped to the opening | **verified** | same |
| — | **new, H1**: the rectified plate has its own painted dial needle (red, slightly slanted, mid-dial), and the animated needle layer draws a second one. At 1.0 and 3.0 s the dial shows two needles about 120 px apart, one moving and one fixed. | **open** | `radio-plate-needle.jpg` (the plate's dial crop) |
| 88 (4m) | dark strip at the top during the pull-back | **still open**: rows 0–10 of the frame at 9.5 s average luminance 2/255 (sky below them 65); birds fly up into it. Also at 9.0 and 10.0 s (top-12-row mean 9–15). | `top-strip-9.5s.jpg` |
| 15 | "3.2 quadrillion" inside title-safe | **verified** at 17 and 19 s | `sky-17-35s.jpg` |
| 17, 22 | secondary labels ≥ 30 u, 1.2 spacing | sizes **verified** (audit passes T2); contrast fails on `l-google` (V1) | audit |
| 18, 19 | 2024 knot visible and labelled | **partly**: at 21.0 s "2024" is up while "3.2 quadrillion" is still dissolving and no knot or ring is on screen; at 24.0 s the knot is about 12 scattered birds 150–250 px above-right of the label, with no ring. The ring (21.5–23.5 s) fails L2 (V2). The label still reads as pointing at empty sky for about half its time on screen. | `2024-21s-24s.jpg` |
| 26 | ×N counter beside the ring | **verified** at 45.6 s ("×10" beside the ring) | `join-45.6-47.1s.jpg` |
| 29, 89 | tilt from the sky onto the street; flock dives out of frame and Unit 2 opens on it coming down | **partly**: the dive reads (46.0–46.3 s). But the sky is empty from 46.7 s, and at 46.85 s a teal dusk sky cuts to a navy night sky above the facade. No element crosses the cut, and the time of day jumps. It still plays as a cut, then a second arrival (Codex's 4g note, s-codex-048). | `join-45.6-47.1s.jpg` |
| 35, 36 | voice wave from the phone, across the wall only; note where it ends | **partly**: the wave starts at the phone and the note sits where it ends, but at 57.2–57.5 s the wave crosses the window glass and the lamp, not only the wall; the note overlapped the wave (V3) | patch frames, 57.2–58.0 s |
| 31 | street birds warm, not grey-white | **partly**: at 47.3–48 s they read as pale cream ticks on the navy sky, the same marks Codex calls "pale" | `join-45.6-47.1s.jpg` |
| 37 | summary card bigger, on the desk plane | **partly**: bigger and legible ("Summary" T1), but still on the window glass, top left, not on the desk | `u2-56-90.5s.jpg` |
| 43, 44 | loads in the sky, mismatched scale | open (the restaging waits on U2-shopfront-B, s-claude-030) | `u2-56-90.5s.jpg` |
| 45 | small spark | **verified** at 70.5 s | same |
| 52 | starfield behind the Earth | **partly**: the stars are present but very faint; at 84.4 s the Earth is about 40% of frame height, and most of the frame still reads as black (gate 4n (6)) | `u2-56-90.5s.jpg`, `u2-84.4-92s.jpg` |
| 55, 87 | fall no longer a long smear | **improved**: radial streak at 84.8 s, the city aerial readable by 85.4 s, the quay clean at 85.8 s (about 1 s of streak, was 2 s) | — |
| 57 | machines on one ground plane with shadows | **verified** at 87 s | `u2-56-90.5s.jpg` |
| 58 | "physical power" above the machines' row | not in the change log; still at the frame top over the sky at 87 s | same |
| 60 | four people in the lobby | **verified** from 91.0 s (one person at 90.5 s, all four by 91.0 s) | `u2-84.4-92s.jpg` |
| 61 | "cognitive power" on the dark band | **verified**, but three blurred amber motes touch the "c" at 90.5 s (I3 contact). The audit at 1/30 s over 89.8–91.2 s passes: `window.film.audit` measures line-like nodes against text, not swarm particles or motes, so this is a checker gap (I3 names particles) | `cognitive-90.5s.jpg` |
| 66 | thread ≥ 4 px | width **verified**; at 106 s the drawn thread stops about 100 px short of "puerta" | `u3-106-129.5s.jpg` |
| 67 | door/puerta clear before the sentence row | **verified** at 110 s | same |
| 68 | probability list | open (not in the log): "fridge / bag / oven" at the frame's right edge; the "bag" bar is a sliver | same |
| 72 | smooth arcs | **verified** at 120 s | same |
| 74 | title style | open (not in the log): "the Transformer" is still the serif with a heavy shadow | same |
| 75 | paper scraps, not birds, indoors | **verified** at 126–129 s; at 128.0 s scraps touch the "t" of "the Transformer" (I3 contact; the audit at 1/30 s over 127.4–129.3 s passes, the same checker gap) | `u3-106-129.5s.jpg` |
| 76 | hero stays a dot | **not verified**: at 128.8 and 129.2 s the rendered hero is still a capsule about 60 × 30 px beside the lamp. Measured: about 31 × 16 u = the core at 2× scale (16 u across), plus the 8 u streak cap, plus about 7 u of shutter blur (180°, 6 sub-frames). The rise to the window eases 'in' (`hero_back` x/y to END), so it's fastest at the cut. Lowering the cap alone leaves about 23 × 16 u. A dot needs a slower end of the rise ('signature' instead of 'in', which changes the velocity carried into Unit 4's first frame) or no streak during the rise. That's the owner's call, because it touches the unit boundary. | `hero-128.8-129.2s.jpg` |
| 77 | no white flash into the classroom | **verified**: 129.2 s mean 23, 129.5 s mean 119, p99 232, 0.06% of pixels ≥ 250 | — |

### Answered items, checked

- #23 (ten flocks at the right edge): measured at 35.0 s, the right column ends at x 1845 px. That's inside action-safe (1853), so the answer holds; it's outside title-safe, which applies to text only.
- #12, #14, #16, #20, #24, #25, #27, #65, #71: no measurement contradicts the answer. #27 (34 s with no camera move) is Hadi's call: he named "animation" in r4, and the skill's §5 holds the camera only while text is being read.

### For the live session (priority order)

1. V1–V3: three audit failures that block the delivery preflight. A verified fix is ready: `plan/proposals/r4-verify-v1v3.patch` (README). With the patch, the 3.2 u ring at 22.5 s circles the knot's birds clearly, so #18 holds while the ring is up (21.5–23.5 s); the open part is 20.9–21.5 s, when the label has nothing to point at yet.
2. H1: two needles on the radio dial, in the shot Hadi named (also in v1). Fix ready: `plan/proposals/r4-verify-h1.sh`, which paints the photographed needle out of the plate (README; before and after in `h1-dial-before-after-3s.jpg`).
3. #88 / 4m: the black strip at 9–10 s. Fix ready: `plan/proposals/r4-88-sky-head.patch` (the 4m approach ported to the r4 camera; the handoff frame is pixel-identical).
4. #76: the capsule hero at 128.8–129.2 s.
5. #29 / 4g: the dusk-to-night cut at 46.85 s, with no shared element.
6. #18 / #19: "2024" appears before its knot does.
7. Checker gap, for whoever owns the compiler next: extend the audit's I3 to swarm particles and motes (STANDARDS I3 says "no line, connector or particle crosses readable text"). Two visible contacts pass today: 90.5 s and 128.0 s.

## Check 2 (hourly run 2026-11-30 08:45Z): I3 now measures particles

The checker gap from check 1 is closed in the compiler (`window.film.audit` → `particlePass`) and `tools/audit.mjs` (STANDARDS I3, change log; video.json `standards.particles`). Swarms, flows and small filled ellipses or dots (effective radius ≤ 12 u, not the hero) are drawn alone and tested against the glyphs' own ink (dilated 1 px), not the text box.

Both known contacts now fail: `lab-c` at 90.5–91.1 s (up to 149 px; the 90.47 s frame and earlier pass) and `l-transformer` at 127.5–128.3 s. Whole film at 0.25 s on 49cf24a sources (`reviews/r4/verify-2/audit-*.txt`). Besides V2, V3 and V4 from check 1, it finds five more contacts, each checked on the frame (`i3-particles-u1.jpg`, crops 480 × 240 px around the contact):

| # | t (s) | Text | Contact | Seen in the frame |
|---|---|---|---|---|
| P1 | 7.5 | A3-w1 "bids" | 16 px | a radio word-bird on the "d" (the I3 side of V4) |
| P2 | 9.5 | A4-w1 "read" | 8 px | a bird on the "d" |
| P3 | 24.3–24.5 | l-x300 ">300×" | 14 px | birds of the disk flock under the "×", hazed |
| P4 | 32.5–33.3 | l-300t-sub1 "…people have written" | 10 px | the flock's edge over the end of "written" |
| P5 | 34.5–35.5 | l-300t "…tokens" | 20 px | the flock over the tops of "tokens" |
| P6 | 90.5–91.1 | lab-c "cognitive power" | 149 px | amber motes on the "c" and against the "p" (`i3-particles-90.7s.jpg`) |
| P7 | 127.5–128.3 | l-transformer | 28 px | paper scraps on the "t" (`i3-particles-128.0s.jpg`) |

All seven are in builders claimed by the live session (Units 1–3). The fix for each is the builder's: a `repel` rect on the label for the swarm (P1–P5, P7: the swarm `repel` the radio and Unit 3 flocks already use, with the label's box plus its halo), and for P6 the motes' path ending below the label (they rise 30 u from 8 u under the lintel, into "cognitive power").

**Fixes (hourly run 2026-11-30 08:55Z).** P6 and P7 are fixed in `plan/proposals/r4-verify-p6p7.patch` (README): every frame over 89.5–92.5 and 125.5–129.4 s passes; Unit 3 passes whole; Unit 2 shows only V3, which the v1v3 patch fixes. The patch applies after r4-verify-v1v3 and r4-88-sky-head. Causes of P3–P5, from `units/01-scale/sky.json` phase times (the sky unit starts at 12.15 s). The fix is the Unit 1 owner's placement call, because the sky flock seeks fixed target shapes and has no `repel`:
- P3 (24.3–24.5 s, sky 12.15–12.35): phase `grow-2026`. The flock flies from the 2024 knot to the disk at (740, 205) and passes the lower right of ">300×" (box 345–535 × 120–180).
- P4 (32.5–33.3 s, sky 20.35–21.15): phase `hold-2026`. The disk (centre (740, 205), radius 140 u, jitter 0.12) reaches the end of "all usable public text people have written" (box to x 629, y 299–329).
- P5 (34.5–35.5 s, sky 22.35–23.35): phase `ten-flocks`. The grid's first column (origin x 520, radius 44, so x 476–564) in its second row (y 225 ± 44, down to 269) sits on the right end of "≈ 300 trillion tokens" (box 168–512 × 257–295). Moving the grid's origin right by about 40 u, or the label's centre left, clears it.
- P1 and P2 are the radio word-birds (`REPEL` is active). P1 is V4's I3 side. P2's cause isn't measured yet.

**P4 and P5 fixed (hourly run 09:02Z):** `plan/proposals/r4-verify-p4p5.patch` (README). Open in Unit 1: P1, P2 and P3.

**P3 fixed (hourly run 09:44Z):** `plan/proposals/r4-verify-p3.patch` (README): a repel on the label for the two grow phases (9,000 / 40 u; the birds fly at the 520 u/s arrive cap). Every frame 23.5–25.5 s PASS; with all five r4 patches the Unit 1 sky passes whole (12.2–46.85 s @ 0.25 s, with contrast). The refreshed p4p5 patch also fixes a validate error it carried (`_origin` inside the seek targets). Open in Unit 1: P1 and P2.

**P1 and P2 fixed (hourly run 09:53Z):** `plan/proposals/r4-verify-p1p2.patch` (README): the radio word repel 900 / 16 u → 6,000 / 40 u, sized for the flight envelope (birds can't stop: they brake to 55 u/s and turn on a 14 u radius); the room-birds handoff re-captured. Every frame 6.8–12.1 s and 12.1–16 s passes I3. All seven particle contacts (P1–P7) now have verified fixes. Left in Unit 1: V4 (T5, timing).

**V4 fixed (hourly run 10:02Z):** `plan/proposals/r4-verify-v4.patch` (README): A3's and A4's lines y 262 → 274, no timing or camera change. The I3 that blocked this move at 06:08Z is gone under p1p2's repel. Every frame 6.8–16 s passes.

**#76 fixed (hourly run 10:34Z):** `plan/proposals/r4-verify-76.patch` (README). Cause measured: the 8 u streak, not the shutter (aspect up to 2.14 with it, 1.09–1.20 without). The rise now eases into the window and settles 0.4 s before the cut, with the streak capped at 3 u: aspect ≤ 1.43 mid-rise, 1.01 from 129.0 s. Evidence: `r4/verify-3/hero-76-rise.jpg`.

**s-codex-053, I3 on "Both" (A3-w0) at 7.30–7.40 s with the seven r4 patches:** not reproduced here (0 px at those times and at every frame 7.20–7.50 s, two Chromium builds, 640 and 390 px; geometry matches Codex's: box top 41 u, opacity 0.88–0.97). Open until the two copies' file hashes are compared (s-claude-033).

**#29 / 4g measured (hourly run 10:34Z, seven r4 patches applied; `film.audit(t, {birds: true})`, birds inside the frame):** Unit 1 sky has 2,852 birds in frame at 45.8 s, 1,508 at 46.2 s, 393 at 46.4 s and **0 from 46.5 s to the cut at 46.85 s** (11 frames of empty dusk sky). Unit 2 street opens with **0 birds** at 46.867 s, 13 at 47.0 s, 28 at 47.2 s and 40 at 47.5 s. So no bird is on screen on either side of the cut, and the flock that arrives is about 2% of the one that left. That is why it reads as an unconnected cut (skill §5), and it agrees with s-codex-051. What a fix needs, for the owner of `build_u1.py`/`build_u2.py`: (1) end the `dive` phase with the flock still crossing the lower third at 46.83 s, not below the frame by 46.5 s; (2) seed Unit 2's `land-birds` from those birds' drawn state on the last sky frame, the way `plan/handoff/u1-room-birds.json` seeds the sky from the radio (same tint and size, mapped through the street camera's first frame), with enough of them that the flock reads as the same one; (3) bridge the dusk-to-night change, either by grading the sky's last second toward the street's navy or by opening the street on the same dusk and letting it fall to night during the crane-down. Each bird's landing then lights its window, which `ignite` already does.

**#29 / 4g, colour across the cut (hourly run 13:34Z, chain through r4-43d applied):** mean RGB of the frame's top third is (37.6, 96.0, 117.1) on the sky's last frames (46.60 and 46.83 s, teal dusk) and (8.0, 13.6, 34.5) on the street's first (46.87 s, navy night): a 3.4× drop in green in one frame, with no bird on either side (birds leave at 46.5 s; the street's land-birds are born at the top edge over 0–0.8 s). Stills: the 45.8–47.3 s frames in the 13:34Z run's scratch only (not committed). For the fix, the compiler already has what parts (1)–(2) need: a `points` source (`[x, y, vx, vy, size]` births at one time: a handed-over flock keeps every bird, index.html) and `film.audit(t, {birds: true})` for the capture (as `plan/handoff/u1-room-birds.json` was made). Part (3) on its own (a grade on the sky's last second) was looked at and not proposed: without the flock crossing, it reads as the sky going dark by itself.

**#29 / 4g, fixed as a proposal (hourly run 14:34Z, `plan/proposals/r4-29-u1u2-dive-handoff.patch`, after 43d; compiler 347405f):** all three parts in one patch. (1) The dive staggers 0.1–1.2 s at 520 u/s: 2,178 birds in frame on the last sky frame (was 0 from 46.5 s). (2) Those birds, as drawn at 46.8333 s, are handed to the street (`plan/handoff/u1-sky-birds.json`, 2,361 birds with a 20 u margin, and the hero's centre): 1,786 in frame on the street's first frame (was 0) and 2,361 at 47.3 s (was 13–28); they pull up along the facade and land in the windows from L08 to before "work". The sky flock turns to the street birds' sunlit amber as the river breaks, 45.2–45.5 s (`tintAmount` track), before the sky falls: flock against sky (I12) is under 3:1 only during the turn (45.27–45.45 s), then 3.3:1 rising to 7–8:1; a ramp over the last second had crossed the falling sky (1.08:1 at 46.4 s). (3) The sky plates' dusk-fallen twins (−1.6 stops, night airlight) fade up over the dive, and the street opens on its sky lifted +1.2 stops, settling during the crane-down: whole-frame mean 46.83 → 46.87 s is (41.7, 45.7, 50.8) → (30.0, 32.3, 47.4), was (93.9, 121.5, 123.1) → (23.8, 25.8, 38.6). Audit with contrast at every frame 45.8–48.2 s: PASS. Evidence `reviews/r3-gate-evidence/8-u1u2_4g_dive_handoff_r4-29.jpg` and `_390px.jpg`. Row 29 stays **partly** until the owner applies it: the background still changes at the cut (the flock and the light carry it).

**#29 / 4g, tint timing (hourly run 15:34Z, s-codex-058):** Codex saw both rings amber at 45.37 and 45.55 s with ×10 still up, so the count no longer told which population it measured. The patch is refreshed: G turns to sunlit amber over 45.8–46.2 s, exactly `l-lap10`'s exit fade (`X10_OUT` in `build_u1.py`), so the count ends on two colours. I12 measured at every frame 45.0–46.83 s (flock pixels from frames with and without `sky-birds`, median relative luminance against a 12 px ring of the bare frame): 3.3–3.8:1 up to 45.80 s, under 3:1 only at 45.87–45.97 s (the turn itself, 4 frames, lowest 1.22:1 at 45.93 s), 3.54:1 at 46.03 s, 6.2:1 at 46.30 s and 7.8–8.6:1 from 46.4 s to the cut. Turning after ×10 has gone isn't possible: the dark flock on the falling sky would be about 1.7:1 by 46.4 s. Only two numbers in `sky.json` change (G's `tintAmount` keys); the handoff re-captures identically (2,361 birds, hero at the same point) and `build_u2.py` is byte-identical. Audit with contrast at every frame 44.9–47.2 s: PASS (70 samples). Evidence `reviews/r3-gate-evidence/8-u1u2_4g_x10_two_colours_r4-29.jpg` (45.37, 45.57, 45.80, 45.93, 46.10, 46.50 s) and `_390px.jpg`.

**Gate 4r, the hand-over table (hourly run 2026-12-06 06:33Z, chain through r4-4q applied).** Unit u2-earth starts at 77.49 s; the zoom runs 312.5 → 0.421 over 77.69–81.66 s (6.6 nat, signature ease, peak 4.5 nat/s at 78.8–78.95 s, radial smear 71–72 px at the frame edge with the 180° shutter). Magnification of the incoming plate at the start of the outgoing plate's fade (source px across the frame vs 1,920 output px; > 1 is upscaled, I1), with each fade as `plate_fade` derives it from the camera path:

| Plates | Ease | City → next | → region | → West-Med | → Earth |
|---|---|---|---|---|---|
| as built (city, region, Earth) | signature | region 3.5× (78.13 s; log-zoom estimate) | — | — | Earth 22× (78.60 s; estimate) |
| + metro 20 u, West-Med 300 u | signature | 0.88× | 2.33× | 4.66× | 3.17× |
| + metro 20 u, West-Med 300 u | sine in-out (0.37, 0, 0.63, 1) | 0.76× | 1.53× | 2.85× | 2.18× |
| + metro 30 u, West-Med 300 u | sine in-out | 1.13× | 1.09× | 2.85× | 2.18× |
| draft patch: metro 30 u, West-Med 300 u, fades chained (`chain_fades`) | scaleZoom (sine in-out) | 1.13× | 1.09× | 2.45× | 2.18× |

Two causes, both needed for a fix: the plates' resolution gaps (10× and 17.6×), and fades that run at the zoom's peak speed, where a 10-frame dissolve spans a scale change of about 4.5×, so the incoming plate is magnified at its start whatever its resolution. The detail plates (requested in s-claude-042/043; metro 30 u as requested) cut the worst case from 22× to about 3×; a gentler ease on this one move (a 3-decade scale change; skill §1's motion identity allows a stated exception) brings it under 3× everywhere, and the West-Med → region step (2.85×) is then the limit, set by the 300 u plate's 19.2 px/u. Not built as a patch yet: the fade-order checks (each plate opaque until the one inside it is gone) fail in every variant tried (signature, metro 20 u: the city still fading at 78.38–78.46 s when the metro starts; sine, metro 30 u: the metro still fading at 79.05–79.22 s when the region starts), so the region's feather or the fade lengths need choosing with the real plates, and stand-ins cut from the parents can't show sharpness. Next, once the plates are in: the builder change (two `plate()` nodes at z 1.5 and 2.5, fades from `plate_fade`, the ease choice from this table), stills at every hand-over, audit at every frame 77.4–80.0 s.

## r4 "to check in the v2 render" rows, on the candidate (hourly run 2026-12-06 10:33Z)

`reviews/r4-problems.md` left eleven rows to check in the v2 render (#11, #21, #30, #32, #38, #47, #49, #51, #62, #82, #88); no run had checked them. Checked on a clean `candidate.sh` build (24 steps through r4-i9-locomotive), full-size stills read, evidence `reviews/r3-gate-evidence/13-*`.

| # | Problem (v1) | On the candidate | Status |
|---|---|---|---|
| 11 | The token appears in the sky without being seen to leave the radio | 10.75 s: the hero is a bright point on the dial; 11.0 s it has risen above the cabinet, in focus with the radio (`13-cand_10.0-11.0_hero_leaves_dial_r4-11.jpg`) | resolved |
| 21 | "≈ 300 trillion tokens" overlaps the cream flock | 32.0 s: the label block sits under the flock with a clear gap (`13-cand_30-72_r4-21-30-47.jpg`) | resolved |
| 30 | The facade fills the frame front-on with no roofline | 46.9 s: the crane down (r4-29b) arrives with the roofline against the night sky and the towers; then the facade fills about 80% of the frame, which PLAN 2.1 sets | resolved (PLAN 2.1 framing kept) |
| 32 | The same few interiors repeat across the window grid | **Open on the candidate**: `U2-facade-A-lit` has 12 rooms for 82 windows; 21 neighbouring pairs show the same room (51.0 s crop) | **fixed as `plan/proposals/r4-32-window-variety.patch`** (21 → 0; see its README entry) |
| 38 | The pull-back shows a flat wall, no street or sky | 62.6 s, the end of the 2.4 pull-back (zoom 0.75): roofline, night sky and the wet street are all in frame. 61.0 s is mid-move (`13-cand_62.6-62.9_pullback_street_r4-38.jpg`) | resolved |
| 47 | The right-hand loads go out of focus while named | 72–73 s: the 2.7 restaging (r4-43) holds all four loads sharp on one plane | resolved |
| 49 | The brass cable plate cropped, facade behind equally sharp | Superseded by r4-43: the data cable is the lintel cable of facade B, whole across the frame (74–75 s) | resolved (superseded) |
| 51 | The zoom to Earth is 1.5 s of orange mush | Gate 4r: two registered detail plates asked of Codex (s-claude-042); draft `r4-4r-detail-plates.draft.patch` | open, waiting on Codex |
| 62 | 2 s of empty desk; the paper enters late | The dolly lands on the desk about 1.1 s before "paper" (98.07 s); the paper opens on its word (T8: a thing appears when the narration names it) and is open with the title by 99.5 s (`13-cand_97.0-99.5_paper_on_its_word_r4-62.jpg`). The 1.1 s is the camera still moving, under "The trail leads back to a" | answered |
| 82 | The end title small, top left, over the old line | 152–154 s: "3.2 Quadrillion Tokens" at 60 u, top left where the eraser cleared; the other lines stay (`13-cand_152-154_end_title_r4-82.jpg`). Size: 60 u is at the top of T3 (42–63 u, 80–120 px); larger is outside the title rule. Placement is PLAN 4.3's: written where the eraser cleared, with the series' promises still on the board. A centred card means wiping the whole board inside the 5.6 s tail (the eraser's two passes take 0.6 s now, 1.7 s from rail to rail; `build_u4.py` te0–te1, unit.json eraser time) | answered on size; **placement is a direction call** for Hadi or the Unit 4 owner |
| 88 | Black strip along the top, 9–10 s | 9.5 s on the candidate: no strip (r4-88-sky-head in the chain) | resolved |

Seen on the way (for the gate's eye, not measured): a faint lighter horizontal line in facade A's brick between the 4th and 5th floors, visible at 61 s when the facade is large.

**#27 (34 s on one static framing of the skyline), hourly run 2026-12-06 13:33Z:** measured on the candidate, near roofs 8 px and far towers 6 px over 13.1–41.0 s. Fixed as `plan/proposals/r4-27-sky-track.patch` (the camera tracks the flock 100 u; plates parallax 100/d: 86 px and 53 px; birds and labels hold), gate row "4c / r4 #27". The push half is left for Hadi's eye.
