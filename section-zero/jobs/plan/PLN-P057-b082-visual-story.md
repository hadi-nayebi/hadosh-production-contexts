# PLN-P057 — B082a–d visual story: steps live in local maps

Job J0079 · ravi-sub P057 · 2026-12-11 · PLAN only (no live edits) · upstream: Hadi's handwritten Doc notes at B082a–d, 02:52 EST:
"Think hard about visual story" + "visually they should be in local maps".
Reads: OBS_story-arc-after-concepts.md (arc v4, M3 = b082a–082d, 22.0 s), B081-086.md (job 25 / VER 14), PROTO_nested-spaces.md (why P035 v5 was held back),
TOOL-3DLINE.md (R36 sphere, R39 nested frames, R40 zoom-into, R45 fuzzy halo, R47 difference burst, R49 reduce), SPACE3D.md §6 arrow look, STANDARDS.md, MATERIAL_PROGRESSION.md.
Key frames (PROTOTYPE, fabricated seeded data, rendered by the live player's space3d layer): see §7.

## 1. The idea in one breath
Every pair Hadi names is drawn **inside its own small local map** (a soft cream halo with a faint 3-axis frame, sitting on the sphere at its branch), and the step between the two words
is **one reusable symbol**: a thick arrow with a fixed colour per step kind. The viewer sees the *same* arrow turn up, parallel, in map after map. That is the claim of the
line ("one direction, shared by many words") shown, not told. Three step kinds, three colours, never mixed:

| step kind | example pairs | colour (core / halo) | branch (locked six) |
|---|---|---|---|
| gender | man→woman, brother→sister, king→queen | amber `#803a18` / `#965a2d` (= SPACE3D arrow-amber) | people |
| plural | boat→boats, house→houses | green `#2e5a3a` | things people make |
| past tense | sail→sailed, row→rowed | ink blue `#2f4a6e` | things people do |

Arrow: 4.5 px core + 9 px soft halo, 17×14 head, depth-scaled width (kMin .35 / kMax 1.7) so near maps read thicker than far ones (real depth, not a flat fan).
Honesty (arc doc, Mikolov et al. 2013): copies are the same world vector jittered ≤4–5°, so they look *nearly* parallel; wording says "also takes", never "exactly".

## 2. Wording (old → new). Keeps the why, names the branch so each local map has an address
| beat | old (est.) | new (est.) | why |
|---|---|---|---|
| B082a | Some directions run right across the ball. The step from man to woman also takes brother to sister, and even king to queen. (6.9 s) | Some steps work all across the ball. Among people, the step from man to woman also takes brother to sister, and even king to queen. (7.3 s) | "Among people" is the cue for the camera to arrive at the people map; "steps" introduces the symbol before it appears. |
| B082b | Others do too: one boat to many boats, sail to sailed. (3.1 s) | **Recommended:** Other steps do the same: among things people make, boat to boats; among things people do, sail to sailed. (5.8 s) | Names the two maps we visit. Fuller alternative (7.2 s): "Other steps do the same. Among things people make, one boat becomes many boats. Among things people do, sail becomes sailed." |
| B082c | Each step is one direction, shared by many words. (2.4 s) | Each step is one direction, shared by many pairs of words, all over the ball. (3.8 s) | "pairs" matches what is on screen (two dots + arrow); "all over the ball" lands the pull-back. |
| B082d | Let's thin it out. Hundreds of thousands of arrows, then just a handful: boat, houseboat, house. (5.4 s) | keep | — |

Runtime: new spoken total 7.3 + 5.8 + 3.8 + 5.4 = **22.3 s vs the arc's 22.0 s M3 budget** (B082d has 1.6 s slack that the reduce move uses). Net ≈ +0.3 s on the locked ~13:18.
Fuller B082b would add +1.4 s more. Voice: Ravi TTS while iterating (Hadi 02:32); no fal takes until Hadi ticks wording.

## 3. Shots (time = from beat start; pulses peak 20 ms before the stressed syllable, ≥0.5 s apart, one per mention)
Budget rule: syllables ÷ 5.0 + 0.5 s per sentence break; gaps between beats 0.6–1.2 s (B081-086 VER 14).

**S1 · B082a 0.0–1.6 s "Some steps work all across the ball."** — lands on *ball*
- Screen: the whole ball from the B081 end pose (sphereDots, 6 families). On *steps*, three tiny step arrows flick once each in three regions (R47 difference burst, 0.25 s each, amber/green/blue). No labels.
- Camera: already moving; eases from wide toward the people arm (orbit 18°, dolly in 30%), ease-in-out cubic, never stops.
- Why: plants "a step is an arrow with a colour" before we zoom in; promises that it happens everywhere.

**S2 · B082a 1.6–4.3 s "Among people, the step from man to woman"** — lands on *woman*
- Screen: on *people* the ink tag "people" (no plate) writes in near the arm; local map 1 opens (R45 halo radius 0→0.135 over 0.6 s, frame axes draw from the centre outwards, never a knot at the sphere's origin, since each frame sits on its own map centre). Dots for man/woman with chips on dashed leaders beside the dot (P035 critique: label at the tip, never floating). On *man→woman* the amber arrow draws from man to woman (draw-on 0.5 s), pulse on *WO-man*.
- Camera: keeps drifting along the arm (≤198 px carry per 3 s). Map 1 occupies the lower-centre third, maps 2–3 already visible further up the arm (parallax: near map slides faster than far).
- Why: one word pair = one local neighbourhood; the step is a direction inside that neighbourhood.

**S3 · B082a 4.3–7.3 s "also takes brother to sister, and even king to queen."** — lands on *sister*, then *queen* — KEY FRAME 1
- Screen: map 2 opens; a copy of the amber arrow **lifts off map 1 and glides, keeping its orientation**, onto brother→sister (0.6 s, lands on *SIS-ter*). Man/woman chips dim to 0.55. Map 3 (king/queen) opens smaller/fainter (ghost 0.7) and gets its copy on *queen*, then is left behind (brief, per arc). Max at full strength: 2 chips + tag; dimmed: up to 4 (see §5 flag).
- Camera: continues up the arm, slight roll-free tilt; maps recede diagonally so three depths read (near map bigger, thicker arrow).
- Why: the identical symbol showing up again IS the point: the same direction works for different words.

**S4 · B082b 0.0–2.9 s "Other steps do the same: among things people make, boat to boats;"** — lands on *boats* — KEY FRAME 2
- Screen: people maps shrink to ghosts (0.4) but stay on the ball as we leave (continuity). On *things people make* the tag writes in; halo opens; boat→boats with the green arrow (pulse on *boats*); a ghost house→houses map nearby shows the same green arrow (no narration, small chips 0.65).
- Camera: arcs over the sphere surface (great-circle path around the ball, never through it) to the make arm, ease-in-out, 1.4 s travel blended into S5 drift.
- Why: a second kind of step has its own colour; it too repeats.

**S5 · B082b 2.9–5.8 s "among things people do, sail to sailed."** — lands on *sailed*
- Screen: same pattern on the do arm: sail→sailed blue arrow (pulse on *sailed*), ghost row→rowed copy.
- Camera: continues the arc to the do arm, then begins to pull out during the inter-beat gap.
- Why: three kinds now, three colours; the viewer has the grammar of the symbol.

**S6 · B082c 0.0–3.8 s "Each step is one direction, shared by many pairs of words, all over the ball."** — lands on *ball* — KEY FRAME 3
- Screen: wide ball, a dozen local maps (4 per branch) with tags people / things people make / things people do. On *one direction* all amber arrows flick together, then green, then blue (three waves 0.25 s apart: the fast reusable difference symbol, never re-taught). No word chips (labels = 3 category tags).
- Camera: dolly out to the wide pose + slow 8° orbit so maps on the near side parallax against the far side.
- Why: parallel arrows at once = "one direction shared by many".

**S7 · B082d 0.0–7.0 s "Let's thin it out. Hundreds of thousands of arrows, then just a handful: boat, houseboat, house."** — lands on *house*
- Screen: on *thin it out* the halos close (radius→0, 0.5 s) and tags fade. On *hundreds of thousands of arrows* the sphereDots `lift` into stems (R49: each dot grows an arrow from its own map centre, 0.8 s). On *just a handful* `reduce` thins to 3 arrows in one continuous move. Chips boat / houseboat / house land at the tips on dashed leaders, one pulse per word, ≥0.5 s apart.
- Camera: one continuous move into the B083 concept pose (B081-086 R49 rule); no hold until B083 takes over.
- Why: returns from "everywhere" to the three words the next unit needs.

## 4. Framing / legibility rules applied in the key frames
- Subject centred (centroid within ±12% of frame centre); nothing important within 40 px of an edge.
- Chips ≥34 px cap height at 720p for the active pair (54–62 px plaques), ghost pairs ≥42 px plaques; checked at 412 px phone width (§7).
- Leader from the dot to the nearest plaque edge; plaque never covers an arrow; arrows drawn 0.012 in front of the halo, halo 0.03 behind the map plane.
- Frame axes short (0.42 × halo radius) and faint (0.55), so they read as "a local space", not as a knot.

## 5. Flags / supersedes
- **Supersedes** in B081-086.md job 25: the B082a–c "single fan from one origin" staging → local maps per pair. Keeps: carry ≤198 px/3 s, R49 continuous reduce, gaps 0.6–1.2 s.
- **VER 14 "labels ≤3 during B082a–d"** must relax to: ≤2 chips at full strength + 1 category tag; up to 4 dimmed chips during S3. Objective reason: three pairs on screen together is the claim.
- B082b grows +2.7 s (recommended lean wording) / +4.1 s (full); M3 total stays ≈ on budget via B082d slack.
- R45 halo has no dedicated prim yet: approximated with `polylineSet` fills + glow (works in kf1–3). A dedicated `halo` prim (radius track for open/close) is optional; without it, open/close = opacity + a scale on a per-map group.
- Lesson from the key frames: discs drawn over arrows hide the amber; z-order (arrow in front, halo behind) is mandatory.

## 6. Execution list (for EXECUTE; job branch muse/sz-b081-086)
1. DATA `system/scenes/section-zero/data/b082_localmaps.json`: seeded (57) map centres on the six branch directions, one world vector per step kind, jitter ≤4°; generator = `pipeline/jobs/J0079-p057/gen_p057.py` adapted to emit points/prims for the fragment instead of stand-alone scenes. (JSON-M ×1)
2. ASSETS: chips man, woman, brother, sister, king, queen, boat, boats, house, houses, sail, sailed, row, rowed (done, B031 chip look, in proto/assets) + houseboat (check B083 asset); ink tags tag-people, tag-things-people-make, tag-things-people-do (done). Copy into `assets/` of the fragment. (IMG ×0–1)
3. STYLES: add `step-gender`, `step-plural`, `step-past` to space3d styles (core+halo per §1). (JSON-1)
4. JSON layers in the B081-086 fragment: halos polylineSet (9 maps + 12 for S6), frames, dots, step arrows with draw-on tracks, arrow-copy glide tracks (S3), chip image nodes anchored to points with leaders, tag nodes, the R47 flick waves (S1, S6), R49 lift/reduce (S7). (JSON-M ×4, JSON-P ×1)
5. CAMERA track: one lookat track S1→S7 with eased keys at arm visits, great-circle arcs between arms; verify carry ≤198 px/3 s. (JSON-M ×1)
6. Narration: Ravi TTS takes for the new wording (P062 voice batch), beat times via P019/P014 time insert. (handled by voice job)

## 7. Key frames (PROTOTYPE / reference, fabricated seeded data, rendered by the player's space3d layer via capture2)
- kf1 = S3 "also takes brother to sister … king to queen" (people arm, three local maps, one amber step reused).
- kf2 = S4 "among things people make, boat to boats" (green plural step, ghost house→houses copy).
- kf3 = S6 "shared by many pairs of words, all over the ball" (12 maps, three colours parallel).
Files and links: listed in the J0079 row of plans/JOBS.md and the job report.
Self-check (v4, 4 render iterations): kf1 centred column of three maps at three depths, chips readable at 412 px phone width, arrows in front of halos. Remaining for EXECUTE:
the man/woman halo touches the bottom edge (dolly back ~5%); kf3's things-people-do maps sit on the limb and two overlap (rotate the ball ~25° so that branch faces the camera,
spread its map centres 0.30→0.38); the people maps in kf3 are the clearest, so match the other branches to them. Arrow copies read as "nearly parallel" under perspective, which fits "also takes".

## 8. Verification list (VERIFY runs exactly this)
1. Phone 412×915 screenshots at S2, S3, S4, S5, S6, S7 end: every active chip readable; no chip covers an arrow; leaders end at the dot.
2. Contrast: step colours vs beige `#bcaf9b` and vs halo `#ece2cc` ≥3:1 (graphics, WCAG 1.4.11); chip text ≥4.5:1. Measured at plan time: amber 3.84 / 6.43, green 3.69 / 6.18, blue 4.19 / 7.02, tag ink `#3a2a18` 6.39 / 10.7, all pass. Track over time: no grade key or fade may drop them below 3:1 (AGENTS.md legibility audit).
3. Motion: frame-by-frame contact sheet at 6 fps across B082a–d: camera never stops (speed >0 at every frame until B083), carry ≤198 px/3 s, no pops (tools/pops.py), arrows copy in S3 keep orientation (angle drift ≤5°).
4. Sync: each pulse within ±45 ms of its stressed syllable (ITU-R BT.1359), ≥0.5 s apart.
5. Parallax: two maps at different depths move at visibly different screen speeds in S2–S3 (measured ratio ≥1.3).
6. No knots: no frame/arrow passes within 20 px of the sphere centre's projection in S1–S6.
7. Identity render of B082a–d (two renders, pixel-identical).

## 9. Estimates (tldr/STATS.md medians, 02:47 EST)
JSON-M 4:30 (IQR 0:44–9:51) ×6 ≈ 27 min · JSON-1 0:34 ×1 · JSON-P 1:11 ×1 · IMG (houseboat check) 1:03 · RND-R 1:23 ×3 ≈ 4 min · CHK 2:00 ×4 = 8 min.
**Total ≈ 42 min of work** (p25–p75 ≈ 15–75 min), excluding render-lock waits (this job measured 49–77 s per fast-lane ticket) and the voice batch.

## 10. Dependencies
- P037 staggered-start bundle fix (S6 flick waves and S7 lift use staggered starts).
- P043 v6 (nested-space prims / leader attach) merged in the player.
- P032 space3d layer (merged, v32).
- Ravi-voice takes of the new wording for timing (voice batch), P019/P014 time-insert for the new beat lengths.
