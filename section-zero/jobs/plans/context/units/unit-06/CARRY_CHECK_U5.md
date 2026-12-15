# Unit 6 v4 vs approved Unit 5 v7: carry check (story-order gate)

Why: Hadi ruled at 14:15 EST on 2026-12-14 that units are approved in story order, because the computer-scene visuals carry from one unit into the next. Unit 6 must open exactly where approved Unit 5 ends, and it must keep Unit 5's grammar (VISUAL_GRAMMAR_STANDARD.md, Hadi 04:06). Unit 7 waits on this.

Compared:
- Approved Unit 5: `plans/context/units/unit-05-APPROVED-v7.pdf` (SHA begins cb3f9141).
  - End state: storyboard pages 26/27 and 27/27 (PDF pp. 29–30), panels P114, P27 and P141.
  - Rules: CHOREOGRAPHY_v7.md (persist list, material, one colour map) and VISUAL_NARRATION_v7.md § B056.
- Unit 6: `plans/context/units/unit-06/unit-06-storyboard-v4.pdf` (sha256 bfd980f5ce995712127bfc5ed0164c19adc9b9a097dc823060f340164776e074, built 2026-12-13 21:03 EST).
  - Panels P1–P20 on collage pages 1/4–4/4 (PDF pp. 2–5), plus desc_v4.json and fresh_check_v4.md.
- Method: both PDFs rendered and viewed side by side (U5 pp. 29–30 against U6 p. 2 and the full U6 contact sheet), then read against desc_v4.json `moves`.

v4 predates two things: the Unit 5 approval (06:05 2026-12-14) and the grammar standard (04:06 2026-12-14). Its 20/20 CONFIRMED fresh check (fresh_check_v4.md) tested only Hadi's 03:47 3D rules. It did not test carry from Unit 5.

## Mismatches (each one = one fix in v5)

| # | Where (U6 v4) | Approved U5 end state (page) | What is wrong in U6 v4 |
|---|---|---|---|
| C1 | P1 (B057 open) | P27/P141, storyboard 26–27/27: head-on, beyond the tips, the 13 tips spread in the second photograph's pattern, each with its cream word tag | Opens on a different arrangement: a symmetric radial star with no tags. The second-photograph pattern and the 13 boat tags vanish at the unit cut, and the boats can no longer be told apart. Hadi 03:47 item P8 also asked for boats at the tips to have clear labels. |
| C2 | P1–P13 | P114/P141 + CHOREOGRAPHY_v7 persist: the ghosted local-origin marker is the only glow at B056. "That hands off to Unit 6, which opens at the local origin." | No ghosted marker. The origin is a plain bright point, so the marker look (the one U10 B088.3 recalls) is dropped at the first cut. B063 "common origin" then has no established marker to return to. |
| C3 | P1–P13 | CHOREOGRAPHY_v7 persist: the boatness tag and the warm-white average arrow carry from B055 into B056 with no fade | No average arrow and no boatness tag until P14 (B062 "the tip of boatness"). They disappear at the cut and reappear five beats later. B062 needs them on screen as a carried element, not reintroduced. |
| C4 | P2, P5, P6 (houseboat/cutter chips) | Cream word tags keep the B033 card look (CHOREOGRAPHY_v7 recurring motifs) | Salmon and lime filled chips under the fan with leaders. This is a new tag style. Unit 6 should light the two existing cream tags at their tips. |
| C5 | P1–P9 colours | One colour map: each boat word keeps one colour from the first lift to the end of the unit | Pastel colours with no tags, so the per-word colour can't be checked against the U5 map. They must be the U5 colour map until the B060 regroup, which is a story-intended recolour into the four purpose bundles. |
| C6 | P2 axis words "size, age, speed" | U5 axes are "size", "history", "speed" (P9: "Size, history and speed"; B049 "one for size and one for history") | The axis label changes from history to age across the cut. The locked U6 transcript says "size, age, and speed" and stays unchanged. Default fix: carry the "history" axis card in and relabel it "age" on the spoken word, as a visible relabel rather than a silent swap. Flag the wording mismatch for an ALT; never change the transcript. |
| C7 | P2→P3→P4→P5 camera | One continuous camera move per idea at one speed; no cuts inside an idea (grammar) | The framing jumps. P2 and P5 are a close head-on fan, while P3 and P4 are a small, low, oblique fan pushed into the upper frame. No camera move is stated, so it reads as a cut and back. Either hold one framing, or state one continuous push-out/push-in tied to the "home"/"patrol" words. |
| C8 | P13 (B061 cruise ship + houseboat) | Material: inside the computer = glowing lit arrows + wire diagrams; "stickers and solid 3D objects stay in the workshop" | Ceramic solid cruise ship and houseboat appear inside the computer. They must be wire diagrams, the same as the P3/P4 wire boats and U5 P131. |
| C9 | P1, P2, P5–P7 shape | Hadi 03:47: "No fan"; bundle bends near the local origin into a small 3D ball of directions; U5 P114 starts ~38° off axis so every head reads as a cone | The full-length star radiating flat around one point reads as a 2D fan spray. The axes lie in the same plane. Show the bend as 3D: a slight off-axis camera so the heads read as cones, and visible depth, as U5 P114 does. |
| C10 | P15–P20 (B063–B065) | U5 B053/B054 far side shot: origin left, shafts run long. This is the reveal motif's "slow pull back" | "Common origin" and the house-arrow reveal are drawn with a fresh framing (origin lower left, flat bundle) that does not reuse the U5 far side shot. Reveal 2 (houses, U7) must be staged like reveal 1, so U6's step-back-to-origin should reuse the U5 far shot. |
| C11 | Whole PDF | VISUAL_NARRATION_STANDARD (Hadi 21:41) + Gemini V4 item 1 | No visual narration, no why-it-works section, and no Visual Choreography & Intent page. CHOREOGRAPHY_INTENT.md exists but isn't in the PDF. pdfscore caps v4 at 79 for this reason. The v4 page 1 also still says 88%, which breaks the 79 cap. |
| C12 | Page 1 | Score printed before the final check, and only for the exact sha | Page 1 claims "Consolidated 88%" and "99% est.", which contradicts the cap. v5 page 1 must print the honest capped score. |

## Hadi feedback on Unit 6 — status in v4

- 03:07 2026-12-13 (v1): houseboat and cruise ship images each missed one of the two house-direction arrows. **Applied in v4** on P10–P13 and P18: two yellow Staying-aboard arrows, confirmed in fresh_check_v4.md and visible on contact page 2/4. Remaining film debt: staging still shows one yellow arrow until B061 line 3 (desc_v4 P11/P12 note). This is a JSON fix row, not a PDF fix.
- 03:07 2026-12-13: approve in order and view Unit 6 again with fixes. That is today's rule.
- 03:47 2026-12-13 rules (apply to U6): real 3D (applied in v4 by the Blender re-render); no fan (**not fully met**, C9); boats at tips need labels (**not met**, C1).

## Not mismatches (checked, consistent)

- Dark computer void, glowing lit tubes with cone heads, 13 arrows, wire boats on P3/P4: consistent with U5.
- The B060 recolour into purpose bundles is story-intended, and the slot machine lands on composite axes, never "purpose" (Hadi 23:29 2026-12-12).
- The transcript is unchanged (TRANSCRIPT_LOCKED.md).

Score rule for v5: capped at 79 until Hadi stamps. A fresh, producer-excluded check runs on the exact v5 sha, and the check now includes C1–C12.

## v5 fixes (row 53008, 2026-12-14; unit-06-storyboard-v5.pdf, 24 pp. (REV-2343 corrected from stale 17 pp.), score 79 capped)

- C1 FIXED — P1 (collage 1/4, PDF p.2): second-photograph pattern, 13 cream boat tags at tips, average + boatness carried.
- C2 FIXED — P1–P13 (PDF pp.2–4): ghosted local-origin marker at the origin in every local panel.
- C3 FIXED — P1–P14 (PDF pp.2–4): warm-white average arrow + boatness tag carried from P1, no fade, labelled at B062 P14.
- C4 FIXED — P2–P5 (PDF p.2): houseboat/cutter cream tags lit at their own tips; no salmon/lime chips.
- C5 FIXED — P1–P9 (PDF pp.2–3): one U5 colour map per boat word (palette_v5.json, palette_check PASS) until the B060 regroup P10.
- C6 FIXED — P2 (PDF p.2): carried "history" axis card visibly relabels to "age" on the spoken word; locked transcript unchanged (balloon diff 0, check_v5.py).
- C7 FIXED — P2–P5 (PDF p.2): one held framing, no camera jump; wire boats swing in lower-left/lower-right.
- C8 FIXED — P13 (collage 3/4, PDF p.4) and P3/P4: wire-diagram cruise ship + houseboat, no solid objects inside the computer.
- C9 FIXED — P1 (PDF p.2): slight off-axis camera, heads read as cones, faded XY grid with soft falloff; straight arrows from origin (53609/53649).
- C10 FIXED — P15–P20 (collage 4/4, PDF p.5): U5 far side shot reused, origin left, shafts run long; house cluster push-in P19–P20.
- C12 FIXED — PDF p.1: honest capped score 79% printed; v4's 88% claim gone.
- C11 (not in this row's check): visual narration + why-it-works now in the PDF (VISUAL_NARRATION_v5.md pages).
- Folded rows: 53609 straight local arrows, 53649 faded XY grid, 53689 palette (check_v5.py ALL CHECKS PASS), 53729 slot camera/device right third P8/P9 with slot_v2 reel machine (asset critique 6/10 in slot_v2/CRITIQUE.md, polish owed in its own row). Two yellow Staying-aboard arrows kept P10–P13 + P18 (check_v5.py counts).
