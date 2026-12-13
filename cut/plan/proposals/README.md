# Proposals for claimed work

Patches here change files that another session owns (an item marked `[~]` in `WORKLOG.md`). The hourly run doesn't edit claimed files; it builds and verifies the fix in a scratch worktree and leaves the patch here for the owner or Hadi to apply. Nothing here is in the film until someone applies it.

## u2-gate-4l.patch (hourly run, 2026-11-30 02:34Z)

Gate finding 4l: Unit 2 r3 fails Step 1's measured picture checks. This patch fixes every 4l failure in `plan/build/build_u2.py` and carries the regenerated `units/02-work/*.json`. It changes picture only; no audio, timing or unit duration changes (each unit keeps its start and end).

Apply on the branch at d327cdb or later: `git apply cut/plan/proposals/u2-gate-4l.patch` from the repo root, then `python3 cut/plan/build/build_u2.py` (it reproduces the patched JSON byte for byte).

| 4l failure | Change | Rule |
|---|---|---|
| Street hero core 1.9 u, field 16 u (47.1–52.4 s) | `**hero_swarm()` from `lib.py` | I13 |
| Window glyphs (lights-A/B/C) 1.21 u, windows-A2 1.62 u | glyph width 1.6 → 2.8 u world and `strokeRole: "secondary"` (inner detail of a window): ≥ 2 u at the pull-back's widest zoom 0.75 | L3 |
| Notice English lines 26.6 u, Spanish 31.6 u (65.8–68.1 s) | the whip lands at zoom 2.15 (was 1.7) and pushes on to 2.4; the English fades in after the landing; same world text size, so the I11 fit is unchanged | T1 |
| Notice Spanish lines 2.38–2.84:1 | ink #1F4E9A → navy #08183F | T6 |
| "token stream → intelligence" at the frame top, doubled by the tilt's motion blur (73.8–77.3 s) | appears after the tilt lands (`t_tok + 0.25`); label at world y 600 and the camera lands at y 820 (was 840), so it sits inside title-safe and above the overhead wire (at y 640 the wire ran through it) | T5, I3, skill §5 |
| q0/q1 29.8 u at 53.6 s | the question types from `t_glass + 0.3` (was + 0.15) at 40 cps (was 30), with an assertion that it finishes before the answer | T1 |
| v1 "Pick up milk" left edge at 48 u during the 6% push | x 190 → 205 | T5 |
| card-title 31.6 u, card-sub 22.8 u while the card scales in (the whole-film 0.25 s grid caught it at 25.6 u) | the card lifts in from scale 0.85 over 0.4 s (was a grow from 0.25 over 0.65 s); text 36 → 40 u and 26 → 30 u at end size, so 34 and 25.5 u at 0.85 (fits the card: 110 and 107 u of 130); texture lines moved down to clear the larger sub-line; the card fades out over 0.12 s as the whip to the city starts (at 60.1 s the whip carried it out of frame while opaque, T5, seen only on a per-frame grid) | T1, T2, T5 |
| lab-e leaves frame on the tilt (73.6–74.1 s) | exits before the tilt starts (`t_tok − 0.55`) | T5 |
| lab-p top at 28 u (86.8–89.1 s) | y 52 → 62 | T5 |

**Verified in the scratch worktree:** `validate.mjs` 0 errors; the card span 58.9–60.19 s audited at every frame (0.033 s) PASS; `audit.mjs --from 46.85 --to 93.63 --step 0.25 --contrast` PASS (it failed I13, T1 ×11, T2, T5 ×4, L2 ×4, T6 ×4 before); `--step 0.1` on the energy unit (69.65–77.49 s) PASS; the notice's Spanish lines measure 4.60–6.56:1; the hero core 4.01–4.24 u, field 34.0–36.0 u. Full-size stills read at 47.5, 53.9, 57.9, 59.55, 61.5, 68.6, 73.0, 75.0, 77.3 and 87.5 s.

**Whole film with the patch applied:** `python3 tools/preflight.py --stems DIR --audit` (the delivery check, gate 4l): validate 0/0; loudest effect −21.6 dB re narration; A10 509 frames PASS; picture audit with contrast, 618 samples over 0–154.4 s: PASS; **PREFLIGHT PASSED** (it fails on the branch today, all in Unit 2). 

**Summary card, one must-read word (hourly run 2026-11-30 04:34Z, s-codex-047):** the card is settled for only about 0.36 s (59.61–59.97 s) before it fades with the whip, too short to read "Summary" and "3 key points" on first viewing. The narration says only "a summary", so the card now carries one must-read word, "Summary" (T1), and shows the three key points as three bulleted texture lines (T4) instead of a second line of words. One word needs about 0.33 s at the BBC's 180 words a minute; "Summary" reads from about 59.4 s (stills 59.30–60.00 s read at full size). No timing changes. Verified: validate 0 errors; audit with contrast 58.9–60.19 s at every frame (0.033 s) and 56.64–60.19 s @ 0.1 s PASS; the patch applies to the branch (`git apply --check`).

**Still left for the owner (not 4l):** the card is on screen about 0.9 s in all, under T8's 2–6 s for a callout. Meeting T8 means moving the whip into L11 (the street pull-back starts on L11 at 60.42 s), which is a timing decision for the owner or Hadi.

## u1-gate-4m.patch (hourly run, 2026-11-30 03:34Z)

Gate finding 4m: a black strip along the frame top of the radio room, 9.0–10.5 s (rows 0–12 at x 500–1660 px, mean luminance 0.2–1.8). During the pull-back, the window opening runs above the frame. The sky plate (`out-sky`, d 8, back-projected for the handoff) had its top edge 6.2–9.4 u inside the frame from 8.5 to 11.0 s, measured with `render.mjs probe` on `window.film.depth`. It's the same family as 4d. The change is picture only: no audio, timing or lock changes. `sky.json` is untouched.

Apply on the branch at 31fbda6 or later: `git apply cut/plan/proposals/u1-gate-4m.patch` from the repo root, then `python3 cut/plan/build/build_u1.py`, which reproduces the patched `radio.json` byte for byte. It applies independently of `u2-gate-4l.patch`.

| Change | Rule |
|---|---|
| `out-sky-head`: the sky plate's own top 4.5% (21 u, flat night blue, green 47–49), cropped, mirrored with `scaleY` −1 and set 4 u behind the plate's top edge, so the two blurred edges leave no seam. It has the same depth, haze and grade as the plate. | Skill §2 (black gaps), I6 |
| `head_check()` asserts the sky reaches at least 3 u above the frame top wherever the opening's top is out of frame, over the whole room camera move. A negative test with the head removed trips it. | Gate 4m |

**Verified in the scratch worktree:** `validate.mjs` reports 0 errors. The top rows at 9.5 s now measure 42.6 / 57 / 65.5 / 67 at rows 0/4/8/12 (before: 1.1 / 0.8 / 1.1 / 7.6). Row 0 is under the vignette, the same as on the untouched 12.0 s frame. `audit.mjs --from 0 --to 12.2 --step 0.25 --contrast` passes. The 12.133 s handoff frame is pixel-identical to the branch (max difference 0). Stills at 7.0–12.2 s were read at full size (`reviews/r3-gate-evidence/5-radio_top_4m_after.jpg`: 9.5, 10.0 and 8.5 s, with no seam).

## u1-gate-4i.patch (hourly run, 2026-11-30 03:34Z; apply after u1-gate-4m.patch)

Gate finding 4i: each line of agent words stepped down from left to right ("read." about 20 px under "contract" at 3.0 s, and the same at 6.0 and 10.0 s). Every word drifted (x +5, y −9 u) from its own onset, so earlier words had risen further by the time later ones appeared. The change is picture only: the radio sound, the lock and every word's onset and lifetime are unchanged.

Apply: `git apply cut/plan/proposals/u1-gate-4m.patch`, then `git apply cut/plan/proposals/u1-gate-4i.patch`, then `python3 cut/plan/build/build_u1.py`, which reproduces both `radio.json` and `sky.json` byte for byte (checked in a clean worktree). All three proposals apply together.

| Change | Rule |
|---|---|
| One drift per line, from its first word's onset to the line's end; each word keeps only its own 6 u entrance rise on top. Settled words share a baseline at every frame. | 4i; skill §4 (a group moves as one) |
| `plan/handoff/u1-room-birds.json` re-captured with the command in its `_about` (452 birds). The words' birds are born from slightly different pixels, so their state at 12.133 s changes, and the sky unit's W population reads it. That is why `sky.json` is in the patch. | Gate 4a (birds cross the handoff) |

**Verified:** validate 0 errors. Audit 0–16 s @ 0.25 s with contrast: PASS. Audit 2–12.2 s @ 0.1 s (I3, the swarm `repel` rects): PASS. Stills at 3.0, 6.0 and 10.0 s show one baseline per line (`reviews/r3-gate-evidence/5-radio_baselines_4i_after.jpg`). The 12.133 and 12.2 s frames show the word-birds continuous across the handoff.

**Not in this patch (layout, the owner's call):** the reviewer also noted that every line crosses the window jamb (x ≈ 400–580 px), running from the dark wall onto the sky. Every line passes T6 there (halo). Keeping the lines on one side is a composition change against PLAN 1.1–1.5.

## u1-gate-4c.patch (hourly run, 2026-11-30 03:34Z; apply after u1-gate-4m.patch and u1-gate-4i.patch)

Gate finding 4c, the labels part. "2026" came in at "three" (23.0 s) over empty sky, on the spire's tip. The flock that becomes the disk was parked at x 1160–1260, well past the frame, so the disk took 1.5–2 s to fill and was still entering through the right edge at 24.2 s. The 2024 knot is unchanged. The change is picture only, and `radio.json` is unchanged by this patch.

| Change | Rule |
|---|---|
| The leaving flock parks just past the frame edge (line x 1045–1085; the visible right edge is x 984 at zoom 1.06) and starts back at "than" (22.79 s, 0.21 s before "three"), with a 0.5 s stagger (was 0.8). The 2024 knot still streams into the disk at "three hundred" (its own phase, `grow-2026-knot`), as PLAN 1.9 says. | 4c; I5 |
| "2026" comes in at "hundred" (23.2 s), on screen 2.03 s, at x 660, clear of the spire and still under the disk (x 600–880). | T8, I3 |

**Verified:** validate 0 errors. Audit 20.5–26 s @ 0.1 s with contrast: PASS. Audit 12.2–46.8 s @ 0.25 s with contrast: PASS. Stills at 23.5, 24.0 and 24.2 s (`reviews/r3-gate-evidence/5-sky_2026_4c_after.jpg`): the disk is inside the frame and under "2026" from 24.0 s (it had only begun entering then). Rebuilt byte for byte from 4m + 4i + 4c in a clean worktree.

**Still open in 4c (not in this patch):** the disk is still coming in through the frame edge during the label's first 0.3 s; a disk that grows out of the knot itself would remove that. The sky also holds one locked frame for 34 s. PLAN 1.7's slow pan was measured at ±5 px, so the parallax layers barely move. Both are the owner's direction calls.

## u2-gate-4n4.patch (hourly run, 2026-11-30 04:34Z; apply after u2-gate-4l.patch)

Gate finding 4n, fix (4): the 2.10 machines had no contact shadows and no common scale. All four were drawn on the same 175 u canvas, so the locomotive looked smaller than the loom and the steam engine hung out over the water. This patch changes picture only, in `power.json`. Timing and audio are unchanged.

Apply: `git apply cut/plan/proposals/u2-gate-4l.patch`, then `git apply cut/plan/proposals/u2-gate-4n4.patch`, then `python3 cut/plan/build/build_u2.py`. The rebuild reproduces the patched JSON byte for byte (checked in a clean worktree).

| Change | Rule |
|---|---|
| Each machine stands on the quay's ground plane at its real height, 54 u per metre at the front row. With distance it shrinks by the ground's perspective, (foot − horizon) / (front − horizon), with the horizon at about y 300 u where the quay edge and the rails converge on U2-industrial. Each image is sized from its own alpha box, so the subject, not the canvas, has that height, and its feet sit on the ground. Results: steam engine 164 × 223 u (3.0 m), loom 112 × 150 u (2.1 m), printing press 123 × 155 u (2.2 m), all at the front (y 478–486); locomotive 95 × 176 u (4.4 m), on the rails behind at y 372. | One scale (gate 4n); I8 (relative scale, perspective) |
| Every machine stands on the paving. The engine's left foot is clear of the quay edge (x 359 u at y 482), the press is inside action-safe (right edge 942 u), and none overlap. | I5; skill §2 |
| A contact shadow under each machine (a multiply ellipse on the paving, which appears with the plate). | I8 (cast and contact shadows) |
| The builder asserts each front-row subject is ≥ 112 u tall and every subject is ≥ 112 u on its longer side. | I9 |
| **Cognitive side:** each of the four people stands in their own lit opening of the lobby, measured on a full-size frame at 91.2 s. Their feet are on the opening's floor line and each is clipped by that opening (`through`), not by the whole lobby band. Each subject is 35 u tall in world units (149 u at zoom 4.25), or as wide as its opening allows: the translator's desk is 125 u. The engineer, who was cut off at the frame edge, now has the fourth opening. The token motes start on each lintel, below "cognitive power" (from higher up they crossed the label and pulled it to 4.14:1, T6). | Gate 4n (4); I9; I3, T6 |
| "physical power" leaves at "era" instead of era + 0.3 s. The pan's zoom-and-pan path pulls out to 0.91 mid-move, which drew the label at 32.9 u at 89.4 s (T1; it was in the 4l-patched film too, caught on a 0.1 s grid). It is on screen about 2.5 s (T8). | T1, T8 |

**Verified:** validate reports 0 errors. Audit with contrast, 84.61–93.63 s @ 0.1 s: PASS (before: T1 ×1 at 89.4 s). Stills at 85.9, 87.5, 89.0, 90.7, 91.2 and 91.8 s were read at full size (`reviews/r3-gate-evidence/6-u2_2.10_machines_4n4_before_after.jpg` and `6-u2_2.10_figures_4n4_before_after.jpg`, before on top).

**Left for the owner:** the engine's plinth still meets the quay coping near its front-left corner, so the owner may want to nudge it right by a few units.

## r4-verify-v1v3.patch (hourly run, 2026-11-30 05:49Z)

The three audit failures that r4 batches 1–2 introduced (`reviews/r4-verify.md`, V1–V3), fixed in the builders and regenerated. It changes picture only and keeps every time. Apply on 2baafda or later: `git apply cut/plan/proposals/r4-verify-v1v3.patch`, then `python3 cut/plan/build/build_u1.py` and `build_u2.py`; both rebuild the patched JSON byte for byte.

| Failure | Change | Rule |
|---|---|---|
| V1: `l-google` 4.49:1 at 18.0–20.0 s (30 u since r4 #17; halo blur 10) | halo blur 12 (`halo(40)`) on that label only: 4.88–5.38:1 measured at 0.1 s over 17.5–20.6 s | T6, R5 |
| V2: `knot-ring` 2.2 u at 21.5–23.5 s | 3.2 u (6.1 px); its `_rule` said L1, and a mark that points at a subject is a primary stroke | L2 |
| V3: the voice wave covers 4.8% of "Pick up milk" at 57.5 s | the line is centred 48 u above the wave's axis (was 0.7 em): its box (±19 u) clears the wave's ±22 u peaks | I3 |

**Verified in a scratch worktree:** audit with contrast 17–24 s @ 0.1 s PASS, 55.5–60.5 s at every frame PASS; stills at 19.0, 22.5, 57.2, 57.5 and 58.0 s read full size (the ring circles the knot's birds; the note types above the fading wave). Whole film with the patch: `audit.mjs --from 0 --to 154.4 --step 0.5 --contrast` PASS (309 samples; on 2baafda without it: FAIL T6, L2, I3).

## r4-verify-h1.sh (hourly run, 2026-11-30 05:56Z)

r4-verify H1: the rectified radio plate `U1-radio-front.png` carries its own photographed needle (red, slightly slanted, mid-dial), so with the animated needle layer the dial shows two needles, one fixed and one moving (v1 had the same double). The script paints the photographed needle out with the new video-agnostic `tools/paint_out.py`. Inside a box it masks the pixels whose red-minus-green stands out from the row's median, and fills each masked run horizontally, so the dial's horizontal scales stay continuous. The script is used instead of a 7.6 MB binary patch. It's deterministic: the plate's SHA-256 starts `9cc95314c66efd9c`. No JSON changes (`build_u1.py` rebuilds byte for byte), and the glow and needle layers are untouched (the glow is a uniform field, with no needle in it).

**Verified in a scratch worktree:** the plate at 2× shows the scales continuous with no red left (a faint dark trace, invisible at film scale, where the radio is drawn about 5× smaller). Film stills at 1.0, 3.0, 6.0, 9.5 and 11.5 s show one needle, the moving one (`reviews/r4/verify-1/h1-dial-before-after-3s.jpg`).

## r4-88-sky-head.patch (hourly run, 2026-11-30 06:00Z)

r4 #88 (gate 4m) under the r4 radio framing. The u1-gate-4m patch no longer applies, because batch 1 rewrote the room camera, so this ports it. During the pull-back the window opening runs above the frame, and the back-projected sky plate (d 8) stops inside it: rows 0–10 of the frame at 9.5 s average 2/255 on 2baafda. The patch extends the plate upward in the room only, using its own top 4.5% mirrored and 4 u behind the plate, and asserts coverage over CAM_START → CAM_PULL → CAM_HAND (`head_check`). It applies alone or after r4-verify-v1v3.

**Verified in a scratch worktree:** `build_u1.py` passes its asserts; rows 0–10 average 54–58/255 at 8.5–11.0 s (vignette only); `r4-88-after-9.5s.jpg` shows no strip or seam; the 12.133 s handoff frame is pixel-identical (max difference 0); sky.json is unchanged. The audit with contrast 0–12.2 s @ 0.25 s fails only T5 on `A3-w0` at 7.3 s, which fails identically on the branch without the patch (r4-verify V4).

## r4-verify-p6p7.patch (hourly run, 2026-11-30 08:50Z)

r4-verify check 2: the audit's I3 now measures particles on the glyphs (7dfd079), and finds seven contacts, each confirmed on the frame. This patch fixes the two outside Unit 1. It changes `plan/build/build_u2.py` and `build_u3.py` and carries the regenerated `units/02-work/power.json` and `units/03-origin/desk.json`. Picture only; no timing changes.

| Contact | Change | Rule |
|---|---|---|
| P6: amber motes on "cognitive power" at 90.5–91.1 s (up to 149 px of particle on ink) | the motes start 4 u inside each lobby opening's head instead of 8 u above it on the lintel. Under the 4.2 push the lintel row is the label's row | I3 |
| P7: paper scraps on the "t" of "the Transformer" at 127.5–128.3 s | the title's `repel` goes from strength 900 and margin 14 u to 1800 and 30 u, and its rect gets 12 u more at each end. The far depth band draws at parallax 0.9, off the simulated position, so one scrap still touched the "t" at 128.2 s with the wider margin alone | I3 |

**Verified in a scratch worktree:** the builders reproduce the branch's JSON byte for byte before the change. `audit.mjs --contrast` at every frame (0.033 s) over 89.5–92.5 s and 125.5–129.4 s: PASS (both failed before). Unit 3 whole (93.6–129.5 s @ 0.25 s, with contrast): PASS. Stills read at full size: at 90.7 and 90.9 s the motes rise inside the openings, clear of the label and still visible; at 127.0, 128.0 and 128.6 s the scrap stream passes under the title as one wheeling flock. Applies together with r4-verify-v1v3.patch and r4-88-sky-head.patch (in that order), and the builders then reproduce the patched JSON byte for byte.

P1–P5 are in Unit 1 (`build_u1.py`, radio and sky flocks) and aren't in this patch.

## r4-verify-p4p5.patch (hourly run, 2026-11-30 09:02Z)

r4-verify check 2, P4 and P5: the sky flock's target shapes lay on two Unit 1 labels. Changes `plan/build/build_u1.py` and carries the regenerated `units/01-scale/sky.json`. Picture only.

| Contact | Change | Rule |
|---|---|---|
| P4: the held 2026 disk on the end of "all usable public text people have written" (32.5–33.3 s) | disk centre (740, 205) → (760, 195) (`DISK_C`, in its three phases), radius kept at 140 u (the 300× area); the hero's point moves with it. Right edge 900 u, inside action-safe | I3 |
| P5: the ten-flocks grid's second row on "≈ 300 trillion tokens" (34.5–35.5 s) | grid origin y 120 → 100: the second row spans 205 ± 44, 8 u above the label's box | I3 |

**Verified:** the builder reproduces the branch's `sky.json` byte for byte before the change. On the branch alone: audit with contrast 30–46.85 s @ 0.1 s PASS. Together with r4-verify-v1v3, r4-88-sky-head and r4-verify-p6p7 (all four applied in that order; the builder then reproduces the JSON byte for byte): Unit 1 sky 12.2–46.85 s @ 0.25 s with contrast fails only P3 (">300×" at 24.4 s, the grow-2026 transit, not in this patch). Stills at 32.75 and 35.0 s read at full size against the branch: the disk and the grid clear the labels, and the grid's top row stays inside action-safe at about 36 u.

Still open for the Unit 1 owner: P1 and P2 (radio word-birds on "bids" and "read") and P3.

## r4-verify-p3.patch (hourly run, 2026-11-30 09:44Z)

r4-verify check 2, P3: birds of the grow-2026 transit on ">300×" (24.2–24.5 s, 25 px of particle on the "×"). Changes `plan/build/build_u1.py` and carries the regenerated `units/01-scale/sky.json`. Picture only; no timing or target changes. Apply after r4-verify-v1v3, r4-88-sky-head, r4-verify-p6p7 and r4-verify-p4p5 (in that order).

| Contact | Change | Rule |
|---|---|---|
| P3: the 2024 knot and the returning flock pass under the "×" of ">300×" on their way to the 2026 disk | `X300_REPEL` on the phases `grow-2026` and `grow-2026-knot`: the label's measured frame box (345–535 × 120–180) taken into the swarm's world through the sky camera at rest (x 512, y 281.25, zoom 1.06), strength 9,000, margin 40 u, from 0.2 s before "than" to L04. Unit 3's title values (1,800 / 30 u) only moved the contact to the "×"'s right end (20 px): these birds fly at the 520 u/s arrive cap, and stopping that inside 40 u needs about 3,400 u/s² on average (v²/2d), 6,800 at the margin's inner edge | I3 |

**Also in this round, r4-verify-p4p5.patch refreshed:** its `_origin` note sat inside the seek `targets` of `ten-flocks`, so `validate.mjs` failed ("unknown seek target _origin") on any tree with that patch applied. The 09:06Z run verified it with the audit only. The note now lives inside the `grid` target; the picture is unchanged (`_` keys are notes).

**Verified in scratch worktrees:** with all five r4 patches applied in order, `build_u1.py` reproduces the patched `radio.json` and `sky.json` byte for byte; `validate.mjs` 0 errors; audit at every frame (0.033 s) over 23.5–25.5 s PASS (was I3 25 px); audit with contrast over 21–27 s @ 0.1 s and the whole sky unit 12.2–46.85 s @ 0.25 s PASS. Stills at 23.9, 24.2, 24.4 and 24.7 s read at full size: the knot streams under the label into the disk, with no visible kink at the margin. The refreshed p4p5 still applies to the branch alone (`git apply --check`).

Open in Unit 1 for the owner: P1 and P2 (radio word-birds on "bids" and "read").

## r4-verify-p1p2.patch (hourly run, 2026-11-30 09:53Z)

r4-verify check 2, P1 and P2: radio word-birds on readable words. Changes `plan/build/build_u1.py`, regenerates `units/01-scale/radio.json`, re-captures `plan/handoff/u1-room-birds.json` (the command in its `_about`; re-capturing on unchanged sources reproduces the file byte for byte) and regenerates `units/01-scale/sky.json`, whose W population reads it. Picture only. Apply after r4-verify-p3 (the full order: v1v3, 88-sky-head, p6p7, p4p5, p3, p1p2).

| Contact | Change | Rule |
|---|---|---|
| P1: A2's birds on "bids compared." (7.4–7.6 s, 30 and 14 px) | the word repel (`REPEL`) goes from 900 / 16 u to 6,000 / 40 u. The flight envelope keeps every bird above 55 u/s and turning at most 4 rad/s, so a bird brakes from the 190 u/s cap and then turns away on a 14 u radius; the margin has to hold both. Measured at every frame: 2,600 / 20 u left 14 px, 4,000 / 32 u left 19 px, 6,000 / 40 u clears both | I3 |
| P2: a bird on the "d" of "read" (9.5–9.6 s, 9 px) | same change (gone from 2,600 / 20 u up) | I3 |

**Verified in scratch worktrees:** with all six r4 patches applied in order, `build_u1.py` reproduces `radio.json` and `sky.json` byte for byte; `validate.mjs` 0 errors. Audit at every frame over 6.8–12.1 s: only T5 on `A3-w0` at 7.2–7.4 s (V4, unchanged, the owner's timing call). Audit with contrast 0–12.2 s @ 0.25 s: the same T5 only. Audit at every frame over 12.1–16 s (the handoff and the W birds leaving the sky): PASS. Stills at 3.3, 6.6, 7.45, 8.3, 9.5, 10.7, 12.1 and 12.2 s read at full size: every line is clear of birds, the words' own birds still lift out of them, and the flock is continuous across the 12.15 s cut.

With this patch every particle contact r4-verify check 2 found (P1–P7) has a verified fix. Left in Unit 1: V4 (T5 on "Both" at 7.3 s).

## r4-verify-v4.patch (hourly run, 2026-11-30 10:02Z)

r4-verify V4: "Both" (`A3-w0`) outside title-safe at 7.2–7.4 s (box top 11 u against 28 u, under CAM_START's 2.32 zoom). Changes `plan/build/build_u1.py` (two line positions), regenerates `units/01-scale/radio.json`, re-captures `plan/handoff/u1-room-birds.json` and regenerates `units/01-scale/sky.json`. Apply last (v1v3, 88-sky-head, p6p7, p4p5, p3, p1p2, v4).

| Finding | Change | Rule |
|---|---|---|
| V4: `A3-w0` 11 u from the frame top at 7.3 s | A3's line y 262 → 274. The 06:08Z try of this move failed I3 (A2's birds lifted through "bids" at the old 900 / 16 u repel); with p1p2's repel it passes | T5 |
| A3's birds, now born at y 274, crossed "read" at 9.4–9.5 s (8 px) while A4 stayed at 262 | A4's line moves to 274 with it, so A3's birds lift from where A4 is then written, as before | I3 |

No timing or camera change, so the owner's framing (r4 #6/#7) is kept; the lines sit 12 u lower in the window's sky, still above the radio.

**Verified in scratch worktrees:** with all seven patches applied in order, `build_u1.py` reproduces `radio.json` and `sky.json` byte for byte; `validate.mjs` 0 errors. Audit at every frame 6.8–12.1 s: PASS. With contrast 0–12.2 s @ 0.25 s: PASS. Every frame 12.1–16 s (handoff): PASS. Stills at 7.3, 7.7, 9.6 and 10.4 s read at full size: "Both" well inside title-safe, both lines clear of birds, the words' own birds lifting out of them.

**Whole film with all seven r4 patches (hourly run, 10:10Z):** `audit.mjs --contrast` 0–154.42 s @ 0.25 s, 618 samples: **PASS** (no T, L, I or I13 failure). The branch alone still fails it.

**Delivery check with all seven r4 patches and `r4-verify-h1.sh` (hourly run, 10:34Z):** in a clean scratch worktree at 6fb0a94, `mix.py --stems`, then `preflight.py --stems DIR --audit`: validate 0/0; loudest effect −21.6 dB re narration (limit −16); A10 `fx_black` 509 frames PASS; picture audit with contrast, 618 samples over 0–154.4 s, PASS; **delivery check: yes, PREFLIGHT PASSED**. The branch alone still fails it (the I3 contacts and V1–V4). With `r4-verify-76.patch` added (all eight patches and the H1 script), the same delivery check passes again: validate 0/0, loudest effect −21.6 dB, A10 509 frames, picture audit 618 samples PASS, **PREFLIGHT PASSED**.

## r4-verify-76.patch (hourly run, 2026-11-30 10:34Z)

r4 #76 / r4-verify #76 and s-codex-051: the hero is still a capsule on its rise to the window (128.4–129.3 s). Changes `plan/build/build_u3.py` and carries the regenerated `units/03-origin/desk.json`. Picture only; no narration, cue or unit-length change. Apply last (v1v3, 88-sky-head, p6p7, p4p5, p3, p1p2, v4, 76). `r4-verify-h1.sh` is independent of it.

**Cause, measured** (Codex asked to isolate the shutter): the hero's drawn shape is taken as the difference from the same frame with `hero-back` removed (luminance +60), and its aspect comes from the second moments. On the branch with the seven r4 patches the aspect is 1.62 / 1.89 / 1.99 / 2.14 / 2.01 at 128.4 / 128.6 / 128.8 / 129.0 / 129.2 s, up to 66 × 33 px. With the streak removed and the motion unchanged (shutter blur only) it is 1.09–1.20. So the 8 u streak cap makes the capsule; the 180° shutter adds 10–20%. The rise eases `in`, so it is fastest at the cut, and the core doubles in size on the way.

| Change | Rule |
|---|---|
| The rise eases `signature` from the book and arrives at the window 0.4 s before the cut (`t_arr = END − 0.4`, film 128.94 s); the 2× growth ends with it. Unit 4's hero enters at its 12.24 s, so no velocity has to carry across the cut. | skill §4 (moves within the frame ease in and out), I13 |
| The streak cap is 8 → 3 u, so a hint of travel stays on the fastest frames | I13 (one hero look, #83) |

| Film s | 127.8 | 128.2 | 128.4 | 128.6 | 128.8 | 129.0–129.3 |
|---|---|---|---|---|---|---|
| aspect, seven patches | (at the book, dim) | (11 × 6 px, at the book) | 1.62 | 1.89 | 1.99 | 2.14 / 2.01 / 1.99 |
| aspect, with this patch | 1.28 | 1.43 | 1.36 | 1.31 | 1.10 | 1.01 (32 × 32 px, settled) |
| (no streak at all, for reference) | 1.10 | 1.14 | 1.07 | 1.02 | 1.00 | 1.01 |

If the owner wants a pure dot throughout, drop `streak` from `hero-back` (third row); the patch keeps 3 u so the hero has the same look as on its other moves.

**Verified in scratch worktrees:** the patch applies after the seven (`git apply --check`) and reverses cleanly; `build_u3.py` rebuilds the patched `desk.json` byte for byte; `validate.mjs` 0 errors; audit with contrast at every frame (1/30 s) over 126.5–129.34 s PASS (I13 core 4.00–8.00 u, field 34.0–68.0 u); Unit 3 whole (93.63–129.34 s @ 0.25 s) with contrast PASS. Stills read at full size at 127.8, 128.2, 128.6, 129.0 and 129.3 s against the branch and the no-streak reference: `reviews/r4/verify-3/hero-76-rise.jpg`. At 129.0 s the core is round and settled inside the arched window as the dawn glow rises. At phone width (390 px) at 128.2–129.3 s the branch's hero reads as a streak at 129.3 s; with the patch it reads as a round dot in the window.

## r4-43-u2-2.7.patch (hourly run, 2026-11-30 11:34Z; r4 #43, gate 4n (2), PLAN 2.7 revision)

PLAN 2.7 built as the revision planned at 04:34Z, on the delivered U2-shopfront-B/-lit take 01 (s-codex-050) with the measured placement from `plan/build/u2_shopfront_fit.py`. It replaces the r3/r4 energy unit (loads hanging from rods in open sky, a tilt away from the power line at "token", the two labels never in one frame). Picture only: unit timing, voice and music clips are unchanged, and no other unit's JSON changes.

Apply on the branch at e9bd0ea or later (alone, or after the nine r4 patches listed in WORKLOG; checked both ways): `git apply cut/plan/proposals/r4-43-u2-2.7.patch`, then `python3 cut/plan/build/build_u2.py`, which reproduces `units/02-work/energy.json` and `assets/U2-facade-B.whole-windows.json` byte for byte.

| Change | Rule |
|---|---|
| One held frame at street level, straight on to facade B (fit: x −731.2, y −781.4, 2,550 u): four apartment windows above, four shop bays below; a 1.00 → 1.06 push toward the token row that keeps world y 50 at frame y 50. No tilt, no cut inside the beat. | PLAN 2.7, P14, skill §5, T5 |
| U2-shopfront-B at the fit (x 25.2, y 241.7, 947.8 × 263.3 u), repeated one period each side; pavement from U2-street-ground's rows below 73.5% under the plinth | PLAN 2.7 fit, I6 |
| The four loads on their counters (counter top measured on the plate, row 1195): bulb 118 u hanging from the bay ceiling, motor 150, heater 138, radio 128 u, each standing on its measured alpha bottom with a contact shadow. Idle loads −1.2 stops (r4 #56); each switches on as the pulse passes its drop. | I9 (≥ 112 u), I8, r4 #43/#44 |
| The bays light one by one from the lit twin (`lights` with `litAsset`, order index, 0.2 s after the pulse passes each drop) | E5, PLAN 2.7 |
| The power line: one photographed wire cropped from U2-power-lines (x .19–.40, y .53–.59: no pole, lamp or trees), at d 0.9, traced along its own measured centre line with a 4 u core and a 2 u warm underside; four 4 u service drops to the fascia. At d 0.6 the depth blur smeared it into the stone (first still). | I1, L1/L2, r4 #46 |
| The electron pulse runs the traced wire (5 u core; 7 u read as a blob on a 4 u wire) | r4 #45, skill §4 (linear for mechanical motion) |
| The data cable (U2-data-cable, three abutting copies at 400 u, d 0.9) along the lintel above the apartment row; tokens run along it and drop into the four windows | PLAN 2.7 |
| Facade B windows light in a wave from the cable at "token", from the lit twin; reveal rects are whole panes taken from the twins' difference and widened pier to pier (find_windows' segments left dark strips in lit windows). The language work (`wave-to-lines`) is drawn in every window, inside the glass (rects inset 31 u a side). | E5, L3, I3 |
| "electron stream → energy" printed on the fascia (T1 36 u, from "electron" to the end); "token stream → intelligence" above the cable (T1 36 u, from "token" to the end): both labels share the frame for the second half of the line | P14, I11, T1, T5, T6 |

**Verified in a scratch worktree:** validate 0 errors; `audit.mjs --from 69.65 --to 77.49 --step 0.1 --contrast` PASS (79 samples; the first try failed T5 on the top label at 74.1–77.3 s under a centre push, fixed by the anchored push); the rebuild is byte-identical; stills read at full size, at 25% (`reviews/r3-gate-evidence/8-u2_2.7_restaged_sheet_25pct.jpg`) and at 390 px. Evidence: `8-u2_2.7_restaged_71.0_electron.jpg`, `8-u2_2.7_restaged_76.6_both_labels.jpg`.

**Still open for the owner (not changed here):** both joins are hard cuts, as before (notice → shopfront at 69.65 s; shopfront → city aerial at 77.49 s, `8-u2_2.7_restaged_joins.jpg`): gate 4n (3), push-throughs. The data cable's three copies repeat its junction box every 400 u; a single wider cable plate from Codex would remove the repeat. The bulb hangs on a 10 u flex from the bay ceiling.

## r4-43b-u2-shelter-whip.patch (hourly run, 2026-11-30 12:10Z; gate 4n (3), the join into 2.7; apply after r4-43-u2-2.7.patch)

The notice → shopfront join at 69.65 s was a hard cut. It is now a motion-blurred whip, the film's convention for street-level joins (the windows unit's whips, skill §5): the city unit's last 0.2 s whips left along the shelter wall (1.4 frame widths at zoom 2.4, so the frame stays on the plate), and the energy unit's first 0.2 s lands it (0.4 frame widths, so the first frame stays on facade B and the strips; a fourth data-cable copy covers the landing's right side). The notice's words fade over 69.39–69.53 s, starting 0.06 s before the whip, as the summary card does (gate 4l): smeared, they drew outside title-safe and under 4.5:1. The Spanish now finishes 1.3 s before the unit end, so it still holds ≥ 1 s before the fade. Picture only; no timing, audio or other unit changes.

Apply: `git apply cut/plan/proposals/r4-43-u2-2.7.patch`, then `git apply cut/plan/proposals/r4-43b-u2-shelter-whip.patch`, then `python3 cut/plan/build/build_u2.py` (reproduces `city.json` and `energy.json` byte for byte). Checked also after the nine r4 patches.

**Verified:** validate 0 errors; `audit.mjs --from 66.0 --to 70.3 --step 0.0333 --contrast` (every frame across the notice and the join, 130 samples) PASS; stills 69.15–69.9 s read at full size (`reviews/r3-gate-evidence/8-u2_2.6-2.7_whip_43b.jpg`). The 77.49 s join (shopfront → city aerial) is still a cut: the earth unit's zoom starts on the aerial, so connecting it means a pull-up from the street there (the owner's).

## r4-verify-s054.patch (hourly run, 2026-11-30 12:34Z; s-codex-053/054; apply after r4-verify-v4.patch)

Codex measured 21, 5 and 14 px of bird on "Both" (A3-w0) at 7.30/7.35/7.40 s on the seven r4 patches, all from room-birds/words bird 182; this build measured 0. Same file hashes on both sides (radio.json da887490…, sky.json 073b7697…, handoff fbef9670…, index.html 07ff5c8b…) and the same text box (top 41.08 u). Bird 182 here is at (320.3, −96.4) at 7.30 s, against Codex's (228.4, 59.9): a different trajectory, not a different rasterization of the word.

**Cause:** every word-bird is born on a pixel of its word, taken from `glyphSamples()`, which draws the word with canvas text and keeps pixels with alpha > 110. Canvas antialiasing differs between Chromium builds (Codex 133.0.6943.0, here 153.0.8010.12), so the sample list differs, `q.smp[Math.floor(r() * q.smp.length)]` lands on other pixels, and since the flock steers by its neighbours, every room bird flies a different path. The film was renderer-dependent in Unit 1's room. Reproduced here by changing the threshold to 60 (a stand-in for another rasterizer): bird 182 moved to (340.8, −110.6).

**Fix:** the compiler (on the branch, not a proposal: `cut/index.html`) takes `picks` on a `textPixels` source, the glyph samples chosen for each bird, and uses them instead of rasterizing; it consumes the RNG exactly as before, so a capture reproduces the film it came from bit for bit. `tools/capture_picks.mjs` writes them (`window.film.textPicks()`). This patch adds `plan/handoff/u1-word-picks.json` (452 samples, 17 words, captured on the seven-patch build), has `build_u1.py` copy each entry into its source with a staleness assertion, and carries the regenerated `radio.json` (only `picks` added; `sky.json` and the room-birds handoff unchanged).

**Verified:** with picks, the threshold-60 build puts bird 182 at exactly (320.2795…, −96.4345…), the same as the threshold-110 build; without picks it moves (above). The compiler change alone leaves the branch's births unchanged (bird positions at 7.30–7.40 s identical with the old and new compiler). validate 0 errors; audit 0–12.2 s @ 0.25 s with contrast PASS; every frame 6.8–8.0 s PASS. Applies after the seven r4 patches, and 76, 43 and 43b still apply after it; `build_u1.py` reproduces radio.json and sky.json byte for byte.

**Not settled by this:** whether Unit 1's flock behaves the same in another Chromium also depends on the simulation's floating point, which is the same IEEE arithmetic in every V8; Codex can confirm by re-running the 7.30–7.40 s samples with the patch applied (expect bird 182 near (320, −96) and 0 px on "Both").

## r4-43c-u2-whip-up.patch (hourly run, 2026-11-30 12:43Z; gate 4n (3), the join out of 2.7; apply after r4-43b-u2-shelter-whip.patch)

The shopfront → city aerial hard cut at 77.49 s (energy → earth) is now a motion-blurred whip, the convention 2.5 already uses for street → aerial, and that 43b uses for the join into 2.7. Changes `plan/build/build_u2.py` and carries the regenerated `energy.json` and `earth.json`. Picture only; no timing, audio or unit-length change.

| Change | Rule |
|---|---|
| The energy camera whips up the facade by one frame height (530.7 u at zoom 1.06) in its last 0.19 s, easing in. An assertion keeps the frame on facade B's opaque rows. | skill §5 (a motion-blurred whip, not a cut) |
| Both labels start their 0.3 s fade as L14's speech ends (77.00 s) and are gone when the whip starts (77.30 s), so they are never smeared. An assertion ties the fade to L14's end. | T8; T5/T6 (43b and 4l: smeared words drew outside title-safe and under 4.5:1) |
| The earth unit lands the whip: its camera starts 0.4 frame heights below the city framing and eases up over 0.2 s. The zoom out to the Earth starts at the end of the landing (0.2 s in, it was 0.06 s), still 0.06 s before L15's first word. The plate fades follow, because `zoom_times` derives them from the path. | skill §5; PLAN 2.8 |

**Verified in a scratch worktree** (branch + v1v3, 88-sky-head, p6p7, p4p5, p3, p1p2, v4, s054, 76, 43, 43b + this): validate 0 errors. Audit with contrast at every frame 76.8–78.0 s: PASS. Energy 69.65–77.49 s @ 0.1 s: PASS. Earth 77.49–84.61 s @ 0.25 s: PASS. `build_u2.py` reproduces both JSON files byte for byte. Stills read full size, `reviews/r3-gate-evidence/8-u2_2.7-2.8_whip_up_43c.jpg`: labels at 77.00 s; gone at 77.30 s; vertical blur up the facade at 77.40 and 77.467 s; blurred landing on the aerial at 77.50 and 77.56 s; sharp at 77.63 s. No text is on screen during the whip, so there is nothing to check at 390 px or 25%.

With this, gate 4n (3)'s two hard cuts around 2.7 are both whips (43b in, 43c out).

## r4-43d-u2-landing.patch (hourly run, 2026-11-30 13:34Z; s-codex-055/056, gate 4n (3) landing; apply after r4-43c-u2-whip-up.patch)

Codex (s-codex-055, s-codex-056): after 43c, at 77.50 s the detailed aerial's straight lower edge sits over a softer map, and at 78.10–78.40 s the shrinking city rectangle shows inside it. Asked: carry one light across the scales and keep the plate boundaries hidden.

**Cause, measured:** the city plate was placed at the region plate's centre, which is dark country with one highway: the region's metro is at (0.666, 0.388) of the plate. So the detailed city landed on nothing it matched. The landing offset (0.4 frame heights at zoom 1.02 plate-fill) put the frame's bottom outside the city plate from the first frame. The fades were keyed to zoom thresholds (0.7× → 0.35× plate-fill), when the plate's edges are already in frame, and the camera sits off the region's centre. One scale up, the region was anchored on a coast with the sea to the north, against the region's own coast with the sea to the south-east, so the coastlines crossed at 79.0–79.1 s.

| Change | Rule |
|---|---|
| The region's metro core sits on the Earth light at (0.6080, 0.2630), the coastal metro whose coast matches the region's; the city plate sits on that core. One light carries the eye from the river city to the metro to the coast. | skill §5 (a shared element across the join); Codex s-codex-055 |
| The landing frame stays inside the city plate's opaque core: zoom 312.5 (frame 3.2 × 1.8 u = 2,304 source px for 1,920, never upscaled), landing offset 0.3 frame heights, feather 18%. Asserted in the builder. | skill §5; I1 |
| Each plate's fade comes from the camera path: start when the frame leaves its opaque core, complete one frame before the frame reaches its edge, at least 10 frames. Region feather 15% → 22%. The region stays opaque until the city is gone (asserted). | skill §4 (transition 10–20 frames); I6 |

**Verified** in a scratch worktree (branch + v1v3, h1.sh, 88-sky-head, p6p7, p4p5, p3, p1p2, v4, s054, 76, 43, 43b, 43c + this): validate 0 errors. Picture audit with contrast at every frame 76.8–79.8 s (91 samples) and the earth unit 77.49–84.61 s at 0.25 s: PASS. `build_u2.py` reproduces earth.json byte for byte (SHA-256 5b99d433…); only earth.json changes. **Edge measurement** (`film.depth` camera at every frame 77.49–80.2 s against each plate's rect and feather): before (43c), the city left its opaque core at 77.52 s at opacity 1 and both plates were drawn at opacity 1 with their boundary in frame; soft edges 56 px (city) and 64 px (region) on screen. After: the city leaves its core at 78.22 s, already fading (0.80); opacity is 0 whenever a boundary is in frame, for both plates; soft edges ≥ 254 px and ≥ 579 px. Stills read at full size: `reviews/r3-gate-evidence/8-u2_2.8_landing_registered_43d.jpg` (77.50–79.20 s): the blurred landing on the river city, the city held sharp, its core dissolving into the metro's bright centre (78.30–78.50 s), the metro on the coast (78.75 s), the coast continuing into the Earth's Mediterranean (79.00–79.20 s). Picture only: no timing, audio or unit-length change.

## r4-29-u1u2-dive-handoff.patch (hourly run, 2026-11-30 14:34Z, refreshed 15:34Z for s-codex-058; r4 #29 / gate 4g, the 46.85 s join; apply after r4-43d-u2-landing.patch; needs compiler 347405f)

r4 #29 and gate 4g (Codex s-codex-048/051, r4-verify 10:34Z and 13:34Z): the sky emptied by 46.5 s (0 birds in frame for 11 frames), the street opened with 0 birds and 43 born at its top edge (about 2% of the flock that left), and a teal dusk (frame mean 94, 122, 123) cut to a navy night (24, 26, 39). No element crossed the cut, and the time of day jumped. All three parts of the fix are in this one patch; part 3 alone was rejected at 13:34Z (the sky going dark by itself).

| Change | Rule |
|---|---|
| **Dive in frame.** The dive's stagger runs 0.1–1.2 s (was 0–0.8) at 520 u/s (was 900), towards a line at y 760: the river peels off from its near side and pours down through the frame, its tail still crossing the lower half on the last sky frame (birds in frame: 2,859 at 46.3 s, 2,786 at 46.6 s, 2,178 at 46.83 s; median y 494). | skill §5 (shared element across the join), PLAN 1.14 |
| **The same birds on both sides.** `plan/handoff/u1-sky-birds.json` holds the 2,361 sky birds inside the frame (20 u margin) as drawn on the last sky frame (46.8333 s), with the hero's centre; the command is in its `_about`. `build_u2.py` advances them to street t = 0 and maps them through the street camera's first frame (world = frame + (0, −321.25)), and `land-birds` is born from them (`points` source: place, velocity, drawn size). They pull up along the facade (flock, contain, flight envelope) and land in the windows between L08's start and "work", each lighting its window (`ignite.swarm`, unchanged). The street hero falls from the sky hero's place (592.7, 480.4 frame) instead of (600, 281). | gate 4g; skill §6 (a flock stays a flock); character continuity (PLAN) |
| **The same colour on the birds.** The dark sky flock turns to the city's light as ×10 leaves (15:34Z refresh, Codex s-codex-058: the counter measures people's writing against Google's month, and turned at 45.2–45.5 s both rings were amber while ×10 was still up, so it read as attached to one ring): G's sprite tint goes 0 → 1.0 sunlit amber over 45.8–46.2 s (signature), exactly `l-lap10`'s exit fade, so the two colours hold through the whole count; measured at 15:34Z (same method), under 3:1 only during the turn, 45.87–45.97 s (4 frames, 1.22:1 at 45.93 s), then 3.5:1 at 46.03 s rising to 7–8:1 at 46.4–46.83 s. A turn after ×10 has gone (from 46.2 s) is not possible: the dark flock against the falling sky would be about 1.7:1 at 46.4 s (flock 0.0115, sky 0.055 relative luminance). Earlier timing, 45.2–45.5 s (14:34Z): the tint H already wears, and the street's birds keep 1.0 (was 0.8). Measured (I12, flock median against its 12 px surround, frames with and without the swarm): a ramp over the last second crossed the falling sky's luminance (1.08:1 at 46.4 s, under 3:1 for about 0.5 s); turning before the sky falls keeps it under 3:1 only during the turn itself, 45.27–45.45 s (about 5 frames, 1.04:1 at 45.30 s), then 3.3:1 at 45.5 s rising to 7–8:1 at 46.4–46.8 s as the dusk falls. Needs the compiler's `tintAmount` track (347405f, on the branch). | I12 (lit birds read on the night sky, r4 #31) |
| **Dusk falls inside the move.** Each sky plate gets a dusk-fallen twin (−1.6 stops, saturation 0.6, the street's night airlight #16233A as its haze colour: haze is added after the grade, so with the dusk airlight a twin stopped down 2.2 still sat at 40/255) that fades up from 45.5 s to the cut. The street opens with its sky and far skyline lifted (+1.2 stops, saturation 0.55) and lets them settle as the camera cranes down (0–0.9 s, signature). The lift is in `street.json` only (the city unit copies the street plates). | PLAN 1.14 ("dusk turns to night inside the move"); skill §5 |

**Measured across the cut** (frame mean RGB, whole frame / top third): before 46.83 s (93.9, 121.5, 123.1) / (37.6, 96.0, 117.1) → 46.87 s (23.8, 25.8, 38.6) / (8.0, 13.6, 34.5). After: 46.83 s (41.7, 45.7, 50.8) / (18.7, 31.1, 42.0) → 46.87 s (30.0, 32.3, 47.4) / (12.1, 17.8, 42.1); the street settles to (37.5, 31.9, 33.6) by 47.3 s. Street birds in frame: 1,786 at 46.87 s (was 0), 2,361 at 47.3 s (was 13–28), 741 at 49.5 s, the last landing by 51.0 s.

**Verified** in clean scratch worktrees (branch + compiler 347405f + v1v3, h1.sh, 88-sky-head, p6p7, p4p5, p3, p1p2, v4, s054, 76, 43, 43b, 43c, 43d + this): validate 0 errors. Picture audit with contrast at every frame 44.9–47.2 s (70 samples, final tint) and 45.8–48.2 s (73 samples), 44.6–49.0 s at 0.1 s, and 12.2–56.6 s at 0.25 s (178 samples): PASS (hero core 4.00–4.27 u, field 34.0–36.2 u). The handoff re-captures identically from the patched `sky.json`; `build_u1.py` and `build_u2.py` reproduce `sky.json` and `street.json` byte for byte; nothing else changes (`radio.json`, the city and every other unit are untouched). Stills read at full size and at 390 px: `reviews/r3-gate-evidence/8-u1u2_4g_dive_handoff_r4-29.jpg` (46.3, 46.6, 46.83, 46.87, 47.3, 47.9 s) and `…_390px.jpg`: the same arc of lit birds crosses the cut, and dusk has fallen before the street. Picture only: no timing, audio or unit-length change.

**Still the owner's call:** the background still changes at the cut (skyline to facade): the flock and the light carry it, as PLAN 1.14's match transition asks, but the sky camera doesn't yet begin the crane-down before the cut (its plates end at the skyline's foot). The two flocks now keep their colours until ×10 leaves (s-codex-058, 15:34Z refresh).

## r4-29b-u1u2-crane.patch (hourly run, 2026-11-30 15:34Z; r4 #29 / gate 4g, the crane down across the 46.85 s join; apply after r4-29-u1u2-dive-handoff.patch)

The open part of 4g after r4-29: the sky camera held still to the cut and the street's crane started from rest on the far side, so the move PLAN 1.14 gives the transition ("C: a crane down (tilt, 1.0 s, signature)") began at the cut instead of carrying across it.

| Change | Rule |
|---|---|
| **The crane starts in the sky.** Once ×10 has gone (46.2 s; the camera holds while text is read) the sky camera tilts down 70 u after the diving flock, accelerating (`in`), to the cut: `sky_cam['y']` in `build_u1.py` (`CRANE_DY`). The nearest plate (skyline-mid, d 2.5) moves 30 u; its bottom edge stays 216 u below the frame. | PLAN 1.14; skill §5 (camera held while text is read; moves eased) |
| **The street's crane leaves at that speed.** Its first move (y −40 → 266 over 0.9 s) uses the new `craneOn` easing in `video.json` (bezier 0.3, 0.303, 0.2, 1: initial slope 1.01, settling like `signature`), so it leaves at 343 u/s on screen, the sky camera's speed at the cut (3 × 70 u / 0.65 s × zoom 1.06). Per frame on screen: 9.2, 10.3 u on the sky's last frames, then 12–14 u on the street's first (was 10 → 0, a stop and restart). | skill §5 (one continuous move across a join) |
| **Handoff re-captured.** The camera moved, so the frame positions on the last sky frame changed: `plan/handoff/u1-sky-birds.json` now holds 2,741 birds in frame (was 2,361), median y 455 u (was 504); the hero is at (592.7, 412.1) and the street hero opens at (592, 406). | gate 4g (the same birds, the same place) |

**Verified** in scratch worktrees (branch with the refreshed r4-29 and the 14 patches before it): validate 0 errors; picture audit with contrast at every frame 45.8–48.2 s, 73 samples: PASS (hero core 4.00–4.22 u, field 34.0–35.9 u). The patch applies to the committed chain and `build_u1.py` + `build_u2.py` reproduce `radio.json`, `sky.json`, `street.json` and `city.json` byte for byte. Stills read at full size and at 390 px: `reviews/r3-gate-evidence/8-u1u2_4g_crane_r4-29b.jpg` (46.5, 46.7, 46.83, 46.87, 47.1, 47.9 s) and `…_390px.jpg`: the skyline rises as the camera follows the dive, and the flock's arc sits in the same place either side of the cut. Picture only: no timing, audio or unit-length change. **Delivery check on the full chain** (v1v3, h1.sh, 88-sky-head, p6p7, p4p5, p3, p1p2, v4, s054, 76, 43, 43b, 43c, 43d, 29, 29b) in a clean worktree: `preflight.py --stems DIR --audit` **PREFLIGHT PASSED** (validate 0/0, loudest effect −21.6 dB, A10 509 frames, picture audit with contrast 618 samples).


## candidate.sh (hourly run, 2026-12-06 05:33Z; the integrated candidate in one command)

Applies the whole chain above in its one valid order (v1v3, h1.sh, 88-sky-head, p6p7, p4p5, p3, p1p2, v4, s054, 76, 43, 43b, 43c, 43d, 29, 29b) to a clean worktree, re-runs `build_u1.py`, `build_u2.py` and `build_u3.py`, fails unless they reproduce the patched unit JSON, `video.json` and handoff files byte for byte, then runs `validate.mjs`. It changes nothing on the branch; run it in a scratch worktree (usage in its header). The gate patches earlier in this file (u2-gate-4l, u1-gate-4m/4i/4c, u2-gate-4n4) aren't in the chain: none of them applies to the branch any more (checked with `git apply --check`, forward and reverse): the live session's r4 batches 33bf063 and ded053d took in their changes (for example 4l's navy notice ink #08183F and the street `hero_swarm()` are in `build_u2.py`), and r4-88-sky-head ports 4m.

**Verified:** in a fresh worktree at 9854332 all 16 apply, the builders reproduce byte for byte, validate 0 errors / 0 warnings, in 8 s. The candidate's unit JSON, `video.json`, handoff files and radio plate hash to `8c1dbd70dd80…`, the same as the hand-applied chain this run rendered from. The mix of that candidate passes `audioqa.py` (A3 every clip; music 20.9–26.6 dB under speech, L13 lowest; loudest gap effect 24.3 dB under its line).

## r4-4o-music-seams.patch (hourly run, 2026-12-06 06:05Z; gate 4o; apply after r4-29b-u1u2-crane.patch; last in candidate.sh)

Gate 4o, the two music-stem clicks that `tools/mix.py`'s rounding fix (89192d7) doesn't cover, both gain steps where the score continues across a unit join:
- **46.85 s:** `build_u1.py` returns the sky music's per-line offset (−1.7 dB after L07) to 0 dB in the gap after L07 (L07's end + 0.2 s → the unit's end − 0.2 s), so the score meets u2-street's clip at the same gain. The gap has no speech (audioqa: gap 45.30–47.35 s). Music may rise between lines (explainer-audio-mix §1).
- **93.63 s:** `build_u3.py`'s room music no longer fades in from silence (0.4 s). The score continues from u2-power's −15 dB and settles to the room's −19.5 dB in 0.25 s (`gainTrack` +4.5 → 0 dB), before L18 at 0.3 s.

**Verified** in a scratch worktree after `candidate.sh`: the builders reproduce the patched `sky.json` and `room.json` byte for byte (sources hash `8ef36bbb058a…`); validate 0/0; with the rounded `mix.py`, the music stem has no 10 ms high-passed (6 kHz) peak ≥ 25 dB over its 1 s median anywhere in the film (before: 46.85, 77.49, 84.61 and 93.63 s; now 46.85 and 93.63 measure −95 and −98 dBFS). `audioqa.py` PASS, L07 22.5 dB and L18 26.6 dB under speech (unchanged). Audio only; no picture change.

## r4-4s-lab-e-reveal.patch (hourly run, 2026-12-06 06:10Z; gate 4s; apply after r4-4o-music-seams.patch; last in candidate.sh)

Gate 4s: "electron stream → energy" (`lab-e`, PLAN 2.7) faded in over 0.4 s (12 frames) with the `enter` ease's steep start, just after the whip lands, so it read as a pop at 70.00 s. `build_u2.py`'s `label()` takes `fade_in` (default 0.4, so every other label is unchanged), and `lab-e` uses 0.6 s (18 frames, inside motion-graphics-explainer §4's 15–25). Only `lab-e`'s second opacity key changes in `energy.json` (0.72 → 0.92 s).

**Verified** after `candidate.sh` (with 4o): the builder reproduces `energy.json` byte for byte; validate 0/0; audit with contrast at every frame 69.6–71.0 s (43 samples) PASS. Stills 69.9–70.6 s were read at full size (`reviews/r3-gate-evidence/9-cand_4s_lab-e_0.6s_69.9-70.6.jpg`).

## r4-4q-sky-night-balance.patch (hourly run, 2026-12-06 06:33Z; gate 4q; apply after r4-4s-lab-e-reveal.patch; last in candidate.sh; needs the compiler's image `grade.balance`)

Gate 4q: the dusk fell inside the dive (r4-29), but the sky kept its slate-teal and stepped to the street's navy in one frame at 46.85 s. Top 15% band, mean RGB / CIELAB, last sky frame | first street frame: (15.0, 27.2, 38.1) L 9.3 a −1.5 b −9.1 | (9.9, 15.2, 38.1) L 5.0 a 5.1 b −15.8, ΔE*ab 10.3; frame-to-frame inside the move ≤ 1. New rule STANDARDS I14 (ΔE*ab ≤ 2.3 across a same-light cut; colour changes of a plate by white balance). The compiler's image `grade` takes `balance` [r, g, b], per-channel gains in linear light (an SVG feColorMatrix in linearRGB); `validate.mjs` checks it. The `-dusk-fall` twins (build_u1.py `NIGHT_FALL`) are now exposure −1.8, saturation 1.0, balance (0.45, 0.2, 1.0): the night's light colour arrives with the darkening over the dive. A hue rotation was tried first (CSS hue-rotate 20–38°): it matched the means (ΔE 2.5) but turned the horizon's orange glow olive-green on the 46.40 s still, so it was dropped.

Verified: top band after: last sky frame (8.7, 17.2, 39.1) L 5.5 a 4.1 b −15.8 | first street frame unchanged, **ΔE*ab 1.1**; the move stays smooth (frame-to-frame ≤ 1.1 over 46.0–46.83 s); stills at 46.40, 46.83 and 46.87 s read full size (the clouds stay rose, the glow stays warm). validate 0/0; audit with contrast at every frame 44.9–47.2 s PASS (70 samples). I12: during G's 4 turning frames (45.87–45.97 s, already under 3:1 by design, s-codex-058) the frame's median luminance is 4–7% lower than before; from 46.2 s the amber flock sits on a ground 19–40% darker, so its contrast rises. build_u1.py reproduces sky.json byte for byte. Only Unit 1's sky twins change; audio untouched.

## r4-4r-detail-plates.draft.patch (hourly run, 2026-12-06 06:33Z; gate 4r; DRAFT: not in candidate.sh; apply after r4-4t-think-hit.patch (refreshed 07:32Z run: same changes, context moved by 4t; with scratch stand-ins build_u2.py reproduces it byte for byte on candidate + 4t) once `U2-earth-westmed-detail` and `U2-region-metro-detail` are delivered)

Gate 4r: the city → region → Earth zoom (78.1–79.0 s) shows each incoming plate magnified (region 3.5×, Earth 22×) because the plates are 10× and 17.6× apart in resolution, and the hand-overs run at the zoom's peak speed (table in `reviews/r4-verify.md`). This draft adds the two registered detail plates requested in s-claude-042/043 (`plan/asset-request.json`): `westmed` (300 u, z 1.5) on the Earth's anchor light and `metro` (30 u, z 2.5) on the region's metro core, with edge feathers like the region's. The four fades are derived from the camera path (`plate_fade`, r4-43d) and then chained from the inside out (`chain_fades`): a plate starts fading only after the plate inside it has gone, or 10 frames before its own edge if that is later, overlapping the inner fade (`FADE_OVERLAP`). The builder prints each hand-over's magnification (`MAGS`). The zoom's ease is one name, `ZOOM_EASE`, for the camera path, the fades and the stars; the draft sets it to `scaleZoom` (sine in-out, 0.37, 0, 0.63, 1, added to video.json `easings`), a stated exception to the signature ease for this one three-decade move (skill §1 motion identity; PLAN 2.8): peak 2.6 nat/s instead of 4.5, so a 10-frame fade spans less scale.

Checked with scratch stand-ins (crops of the parents at the requested rectangles, Lanczos-resized; never committed): they land registered on their parents in stills 78.0–80.0 s (no double image, so the rectangles in the request and the builder agree); validate 0/0; picture audit with contrast at every frame 77.4–82.0 s PASS (139 samples); build_u2.py reproduces earth.json byte for byte; only earth.json and video.json change; applies on a clean `candidate.sh` build. Magnification at each hand-over (incoming plate at the start of the outgoing fade): signature metro 1.31×, region 1.86×, West-Med 4.66×, Earth 3.17× (region overlap 0.205 s); **scaleZoom metro 1.13×, region 1.09×, West-Med 2.45×, Earth 2.18× (overlap 0.107 s)**; as built today: region 3.5×, Earth 22×. Still to do once the real plates are in: intake, stills at every hand-over at full size and 390 px, the audit, a fresh read of the motion, and the grey wash at 78.3 s, which is also two different cities (the river aerial and the region's radial metro) crossfading, something a detail plate doesn't change.

## r4-4t-think-hit.patch (hourly run, 2026-12-06 07:32Z; gate run 2 row 4t; P6; last in candidate.sh)

Hadi, r2 review (P6): "You have a nice sound effect where you say think about it, which silence everything with a good sound effect. That part is very nice. Don't change it." In r2 the effect was two things: everything cut to silence (the effects bed and the music) and a low hit. The r3 score keeps the cut (music-r3 is silent 82.45–84.1 s), but the hit lived in r2's effects bed (`units/02-work/assets/audio/fx.wav`, a retired r2 file), and r3's Unit 2 mounts no effect at all: the candidate's fx stem is digital silence from 46.85 to 93.63 s. So the half Hadi praised was gone, and Gate run 1 / gate run 2 had marked P6 only on the pause.

`tools/synth_think_hit.py` renders the same hit from its measured parameters, so no retired file is mounted: a sine kick, pitch 40 + 15 exp(−t / 0.08 s) Hz (55 → 40 Hz, from r2's zero crossings), amplitude 0.906 exp(−t / 0.25 s), 0.60 s (least-squares fit, residual 0.004 % of the energy). `--check` against r2's samples: correlation 1.0000, level −0.00 dB. The one change: r2's hit stopped dead at 9 % of its peak; the last 15 ms now fade to zero (no click). Output `units/02-work/assets/audio/sfx-think-hit.wav` (committed on the branch; SHA-256 0a0a423f…).

The patch mounts it in `earth.json` (build_u2.py `THINK_HIT`) at film 82.50 s: 0.05 s after the score has cut (r2's hit followed its cut by 0.10 s), 0.56 s after L15's voiced end (81.94 s) and 0.53 s before L16's (83.03 s), by when it has decayed 18 dB (A5, a gap effect). Gain −14 dB on the fx bus (S7 holds the bus 10 dB down): at r2's −12 dB, preflight measured −16.1 dB re narration, 0.1 dB inside S7's −16 limit; −14 gives −18.1.

Checked on a clean `candidate.sh` build: build_u2.py reproduces earth.json byte for byte; validate 0/0; audioqa PASS (gap 82.35–82.75 s: 41.4 dB under L16 with audioqa's 100 Hz high-pass; unfiltered 400 ms short-term −33.1 dBFS against L16's −15.6 and L15's −13.3: 17.5 dB under the nearer line); `preflight.py --stems` PASS (fx_black: the Earth is on screen, 527 frames; loudest effect −16.1 dB at −12, so the gain went to −14); `preflight.py --stems --audit` on the final patch: see the WORKLOG line of this run. By ear (pending Hadi): the hit is 40–55 Hz, so a phone speaker will barely reproduce it, as with r2's; it is r2's sound, kept as he asked.

## r4-4u-load-sizes.patch (hourly run, 2026-12-06 07:32Z; gate run 2 row 4u; P21 / I9; after r4-4t in candidate.sh)

The four loads in the 2.7 bays were sized as whole images (118/150/138/128 u) on the assumption that each subject fills about 75 % of its image. Measured (alpha > 128 bounding box of each 1024 px image): bulb 0.32 × 0.93, motor 0.73 × 0.62, heater 0.90 × 0.46, radio 0.58 × 0.59. So on screen at zoom 1.00, when "electron stream → energy" is spoken, the subjects were 109, 109, 124 and **75 u** on their longer side, against I9's 112 u (the radio about 140 px on a 1080 px frame). build_u2.py now derives each image size from its measured subject so every subject is 120 u on its longer side (`LOAD_SUBJ`, `LOADS`); shadows, glows and the counter contact follow the size as before.

Checked on a clean `candidate.sh` build (+ r4-4t): build_u2.py writes energy.json (only file changed besides the builder); validate 0/0; picture audit with contrast at every 0.1 s 69.6–77.5 s PASS (80 samples); stills at 70.6, 71.0 and 74.5 s read full size: each load stands on its counter (contact kept), inside its bay, the radio's aerial inside the bay's top (`reviews/r3-gate-evidence/11-cand_71.0_loads_I9_before_after_4u.jpg`, `11-cand_74.5_loads_4u.jpg`); the 4r draft still applies after it.

## r4-i9-symbols.patch (hourly run, 2026-12-06 08:33Z; gate run 2 row 4u's follow-up; P21 / I9; after r4-4u in candidate.sh)

Marks the film's meaning-carrying objects with `symbol` so the new I9 audit (5ad5def and the visibility pass) measures them as drawn while their line plays: the Unit 1 radio (A1 → A4), the four 2.7 loads ("electron" → "token"), the four 2.10 machines (lighting → "era"), the four cognitive workers (entrance → the library whip), the three Unit 3 blocks (while labelled). Unit 4's agent sketch is drawn as paths, which I9's image measure does not cover yet. Builders only add the field; no picture change. Checked: candidate.sh applies, builders reproduce byte for byte, validate 0/0. Negative test: with r4-4u reversed, the loads fail at 109 / 109 / 75 u (the gate row's figures); with it 119–126 u. Whole film @ 0.25 s: every symbol ≥ 119 u (smallest load-1, 119.3 u); evidence `reviews/r3-gate-evidence/12-cand_I9_symbol_boxes.jpg`.

## r4-i9-locomotive.patch (hourly run, 2026-12-06 08:33Z; I9 visibility; after r4-i9-symbols)

The new visibility measure found the 2.10 locomotive 0% visible at 87.75–89.0 s, every sample, while its size passed (184 u): its group was at z 3.5, under the opaque `industrial` plate (z 4). It was never seen while "physical power" played (on the branch too, since gate 4n (4)). Now z 4 like the other machines, after the plate in sibling order; it doesn't overlap the steam engine on screen. Checked: validate 0/0; audit with contrast 84–96 s @ 0.25 s PASS, locomotive 99.9–100% visible; still `reviews/r3-gate-evidence/12-cand_88.5_locomotive_visible.jpg`. For Hadi's eye at the gate: the locomotive reads warmer and brighter than the dusk quay around it.

## r4-32-window-variety.patch (hourly run, 2026-12-06 10:33Z; r4 #32; after r4-i9-locomotive, last in candidate.sh; needs compiler lights `sources`)

r4 #32, re-checked on the candidate (still open): the lit twin `U2-facade-A-lit` holds **12 rooms for 82 windows** (groups of 11, 10, 8, 7 ×5, 6, 5, 5, 2), and **21 neighbouring pairs** showed the same room (crop at 51.0 s: the pendant lamp, the paper globe and the bookshelf desk side by side). Measured by the new video-agnostic `tools/window_variety.py`: thumbnails compared over small shifts and a mirror, copies 0.03–0.57, different rooms ≥ 0.39 (the 12 groups read as 12 rooms on a contact sheet, `reviews/r3-gate-evidence/13-facadeA_rooms.jpg`). It writes the lights node's new `sources` (compiler, this run): window i shows window j's lit pixels, optionally mirrored. Assignment keeps a window's own room where it can, never puts a room beside itself (8-neighbourhood), only borrows from a window within 6% of its size (largest stretch 1.053), and keeps the search window W1 (index 42, the push-through) as photographed (`--keep 42`). Result: **21 → 0** neighbouring repeats, 41 windows changed (16 of them mirrored). `build_u2.py` reads `units/02-work/assets/U2-facade-A.sources.json` (asserts the length, W1 and zero repeats) for `windows-A` (street) and `lights-A` (city). Facades B and C are left alone: their own repeats are few (4 and 3 pairs) and on them the shift-tolerant grouping over-merges (C: a 48-window group spanning distances up to 0.98), so the measure isn't trusted there.

Regenerate: `python3 tools/window_variety.py units/02-work/assets/img/U2-facade-A-lit.png units/02-work/assets/U2-facade-A.windows.json units/02-work/assets/U2-facade-A.sources.json --keep 42`, then `python3 plan/build/build_u2.py`.

**Verified** on the candidate: validate 0/0; audit with contrast 46.9–69.6 s @ 0.25 s PASS; the 66.0 s frame is pixel-identical (lights not on screen); full-size stills at 49.5, 51.0, 52.5, 61.0 s read (window frames and sills register; no room beside itself); before/after `reviews/r3-gate-evidence/13-cand_51.0_window_variety.jpg`. Not addressed: #30/#38 (the facade still fills the frame front-on with a thin roofline, and the 61 s pull-back shows no street), and a faint horizontal line in the facade plate's brick between the 4th and 5th floors (visible at 61 s).

## r4-u3-attention-t1.patch (hourly run, 2026-12-06 11:33Z; gate run 2 Step 2, row 4w; after r4-32-window-variety, last in candidate.sh)

A fresh agent's Step 2 read of the candidate's Units 1, 3 and 4 measured the block labels at 116 s at a 37 px cap height (about 51 px, 26 u: the T2 the plan set). PLAN 3.4 says "At "attention" (L21+3.62), the top block glows", so the narration names that word while its label shows, and T1 defines must-read text as "words the narration points at": "attention" is T1 (≥ 33 u), not T2. "feed-forward" and "× N" are never spoken and stay T2 (26 u, ≥ 25 u and ≥ 0.6 × the 34 u label above them). `build_u3.py`: the attention label is 20 u world × camera D's 1.7 = 34 u, tier T1.

**Verified** on a clean `candidate.sh` build: build_u3 reproduces the patched desk.json; validate 0/0; audit with contrast 113.0–121.0 s at every 0.1 s PASS (T1 on the label; lowest label contrast 6.14:1, `block-l2`; I9 smallest 124.5 u; I13 PASS); stills at 116.0 and 117.0 s read full size and at 390 px; before/after `reviews/r3-gate-evidence/14-cand_116.0_attention_T1.jpg`. Not addressed (same read, for the Unit 3 owner): the blocks stand in a slightly crooked stack with no contact shadow on the desk; the GOOGLE · 2017 stamp text is 36 u at camera P but 28 u (T2) once the camera eases to D, after "Google" is spoken.

## r4-4z-title-weight.patch (hourly run, 2026-12-06 11:33Z; gate run 2 row 4z; after r4-u3-attention-t1, last in candidate.sh)

The fresh agent's Step 2 read found the end title, "3.2 Quadrillion Tokens", written in a lighter hand than the rest of the board. Cause: every chalk word uses one stick, 4.4 u on screen (L4). That gives a stem of 0.163 em on the 27 u example row, 0.092 em on "In this series" (48 u), and 0.073 em on the 60 u title. 0.073 em is lighter than Regular, and T7 requires Regular or heavier (Inter Regular's stem, measured, is 0.088 em). `build_u4.py chalk_write`: the stroke is max(4.4 u, 0.088 em), so only the title changes (4.4 → 5.28 u; "title-3" and "title-b", in all three Unit 4 variants). Everything under 50 u keeps the stick's 4.4 u, as a real stick would.

**Verified** on a clean `candidate.sh` build: build_u4 reproduces the patched JSON; validate 0/0; audit with contrast 148.0–154.4 s at every 0.1 s PASS; before/after at 153.5 s `reviews/r3-gate-evidence/14-cand_153.5_title_weight_4z.jpg`, read full size and at 390 px. Not addressed: the ghosts under the title (4x, a direction call).

## r4-4y-sky-fill.patch (hourly run, 2026-12-06 12:33Z; gate run 2 row 4y; I2, P16; after r4-4z-title-weight, last in candidate.sh)

The fresh agent's Step 2 read found the sky mostly empty at 12.8–13.6 s, between the window push-through and "3.2 quadrillion". Measured on a clean candidate build with `window.film.audit(t, {birds: true})` (birds inside the frame; occupied cells of an 8 × 4 grid): 12.7–13.3 s held 207–1,010 birds in 5–13 cells. Cause: the radio's word-birds (W) leave over the top by about 12.8 s, while the murmuration (G) was born at x −60 and 1060 (plus up to 40 u behind) over 0.9 s. Its flight ceiling is 190 u/s (FLIGHT), so it couldn't reach the frame, let alone its centre, before the number formed. `build_u1.py` `src-G`: births within 0.6 s, at 150–190 u/s (inside the envelope), from 12 u outside the frame on six ribbons: the three sides as before (r4 #13: never up through the skyline), one more on the right, and two across the top, where the flock's centre (y 175) is closest. Now 12.7–13.3 s holds 1,153–2,593 birds in 16–21 cells, and the word-birds lift away through the incoming flock. The whole sky simulation changes from here on, so the street handoff `plan/handoff/u1-sky-birds.json` was re-captured with the command in its `_about` (2,742 birds in frame, was 2,741; hero (592.72, 412.09), unchanged) and `build_u2.py` was re-run (street.json).

**Verified** in a clean worktree: candidate.sh applies all 28 steps and the builders reproduce the patched JSON byte for byte; validate 0/0; audit with contrast 12.1–46.9 s at 0.25 s, at every frame 12.1–14.6 s and 46.8–48.3 s: PASS. Before/after `reviews/r3-gate-evidence/15-cand_12.8-13.2_sky_fill_4y_before_after.jpg`; the number at 14.0 s and the cut at 46.8/47.5 s `15-cand_14.0_46.8_47.5_after_4y.jpg`, read full size. Not changed: the 2024 knot's 0.45 s alone at 22.75–23.2 s (gate 4y (2), answered: the comparison's held beat).

## r4-27-sky-track.patch (hourly run, 2026-12-06 13:33Z; r4 #27, gate 4c; I8, P20, skill §2/§5; after r4-4y-sky-fill, last in candidate.sh)

Hadi's r4 #27: the sky (12.15–46.85 s) is "34 s on one static framing of the skyline: a slideshow (no camera move)", fix: "a slow push and a slight pan with parallax between the skyline plates". Gate 4c had left "the locked 34 s sky" open as direction. Measured on the candidate (phase correlation, 13.1 → 41.0 s): near roofs 8 px, far towers 6 px. `build_u1.py`: the camera tracks the murmuration `TRACK_DX` = 100 u right, from sky t 0.9 s (after the push-through settles, so the radio handoff frame is unchanged) to the cut, in one signature ease. The flock travels with the camera, so the birds, the number and every frame-space label keep their screen positions (camera still for reading, skill §5; no label anchor, repel rect or the street's bird handoff changes), and each plate (and its dusk-fall twin) slides `TRACK_DX / d` (compiler `depthOf`, parallax 1/d): skyline-mid 40 u, skyline-far 25 u, clouds 16.7 u on top of their −3 → −50 u drift (sampled every 0.5 s), sky 12.5 u. After: near roofs 86 px, far towers 53 px over 13.1–41.0 s.

**Verified** in a clean worktree: candidate.sh applies all 29 steps and the builders reproduce the patched JSON byte for byte (only sky.json changes; build_u2's street is untouched); validate 0/0; audit with contrast 12.1–46.9 s at 0.25 s PASS (140 samples); stills at 13.1, 17, 26, 34, 41, 46, 46.80 and 46.867 s read at full size and 26 s at 390 px. Delivery preflight on the 29-step chain (`mix.py --stems`, `preflight.py --stems DIR --audit`): PREFLIGHT PASSED. Evidence `reviews/r3-gate-evidence/16-*`. Not done: the push (zoom) half of #27, because a dolly moves the world-space number against its frame-space labels (their anchors and the I3 repel rects are set through the camera at rest); for Hadi's eye on the track first.

## r4-27b-sky-push.patch (hourly run, 2026-12-06 14:33Z; r4 #27, gate 4c; I8, I5, skill §4/§5; after r4-27-sky-track)

Hadi's r4 #27 asked for "a slow push **and** a slight pan with parallax between the skyline plates"; r4-27-sky-track built only the pan, so his point was half captured. `build_u1.py`: in the same signature ease as the track (sky t 0.9 s to the cut), the camera also dollies forward with the flock by `PUSH_DZ` = 0.2 of the flock's distance (d 1). A plate at depth d comes nearer by the same amount and grows d / (d − 0.2) (I8, scale under dolly; the near layers grow most): skyline-mid 1.087, skyline-far 1.053, clouds 1.034, sky 1.026, and each dusk-fall twin with its plate. The scale is about the focus of expansion on the roofline (frame centre x, frame y `PUSH_FOE_Y` = 470 u), because the camera flies level: the roofline keeps its place and the sky opens out above it. The first try scaled about the frame centre and dropped the near roofs up to 20 u, cutting the water towers' legs at 41 s; rejected. The flock, the number and the frame-space labels travel with the camera, as with the track, so nothing that is read moves or changes size (skill §5, I5); a camera zoom would have grown the world-space number against its frame-space labels. The compiler translates, then scales about `origin`, so each plate gets origin C (its point under the FOE through `depthOf` at the sky camera's rest) and x' = s · x, sampled every 0.5 s with linear segments (as the clouds' drift already was); the clouds' share of the track now follows the same signature curve as the other plates (it was a cosine).

**Verified** in a clean worktree on the 29-step chain: builders reproduce the patched JSON byte for byte (only sky.json changes); validate 0/0; audit with contrast 12.1–46.9 s at 0.25 s PASS (140 samples); stills at 13.1, 25, 35, 41, 44 and 46.8 s read at full size against the candidate, 41 s at 390 px. 13.1 s is unchanged (mean luma difference 0.01/255); 25–44 s differ by 4.3–6.3 (the plates only). Evidence `reviews/r3-gate-evidence/17-cand_25.0_41.0_sky_push_27_before_after.jpg` and `17-cand_41.0_sky_push_27_390px.jpg`. Hadi's eye on the moving film decides the amount (`PUSH_DZ`).

## r4-4aa-2026-label.patch (hourly run, 2026-12-06 14:33Z; gate 4aa; I3; after r4-27b-sky-push, last in candidate.sh)

Seen in the 25 s still while checking r4-27b: the tallest tower's spire ran up behind the "2026" label's halo and touched its "2" (23.2–25.2 s), on the candidate before and after r4-27b. Gate 4c had moved the label from 740 to 660 u to clear this spire; r4 #27's track then slid the far plate left under it again. The label now centres at x 690 u: its glyphs start at 642 u, 34 u clear of the spire (frame x 604–608 u in that window), still under the 2026 disk (x 600–880). No repel rect or anchor refers to it. Verified: validate 0/0; audit with contrast 22.5–26.0 s every 0.1 s PASS; read at full size and at 390 px (`17-cand_23.4_24.5_2026_label_4aa_before_after.jpg`, `17-cand_24.2_2026_label_4aa_390px.jpg`).

## r4-u3-contact-shadows.patch (hourly run, 2026-12-06 14:33Z; gate notes "U3 lamp cone has a hard edge (95 s); the blocks stand crooked with no contact shadow (116–118 s)"; I6, I8; after r4-4aa-2026-label, last in candidate.sh; needs the compiler's `radial.fit`, committed on the branch with it)

Two causes, two changes. **The hard edge** is a compiler fact, not a plate: a radial fill on an ellipse was a circle of radius max(rx, ry), so every flat glow or shadow was cut off along its short axis with a visible rim (95 s: the room's lamp pool [120, 70] showed a dome over the lamp; 117 s: the block glow [70, 55] drew an arc across the middle block; 100 s: a darker band round the paper's shadow). The compiler now takes `radial.fit: "ellipse"` (opt-in, so no other film or unit changes; validate rejects other values; CONTRACT.md), and `build_u3.py` sets it on lamp-glow (and its desk twin), paper-shadow, dict-shadow and block-glow. Unit 2's flat load and machine shadows ([72, 5] and the like) have the same rim and are left for the Unit 2 owner: opting them in makes them fainter, which needs an eye on each. **The floating blocks:** each block gets a contact shadow where it rests (I6: nothing floats; I8: cast and contact shadows), the bottom one on the desk, the others on the block below (z between the two), placed from the block PNGs' alpha (bottom vertex at 0.81–0.82 of the box, side vertices at 0.23/0.77, so the base diamond centres at about 0.67), leaning down-left away from the lamp (up-right of the desk), and starting wide and faint and tightening as the block lands (scale 1.35 → 1, opacity 0 → 1 with the block's own 0.45 s `enter`). **Not done:** "crooked": the three block renders are seen from different angles (the top one a tall cuboid, each block resting on a vertex of the one below); that needs a matched set of renders from Codex, or Hadi's call that it reads as a playful stack.

**Verified** in a clean worktree on the 31-step chain: builders reproduce the patched JSON byte for byte (desk.json and room.json change); validate 0/0; audit with contrast 89–132 s at 0.25 s PASS (172 samples; I9 smallest 124.5 u, block-1); stills at 95, 100, 108, 116.2 and 117 s read at full size against the chain without it, 117 s at 390 px. Evidence `17-cand_95.0_lamp_glow_fit_before_after.jpg`, `17-cand_100.0_paper_shadow_fit_before_after.jpg`, `17-cand_117.0_block_contact_shadows_before_after.jpg` (before left, after right) and `17-cand_117.0_block_contact_shadows_390px.jpg`.

## r4-shadow-fit.patch (hourly run, 2026-12-06 15:32Z; gate notes "Unit 2's flat load and machine shadows have the same rim" and 4n (4); I6, I8; after r4-u3-contact-shadows, last in candidate.sh; uses the compiler's `radial.fit`, already on the branch)

Every remaining flat radial fill in the film without `radial.fit: "ellipse"` (found by scanning all unit JSON for ellipses with rx/ry > 1.15 and no fit), fixed in the Unit 1 and Unit 2 builders. Each one was drawn as a circle of radius max(rx, ry) cut off along the short axis, so it showed as a hard-edged slab. Seen at full size:

- **59 s, the report glow** ([44, 18], additive): a pale ellipse with a hard rim across the binder and the shelf behind it, the plainest case in the film. Fitted, it's a soft pool on the report.
- **89 s, the machine glows** ([0.6 wu, 0.6 hu], additive): the locomotive's glow ended in a curved edge across the paving and washed over the bollard in front of it (the "dark slab"); the loom's and the press's left a lighter ring on the ground. **The machine shadows** were 0.07 wu tall, a flat band. Fitted alone they fade to nothing (the 14:33Z run's finding), so each is now two layers: an ambient-occlusion pool (0.62 wu × (0.06 + 0.08 × perspective) wu, `#00000090` → `50` at 0.55 → 0) and a tight contact core under the base (0.5 wu × (0.03 + 0.04 × perspective) wu, a plateau profile `E0` → `B0` at 0.5 → `40` at 0.85 → 0). Their height grows with the perspective factor, since nearer ground is seen more steeply.
- **74 s, the load shadows** on the counter ([0.44 LS, 5]): a grey band under the heater, motor and radio. The counter top is about 5 u deep on screen, so the shadow stays that shallow; its weight comes from the same plateau profile (core [0.42 LS, 4]) and a wider, lighter occlusion pool ([0.56 LS, 6]). The load glows are fitted too.
- **70.0–71.7 s, the wire pulse** ([2.6 r, r], additive): its hard-edged lozenge becomes a soft comet along the wire.
- **0–12 s, the Unit 1 radio**: the cabinet's occlusion ([140, 7]) was a flat band across the sill between the feet, with a step from luma 52 to 120 at its lower edge (column 820–860 px, 3 s). It's now [150, 12] centred 4 u higher, fitted, with the plateau profile, so the gap under the cabinet darkens smoothly from the body (luma 17) to the sill (52). The feet's contact shadows are fitted. The radio's sound (`plan/locked/u1-radio.json`) is untouched.

**Verified** in a clean worktree on the 33-step chain: builders reproduce the patched JSON byte for byte (radio.json, energy.json, power.json and windows.json change); validate 0/0; audit with contrast 0–12.1 s and 56–93.63 s at 0.25 s PASS; stills at 3, 59, 70.6, 74 and 89 s read at full size against the chain without it, 74 and 89 s at 390 px. Evidence `18-cand_03.0_radio_occlusion_fit_before_after.jpg`, `18-cand_59.0_report_glow_fit_before_after.jpg`, `18-cand_70.6_wire_pulse_fit_before_after.jpg`, `18-cand_74.0_load_shadows_fit_before_after.jpg`, `18-cand_89.0_machine_shadows_glows_fit_before_after.jpg` (before left, after right), `18-cand_74.0_loads_390px.jpg`, `18-cand_89.0_machines_390px.jpg`. A side effect to judge by eye: the fitted machine glows light a smaller area, so the loom and the press read a little darker at 89 s.

## r4-4ab-think-hold.patch (gate 4ab, hourly run 2026-12-06 18:32Z)

Gate run 3's qa.py failed a frozen picture at 82.70–84.60 s: "Think about it" and the silence after it. The hold is designed: PLAN 2.9 ("designed stillness, 82.8–84.5", "the arcs freeze"), build_u2.py's camera note ("then stillness through 'Think about it'"), and r2's frozen moment, which Hadi kept in his verbatim review (P6: "You have a nice sound effect where you say think about it, which silence everything with a good sound effect. That part is very nice. Don't change it."). Unit 1's designed hold already declares its window; this unit never did. `unit_json` gains a `qa` argument and earth.json declares `qa.allowStill` from the last arc's end (`t_arc1`, the picture's last change, L16 − 0.76 s) to the unit's end, in L16-relative time so it follows any retiming. Picture and sound are unchanged (only the `qa` key is added).

The fresh reviewer read the hold as "static after a move" (skill §0). That reading is answered, not fixed: an ambient layer (a slow push, twinkle) would change the moment Hadi asked to keep. If he wants life in it, the alternative is a 4% push in through the silence that the descent (2.10) continues, which needs CAM_P0 matched.

**Verified:** builders reproduce the patched JSON byte for byte (only earth.json changes); validate 0/0; `qa.py` reads `allowStill [(35.6, 38.02), (82.26, 84.61)]` on the chain, which covers 82.70–84.60 s.

## r4-4ac-sub-lines.patch (gate 4ac, hourly run 2026-12-06 18:32Z)

Gate run 3's fresh read squinted at the T2 sub-lines at 25% and at 390 px: "Google alone · by Google's own count" (17–20 s) and the Epoch pair (31–37 s), against Hadi's P9 ("either too small or … a little bit smaller than what needs to be easily readable"). Measured cause: they were 30 u (not T2's 25 u floor, as the gate row first said) but set in Inter Regular, whose 0.088 em stem is about 5 px at 1080p and about 1 px at phone width.

- The three T2 lines use Inter Medium (new font token `bodyMedium`, `assets/fonts/Inter-Medium.woff`, OFL; stem 0.106 em; STANDARDS T7 note).
- The 1.4 pair grows: "tokens processed every month" 36 → 42 u (T1) at y 310, "Google alone …" 30 → 33 u (T2, 79% of its T1) at y 360, clear of the tower tip; its halo scales with it (halo(44)).
- The 300t pair keeps 30 u (79% of its 38 u line): any wider and the 585 u sub-line leaves title-safe or reaches the 2026 disk. Medium is wider, so the group moves 340 → 346 (left edge x 53.7, T5).

Review films (`review-*.json`) are not in this patch; run `python3 tools/sync_reviews.py` after applying (they were already out of step on `standards` on the branch).

**Verified:** builders reproduce the patched JSON byte for byte (sky.json changes); validate 0/0; audit with contrast 12.1–46.9 s @ 0.25 s (see the WORKLOG line for the result); stills at 16.5, 18.8, 20.4, 23.5 and 33.5 s read full size and at 390 px. Evidence `21-cand_18.8_google_line_before_after.jpg`, `21-cand_33.5_epoch_lines_before_after.jpg` (before left), `21-cand_18.8_390px.jpg`, `21-cand_33.5_390px.jpg`.

## r4-4ad-u3-shares.patch (gate 4ad, hourly run 2026-12-06 18:32Z)

The next-word shares (62%, 17%, 12%, 9%; 110–112 s) were T2 at 26 u beside 34 u words and failed the fresh read at 390 px. They are what the beat shows (the model's probabilities), not a qualifier, so they're T1 (STANDARDS T1: "numbers, labels that carry meaning") at 34 u, as the words beside them (the camera here is at zoom 0.994, so 33 u drew 32.8 u and failed the audit). The widest row ("62%", 71 u) ends at world x 941, inside title-safe (T5).

Still open from 4ad: the two unspoken block labels (15.5 u × 1.7 = 26 u, 116–118 s) and Unit 4's chalk sub-lines (138–154 s), for a later run.

**Verified:** builders reproduce the patched JSON byte for byte (desk.json changes); validate 0/0; audit with contrast 106–118 s @ 0.1 s (see the WORKLOG line); still at 111 s full size and at 390 px. Evidence `21-cand_111.0_shares_t1.jpg`, `21-cand_111.0_390px.jpg`.

## r4-4af-whip-lead.patch (gate 4af, hourly run 2026-12-06 19:33Z)

Gate 4af: the whip from the search room (laptop) to the voice window (PLAN 2.3) passed through black. The windows unit lands the whip from two frame widths left of the voice-window plate (camera x −1174 at zoom 1.15, frame x −1609 to −739), where nothing was drawn, so its first frames were black: mean luma at 160 × 90 **0.0 at 56.667 s and 2.7 at 56.700 s** (36-step chain; the gate's render read 2.9 and 4.9). Skill §5: a whip connects two shots through what they share and leaves no black gap; I6 (everything plays in the scene).

| Change | Rule |
|---|---|
| `street-lead`: the street runs on to the left of the voice window. The hero's own lit facade (U2-facade-A-lit, already in Unit 2; window rows cropped inside its opaque box, 0.07/0.10/0.86/0.86), the building the camera has just left, abuts the plate's left edge at the voice window's plane (d 1), 1706.7 × 960 u, visible only for the landing (0–0.35 s of the unit), seen in the whip's motion blur. An assert in `build_u2.py` checks it covers the frame at the unit's first frame with a 5% margin. | Skill §5, I6, I10 (d 1, same plane) |

Picture only; no audio, timing or other unit changes. The search room's exit whip (the street unit's last 0.2 s) is unchanged: it runs onto facade A's wall beside the window, navy, mean luma 21.3 at its last frame (p99.5 28, above A10's 24).

**Verified:** applies after r4-4ad-u3-shares; `build_u2.py` reproduces `windows.json` byte for byte (only that unit changes); validate 0/0; audit with contrast 56.4–60.3 s at every frame (0.033 s) PASS; whole-film audit @ 0.2 s PASS. Mean luma per frame through the whip is now 76.6, 39.8, 21.3, **38.4, 37.2**, 35.1, 33.9, 35.5 (56.567–56.80 s); stills read full size. The other whips the agent named were scanned the same way (every 2 frames, ±0.4 s): 60.19, 63.0 (the whip up to the city reads sky and towers, min mean 20.3 at 62.73 s with p99.5 80), 65.5, 69.65, 77.49 and 91.5 s: no frame is black (lowest mean 20.3; the 93.7 s library interior is a lit dark room, p99.5 105–153). Evidence `22-cand36_56.40-56.90_whip_black_4af_before.jpg`, `22-cand37_56.57-57.00_whip_lead_4af_after.jpg`, `22-cand37_whips_62.7-93.7_4af_scan.jpg`.

## r4-4ad-u3-blocks.patch (gate 4ad, hourly run 2026-12-06 19:33Z; apply after r4-4af-whip-lead)

Gate 4ad's Unit 3 half: the block labels "feed-forward" and "× N" (116–118 s) were T2 at 15.5 u × zoom 1.7 = 26 u and failed the fresh R1 read at 390 px. Hadi P9 asks for the words the film uses to be easily legible, not "a little bit smaller than what needs to be"; the block names are what the stack shows, so all three are T1 at 20 u × 1.7 = 34 u (STANDARDS T1).

| Change | Rule |
|---|---|
| "feed-forward" and "× N" 15.5 → 20 u (T1, 34 u effective), as "attention" | T1, P9 |
| At 34 u "feed-forward" is about 205 u wide and from x 776 ran past title-safe, so the stack moves 10 u left (`BLK_X` 420 → 410; 17 u on screen; at 18 u the middle block met the paper's corner) and the labels sit 32 u from the blocks' centre (was 42). Shadows and the glow follow `BLK_X`. | T5, I6 (the blocks stand on the desk, not the paper) |
| "× N" 6 u further right, clear of the bottom block's lit face | I3 |

**Verified:** applies after r4-4af-whip-lead; `build_u3.py` reproduces `desk.json` byte for byte (only that unit changes); validate 0/0; audit with contrast 106–118.6 s @ 0.1 s PASS (T1, T5, T6, I3; I9 blocks ≥ 124.5 u). Still at 116.5 s read full size, at 25% and at 390 px: all three names read (`22-cand38_116.5_blocks_t1.jpg`, `22-cand38_116.5_blocks_t1_25pct_390px.jpg`). Still open from 4ad: Unit 4's chalk sub-lines (138–154 s).

## r4-4ad-u4-example.patch (gate 4ad, hourly run 2026-12-06 19:33Z; apply after r4-4ad-u3-blocks)

Gate 4ad's Unit 4 half: the chalk example "the cat sat on the mat" (138–154 s) was the board's only T2 line (27 u) and failed the fresh R1 read at 390 px. It is the example the left box shows (what "predict the next word" means), not a qualifier, and Hadi P9 asks for every word the film uses to be easily legible, so it is T1 34 u, as "predict the next word" above it and "agents doing jobs" opposite.

| Change | Rule |
|---|---|
| `example` 27 u T2 → 34 u T1 (chalk strokes keep the stick's 4.4 u, 0.13 em, heavier than Regular, T7) | T1, P9 |
| The example row's baseline 168 → 172 (world). At 168 the larger ascenders rose into the eraser's pass over the predict row (150.6 s: "the" under the eraser, T6 4.44:1 in the audit). The example has no descenders; "agents doing jobs" opposite keeps 4 u world (7 u on screen) between its descenders and the timeline. | I3, T6 |
| `candidate.sh` now also rebuilds `build_u4.py` and checks Unit 4's JSON byte for byte (it reproduced the chain's Unit 4 before this patch). | R2 |

Picture only: Unit 4's audio (the chalk sound follows each line's write times, unchanged) is identical. **Verified:** a clean worktree runs the 39-step chain and the builders (now u1–u4) reproduce the JSON byte for byte; validate 0/0; audit with contrast 129.4–154.4 s @ 0.1 s PASS (it failed T6 once at 150.6 s before the row moved). Stills at 145, 150.6 and 154 s read full size, at 25% and at 390 px (`22-cand39_145_154_example_t1_25pct_390px.jpg`, `22-cand39_150.6_example_clears_eraser.jpg`).

## r4-4ah-eraser-flight.patch (gate 4ah, hourly run 2026-12-06 19:33Z; apply after r4-4ad-u4-example)

Gate 4ah's "148–150 s orange bar under 'agents doing jobs' during the erase" is the board's eraser in motion-blurred flight. Its flights from the rail to the first pass and back crossed the board diagonally over the lines that stay: measured per frame on the 39-step chain, "the cat sat on the mat" at 150.7 s drew 3.35:1 under the eraser (T6; the 0.1 s audit grid missed it), and with the example row 3 u lower (a trial) "agents" drew 4.02:1 at 149.5 s (`22-cand39_150.2-150.87_eraser_over_example_4ah_before.jpg`, `22-trial-row175_149.5_eraser_over_agents_4ah.jpg`).

| Change | Rule |
|---|---|
| The flights go round the writing, as a hand keeps clear of what it isn't wiping. Out: rail → up past the board's right edge over the frame (x 772) → along above the slate's top (y 43) → down onto the first pass. Back: from the end of the second pass, right along the band between the new title and the example row (y 135) → down past the right edge → the rail. Every run is split so no key crosses more than 1/3 of the frame (asserted). | I3, T6, skill §4 (arcs, 1/3 rule) |
| Lift 0.35 s earlier and put back 0.15 s later (`t_lift` te0 − 0.8, `t_back` te1 + 0.75) for the longer path; the rail patch follows them. The passes, the wipe timing and every sound are unchanged (the eraser's sound sits on the passes). | — |
| The u4-example comment at the row: why 172 and not lower. | — |

Picture only (Unit 4's audio identical). **Verified:** a clean worktree runs the 40-step chain, builders u1–u4 reproduce the JSON byte for byte; validate 0/0; audit with contrast 148.9–151.3 s at every frame (0.033 s) PASS (it failed T6 at 150.7 s before) and 129.4–154.4 s @ 0.1 s PASS; 17 stills through both flights read (`22-cand40_148.98-151.11_eraser_flight_4ah.jpg`).

**Rebased (hourly run 2026-12-06 20:32Z):** as committed in eb7e48d this patch did not apply after the r4-4ad-u4-example in the same commit: it was made against that patch's earlier example row 172, and the commit moved the row to 175 (the eraser's passes touched the second "the" at 172). candidate.sh stopped at step 40. The patch is now regenerated on the 39-step chain with the row at 175 and the same flights (the old note "not lower than 172" is replaced: the diagonal flight that crossed "agents" at 175 is the one this patch removes). **Verified:** a clean worktree runs all 40 steps, builders u1–u4 reproduce the JSON byte for byte, validate 0/0; audit with contrast 147.5–152.5 s at every frame (0.033 s, 151 samples) PASS, lowest T1 under the flights 5.52:1 ("2017", 151.7 s), "the cat sat on the mat" ≥ 6.72:1 (was 3.35:1); stills at 0.1 s through both flights read full size (`23-cand40-rebased_148.9-151.4_eraser_flight_4ah.jpg`, `23-cand40-rebased_150.7_eraser_return_band_4ah.jpg`: the return runs through the wiped band, clear of the example row).

## r4-4ai-whip-cover.patch (hourly run, 2026-12-06 21:33Z; last in candidate.sh, step 41)

Gate run 4 rows 4ai and 4aj, and 4an found by the new coverage check: in Unit 2's last unit (`u2-power`, 84.61–93.63 s) the frame showed the film's black background in three places. A new measured rule, STANDARDS **I15** (the scene covers the frame at every sub-frame the shutter sees), and its checker `tools/cover.mjs` (compiler `window.film.cover(t)`, committed on the branch, not in this patch) found all three; the patch changes only `plan/build/build_u2.py` and the regenerated `units/02-work/power.json`. No timing, audio or text change.

| Finding | Cause | Change | Rule |
|---|---|---|---|
| 4ai: black bars 175 px top and bottom, 164 px right, 89.33–89.80 s | the van Wijk path from the quay to the lobby (rho 1.42) zooms out to 0.68 mid-move, a frame 1.5 plates high | the path takes the largest rho, in 0.05 steps down from 1.42, whose every frame stays on the quay and towers plates: **0.97**; the builder asserts it and that the lobby is in the middle 80% of the frame from 0.48 of the path | I15, skill §5 |
| 4aj (whip): a black 100 u gap crossed in the whip to the library, 92.10–92.30 s (up to 31% bare) | the library plate stood at x 2100, the towers end at 2000 | the library plate abuts the towers (x 2000): the waterfront runs on into the library's street | I15, skill §5 |
| 4aj (landing): black 76 px top, 40–44 px right, 92.33–92.90 s | the whip landed centred on the window at zoom 1.0, a whole plate, with the window above the plate's centre | it lands at **1.198**, the least zoom that keeps a frame centred on the window inside the plate (+3%), then pushes on through the glass as before (to 6.286) | I15 |
| 4an (new): 54% of the frame bare at 85.06–85.13 s, 49% at 85.70–86.10 s | in the fall, each plate left as the next came in, but the next one's 15% feathered edges then lay over nothing (a dark ring round the region; a black border round the quay) | a plate stays until the plate inside it covers the frame with its opaque core: the Earth until the region's core spans the frame (+10%), the region and city until the solid quay is in (`t_fall1 + 0.3`) | I15 |

**Verified** in a clean worktree on the 40-step chain: the builders reproduce the patched JSON byte for byte; validate 0/0; `tools/cover.mjs --from 84.61 --to 93.63` at all 6 sub-frames per frame: **PASS, worst bare 0.000%** (before: 4 failing runs); `audit.mjs --from 84.61 --to 93.63 --step 0.1 --contrast` PASS (I9 smallest 140.3 u). Stills at full size (85.07, 85.80, 89.53, 92.13, 92.45, 92.90 s; evidence 24-*): no black in either whip; the landing frames the window with stone on all sides. For the eye: at 85.80 s the city aerial's lights show through the quay's feather for about 0.4 s as the fall lands (it was black), a nested-zoom ring rather than a border.

**Found elsewhere by the same check (not in this patch; gate rows 4ao–4ar):** 79.57–80.03 s up to 26% bare (the starfield fading in behind the Earth: space, so likely a declared `allowBare`); 93.63–94.03 s 100% bare (Unit 3's room fades up from black after the push through the glass: a 0.4 s dip at the join, to check against skill §5); 60.83–62.97 s 2.2% (4ak, the aerial plate's edges); 1–4 u bands at the frame edge in 0–11.8 s, 46.9–53.2 s, 56.7 s, 60.2–60.4 s and 65.6–68.9 s (one row at 480 px: to check at full size).

## r4-4ar-shelter-cover.patch (hourly run, 2026-12-06 21:33Z; after r4-4ai-whip-cover, step 42)

Gate row 4ar (found by `tools/cover.mjs`, I15) in `u2-city`, the shelter notice (2.6). Changes `plan/build/build_u2.py` and the regenerated `units/02-work/city.json`; camera and plate position only, no timing, text or audio change.

| Finding | Cause | Change | Rule |
|---|---|---|---|
| a bare band 1–2 px down the right edge, 65.90–68.87 s (a 6 px dark band at full size, 66.39 s) | the push framed the plate's right edge exactly, and the film's ambient camera (drift 1.4 u, breath 0.6%) carried the frame past it | the notice framing keeps a margin of the ambient drift plus the breath's widening plus 1 u (read from video.json `ambient`); the builder asserts the board keeps room to its right | I15 |
| a bare band on the left, 65.60–65.73 s, as the whip lands | the shelter plate stood 100 u right of the aerial | the plates abut (x 1000); the notice, the board and the camera are all derived from the plate, so they move with it | I15, skill §5 |

**Verified** on the 41-step chain: builders byte-identical (checked by candidate.sh); validate 0/0; `cover.mjs --from 60.19 --to 69.65`: the 65.6–68.9 s runs are gone (left: 60.20–60.37 s at the unit's first frames, and 60.83–62.97 s, 4ak/4aq); `audit.mjs --from 60.19 --to 69.65 --step 0.1 --contrast` PASS; stills at 65.70, 66.39, 68.80, 69.55 s read at full size (evidence `24-4ar-shelter-cover_after_65.70-69.55.jpg`): the notice framed with wall to its right, the whip carries the city's lights in on the left.

## r4-4ap-through-glass.patch (hourly run, 2026-12-06 21:33Z; after r4-4ar-shelter-cover, step 43)

Gate row 4ap (found by `tools/cover.mjs`, I15): Unit 3's room faded up from black over 0.6 s, so Unit 2's push through the library glass landed on black (93.63–94.03 s, the whole frame bare). Changes `plan/build/build_u3.py` and the regenerated `units/03-origin/room.json` (and `desk.json`, which shares the asset table: one asset entry, unused there). No timing, text or audio change.

| Change | Rule |
|---|---|
| Under the room, in frame space, lies u2-power's last view: the library window's glass as the push ends. The builder reads it from `power.json` (the camera's last key on the `library` plate as placed), so it follows r4-4ai-whip-cover's plate move, and asserts the crop lies on the plate. The room fades up over it as before: the cut dissolves through the window the camera just went through. | I15; skill §5 (a push-through) |

**Verified** on the 42-step chain: builders byte-identical (candidate.sh); validate 0/0; `cover.mjs --from 93.0 --to 94.5` PASS, worst bare 0.000% (was 100% for 0.4 s); stills 93.567–94.233 s read at full size (`24-4ap-through-glass_after_93.57-94.23.jpg`): the glass and its glazing bars, then the reading room appearing through them, then the room alone. For the eye: the push's last frame (93.567 s) is a little wider than the glass view the room dissolves over, a small scale step at the join.

## r4-4ao-space-allow.patch (hourly run, 2026-12-06 21:33Z; after r4-4ap-through-glass, step 44)

Gate row 4ao (found by `tools/cover.mjs`, I15): 79.57–80.03 s, up to 26% of the frame bare as the camera pulls out to the whole Earth. The bare part is the space round the globe: the background's black, first alone and then under the starfield as it fades in (PLAN 2.8). Nothing is missing there, so the unit declares it, as `qa.allowStill` declares 2.9's designed stillness. `earth.json` changes only in `qa` (no picture change). `validate.mjs` now accepts `qa.allowBare` and requires its reason; `cover.mjs` reads cue times there (both on the branch).

| Change | Rule |
|---|---|
| `qa.allowBare` from the first frame the globe's limb enters the frame (the builder finds it on the camera path, `frame_at`, on a 1/600 s grid, one frame early for the shutter) to the end of the starfield's fade-in, with the reason | I15 (designed dark declared) |

**Verified:** builders byte-identical; validate 0/0; `cover.mjs --from 77.49 --to 84.61` PASS (96 samples skipped as declared, 79.52–80.04 s; nothing bare outside it).

## r4-4ak-aerial-overscan.patch (hourly run, 2026-12-06 22:33Z; after r4-4ao-space-allow, step 45)

Gate rows 4ak/4aq in `u2-city` (2.5, the whip up to the city from above). The aerial plate was exactly one frame (1000 × 562.5 u) and the whip lands at zoom 1.0, so while the whip's zoom was under 1 (0.75 → 1.0) the map dropped in as a card: navy sky at both sides (about 35 px) and a hard bottom edge with sky under it (62.73–62.88 s, `25-cand44_4ak_before_62.60-63.00.jpg`). Changes `plan/build/build_u2.py` and the regenerated `units/02-work/city.json`; plate geometry only, no camera, timing, text or audio change.

| Change | Rule |
|---|---|
| The aerial plate scaled 1.25× about the same centre (−125, −1570.3, 1250 × 703.1 u). Measured on the camera path at every 1/180 s of the whip: whenever the plate is in view, the view is narrower than a plate of 1.2× (1.1× still shows its sides at 62.73–62.74 s); 1.25 adds the ambient camera's drift | I15, I6 (no card floating on a plain background), skill §5 (the whip connects two places) |
| Its bottom edge, the one the whip comes up through, is feathered (`edgeFade.bottom` 0.078, 55 u), inside the 70 u between the plate's bottom and the landing frame's bottom (asserted in the builder) | I6; skill §2 (depth: the map dissolves into the sky instead of a line) |
| The shelter plate moves with it so they still abut (x 1000 → 1125; gate 4ar); the shelter camera keys follow from its position as before | I15 |
| The answer lights are placed on the plate's fractions, so they scale with it | PLAN 2.5 |

Effect on the landed frame: at zoom 1.0 it shows the plate's central 80%, so the map reads 1.25× closer (streets and the river larger; the answer lights the same share of the frame).

**Verified** on the 45-step chain (compiler 47c2ffd): builders byte-identical; validate 0/0; `cover.mjs --from 60.19 --to 69.65` PASS, worst bare 0.000%; `audit.mjs --from 60.19 --to 69.65 --step 0.1 --contrast` PASS; contact sheet 62.60–63.00 s every frame and stills at 62.80, 63.40, 65.40, 65.70 s read at full size (`25-4ak-aerial-overscan_after_*.jpg`): the map comes down full-width with its lower edge soft into the sky, the landing and the push are full-frame map, the shelter whip unchanged.

## r4-cover-seams.patch (hourly run, 2026-12-06 22:33Z; after r4-4ak-aerial-overscan, step 46)

The last I15 failures on the whole film once the compiler's measurement fix (47c2ffd) removed the false edge bands: `cover.mjs` on the 45-step chain left 8.07–11.83 s (u1-radio) and 56.67–56.83 s (u2-windows). Changes `plan/build/build_u1.py`, `plan/build/build_u2.py` and the regenerated `units/01-scale/radio.json` and `units/02-work/windows.json`. No camera, timing, text or audio change; sky.json and the 12.15 s handoff frame are unchanged (still identical).

| Where | Cause (measured) | Change | Rule |
|---|---|---|---|
| 8.07–10.87 s, frame top in the window opening, 0.4–0.5% | the sky head (r4 #88) overlapped the sky plate by 4 u, under the two blurred edges' reach (blur up to 2.63 u, 3σ ≈ 7.2 u on the d 8 plate): the seam stayed partly transparent | overlap 16 u, head 7.5% of the plate (its top no lower than before; flat night blue rows) | I15 |
| 11.47–11.73 s, right side, 1.28% — **visible in the render as a black bar down the right edge at 11.54 s** | in the push the opening fills the frame and the frame runs 45–980 u across the sky plate's space (probed every 1/60 s), past its sides (101–934.5) | side wings of the plate's own columns, mirrored, 16 u behind it (reach 17–1018.5 u; asserted) | I15, I6 |
| 11.23–11.30 s, 11.80 s, last rows, 0.11–0.29% (a dark base line at 11.80 s) | the frame runs past the skyline-mid plate's blurred base, and through the gaps between its buildings past the sky plate's base | each gets a foot of its own bottom rows, mirrored, 16 u behind it | I15 |
| 56.67–56.83 s, a vertical seam in the whip, 0.9% | the lead facade (gate 4af) butted the voice window at x 0, and its crop reached the cut-out's last columns (alpha 2–245); the lit twin's interior alpha is 240–252 in places with nothing behind it | the lead runs 4 u under the window, its crop's right edge 0.93 → 0.92, and the street's base plate U2-facade-A sits under it (the street's own pairing) | I15 |

**Verified** on the 46-step chain (compiler 47c2ffd): builders byte-identical; validate 0/0; `cover.mjs --from 0 --to 12.15` PASS (worst 0.004%), `--from 56.64 --to 60.19` PASS (0.000%); `audit.mjs --contrast --step 0.1` PASS on 0–12.15 s and 56.64–60.19 s; render stills at 2.0, 6.0 and 12.1 s identical to the chain without it, at 57.2 s identical; before/after at 11.54, 11.80 and 56.70 s read at full size (`25-r4-cover-seams_*.jpg`): the sky runs on to the frame's right edge in the push, the rooftops' base continues, the whip passes one continuous facade.

## r4-4am-hero-climb.patch (hourly run, 2026-12-06 22:33Z; after r4-cover-seams, step 47)

Gate row 4am: the "ghost eraser" over "agents doing jobs" at 150.50–150.53 s is the hero (`hero-title`) on its way from "today" to the title's decimal point: x and y set off together, so the dot (halo 25 u) and its motion blur ran left across the tops of the row (chalk x 547–690, y 160–179). Changes `plan/build/build_u4.py` and the regenerated `units/04-board/unit.json` (and the two review variants that share the builder). Timing of the flight and its landing unchanged (e_3 − 0.1 → t_land).

| Change | Rule |
|---|---|
| It climbs first at "today" (x 730: the halo's left edge 705 clears the row's end at 693 with the brush) to y 110, the erased title band, empty there until the title is written after it lands; x leaves 0.12 s after y and runs left along the band: one arc, eased (signature) | I3 (nothing crosses readable text), skill §4 (arcs, 1/3 rule: two legs of 207/209 u) |

**Verified** on the 47-step chain: builders byte-identical; validate 0/0; `audit.mjs --from 147 --to 154.42 --step 0.1 --contrast` PASS; hero position probed every 1/240 s over 150.40–150.90 s: nearest approach to the row's chalk 37.2 u (halo 25 u), was through it; stills at 150.50, 150.567, 150.633, 150.90 s read at full size (`25-4am-hero-climb_after_150.50-150.90.jpg`; before `25-cand46_4am_before_150.47-150.57.jpg`): "agents doing jobs" untouched, the dot lands as before.

## r4-4at-whip-window.patch (hourly run, 2026-12-06 23:32Z; after r4-4am-hero-climb, step 48)

Gate row 4at: with the shutter clamped to its own unit (compiler 296e6ac, gate 4al), the street's last frame (56.633 s) is the whip's own end: a navy smear (p99.5 28/255 at 480 × 270) between the brick (56.60 s) and the lit facade the windows unit lands from (56.667 s). The whip pans two frame widths right from the search window W1 and ends inside its right-hand neighbour (world 800–839 × 237–265), which `tools/find_windows.py --lit` missed: its lit room is dim (twin − plate mean luma 1.1, against 13+ for every window it found), though it is lit (warmth gain R − B 34). So it never lit, and the frame showed the plate's navy curtain. Changes `plan/build/build_u2.py` and the regenerated `units/02-work/street.json` and `city.json`.

| Change | Rule |
|---|---|
| `LEAD_WIN_A`: the next window right of W1, in W1's row (from WIN_A's geometry, asserted absent from WIN_A), appended to the street's `windows-A` rects and the city's `lights-A` (so it is lit in both units: continuity), sources `null` (its own room: distance to each neighbour's shown room 0.52–0.88, over window_variety.py's 0.35) | skill §5 (a whip connects two shots through what they share, no dark gap); r4 #32 (no neighbouring copies) |
| Not added to the birds' targets: the street flock, the sky handoff and every other window's ignition are unchanged (appended last: the wave's farthest key and every earlier window's random draws stay the same); it lights in the wave without a bird, as every window no bird reaches does | I3/A10 context: nothing else moves |

The other 13 windows the detection missed (all lit in the twin, warmth gain 32–55) stay dark: they read as unlit flats in the 2.4 pull-back, and adding them to the birds' targets would re-run the flock and the handoff. Noted for the owner.

**Verified** on the 48-step chain: builders byte-identical but for street.json and city.json (7 lines each); validate 0/0; `audit.mjs --contrast` 52.0–56.64 s and 60.19–64.0 s every 0.1 s PASS; `cover.mjs` 56.3–56.7 s and 60.19–62.0 s PASS (0.000%); frames 56.567–56.667 s and 61.5 s read at full size (`26-4at_56.60-56.67_after.jpg`: 56.633 s is now the lit room smeared, p99.5 62/255, between the brick and the lit facade); render chunk keys change only for u2-street and u2-city.

## r4-4ag-token-arcs.patch (hourly run, 2026-12-07 00:33Z; after r4-4at-whip-window, step 49)

Gate 4ag (Gate run 4, fresh agent): the trade arcs over the Earth (2.8) "read as clip-art vector lines more than data": flat, even strokes with no glow, taper or travel, chained into continent-long lines, some ending mid-ocean. Needs the compiler change committed with it (`index.html` path `brush.profile` and `head`, schema `head`; pixel-neutral for every node without them). Changes `plan/build/build_u2.py` and the regenerated `units/02-work/earth.json` only.

| Change | Rule |
|---|---|
| Hops between lit cities 0.05–0.16 of the plate (was 0.06–0.22, which chained into lines across the Atlantic) | skill §2 (one hop reads as one connection) |
| Endpoints only on cities with ≥ 3 other lights within 0.03 of the plate (a lone island light east of Madagascar and Tierra del Fuego read as ending in the ocean, fresh-agent re-read) | gate 4ag |
| Each arc is an amber body 4.0 u at the apex thinning to 2.96 u at its cities (`brush.profile` 0.74 → 1 → 0.74) with one 8 px glow, and a warm-white core 2.05 u inside it: a lit filament, not a flat line | L3 (secondary ≥ 2 u; core ≤ 0.7 × the body at its thinnest); I8 (relative scale: the lifted apex is nearer) |
| A warm-white head of light travels on the core at the drawing front (radius 14 u) and flares on the city it lands on (radius 26 u, swells over 0.15 s, decays over 0.6 s) | skill §2 (secondary motion layer); I13 (warm white, not amber; the head's ≥ 10% disc ≈ 20 u, under the hero's 33 u amber field, so no token reads as the hero) |
| The 30 arcs start over a span 0.6 s shorter, so the last flare has decayed exactly where the declared hold begins (L16 − 0.76 s) | PLAN 2.9, P6 (designed stillness unchanged: `qa.allowStill` untouched) |

Tried and rejected: a separate wide glow pass under each arc (read as a second band: crescents); two chained drop-shadows (the compiler's `parseShadow` reads only the first, so the glow shrank to 3 px); wider midpoint spacing (0.09) to untangle North America (it lengthened the hops instead).

**Verified** on the 49-step chain from a clean worktree: builders byte-identical but for earth.json; validate 0/0; `audit.mjs --contrast` 77.4–84.7 s every 0.1 s PASS (L3 on every segment; the core first measured 1.99 u after rounding and was raised to 2.05 u); whole-film audit at 0.2 s PASS (773 samples); `cover.mjs` 77.4–84.7 s PASS (0.000%, the 4ao span declared as before); stills 80.6–83.5 s read at full size (`27-4ag_81.93_arcs_before_after.jpg`, `27-4ag_80.6-83.5_after.jpg`). Every render chunk key changes (keys include the compiler), but the compiler change is pixel-neutral elsewhere: stills at 5.0, 11.54, 30.0, 56.633, 62.8, 70.0, 89.5, 100.0, 129.333 and 150.5 s are byte-identical between the 48- and 49-step chains, so only u2-earth's pixels change. Open for the owner: arcs still crowd over the eastern United States (the lit land in view is mostly the Americas and Europe).

## r4-4av-machines-with-quay.patch (hourly run, 2026-12-07 00:33Z; after r4-4ag-token-arcs, step 50)

Gate 4av (Gate run 5 re-read, fresh agent): at 85.80 s the flywheel engine stood on the empty quay as a translucent double exposure; the four idle machines and their shadows faded in over 0.3 s (85.70–86.00 s) after the quay plate was already opaque, so they arrived as ghosts on a set. Changes `plan/build/build_u2.py` and the regenerated `units/02-work/power.json` only.

| Change | Rule |
|---|---|
| The idle machines (`m*-dim`) and their occlusion pools and contact shadows (`m*-ao`, `m*-shadow`) take the quay plate's opacity keys (`QUAY_OP`, tf[4] → tf[5], 85.49–85.70 s, smooth): they arrive with the quay inside the fall, where the radial motion carries the change | I6 (objects are part of the place); skill §0 (no fade-in on a set) |
| Unchanged: each machine still lights at "physical" in turn (`m*-lit`, I9 symbol window) | PLAN 2.10 |

**Verified** on the 50-step chain from a clean worktree: builders byte-identical but for power.json; validate 0/0; `audit.mjs --contrast` 84.6–93.6 s every 0.1 s PASS (I9 smallest 140.5 u); `cover.mjs` 84.6–93.6 s PASS (0.000%); stills 85.4, 85.6, 85.8, 86.1 s read at full size (`28-4av_85.4-86.1_after.jpg`: at 85.80 s the machines stand solid on the quay as it lands).

## r4-4aw-through-pane.patch (hourly run, 2026-12-07 01:33Z; after r4-4av-machines-with-quay, step 51)

Gate row 4aw (Gate run 5): the push through the library glass landed as a dissolve (93.667–93.80 s): r4-4ap-through-glass laid u2-power's last view under the room as a still, and the room faded up over it, so the push stopped at the cut. Changes `plan/build/build_u3.py` and the regenerated `units/03-origin/room.json`. No timing, text or audio change; `desk.json` unchanged.

| Change | Rule |
|---|---|
| The glass lies over the room (z 2) and carries u2-power's push on: it scales about the frame centre from the push's own log-zoom rate at the cut (2.02/s, read from power.json's last segment, `z0 + (z1 − z0) v³`), accelerating (no slower at any key; asserted) to 10× at 0.5 s, keyed every 1/30 s | Skill §5 (push-through), §4 (no stop at the join) |
| The push's target, the frame centre, lies on the window's middle glazing bar, so it steers into the pane right of it, below the transom (centre 615.5, 418.5 u, half-size 107.5 × 116.5 u, measured from the column and row luma minima of the 93.567 s still), with a smoothstep over 0.3 s: the bars sweep out past the frame edges (first try, without the steer, left the middle bar in frame) | Skill §5 |
| The glass stays opaque until every bar is 30 u past the frame edge (0.395 s, found on the curve), then fades over 0.105 s ('exit'): what fades is clear glass, not bars over the room. The room is opaque from its first frame under it (no fade from the glass's colour) | I15; skill §5 (no crossfade between unrelated frames) |
| The room camera takes the push's momentum: a fast-start 3% drift over 0.5 s ('enter'), then the existing slow settle to 1.06 at "The" | Skill §4 (follow-through) |

**Verified** on the 51-step chain from a clean worktree (candidate.sh: builders byte-identical, validate 0/0), with the 4au compiler (ebfdf8c, adaptive motion blur: the glass's frames take up to 32 samples): `cover.mjs` 93.0–94.6 s PASS (0.000%); `audit.mjs --contrast` 93.0–95.5 s every 0.033 s PASS; stills 93.60–94.23 s read at full size (`reviews/r3-gate-evidence/29-cand51_4aw_through_pane_93.60-94.23.jpg`): the bars open outward from the pane, the last leaves the left edge at about 94.0 s, then clear warm glass for a frame and the reading room. For the eye at the fresh-agent re-read: the view through the glass is the library window plate's own interior (an arched hall with a chandelier), not the reading room, so the pane is a different room for about 0.4 s; the transition is the glass, not a match of the two interiors.

## r4-4ax-whip-out.patch (hourly run, 2026-12-07 01:33Z; after r4-4aw-through-pane, step 52)

Gate row 4ax (Gate run 5): the street → windows whip (56.57–56.83 s) flickered through three unrelated images, one of them dark: the street's whip panned two frame widths right at zoom 39.5, inside the laptop room and on into the dim room next door (56.633 s, mean luma 24 against 37–40 after), and the cut put it onto the whole lit facade at u2-windows' scale. Changes `plan/build/build_u2.py` and the regenerated `units/02-work/street.json`; `windows.json` and the handoffs unchanged. No timing or audio change.

| Change | Rule |
|---|---|
| The whip pulls back out of the window as it pans right: over the last 0.14 s (log zoom, 'in') the camera goes from zoom 39.5 to 2.72, the facade scale u2-windows opens at (its lead is facade A at 0.4233 street u per windows u: 1.15 / 0.4233), ending at x 800, y 272 (facade A's lit rows, right of where the pan started), so the last street frame is the window seen from outside on its lit facade, not a dim interior | Skill §5 (a whip connects two shots through what they share) |
| The pan still starts 0.2 s before the cut; the pull-out starts 0.06 s after it, so the laptop's answer smears and fades inside the pan at its own size (hold to the pan, then 0.1 s on the fast-start curve, as the summary card in gate 4l) and is gone before the pull-out shrinks it (asserted against the zoom curve). Before, it faded from 0.25 s before the cut | T1, T8 (answer on screen 2 s or more, asserted) |

**Verified** on the 52-step chain from a clean worktree (candidate.sh: builders byte-identical, validate 0/0), with the 4au compiler: mean luma per frame 56.40–56.67 s: 89, 89, 91, 93, 92, 68, 42, **42** (56.633 s, was 24), 40; `audit.mjs --contrast` 55.5–57.5 s every 0.033 s and 46.85–56.64 s every 0.1 s PASS; `cover.mjs` 55.5–57.5 s PASS; stills read at full size (`reviews/r3-gate-evidence/29-cand52_4ax_whip_out_56.40-56.67.jpg`). Still for the eye at the re-read: u2-windows' lead plate is a different part of facade A (its left half) from where the street's whip ends, so the join is facade to facade at the same scale inside the blur, not one continuous strip; the seams inside u2-windows at 56.70 and 56.83 s (lead against the dome-and-street plate) are unchanged.

## r4-4ay-aerial-closer.patch (hourly run, 2026-12-07 01:33Z; after r4-4ax-whip-out, step 53)

Gate row 4ay (Gate run 5): the whip up from the street to the city seen from above crossed about 900 u of bare navy sky between the roofs (y 30) and the aerial plate's feathered bottom, so 62.70–62.73 s were almost empty navy frames (mean luma 21–24 against 42 either side) before the map dropped in from the top. Changes `plan/build/build_u2.py` and the regenerated `units/02-work/city.json`; plate geometry only, no camera timing, text or audio change.

| Change | Rule |
|---|---|
| The aerial's bottom sits 300 u above the roofs (`AER_GAP`; centre y −1218.75 → −759.38), under half the whip's widest view (zoom 0.75: 750 u tall), so the roofs or the skyline and the map's lit edge are in frame together through the whip (asserted) | I2, I6; skill §5 (no empty frame in a whip) |
| The shelter keeps its height relation to the aerial (`SH[1] = AER_C[1] − 281.25`, as −1500 against −1218.75 before), so the whip right to it and its notice framing are unchanged (it still abuts the aerial's right edge, I15) | I15 |

**Verified** on the 53-step chain from a clean worktree (candidate.sh: builders byte-identical, validate 0/0), with the 4au compiler: mean luma 62.57–62.90 s 42, 41, 37, **32, 34**, 39, 41, 42, 42 (was 42 … 24, 21 …); `cover.mjs` 60.19–69.70 s PASS (0.000%); `audit.mjs --contrast` 60.19–69.65 s every 0.1 s and 62.4–63.2 s every 0.033 s PASS; stills read at full size, including the landing (63.5 s) and the shelter notice (66.0, 69.0 s) (`reviews/r3-gate-evidence/29-cand53_4ay_aerial_closer_62.57-69.0.jpg`). For the eye at the re-read: the map still enters from the top of the frame, as a tilt up past the skyline would show it, with the towers under its feathered edge for about 3 frames.

## r4-4ax-seam.patch (hourly run, 2026-12-07 02:32Z; after r4-4ay-aerial-closer, step 54)

Gate row 4ax, the part left open by r4-4ax-whip-out: at 56.70–56.73 s the street → windows whip crossed a hard vertical line where the voice-window photograph's left edge sat over the lead facade (two photographs butted, I15 seam; skill §5, a whip passes as one move). Changes `plan/build/build_u2.py` and the regenerated `units/02-work/street.json` and `units/02-work/windows.json`; plate geometry, one image fade and the street pull-out's end zoom; no timing, text or audio change.

| Change | Rule |
|---|---|
| The voice window's left 10% (`VO_FADE`, 100 u) feathers onto the lead (image `edgeFade.left`, smoothstep), and the lead runs that far under it (`LEAD_OVERLAP` 4 → 104 u); the feather is outside the settled view (x ≥ 130) before the lead ends (asserted) | I15; skill §5 |
| The lead is taller (`LEAD_H` 960 → 1040 u, 140 u wider), so its left edge stays outside the whip's first frame by the 4af margin with the larger overlap (64 u spare, asserted) | gate 4af |
| The street's pull-out ends at the lead's new scale: 0.3907 street u per windows u, zoom 1.15 / 0.3907 = 2.94 (was 2.72; asserted against `LEAD_W`) | gate 4ax (scale match across the cut) |

**Verified** on the 54-step chain from a clean worktree (candidate.sh: builders byte-identical, validate 0/0): `cover.mjs` 55.5–60.19 s PASS (0.000% bare); `audit.mjs --contrast` 55.5–57.5 s every 0.033 s and 46.85–60.19 s every 0.1 s PASS; mean luma (stills) 56.60–56.83 s 42, 42, 40, 40, 38, 37, 38, 37 (no dip). Full-size stills 56.567–56.833 s read: at 56.733 s the facade rows now dissolve over about 200 px into the window photograph instead of stopping on a vertical edge (`reviews/r3-gate-evidence/30-cand54_4ax_seam_56.733_before_after.jpg`, before above, after below; `30-cand54_4ax_seam_56.57-56.83.jpg`). The 56.83 s line at x ≈ 740 px is inside the voice-window photograph itself (its pilaster against the dome view), not a join, and is left as the photograph's content.

## r4-4ba-glass-room.patch (hourly run, 2026-12-07 03:33Z; after r4-4ax-seam, step 55)

Gate row 4ba: the push through the library glass (r4-4aw-through-pane) showed, through the glass, the photograph's own interior (a pale arched hall under a chandelier), then landed by dissolve in a different room, Unit 3's reading room (dark stacks, green lamp). Changes `plan/build/build_u2.py`, `plan/build/build_u3.py` and the regenerated `units/02-work/power.json`, `units/03-origin/room.json`, `units/03-origin/desk.json` (asset entry only). New on the branch (not in the patch): `tools/glaze.py` and its output `units/02-work/assets/img/U2-library-glazed.webp` (3840 × 2160, lossy colour, lossless alpha, 0.85 MB), made from the delivered `U2-library-window.jpg`. No timing, text or audio change.

| Change | Rule |
|---|---|
| The library plate is the glazed twin: frame, bars and stone opaque, panes clear (bars measured on the median column and row luma; fanlight from a luma ramp; a 9 px ring round each pane where lit bleed counts as glass; 2 px solid bar cores; the chandelier's glare on the middle bar taken to the bars' own colour) | I17 |
| The reading room lies behind it in frame space (`library-room`, z 1.5, under every street plate) from the whip on, the same picture, size and place as u3-room's first frame; a depth layer at d 4–40 left up to 184 u of pane bare in the whip and the push (the tall window outgrows a room still smaller than the frame), so the room holds still (d → ∞) | I17, I8, I15 |
| A copy graded +1.25 stops (`library-room-lit`) lies over it and fades out from the landing to 0.1 s before the cut: the room first seen lit from the street, settling to its own exposure | I17 |
| u3-room's through-glass layer uses the glazed plate, so the panes show u3-room's own room plate as the glass sweeps out | I17; skill §5 |

**Verified** on the 55-step chain from a clean worktree (candidate.sh: builders byte-identical, validate 0/0): `cover.mjs` 91.9–94.6 s PASS (0.000% bare); `audit.mjs --contrast` 91.9–95.5 s every 0.033 s and 84.61–93.63 s every 0.1 s PASS; 16 stills 92.04–94.10 s read at full size (`reviews/r3-gate-evidence/32-*`).

## r4-4bc-push-through-glass.patch (hourly run, 2026-12-07 03:33Z; after r4-4ba-glass-room, step 56)

Gate row 4bc: the push into the hero's window stopped dead at the glass for one frame (53.33 s) and the screen lit in one frame. Changes `plan/build/build_u2.py`, `video.json` (two named easings) and the regenerated `units/02-work/street.json`. No timing, text or audio change.

| Change | Rule |
|---|---|
| The path to the glass eases in and still moves at the glass: `pushGlass` [0.4, 0, 0.6, 0.84] (leaves from rest like signature, end slope 0.4) instead of `in` | skill §4 (moves ease in and out; no stop mid-move) |
| Stage 2 (x, y, zoom into the room) leaves at that speed and settles like signature: `pushRoom` [0.12, 0.422, 0.2, 1]; build_u2.py asserts the log-zoom speeds on both sides of the glass agree within 3% (1.43 e-folds/s each), from the van Wijk path's d ln w / dp at p = 1 | skill §4; gate 4bc |
| `screen-on` brightens with `signature` over its 0.3 s (was `enter`) | T6 unchanged (lit by the first word); gate 4bc |

**Verified** on the 56-step chain from a clean worktree (candidate.sh: builders byte-identical, validate 0/0): `cover.mjs` 52.3-54.6 s PASS; `audit.mjs --contrast` 52.8-54.4 s every 0.033 s and 46.85-56.62 s every 0.1 s PASS; 15 stills 53.20-53.80 s read at full size (`reviews/r3-gate-evidence/33-cand56_4bc_push_53.20-53.80.jpg`), largest frame-to-frame mean-luma step 7.8.


## r4-4bd-room-depth.patch (hourly run, 2026-12-07 04:33Z; after r4-4bc-push-through-glass, step 57)

Gate row 4bd (Gate run 7, fresh agent): the reading room behind the library glass read as a flat backdrop: in frame space it held its screen place and size while only the facade grew past it, stayed sharp inside the motion-blurred facade in the whip, the lamp seen at the first glimpse left the panes for about 1 s and popped back at the right jamb (93.47 s), and the +1.25-stop copy read as a different picture. Changes `plan/build/build_u2.py` and the regenerated `units/02-work/power.json` (u2-power only). No timing, text or audio change; u3-room unchanged.

| Change | Rule |
|---|---|
| The room (`library-room`, a group of the plate and its lit copy) is a world-space depth layer at d 26, haze 0, placed with `depth_unproject` so that at the cut it is exactly u3-room's first frame | I8, I10, I17 |
| d is solved, not chosen: the room's log-growth rate at the cut, z' / (d + z − 1) with the camera's 'in' push to zoom 6.29, equals u3-room's opening rate (enter 1.00 → 1.03 in 0.5 s: 0.828/s); measured 0.833/s (asserted within 5%) | skill §4 (no stop mid-move); gate 4bd |
| Focus pull on u2-power's camera: focus 1 (the facade) until the landing, then `signature` to 26 by 0.05 s before the cut: the room is soft behind the glass in the whip (σ 2.9 u) and sharp at the cut; the facade goes soft as the glass sweeps past | I8 depth of field, I10 |
| Lamp hold: the room slides inside the window (x keys every 1/30 s, linear, from the camera keys) so the lamp stays in the panes from the first glimpse: 30% of the way from the window's centre to its right jamb at the landing, drifting to 75%; released as a smooth minimum (15 u) with the place the depth layer alone gives it, under 1 u from 8.987 s (unit time), exactly 0 at the cut; asserted ≥ 40 u inside both jambs whenever the window is on screen | gate 4bd (the lamp's pop) |
| Backing copy (`library-room-back`), 1.2× about the room's centre, the smallest 0.05 step that covers every visible pane box at every key (asserted): from about 93.2 s the panes are taller than the frame while the room is not | I15 |
| Lit copy +0.6 EV (was +1.25), same fade | I17 (amended) |

**Verified** on the 57-step chain from a clean worktree (candidate.sh: builders byte-identical, validate 0/0): `cover.mjs` 91.9–94.6 s PASS (0.000% bare, 1551 sub-frames); `audit.mjs --contrast` 91.9–95.5 s every 0.033 s and 84.61–93.63 s every 0.1 s PASS (and the whole film every 0.2 s PASS); 16 stills 92.10–93.70 s and 14 frame-by-frame stills 93.23–93.67 s read at full size (`reviews/r3-gate-evidence/35-*`). Lamp shade centroid per frame 93.23–93.60 s: 614, 624, 635, 648, 664, 681, 700, 723, 746, 766, 780, 788 u (no jump; it decelerates into the cut), visible in every frame from the first glimpse (92.21 s). At the cut the room matches the 56-step chain's last and first frames (before/after crop `35-cand57_4bd_cut_93.57-93.67_before_after.jpg`). Seen while checking, already in the 56-step chain: the window bars jump about 35 u right across the cut (u2-power's facade at 93.600 s against u3-room's through-glass layer at 93.633 s), new gate row 4be.

## r4-4be-glass-rate.patch (hourly run, 2026-12-07 04:33Z; after r4-4bd-room-depth, step 58)

Gate row 4be (found while checking 4bd; already in the 56-step chain): across the cut into u3-room the library glass's bars slowed to about half speed (55–70 px a frame before the cut, about 30 after). Cause: build_u3.py read u2-power's end push rate with the linear-zoom formula 3 (z1 − z0) / (z1 dt) = 2.03/s, but u2-power's camera interpolates zoom in log space (`zoomSpace: "log"`), whose end rate is 3 ln(z1 / z0) / dt = 4.15/s. Changes `plan/build/build_u3.py` (four lines) and the regenerated `units/03-origin/room.json` (the `through-glass` keys; the glass is past the frame edges at 0.358 s instead of 0.395 s, then fades as before).

| Change | Rule |
|---|---|
| `GLASS_RATE` uses the log-space formula when the source camera's `zoomSpace` is `log` | skill §4 (no stop mid-move), §5 push-through; gate 4be |

**Verified** on the 58-step chain from a clean worktree (candidate.sh: builders byte-identical, validate 0/0): log-zoom step per frame 93.567→93.600 0.127, 93.600→93.633 0.134 (u2-power's camera), 93.633→93.667 0.138 (the glass; was 0.072); `cover.mjs` 93.5–94.3 s PASS; `audit.mjs --contrast` 93.5–94.3 s every 0.033 s PASS; stills 93.50–93.80 s every frame read at full size.

## r4-4bb-tilt-landing.patch (hourly run, 2026-12-07 04:33Z; after r4-4be-glass-rate, step 59)

Gate row 4bb (Gate run 6, fresh agent): the Earth dive ended as a crossfade from the aerial city map into the street-level quay (85.40–85.60 s), the zoom's momentum the only link. Changes `plan/build/build_u2.py` and the regenerated `units/02-work/power.json`. No timing, text or audio change.

| Change | Rule |
|---|---|
| From tf[3] (the city map fills the frame, 85.37 s) to the landing (85.81 s) the fall ends in a tilt up: `region` and `city2` slide down by TILT_Y = 802.8 u and leave through the bottom edge (asserted on the fall's van Wijk path); `industrial`, `industrial-solid` and the four machine groups ride the same TILT_Y down from just above the frame's top edge (8 u margin, measured on the path at tf[3]); signature ease; motion blur from the shutter | skill §5 (a move connects the shots), §4; I16 |
| The quay is opaque from the tilt's start (`hold`), while still above the frame: no crossfade; the region map, larger than the frame, stays under it all the way | gate 4bb; I15 |

**Verified** on the 59-step chain from a clean worktree (candidate.sh: builders byte-identical, validate 0/0): `cover.mjs` 84.6–86.6 s PASS (0.000% bare); `audit.mjs --contrast` 84.6–86.6 s every 0.033 s PASS; 12 stills 85.30–86.40 s read at full size (`reviews/r3-gate-evidence/36-cand59_4bb_tilt_85.30-86.40.jpg`): the map streaks down out of frame (85.43–85.50 s), the quay comes down in from the top (85.57–85.70 s), lands sharp at 85.83 s. The map's lights still show in the quay's feathered corners until the solid copy is in (85.70–86.10 s), as before this patch: to judge on the moving render.

## r4-4ag-pulses.patch (hourly run, 2026-12-07 06:32Z; after r4-4bb-tilt-landing, step 60)

Gate row 4ag (Gate run 6, fresh agent): over the Earth the trade arcs still read "as thick, uniform glowing tubes, drawn whole and tangled over North America and Europe"; no pulse travelled along them. Changes `plan/build/build_u2.py`, the regenerated `units/02-work/earth.json`, and the compiler (`index.html` path `trail`, schema `trail`; pixel-neutral for every node without it). No text, voice or timing change; the think hit moves from 82.50 s to `T_FREEZE` = 82.50 s (same value, now one constant).

| Change | Rule |
|---|---|
| The light is no longer the line. Each of 20 routes (was 30 arcs) is a faint filament, 2.05 u at 0.42 opacity, laid down under its first pulse's head; what reads is the **pulse**: a comet of tokens (amber body 4.5 u at the head tapering to 2.07 u at the tail, warm-white core 2.05 u over its front half, head glow 14 u, landing flare 26 u) that travels the route at constant speed and leaves the city it lands on | gate 4ag; L3 (≥ 2 u; core ≤ 0.7 × body where it sits, 2.05/3.29); I13 (glows under the hero's 33 u amber field); skill §4 (linear only for constant mechanical motion: data on a wire) |
| Pulses keep coming while L15 speaks (each route every 1.05 s from its first, 0.9 s per trip, 43 pulses), first pulses staggered 79.89–81.60 s so every route is laid down before the freeze | skill §2 (three motion layers: the zoom, the pulses, the flares) |
| **The arcs freeze** on the hit (82.50 s): every pulse in flight holds where it is, its glow and flare with it (`trail` keys the flare to the pulse's own position, so a hold in `draw` freezes all three). `qa.allowStill` now starts at the freeze | PLAN 2.9 ("the arcs freeze"), P6 (the hit and the silence kept as Hadi asked) |
| No tangle: a route is chosen only if its polyline crosses no chosen route and shares no city with one (20 u); 2 of 20 needed the relaxed midpoint rule (asserted ≤ 2) | gate 4ag; skill §2 (clean layout) |

**Verified** on the 59-step chain from a clean worktree (candidate.sh then this patch: builders byte-identical, validate 0/0): `audit.mjs --contrast` 77.4–84.7 s every 0.033 s PASS (L3 on every trail segment); whole-film audit at 0.2 s PASS (773 samples); `cover.mjs` 77.4–84.7 s PASS (0.000%); u2-earth rendered alone (214 frames) and `qa.py` PASS (allowStill 82.50 s → end); mean frame difference 81.9–82.5 s 0.32 luma, 1.45% of pixels changing (the pulses), 82.5–84.6 s 0.06 (the designed hold). Compiler pixel-neutral: stills at 5.0, 30.0, 56.633, 100.0, 129.333, 150.5 s byte-identical with and without the `trail` change. Stills read at full size: `reviews/r3-gate-evidence/37-4ag_81.93_before_after.jpg`, `37-4ag_82.60_frozen_crop.jpg`, `37-4ag_81.80-82.40_pulses_travel.jpg`. Open for the re-read: at 25% scale a pulse is about 4 px with its glow; the routes over the eastern United States still converge on its lit cities (no crossings).

## r4-4bf-solid-quay.patch (hourly run, 2026-12-07 06:32Z; after r4-4ag-pulses, step 61)

Gate row 4bf (Gate run 8, fresh agent): after the 4bb tilt, the map's lights showed through the feathered quay plate's edges until the unfaded copy came in 0.3 s after the landing (85.83–86.10 s), on a picture that had stopped: "dirt on the lens". Changes `plan/build/build_u2.py` and the regenerated `units/02-work/power.json`. The quay plate is exactly the frame at the landing (IND 1000 × 562.5 u, camera zoom 1), so any feather on it is in frame; the fix is timing, not a smaller feather.

| Change | Rule |
|---|---|
| `industrial-solid` fades in over the tilt's last 0.2 s (`SOLID_IN`) and is full at the landing (`t_solid` = t_fall1, was + 0.3 s); the region and city plates still leave 0.05 s after it, so nothing is bare under the feather | gate 4bf; I15 |

**Verified** on the 60-step chain plus this patch from a clean worktree: builders reproduce the JSON, validate 0/0; `cover.mjs` 84.6–86.6 s PASS (0.000%); `audit.mjs --contrast` 84.6–86.6 s every 0.033 s PASS; stills 85.60–86.10 s read at full size (`reviews/r3-gate-evidence/39-4bf_85.60-86.00.jpg`): map lights only in the motion-blurred tilt (85.60–85.70 s), none from 85.77 s.


## r4-4bh-window-words.patch (hourly run, 2026-12-07 08:33Z; after r4-4bf-solid-quay, step 62)

Gate row 4bh (Gate run 9, fresh agent; legibility scored 2 on this shot): the street facades' window marks (60.2–62.7 s) carried the line's meaning but didn't read at 480×270 or 390 px, and repeated the same three shapes about 100 times. Changes `index.html` (lights `content`, opt-in fields only), `plan/build/build_u2.py` and the regenerated `units/02-work/city.json`.

| Change | Rule |
|---|---|
| The marks start in the window at the frame's centre while the camera is still at zoom 1.5 and spread outward, reaching the widest frame's corners as the pull-back ends (`content.from` the camera's rest point, `reach` 760 u, `jitter` 0.25 s); before, starts were random over the line, so the first marks could be anywhere, including outside the close frame | PLAN 2.4; skill §0 (the subject fills the frame) |
| `style: 'words'`: each window its own wave (2–4.5 cycles, 0.12–0.20 of its height) settling into 2 or 3 ragged lines broken into 1–4 words (3 lines only where they keep 1.4 stroke widths clear; a word only where it keeps 3.5 widths) | I4 (no repeated identical symbols for "many"); gate 4bh |
| Marks 3.6 u wide in the world (was 2.8): 5.4 u at the pull-back's start (L2 emphasis 4 u) and 2.7 u at its widest zoom 0.75 (L3); window margin 0.12 (was 0.18) | L2, L3 |
| A dark under-stroke (#120c08, 0.5 × the mark's alpha, 1 u each side) under every mark, for contrast on lamp-lit rooms | R1 (reads at 25% and 390 px); T6 by analogy (marks, not text) |
| 2.7's token windows keep their r3 marks (`GLYPH_W_ENERGY` 2.8, no new fields): the compiler's default path is unchanged | — |

The flat navy above the roofs at the widest frame is the `U2-sky-night` plate's upper band under d 6 haze; moving the plate down 380 u was tried and brings no texture into frame, so that part of 4bh rides with 4p (the skyline redo, waiting on Codex).

**Verified** on the 61-step chain plus this patch from a clean worktree: builders reproduce the JSON, validate 0/0; `audit.mjs --contrast` 60.0–63.0 s every 0.033 s PASS (strokes L1–L3 on what is drawn); `cover.mjs` 60–63 s PASS; u2-energy stills at 75.5 and 76.2 s byte-identical to the 61-step chain (the compiler change is opt-in); stills 60.5–62.6 s read at full size and at 25% (`reviews/r3-gate-evidence/43-4bh_*`).

## r4-4bi-whip-cut.patch (hourly run, 2026-12-07 08:33Z; after r4-4bh-window-words, step 63)

Gate row 4bi (Gate run 9, fresh agent): in the whip up to the city from above (62.67–62.80 s) the facades dropped away, the upright skyline showed sharp in the gap, and the map slid down over it like a curtain. Changes `plan/build/build_u2.py` and the regenerated `units/02-work/city.json`.

| Change | Rule |
|---|---|
| The whip is a cut on the blur: the camera tilts up from the street (y 230 → −200, zoom 0.75 → 0.8, `exit` easing: accelerating) past the roofs into the sky, the roofs still in the frame's lower part | skill §5 (motion-blurred whip) |
| The cut lies at absolute 62.75 s, midway between output frames (asserted), so no frame's shutter straddles it | I16 |
| After the cut the frame is inside the map (y −551 → −621.6, zoom 1.3 → 1.0, `outExpo`), already moving at about the pre-cut screen speed (2.9k against 3.3k u/s) and settling by 62.95 s; the landing never shows the map's edge or feather (asserted) | I15; skill §4 (entrances decelerate) |
| The map plate is drawn only from the cut, so it never slides over the skyline | gate 4bi |

**Verified** on the 62-step chain plus this patch from a clean worktree (candidate.sh, 63 steps, builders byte-identical, validate 0/0): `cover.mjs` 62.3–63.3 s PASS (0.000%); `audit.mjs --contrast` 60.2–66.0 s every 0.033 s PASS; twelve stills 62.60–62.97 s read (`reviews/r3-gate-evidence/43-4bi_*`; the last pre-cut frame shows the skyline soft under depth blur, moving at a third of the roofs' speed as a crane would). Not yet checked: `qa.py` freezes on a u2-city chunk render, and a fresh-agent read at speed.

## r4-4bl-printed-notice.patch (hourly run, 2026-12-07 08:33Z; after r4-4bi-whip-cut, step 64)

Gate row 4bl (Gate run 9, fresh agent): the shelter notice's words behaved as an overlay: the poster landed blank (f1976), the English faded on 0.4 s later (f1980), and both languages faded before the whip out while the poster stayed. Changes `plan/build/build_u2.py` and the regenerated `units/02-work/city.json`.

| Change | Rule |
|---|---|
| The English lines exist from the whip in (unit 5.37 s); while the whip smears them (to 0.06 s after the landing) they are separate `texture` nodes, then the T1 nodes hold at full opacity, with no fade-in | gate 4bl; T4 (smeared print carries nothing readable); T1 |
| Both languages stay on the notice through the whip out: the T1 nodes end 0.06 s before it (where r4-43b measured the first smeared frame under 4.5:1), `texture` copies carry them to the unit's end | gate 4bl; T5/T6 apply to the T1 spans only (r4-43b) |
| The Spanish still writes in (type reveal, 34 cps) on "another" (PLAN 2.6, the A2 payoff) | PLAN 2.6 |

T4 allows texture text only where it carries no information; the smeared spans carry none (the reader can't read them), though the narration names the notice. That reading is flagged for the fresh-agent re-read. The board sits near-frontal on the plate, so the lines stay flat (no perspective change).

**Verified** on the 63-step chain plus this patch: builders reproduce the JSON, validate 0/0; `audit.mjs --contrast` 65.3–69.66 s every 0.033 s PASS; `cover.mjs` 65.3–69.66 s PASS; twelve stills 65.60–66.10 s and 69.30–69.63 s read (`reviews/r3-gate-evidence/43-4bl_whips.jpg`).

## r4-4bq-dictionary-push.patch (hourly run, 2026-12-07 08:33Z; after r4-4bl-printed-notice, step 65)

Gate row 4bq, first part (Gate run 9, fresh agent): the closed dictionary sat dead still from its landing to "understand" (103.0–104.4 s, 41 frames under 0.25/255 of change), with only motes moving. Changes `plan/build/build_u3.py` and the regenerated `units/03-origin/desk.json`.

| Change | Rule |
|---|---|
| The dictionary (and its shadow) slide lands 18 u short at t19 + 1.0 and creeps the rest (outQuint) until 0.1 s before "understand", when the cover opens | skill §0 (static after a fade); §4 (follow-through) |
| The camera pushes slowly towards it, CAM_B (500, 281.25, 1.0) → CAM_B2 (515, 285.25, 1.035), inOutQuart, from the move's end to 0.1 s before "translate", then holds through the tiles' words | skill §5 (still while text is read); I15 (frame on the desk plate: x 32–998, y 13–557 u) |

**Verified** on the 64-step chain plus this patch: builders reproduce the JSON, validate 0/0; `audit.mjs --contrast` 101.5–113.5 s every 0.05 s PASS; `cover.mjs` 101.5–113.5 s PASS; stills 102.6–108.0 s read (`reviews/r3-gate-evidence/44-4bq_102.6-108.0.jpg`); mean frame change 103.0 → 103.7 → 104.3 s: 7.6 and 10.2 /255.

## r4-4bq-attention-pulses.patch (hourly run, 2026-12-07 08:33Z; after r4-4bq-dictionary-push, step 66)

Gate row 4bq, second part: once the attention threads were drawn, the frame held with only motes moving until the blank filled (120.6–121.7 s). Changes `plan/build/build_u3.py` and the regenerated `units/03-origin/desk.json`.

| Change | Rule |
|---|---|
| Warm pulses (heroAmber, compiler `trail` length 0.3, tapered 0.75 → 1) run down each thread from its word into the blank at constant speed (0.55 s a run), staggered 0.23 s per thread, every 1.1 s on the heavier threads (width ≥ 5 u) and 1.6 s on the rest; none starts after t23 − 0.8 s | skill §0 (static after a fade), §2 (secondary layer); PLAN 3.5 |
| Width max(4.2, 1.25 × the thread's): 3.15 u at the tail at zoom 1 | L2 |

**Verified** on the 65-step chain plus this patch: builders reproduce the JSON, validate 0/0; `audit.mjs --contrast` 118.5–123.5 s every 0.033 s PASS; `cover.mjs` PASS; stills 120.6–121.5 s read (`reviews/r3-gate-evidence/44-4bq_arcs_120.6-121.5.jpg`).

## r4-4bj-even-dusk-fall.patch (hourly run, 2026-12-07 08:33Z; after r4-4bq-attention-pulses, step 67)

Gate row 4bj (Gate run 9, fresh agent): the dive's grade went dusk → night in about 15 frames (45.93–46.47 s) with nothing in the shot motivating it. Changes `plan/build/build_u1.py` and the regenerated `units/01-scale/sky.json`.

| Change | Rule |
|---|---|
| Builder bug: the dusk-fall twins' opacity keys were built as `[t, v] + k[2:]` where `k` already held only the easing, so the easing was dropped and the fall ran with the default `smooth` curve, fastest mid-dive. Now `[t, v] + k` | — |
| `NIGHT_UP` easing `linear` (was `in`, never applied): a grade crossfade is not spatial motion; the fall spreads evenly over its 1.35 s (unit 33.35–34.70, film 45.50–46.85 s) and reaches the same value at the cut, so the I14 match across 46.85 s (r4-4q) is unchanged | skill §4 (linear for constant, non-spatial change); I14 |

**Verified** on the 66-step chain plus this patch: builders reproduce the JSON, validate 0/0; `audit.mjs --contrast` 44.5–47.2 s every 0.1 s PASS (the ×10 label included); `cover.mjs` PASS; frame means before/after at 45.50, 45.93, 46.20, 46.47, 46.80, 46.90 s: 112.1/111.2, 95.4/84.5, 68.4/70.0, 43.6/54.6, 34.0/36.1, 35.8/35.8 (`reviews/r3-gate-evidence/45-4bj_before-top_after-bottom.jpg`). Not re-measured: I12 (flock against the falling sky; no checker in `tools/`), for the fresh-agent read with Codex's ×10 timing (s-codex-058/059).

## r4-4br-row-into-book.patch (hourly run, 2026-12-07 09:32Z; after r4-4bj-even-dusk-fall, step 68)

Gate row 4br (Gate run 9, fresh agent): every desk prop left in PROP_OUT (L23 + 0.1 → + 0.4), so the close-up was empty desk until the reading room dissolved in, and the room's own open book then appeared from nothing on the bare desk: a double exposure (film 123.5–123.97 s). Changes `plan/build/build_u3.py` and the regenerated `units/03-origin/desk.json`.

| Change | Rule |
|---|---|
| The sentence row leaves with the pull, not before it: the eight wooden tiles ride the pull and settle (signature ease, PROP_OUT[0] → XF1, 0.72 s) into the line where the room plate's open book lies (its pages measured on U3-reading-room: x 644–800, y 290–324 room units, centre (722, 307) → desk world (558, 496)); the reading room's book then dissolves in where the row lies | skill §5 (transitions through a shared element: a match on position); skill §0 (no empty frame) |
| The row closes up to 0.7 about the book's centre, centres and widths together, so the landed row (x 246–871) sits inside the spread (230–885) and no tile overlaps another (asserted at build time) | I3 |
| The words still fade in PROP_OUT on the fast-start curve, so no word is drawn shrunk while readable (opacity ≥ 0.5 only while the pull's zoom is ≥ 0.99: 33.6 u ≥ 33) | T1 |
| The hero rides the blank tile's top edge through the slide, then glides to the book over the pull's second half as before (no jump at the pull start, asserted) | skill §1.5 (the character tracked across the boundary) |
| The paper, threads and the rest still leave in PROP_OUT | — |

**Verified** on the 67-step chain plus this patch: candidate.sh 68 steps from a clean worktree, builders reproduce the JSON byte for byte, validate 0/0; `audit.mjs --contrast` 121.5–127.5 s every 0.033 s PASS (182 samples, I13 hero core 4.00–4.13 u); `cover.mjs` 121.5–127.5 s PASS (worst bare 0.000%); stills read: `reviews/r3-gate-evidence/46-4br_123.1-124.2.jpg` (every 0.1 s), `46-4br_123.70.jpg` (full size, mid-dissolve: the book's spread opens under the row), before: `46-4br_before_122.0-125.75.jpg`. Left for a later step: the stacked books and pen cup still ghost in during the 0.35 s plate dissolve (the two plates differ there); the lead's "dissolve only where the plates agree" is not done.

## r4-4bp-block-contact.patch (hourly run, 2026-12-07 09:32Z; after r4-4br-row-into-book, step 69)

Gate row 4bp, the stack (Gate run 9, fresh agent): the attention / feed-forward / × N blocks hovered with gaps and leaned off one another. The builder spaced every block 0.5 of its 120 u box above the one below, but the photographs are seen from high above (the cubes' front edge is 0.22 of the box), so true contact is far closer. Changes `plan/build/build_u3.py` and the regenerated `units/03-origin/desk.json`.

| Change | Rule |
|---|---|
| Faces measured from the PNGs (alpha > 200; the top face's four vertices; the front-top vertex from the luminance step on the front edge): top-face centre (0.497, 0.401) / (0.501, 0.385) / (0.493, 0.337), vertical edge 0.223 / 0.244 / 0.379 of the box for U3-block-1 / -2 / -3 | I6 (nothing floats), I8 (contact) |
| Each block's bottom-face centre (top-face centre + edge) sits on the top-face centre of the block below; the bottom block stays where it stood. Box tops 161.5 / 199.3 / 228 u (were 108 / 168 / 228) | I6, I8 |
| Labels at each block's front-face middle: y 236.4 / 282.4 / 311.4 u (pitch ≥ 24 u asserted; 29 u × 1.7 = 49 u on screen for 34 u text) | T1, I3 |
| Contact shadows on a block centred on the upper block's bottom face; they stay inside the face (no 1.35× start) and darken only as the block arrives (t0 + 0.25 → + 0.45). The 1.35× start spilled off the face and hid 33% of the middle block (I9 fail at 115.3 s) | I8, I9 |
| Each block is set down with the signature ease and is opaque by t0 + 0.1 (53 u up): with 'enter' it was most of the way down while half transparent and ghosted through the block below | skill §4 (motion identity), skill §0 (no double exposure) |
| The attention glow re-centred on the top block | — |

**Verified** on the 68-step chain plus this patch: candidate.sh 69 steps from a clean worktree, builders reproduce the JSON byte for byte, validate 0/0; `audit.mjs --contrast` 113.0–118.5 s every 0.033 s PASS (I9 smallest 124.5 u, every block ≥ 75% visible); `cover.mjs` PASS; stills read: `reviews/r3-gate-evidence/47-4bp_116.60.jpg` (full size), `47-4bp_drop_115.13-116.6.jpg` (the set-down, cropped), `47-4bp_sheet_115.4-117.6.jpg` (25%). Not done in this step (rest of 4bp): the probability bars as wooden bars with the 9%/12% bars at least L2 tall, and dropping the labels' halo where T6 allows.

## r4-4bg-murmuring-hold.patch (hourly run, 2026-12-07 09:32Z; after r4-4bp-block-contact, step 70)

Gate row 4bg, first part (Gate run 9, fresh agent; Hadi P16, "I still don't see the swarm as real flock of birds"): from 24.5 s Google's 2026 flock was a near-uniform disc, its edge as dense as its centre, for 8 s. Each of its 2,600 birds was sprung to a fixed point of a disk (`hold-2026`: seek cluster, disk, arrive spring). Changes `plan/build/build_u1.py`, the regenerated `units/01-scale/sky.json`, the re-captured `plan/handoff/u1-sky-birds.json` and the regenerated `units/02-work/street.json`.

| Change | Rule |
|---|---|
| `hold-2026` (L04 start → "tenth") flies free: no arrival spring, topological 7-neighbour flocking (separation [5, 1.0], own population only), curl noise, the flight envelope (55–190 u/s, turn rate 4 rad/s: never hovering), one slowly wandering attractor (lissajous about (745, 195), amp [55, 22], 6.5 s, strength 120) and a soft wall round the disk's footprint (rect x 625–870, y 70–320, strength 420) | skill §6 (murmuration model: topological neighbours, denser at the edge, turning waves); P16 |
| The hero holds its point in the flock (`hero-hold-2026`) while the birds wheel round it | I13, skill §1.5 |
| **Handoff re-captured** (its `_about` asks for it after any change to sky.json's swarm): the free-flying hold changes every bird's state at the dive, so `plan/handoff/u1-sky-birds.json` was captured again on the last sky frame (46.8333 s; 2,727 birds in frame, was 2,742; hero unchanged at (592.72, 412.09)) and `build_u2.py` re-run, so the street's `land-birds` start where the sky's birds are | gate 4g (the same birds, the same place); skill §5 |
| Tuning, measured on stills: attract 230 collapsed the flock into a knot a fifth of the human flock's size (breaks the 1/10 comparison); separation 2.5 with attract 60 spread it over the labels and roofs; attract 120, separation 1.0, wall 420 keeps the footprint and folds into bands and holes. With the wall at 895 u, overshoot reached 984 u (past action-safe, 965 u); the wall now ends at 870 u | I2, SMPTE action-safe (T5 note) |

**Verified** on the 69-step chain plus this patch: candidate.sh 70 steps from a clean worktree, builders reproduce the JSON byte for byte, validate 0/0; `audit.mjs --contrast` 24.0–38.5 s every 0.1 s PASS (I3 particles on every label; I13 hero core 4.21–4.27 u); `audit.mjs --contrast` 38.5–46.9 s and 46.5–49.5 s every 0.1 s PASS (river, dive, the cut, the street's landing); `cover.mjs` 24–46.9 s PASS; stills across the cut 46.80/46.83/46.87/46.90 s read: the flock's shape carries over (`48-4bg_cut_46.80-46.90.jpg`); stills read: `reviews/r3-gate-evidence/48-4bg_hold_25.0-33.4.jpg` (25%, every 0.7 s), `48-4bg_30.10_pre-contain.jpg` (full size, the run before the wall was pulled in). Not done (rest of 4bg): "1/10" is still a 5×2 grid of identical clumps (`ten-flocks`; PLAN 1.11 asks for an arc, `48-4bg_tenths_32.2-36.4.jpg`) and the ×N river is a rigidly rotating ring (`river`, orbit spring).

## r4-4bg-tenth-flocks.patch (hourly run, 2026-12-07 10:32Z; after r4-4bg-murmuring-hold, step 71)

Gate row 4bg, second part (Gate run 9, fresh agent; Hadi P16): for "1/10" (PLAN 1.11) Google's flock became ten identical clumps on a 5×2 grid, each bird sprung to a fixed point (`ten-flocks`: seek grid, arrive spring), then held still through L06. Changes `plan/build/build_u1.py`, the regenerated `units/01-scale/sky.json`, the re-captured `plan/handoff/u1-sky-birds.json` (2,790 birds in frame, was 2,727; hero unchanged at 592.72, 412.09) and the regenerated `units/02-work/street.json`. Uses three opt-in compiler fields committed to `index.html` with it (pixel-neutral for every film that doesn't set them): grid `centers`, `seek.free` and `flock.mates: "group"`.

| Change | Rule |
|---|---|
| **Ten living sub-flocks** (`ten-flocks`, from "tenth" to L06 − 0.16 s): each bird takes its nearest slot, so each sub-flock is the part of the 2026 flock already there; then it flies free round its group's centre (`seek.free`: attraction 300, soft wall at 30 u, strength 420), flocks with its own group only (`mates: "group"`, 7 neighbours), keeps a flight envelope scaled to a 44 u flock (30–150 u/s, 5 rad/s), and its centre wanders on its own lissajous (amp 14×7 u, period 2.6 s × 1–1.39, phase by group). A first tuning (wall 34 u, 45–170 u/s) made every group the same circling ring (stills `st1`, 35.5 s), so the wall was softened and the wander widened | P16; skill §6 (topological neighbours, flight envelope); PLAN 1.11 |
| **On an arc**: the grid's two rows bent, middle columns raised 0/12/20/12/0 u (`TEN_LIFT`). One arc of ten r 44 groups needs ≥ 880 u, more than the sky right of the labels holds | PLAN 1.11; r4-verify P5 (lower row clears "≈ 300 trillion tokens") |
| **Stillness** (`ten-still`, L06 − 0.16 s to L07, the qa `allowStill` window): no flight envelope, `damping` ln 20 / 0.5 s = 5.99/s (5% of speed in half a second), the same walls, no flocking: separation alone spread each crescent back into a uniform disc within 1.3 s, so the birds now coast to rest in the shapes they were flying | PLAN 1.12 ("slow to 5% speed mid-air, and everything holds") |
| **Hero** (`hero-tenth`): seeks the centre of the sub-flock nearest its 2026 place, (710, 185) | I13 |

Verified (in a scratch worktree of the 70-step chain): validate 0/0; stills at 34.2, 34.7, 35.5, 36.2, 37.0, 37.6 and 38.4 s read full size (the split, ten distinct wheeling sub-flocks, the hold in mid-air shapes, the river taking them at L07). Still open in 4bg: the ×N river (a rigidly rotating ring; lead in the gate row). For the fresh read: at 37.6 s a few groups hold as two or three dense knots rather than one crescent.


## r4-4bg-river.patch (hourly run, 2026-12-07 12:32Z; after r4-4bg-tenth-flocks, step 72)

Gate row 4bg, last part (Gate run 9, fresh agent; Hadi P16): for L07 (PLAN 1.13) Google's flock was a rigidly rotating ring, every bird sprung (`orbit`, follow k 18) to a point on a circle turning at one rate. Changes `plan/build/build_u1.py`, the regenerated `units/01-scale/sky.json`, the re-captured `plan/handoff/u1-sky-birds.json` (2,702 birds in frame, was 2,790; median y 351 u, was 451; hero unchanged at 592.72, 412.09) and the regenerated `units/02-work/street.json`. Uses one opt-in compiler field committed to `index.html` with it (pixel-neutral for every film that doesn't set it): `orbit.free`.

| Change | Rule |
|---|---|
| **A river, not a ring** (`river`, L07 to its end): no spring. Each bird flies free (7-neighbour flocking with its own population, the flight envelope 40–200 u/s and 4 rad/s, curl noise) after a point running the loop from its own place at its own speed (0.9 rad/s ± 12.5%), pulled by a bounded force (700, full beyond 30 u), so the stream bunches, thins and overtakes and the band has a ragged edge | P16; skill §6 (topological neighbours, flight envelope, agents not dots); PLAN 1.13 |
| **Fills from its head**: the birds furthest along the loop (measured back from `entry` −0.1 rad, the loop's right side next to the arc of sub-flocks) take off first, the rest in turn over 2.8 s, so the ten held sub-flocks peel off one after another into the loop at "Every" and the river has a head and a tail (about 270° of the loop at ×4–×9). A first tuning (strength 420, stagger 1.6 s) left a half-loop band twice as thick (`50-4bg_river-first-tuning_*`) | PLAN 1.12–1.13 (time resumes at "Every"; the murmuration becomes a river) |
| **An ellipse seen in perspective**: the loop squashed to 0.85 of its height | PLAN 1.13 |
| **The counter stays clear** (`X10_REPEL`, from "ten" to ×10's exit, in `river` and `dive`): the ×N box (frame 620–800 × 100–195, wider than the glyphs for the near band's 1.15 parallax) taken into the sky's world at rest repels the flock, 14000 / 40 u. Without it the audit found birds on "×10" while it fades during the dive (45.6 s, 5 px; at 9000 with the bare box, 19 px at 45.9 s) | I3 |

Unchanged: people's flock (H) still runs its ten counted laps past the hero gate (`laps`, orbit with spring), and the dive. Verified (in a scratch worktree of the 71-step chain): validate 0/0; `audit.mjs --contrast` 37.5–47.2 s every 0.1 s PASS (hero core 4.00–4.27 u, field 34.0–36.2 u); `cover.mjs` 37.5–47.2 s PASS (worst bare 0.000%); stills read full size and as sheets (`50-4bg_river_*`, `50-4bg_river-dive-cut_*`): the take-off from the held sub-flocks, the river at ×2–×10, the dive and the 46.85 s cut (the same arch of birds either side). For the fresh read: the river's dive keeps the loop's arch as it falls ("the river breaks … in one sweep"); judge at speed whether it reads as breaking.

## r4-4bp-wood-bars.patch (hourly run, 2026-12-07 12:32Z; after r4-4bg-river, step 73)

Gate row 4bp, the rest (Gate run 9, fresh agent): the next-word shares (3.3, "oven 62% / bag 17% / fridge 12% / box 9%") were flat amber rects at 1 u per percent, 18 u thick: box's 9% bar was a 9 u speck, and a flat fill stands in for an object (skill §0). Changes `plan/build/build_u3.py` and the regenerated `units/03-origin/desk.json`; no compiler change (it uses the image `crop` the compiler already has).

| Change | Rule |
|---|---|
| **Wooden bars**: each share is a strip of the tiles' own maple (U3-tile), 22 u thick, three-sliced: the photo's bevelled ends (180 px each, past its 24 px perspective slant) keep their own scale and only the middle stretches, along the grain; the tile's soft contact shadow comes with it. A first try stretched the whole tile, which put a 15 u slanted inset at the long bar's start (`51-4bp_bars-first-try_110.4.jpg`) | I1 (objects are images); skill §0 (no flat fill posing as a surface); I6 |
| **Length 2.5 u per percent** (box 22.5 u, fridge 30, bag 42.5, oven 155), the row moved 95 u left (bar start x 705) so "62%" still ends at x 939, inside title-safe | 4bp ("the 9% and 12% bars are tiny"); T5 |

Unchanged: the words and shares (T1 34 u), their times and halos (T6 needs them on the lamp-lit wood: the bars' maple is lighter than the desk, the text sits beside it, not on it). Verified (scratch worktree of the 72-step chain): validate 0/0; `audit.mjs --contrast` 108.0–112.5 s every 0.05 s PASS; `cover.mjs` PASS; stills read full size (`51-4bp_wood-bars_110.4.jpg`, `51-4bp_wood-bars-grow_109.5-110.1.jpg`: the bars grow from the words as before, fading in). Still open in 4bp for the fresh read: the label halos (kept: T6).

## r4-4bs-river-swell.patch (hourly run, 2026-12-07 12:32Z; after r4-4bp-wood-bars, step 74)

Gate row 4bs (Gate run 10 partial, fresh agent on stills): from 41.8 s the river of r4-4bg-river settled into an even-width "C" band. Changes `plan/build/build_u1.py`, the regenerated `units/01-scale/sky.json`, the re-captured `plan/handoff/u1-sky-birds.json` (2,709 birds in frame; hero unchanged at 592.72, 412.09) and the regenerated `units/02-work/street.json`. Compiler: one opt-in sub-field, `orbit.free.swell` (pixel-neutral for films that don't set it).

| Change | Rule |
|---|---|
| **The band breathes**: each bird's place across the band (radius 140–182 u, was 150–172) is scaled by 1 + 0.9 sin(3θ − 1.1 t), so the river swells and pinches in three travelling lobes (0.1–1.9× its width) | 4bs; skill §6 (denser where turning birds bunch); P16 |
| **A radial wave runs round it**: 18 u sin(2θ + 1.7 t), against the flow, so the stream bends and the loop is never a clean circle | 4bs ("a turning wave"); skill §6 |

Verified (scratch worktree of the 73-step chain): validate 0/0; `audit.mjs --contrast` 37.5–47.2 s every 0.1 s PASS; `cover.mjs` 37.5–47.2 s PASS; stills 40.5–44.8 s read (`52-4bs_river-swell_40.5-44.8.jpg`: swells, pinches and stragglers, the take-off unchanged) and either side of the 46.85 s cut (`52-4bs_cut_46.80-46.90.jpg`: the same birds in the same place). Still open: 4bt (the dive keeps the arch), the near side of the ellipse larger (depth by angle) as a further lead in 4bs.

## r4-4bt-dive-sweep.patch (hourly run, 2026-12-07 13:32Z; after r4-4bs-river-swell, step 75)

Gate row 4bt (Gate run 10 partial, fresh agent on stills): the dive kept the river loop's arch from 46.5 s through the 46.85 s cut onto the facade, instead of PLAN 1.14's "the river breaks, and the flock dives toward the city in one sweep". Cause: every bird was sprung at once to a line 840 u wide (`assign: orderX` keeps each bird's x), so the loop translated down whole; birds waiting out their delay coasted to a stop, which held the arch's top. Changes `plan/build/build_u1.py`, the regenerated `units/01-scale/sky.json`, the re-captured `plan/handoff/u1-sky-birds.json` (1,988 birds in frame at the cut, was 2,709; hero unchanged at 592.72, 412.09) and the regenerated `units/02-work/street.json`. Compiler: two opt-in seek fields (pixel-neutral for films that don't set them); schema and `tools/validate.mjs` know them.

| Change | Rule |
|---|---|
| **The river peels off from its head**: compiler `seek.delayBy: "loop"` with `loop {center, entry, direction}` gives each bird its delay by how far back along the flow it is from `entry` (−0.3 rad, the head on the right where the stream already heads down), over 0–1.5 s, so the turn travels back along the stream | 4bt; PLAN 1.14 ("one sweep"); skill §6 (release along the tangent: a peeled bird leaves with the river's own velocity) |
| **Waiting birds keep flying the river**: compiler `seek.wait: ["river", "laps"]`: until its delay, a bird is governed by the first listed earlier phase that holds it, instead of coasting to a stop | 4bt (the stalled top held the arch); skill §6 (no inert agents) |
| **One funnel**: the target line narrows from 840 u (x 80–920) to 100 u (x 460–560, y 760), so the stream converges into one sweep pouring down through the skyline; dive speed 520 → 360 u/s, so 1,988 birds are still pouring through the frame on the last sky frame and cross the cut (gate 4g) | 4bt; gate 4g; PLAN 1.14 |
| **The counter**: the peeled stream passes the ×10 counter's left edge under an arrival spring about twice the counter's push, so the dive's repel is 45,000 (`DIVE_REPEL`); with the funnel at x 460–560 the birds above the counter slide round its left instead of being held above it (a detached knot in the first tunings) | I3 |

Tunings, read as sheets: the 840 u line kept the arch (`53-4bt_before_45.2-47.6.jpg`); a narrow funnel alone translated the whole ring down and emptied the frame by 46.2 s; peeling with coasting waiters left the top hanging; entry −0.1 or −0.7 failed I3 or split the stream in two; funnel x 555–655 left a knot held above ×10 until it faded.

Verified (scratch worktree of the 74-step chain): validate 0/0; `audit.mjs --contrast` 37.5–49.5 s every 0.1 s and 44.8–47.6 s every frame PASS; `cover.mjs` 44.5–49.0 s PASS; the handoff re-captures byte for byte on unchanged sources; stills read full size and as sheets (`53-4bt_peel-sheet_45.0-47.6.jpg`: one stream pours down from the head; `53-4bt_cut_46.80-46.90.jpg`: the same birds in the same place either side of the cut). Still open in 4bt: "on the facade it reads as an overlay" (lead: the street-lit birds cast no shadow on the brick; a soft contact shadow below each bird on the facade plane, I8).

## r4-4bp-tile-h.patch (hourly run, 2026-12-07 14:32Z; after r4-4bt-dive-sweep, step 76)

A regression found while reading `build_u3.py` for gate 4bu: r4-4bp-wood-bars (step 73) named the U3-tile image's pixel size `TILE_W, TILE_H = 1024, 512`, which rebound the builder's `TILE_H = 72` (the tile face, in u). Everything after that line that uses `TILE_H` moved: the attention threads' top `TOP = ROW_Y - TILE_H / 2 - 4` (412 → 192 u) and the hero's desk point `H_DESK` and its landing on the blank (406 → 186 u). From step 73 the 3.5 threads started 220 u above the row, over the book and out of frame, and the hero waited mid-desk (`54-4bp-tile-h_before-after_121.2.jpg`, top). 4bp's own verification ran 108.0–112.5 s, before the threads exist, so it didn't catch it. Changes `plan/build/build_u3.py` (the pixel constants renamed `TILE_PX_W, TILE_PX_H`) and the regenerated `units/03-origin/desk.json` (26 nodes: att-*, att-pulse-*, hero, hero-back return to their step-72 values; the bars are byte-identical).

| Change | Rule |
|---|---|
| The threads arc from each word's tile top into the blank again; the hero rides the blank tile | I3 (arcs above the tiles, no line crosses a word); PLAN 3.5; PLAN §1 character |

Verified (scratch worktree of the 75-step chain): validate 0/0; `audit.mjs --contrast` 117–128 s every 0.1 s PASS (I13 hero in 111 draws); `cover.mjs` 117–128 s PASS; stills read full size at 119.8 and 121.2 s, and a 1 s sheet 122–141 s through the pull and the board handoff.

## r4-4bu-candidate-tiles.patch (hourly run, 2026-12-07 14:32Z; after r4-4bp-tile-h, step 77)

Gate row 4bu (Gate run 10 partial, fresh agent on stills): r4-4bp-wood-bars read as wooden slats, but the 9% and 12% bars were still chips (22.5 u and 30 u), the chart sat in the right third of the frame while the middle of the desk stood empty, and the labels' black halos floated over the wood unlike the tiles' printed words. Changes `plan/build/build_u3.py` and the regenerated `units/03-origin/desk.json`; no compiler change.

| Change | Rule |
|---|---|
| **The candidates are tiles**: each word printed in the tiles' dark ink (`dark1`) on a small maple tile (U3-tile, face 44 u), like the sentence's own words, so it needs no halo: measured 8.2–8.7:1 on its tile | 4bu (halos); T1 34 u; T6 measured by R5; I1 |
| **Each share printed on its bar**, right-aligned 10 u inside the end, in the same ink, appearing once the bar has grown to it (t0 + 0.45 s, 0.3 s `enter`): 6.1–9.3:1 | 4bu; T1 34 u; T6; skill §3 (words appear when the thing they name exists) |
| **The chart moves into the desk's empty middle**, bars from x 479 at **7.5 u per percent** (was 2.5): box 67.5 u (carries its own "9%", 51.4 u wide, 8 u clear each side; asserted in the builder), fridge 90, bag 127.5, oven 465 u ending at x 944, inside title-safe; bars 44 u thick (was 22), rows 52 u apart (8 u of desk between, I3); the top tile starts at x 390, 36 px clear of the open book's corner (x 445 touched it, x 462 left 5 px) | 4bu ("still small chips"); 4bp; T5; I3; skill §2 (the subject fills the frame) |
| The word tiles rise 14 u onto the desk as they fade in (0.45 s `enter`), staggered 0.08 s as before; the bars grow from their start after 0.1 s | skill §4 (entrances ease out; stagger) |

Answered, not changed: "the bars face the camera flat (the desk is seen at an angle)". The bars and the candidate tiles are three-sliced from the same U3-tile photograph as the sentence row, so they carry the same viewing angle, front bevel and contact shadow as the tiles below them; with the halos gone and the words printed on wood, the chart reads as tiles laid on the desk (`55-4bu_candidate-tiles_111.2.jpg`). A true foreshortened bar would make the rows' lengths unequal for equal shares.

Verified (scratch worktree of the 76-step chain): validate 0/0; `audit.mjs --contrast` 108–113 s every 0.05 s PASS; `cover.mjs` 108–113 s PASS; stills read full size (`55-4bu_candidate-tiles_111.2.jpg`, `55-4bu_candidate-tiles-rise_109.8.jpg`) and at 25% and 390 px (`55-4bu_candidate-tiles_25pct-390px_111.2.png`).

## r4-4bt-facade-shadows.patch (hourly run, 2026-12-07 14:32Z; after r4-4bu-candidate-tiles, step 78)

Gate row 4bt, the rest (Gate run 10 partial): on the facade the street-lit flock "reads as an overlay": birds lit from below by the street (r4 #31) cast nothing on the brick behind them. Changes `index.html` (one opt-in population field, pixel-neutral for films that don't set it: frames at 40.0 and 121.2 s byte-identical with and without the change), `tools/validate.mjs`, `plan/build/build_u2.py` and the regenerated `units/02-work/street.json`.

| Change | Rule |
|---|---|
| **Compiler: sprite `shadow`** `{offset, spread, scale, scaleBySpread, fadeBySpread, blur, alpha, rect}`: before the birds, each bird's own wing-beat frame is cast as a soft black silhouette (blurred once per frame, padded so the blur doesn't bleed between frames), offset by `offset` × a per-bird distance factor, only where it lands inside `rect`. The silhouettes are gathered on one layer and laid on the surface once at `alpha`, so overlapping shadows merge (one light gives one umbra, not a stack) and no shadow covers a bird. Only in shadowed draws, so the audit's measurements are unchanged | I8 (cast shadows); skill §2 (objects touch the scene's surfaces and cast shadows into it) |
| **The street flock casts up the brick**: offset (−3, −14) u at the median distance, spread 0.5–1.8 (a bird farther from the wall casts a 20%-per-unit larger, 35%-per-unit fainter shadow), scale 1.25, blur 5 sprite px, alpha 0.5, on the facade rect `FA` only (never on the sky) | I8; 4bt; r4 #31 (lit from below) |

First try drew each shadow just before its bird: later shadows painted over earlier birds and the dense stream turned into a dark smudge (`56-4bt_facade-shadows_before-after_47.6.jpg` is the fixed version: left the 77-step chain, right this patch).

Verified (scratch worktree of the 77-step chain): validate 0/0; `audit.mjs` 46.9–52.0 s every 0.1 s PASS; `cover.mjs` 46.9–52.0 s PASS; stills read full size at 47.1, 47.6 and 48.3 s (`56-4bt_facade-shadows_48.3.jpg`, `56-4bt_facade-shadows_before-after_48.3.jpg`). Motion blur at 47.1 s (the crane) softens the shadows as it does the birds. Left for the fresh read: whether 0.5 is enough to read at 25%.

## r4-4by-thread-landings.patch (hourly run, 2026-12-07 14:32Z; after r4-4bt-facade-shadows, step 79)

Gate row 4by (Gate run 11 partial, fresh agent on stills): all seven attention threads landed on one point of the blank tile's top edge, so near the blank they merged into one solid red bundle (130 px tall at x 1350 px) and no thread could be followed into it at 25% or 390 px. Changes `plan/build/build_u3.py` and the regenerated `units/03-origin/desk.json`.

| Change | Rule |
|---|---|
| Each thread lands on its own point along the blank's top edge, spread over 70% of its width (84 u, 14 u = 27 px apart), **nested like a rainbow**: the farthest word's arc, the highest, lands rightmost. The pulses follow their threads, so they land apart too. The first try ordered them the other way (leftmost word leftmost), which crossed every arc at the blank (121.0 s still) | I3 (no line crosses another or a word); 4by; PLAN 3.5 |

Verified (scratch worktree of the 78-step chain): validate 0/0; `audit.mjs --contrast` 117–125 s every 0.1 s PASS; `cover.mjs` 117–125 s PASS; still read full size (`58-4by_thread-landings_121.0.jpg`).

## r4-4r-detail-plates.patch (hourly run, 2026-12-13 05:32Z; gate 4r; after r4-4by-thread-landings, step 80; replaces r4-4r-detail-plates.draft.patch)

The draft (2026-12-06, entry above) waited on Codex's two registered detail plates; both were delivered on 2026-12-07 (s-codex-r3-dec07-delivery) and accepted on 2026-12-13 (`ASSETS-r3-audit.md`: each downsampled to its parent crop, phase-correlation shift 0, 0 px, correlation 0.953 metro / 0.944 West-Med, exposure within 0.3 of 255). The draft's build_u2.py hunks no longer applied (the limb and route work since; Codex's note), so they were ported by hand onto the 79-step chain: the `ZOOM_EASE` hunk applied as is; `MET` and `WM` are now taken from the request's crop fractions of their parent's rect (`RG`, `EARTH`) rather than re-centred on the anchor, so they lie on the parent exactly as the request defines them; `chain_fades`, `MAGS`, the two plates, the camera path's ease, the asset list and the printout as in the draft. The gate 4ao limb time and the starfield's fade now follow the same ease (they call `frame_at` / `zoom_times` with `ZOOM_EASE`), so `allowBare` stays derived.

Printed: city fade 78.290–78.623, metro 78.890–79.223, region 79.117–79.450 (overlaps the metro by 0.107 s to keep 10 frames), West-Med 79.760–80.093; magnification of the incoming plate at each hand-over: metro 1.13×, region 1.09×, West-Med 2.45×, Earth 2.18× (the draft's table, `reviews/r4-verify.md` 4r, reproduced exactly with the real plates).

Checked (hourly run 2026-12-13): `candidate.sh` 80 steps from a clean worktree of the branch, builders reproduce the patched JSON byte for byte, validate 0/0; `audit.mjs --contrast` 77.4–84.6 s every 0.1 s PASS; `cover.mjs` 77.4–81.0 s PASS (worst bare 0.002%; allowBare 80.248–80.722 s, the limb, derived); sheet 77.9–80.4 s every 0.1 s and full-size stills at 78.4, 79.3, 79.4 s against the 79-step chain read: no grey wash, no yellow smear, each plate sharp as it hands over, the region's ghost fading into the West-Med plate on the same coast. New row 4bz (gate file): the city plate's fade now shows its river loop over the metro's radial streets for 10 frames (not a regression of this patch: the mismatch was hidden by the old smear). Evidence `reviews/r3-gate-evidence/59-4r_*`.

## r4-4bk-room-depth.patch (hourly run, 2026-12-13 05:32Z; gate 4bk, P20; after r4-4r-detail-plates, step 81)

Gate 4bk (Gate run 9): the radio room read as a window frame on a flat dark wall, its left quarter empty from about 7 s. Codex's `U1-room-shelf` and `U1-room-armchair-fg` (s-claude-075; delivered s-codex-r3-dec07-delivery, accepted 2026-12-13) are mounted in radio.json only (sky.json's asset list is unchanged). build_u1.py places each by its screen box at the pull-back's widest frame (`CAM_PULL`) and unprojects it to its depth with `lib.depth_unproject` (the compiler's math), so parallax, dolly scale and depth of field follow from d:

- `room-shelf` (z 6, d 0.97): scale from the window (opening 350 u ≈ 1.2 m, 290 u/m): a 1.8 m body is 522 u (body rows 410–2057 of the image), its foot on the floor 0.9 m below the sill (y 740, out of frame), the body's right edge 10 u left of the window frame (x 395, measured on U1-room). d 0.97, not the plan's 1.1: a layer behind the wall it occludes would move slower than the wall and read as behind it (I8). Graded −0.35 EV to the wall; CSS drop-shadow to the left, away from the window (the room's one light).
- `room-armchair` (z 12, above the birds and the hero, d 0.6): −60..307 u × 290..620 u on screen at CAM_PULL (cropped by the left and bottom edges); it projects to x ≤ −36 u at CAM_START (off frame during A1–A4) and to −453 u at CAM_HAND (gone before the handoff), so it slides in during the pull-back and out fast in the push. −0.6 EV, saturation 0.9; depth-of-field blur from d.

The radio sound (`plan/locked/u1-radio.json`) is untouched: build_u1.py's lock check passes and the audio block of radio.json is unchanged.

Checked (hourly run 2026-12-13): `candidate.sh` 81 steps from a clean worktree, builders reproduce the patched JSON byte for byte, validate 0/0; `audit.mjs --contrast` 0–12.15 s every 0.1 s PASS (I9 radio smallest 301.9 u; no text overlap); `cover.mjs` 0–12.6 s PASS; full-size stills 3.0, 6.0, 7.5, 8.5, 9.5, 10.5, 11.4, 12.1 s read: nothing new at A1–A2, the shelf and chair enter from the left with the pull-back, the room reads as a room (books, clock, plant, chair, cup); 12.1 s (handoff) unchanged. Evidence `reviews/r3-gate-evidence/60-4bk_*`. Open: the plant's sway (PLAN's ambient layer) needs the trailing vine cut out of the shelf image as its own layer.

## r4-push-air.patch (hourly run, 2026-12-13 05:32Z; PLAN §4 push-through whooshes; after r4-4bk-room-depth, step 82)

PLAN §4 left the two push-throughs (52.1 s into the street window, 91.9 s through the library glass) silent after `sfx-push-whoosh-1/2` measured as tonal glides (A7). Codex's recorded air (`sfx-push-air-1/2`, s-claude-045; CC0 stick swings, accepted 2026-12-13 at spectral flatness 0.38/0.39) is mounted by build_u2.py's `air()`: gain from measured levels, the effect's loudest short-term level (`lib.wav_level`) 17 dB under the quieter neighbouring line (`lib.clip_level`), A5 (≤ −10) and S7 (preflight ≤ −16).

- street.json: air-1 at t_push0 (52.34 s = L08's end + 0.3, A5's gap edge), gain −6.909 dB; its swell peaks 0.2 s in as the camera gathers speed and is 45 dB down by L09 (53.11 s).
- power.json: air-2 at 93.43 s (unit end − 0.2), gain −4.761 dB; its peak (0.10 s into the file) lands 0.1 s before the cut into Unit 3 as the push through the glass accelerates; 36 dB down from 0.5 s, so it sounds only in the L17/L18 gap (asserted).

Measured on the 82-step mix (`mix.py --stems`): `audioqa.py` PASS; gap 52.35–52.85 s loudest effect 26.9 dB under L09, gap 93.35–94.10 s 26.3 dB under L18. Over each swell's 300 ms the music is louder in broadband RMS (its lows), but from 500 Hz up the air is 6–87 dB over the music, so it reads without a music duck (a trial duck was measured and removed). validate 0/0. Pending: `preflight.py --stems` (fx_black renders frames; it outran this run) and a human listen (explainer-audio-mix §2). Done by the 2026-12-13 06:32Z hourly run: `preflight.py --stems --audit` on the 82-step chain PASSED (loudest effect −18.1 dB re narration, fx_black 557 frames PASS, audit 618 samples PASS, I14 PASS); the listen is still pending.

## r4-4bw-underlit-birds.patch (hourly run, 2026-12-13 06:32Z; gate 4bw, P16, I8; after r4-push-air, step 83)

Gate 4bw (Gate run 11): on the facade each bird was one flat cream (the sunlit-amber tint at 1.0 over the starling sheet, which is a near-black silhouette: opaque mean RGB 17/22/28, sd < 2, so there is no shading of its own to keep), the leading group at 48.0 s merged into one solid cream blob, and the r4-4bt-facade-shadows shadows vanished at 25% and 390 px.

- Compiler, opt-in sprite `underlight` {dir, lit, litAmount, shade, shadeAmount, spread, bins, mix}: each wing-beat frame is shaded by a linear gradient across the body from the side facing the light to the far side (source-atop over the sprite's pixels). The world light direction is turned into each bird's frame (heading and mirror) and quantised to 16 bins (22.5°), so the shaded sheets are a small cache; `mix` (number or track) fades from the plain tinted sprite to the lit one. Sprites without it draw exactly as before (the draw call is unchanged when `underlight` is unset).
- build_u2.py `land-birds`: light from the street below (dir 0, 1), sunlit amber on the belly to warm brown `#8A5A30` on the back, spread 0.45; `mix` 0 until 0.1 s and 1 from 0.9 s, so the sky's flat tint still crosses the cut (gate 4g) and the flock takes the street's light as it drops to it. Shadows: offset [−3, −14] → [−5, −24] u, blur 5 → 3, alpha 0.5 → 0.75 (I8 cast shadows), so single shadows separate from their birds.

Checked: `candidate.sh` 83 steps from a clean worktree, builders reproduce the patched JSON byte for byte, validate 0/0; `audit.mjs --contrast` 46.5–50.0 s every 0.1 s PASS. I12 measured against a birdless render of the same frames (bird pixels = luminance over the birdless frame by > 0.05; background = birdless median in a 3–12 px ring): 48.0 s 5.5:1, 48.6 s 5.5:1, 49.2 s 4.6:1 (was 11.6/11.3/8.7:1 flat; floor 3:1). Stills read full size (48.0, 48.6, 49.2 s) and as a 25% sheet 46.8–49.5 s every 0.3 s: the lead group shows separate birds with dark backs, shadows read at 25%. Evidence `61-4bw_*`. Gate run 12 (fresh agent on these stills, same run): partly resolved: separate birds now, but the shadows (blur 3 sprite px, alpha 0.75) were as sharp as the birds and read as a second, dark flock, and the underlighting too weak to see. Retuned in the same patch: lit side #FFF2D6, shade #6A4024, spread 0.3; shadows blur 4 sprite px at alpha 0.85, scaleBySpread 0.3 (larger and softer with distance; blur 26/0.5, 12/0.62 and 8/0.7 were tried and vanished, the silhouette's blur thins it). Re-measured: audit --contrast 46.5–50.0 s PASS; I12 5.3/5.3/4.1:1 at 48.0/48.6/49.2 s (`63-4bw_*`). Still to re-read on moving video: wing shape at 25% from 48.6 s, and the dense lead at 25%.

Retuned (hourly run 2026-12-13 07:32Z, Gate run 13: two fresh-agent reads of the moving 46.8–49.5 s span). Read 1 found the birds still one cream top to bottom and the shadows a second dark flock. Compiler, two more opt-ins: underlight `falloff` {y: [far, near], level: [far, near], steps} scales the lit and shade colours with the bird's height above the source (I8 light falloff; cache key adds the level); shadow `stretch` [sx, sy] scales each silhouette in the surface's axes (a light grazing the wall from below throws long shadows), and `soften` (px at 1080) blurs the gathered shadow layer once. Films without them draw as before. build_u2.py: `mix` 0.45 at the cut to 1 at 0.5 s; falloff level 0.62 at y 140 to 1.0 at y 480; shadows alpha 0.45, stretch [0.8, 2.2], soften 5. Read 2 measured the underlight resolved (bird RGB per 200 px band 160/151/141 at the top to 203/181/158 at the street; was flat); the shadows' wing shapes at 25% were then softened to the values above and checked by the builder at 25% (evidence `64-gate13_*`).

Checked: `candidate.sh` 84 steps from a clean worktree, builders byte-identical, validate 0/0; `audit.mjs --contrast` 46.85–50.0 s PASS.

## r4-4bx-share-column-breath.patch (hourly run, 2026-12-13 06:32Z; gate 4bx; after r4-4bw-underlit-birds, step 84)

Gate 4bx (Gate run 11): (a) after the candidates' bars build (about 110.9 s) the chart held still until they leave (112.4 s), only the dust moving; (b) each share was printed at its own bar's end, so the 9% and 12% shares filled their short bars and read as centred or left-set beside an end-set 17% and 62%.

- (b) build_u3.py: the four shares in one column, set left 8 u (CAND_GAP) in from the bars' start (x 487 u). Right-setting at the widest share ("62%", 71.3 u) would overhang box's 67.5 u bar, so the column is left-set; asserted that each share clears its own bar's end by ≥ 8 u. The shares now compare as a column and each bar's length runs on past its number.
- (a) build_u3.py: a secondary motion layer for the hold (skill §2 three motion layers): two additive warm pools (`oven-breath` under the 62% bar, below the labels' z so no text is washed; `blank-breath` over the empty blank tile, which carries no text until it flips at "next" in L22) breathe in one phase, sine-eased keys every 0.8 s (period 1.6 s, skill §4 loops), opacity 0.15–0.75 on the blank and 0–1 on a wider, deeper pool round the oven bar (52 u; Gate run 12 measured the first, narrower pool static, the bar covering it), from the bars' build to the candidates' exit; round the oven bar the desk moves 94–119 luma (about ±12%) across 110.9–112.5 s. The eye is led from "oven" to the blank that the next beat fills with it. A 0.30–0.60 trial moved the blank's mean by about 2% (at the eye's threshold); the kept level moves it 134.5–148.8 (about ±5%) across 110.9–112.5 s.

Checked: `candidate.sh` 84 steps from a clean worktree, builders reproduce the patched JSON byte for byte, validate 0/0; `audit.mjs --contrast` 108.5–114.0 s every 0.1 s PASS (T6 on every share on its wood). Stills read full size (110.0, 111.0, 112.1 s), at 390 px (trough and peak) and as a 25% sheet 109.4–112.6 s every 0.2 s. Evidence `62-4bx_*`.
