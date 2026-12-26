# Unit 5 v7 A/B/C + joined Units 1–6 review checklist

Prepared Dec 24, 2026 18:36 EST (job REV56-prep), before the three files land.
Review worker rules: pass / fail / flag with evidence, change nothing, extract
frames in one decode pass per film, judge legibility at 400 px phone width.
Files under review when they land:
`unit5-ravi-v2/deliver/Unit-05-Ravi-v7-{A,B,C}.mp4` (3236 f, 1280×720/30).

## Already provable now (measured Dec 24, 18:36, no Blender)

- Mixes ready: `work/audio/u5-v7{A,B,C}-mix.wav`, each 3236 f / 107.87 s.
  J03 measured every mix −14.7 LUFS, true peak −1.9 dBTP; line levels after
  limiter A −13.2, B −13.2, C −13.7 LUFS vs neighbours −13.6 (A/B 0.4 dB hot —
  listening check below, not a fail).
- Music beds bit-identical across A/B/C: MD5 `02f7f83a…` for all three
  `u5-v7?-bed.wav` (re-measured for this checklist). Mixes differ
  (`deec0433…` / `eaa63759…` / `f60b1951…`), as they must — only the line.
- Word timings: `origin-grid/grammar/ab/words-u5-v7.json` has 290 entries,
  first "Remember" f1, last "view." f3203–3213. The added line is NOT
  itemised: one entry `or` spans f1584–1745, covering the whole 149 f slot.
  So the line's own onsets must be checked by ear/waveform, not from this file.
- Context frames from that file: "As straight lines from the distant origin"
  f1540–1584 ("distant" f1567, "origin" f1575–1584); slot f1585–1744;
  "Or" lands inside the `or` entry ending f1745, "bend" f1745–1757,
  "local origin." f1769–1785; "Their fourth coordinate is identical."
  f1817–1861.
- Gaps each side of the line (audio.json): A 0.938 s, B 0.933 s, C 0.888 s —
  inside the 0.7–0.95 s sentence range. Line speech A 92.7 f, B 93.0 f,
  C 95.7 f.
- Motion audit on the final scene (pre-W1-fix): G1–G6 PASS all grid events,
  G5 worst mismatch 0.000°, landed origin exactly O
  (3.792702, 2.224241, 1.026972), L 0.040438 = Unit 6 #14, hub ends at px
  [615, 388] vs #14's (614.8, 388.1). W1 FAIL (18 axis pills/ticks) is being
  fixed by U5-W1 — the delivered files must come with a PASS audit rerun.
- B040 photo in the scene is the Unit 4 v5 re-exposure
  (`photos/B040-exposure-v5.png`, SHA prefix `ca8f69be`); only the speedboat
  label area changed vs v4c, underlines still align.
- Joined-film arithmetic: 4104 (U1–2) + 4084 (U3 v6) + 1962 (U4 v5) +
  3236 (U5 v7) + 2346 (U6) = **15,732 f = 8:44.4**. Chapters: U1 0:00,
  U2 0:45.200, U3 2:16.800, U4 4:32.933, U5 5:38.333, **U6 7:26.200**
  (watch-all/chapters.txt still says 7:21.500 — stale, from U5 v5b's 3095 f;
  must be regenerated, not reused).

## A. Format and identity (all three files)

- [ ] Each file: 3236 frames decoded, 1280×720, 30 fps, 107.87 s, no black
      segments, decode clean.
- [ ] Picture identical across A/B/C: framemd5 of the video stream equal for
      all three (MD5 of stream, not container). Any difference = FAIL.
- [ ] Audio differs only inside the line region (~f1619–1715): pairwise
      waveform diff confined there; beds already proven identical above.
- [ ] Loudness each file −14.7 LUFS ±0.3, true peak ≤ −1.5 dBTP, matching
      Unit 6's −14.7. No click at the two line joins (sample step ≤0.001;
      J03 measured ≤0.0005 in the mixes — re-check after AAC encode).
- [ ] Splice proof from the builder: reused frames (only f1–9 and f41–184
      are candidates) framemd5-identical to source; changed union is
      f10–40 and f185–3236 continuous. A changed range that matches the old
      cut is a FAIL, not noise.

## B. Word sync (the J21 lesson: same picture ≠ in sync)

Check picture against narration at named onsets, ±1 frame, on ONE file
(picture is shared), then the line itself on all three:

- [ ] f1 "Remember" — opening picture matches the word, not ~5 s behind
      (the timemap-sag failure mode). Spot-check f186 (A1 opens, below),
      f748 (A2 opens), f1295 "origin", f1540 "As straight lines…".
- [ ] Added line, each version: starts after "…distant origin" (ends f1584)
      with a 0.89–0.94 s gap, ends before "Or bend them…" (bend f1745) with
      the same gap. No clipped first/last word; B's first word "Seen" not
      clipped to "Seeing".
- [ ] f1745 "bend" — bend visual starts with the word; f1774–1785
      "local origin." with the B pulse peak f1785 on "origin." (see D).
- [ ] f1817 "Their fourth coordinate is identical." — joint settled, pulse
      58.40 s lands f1857 on "identical."
- [ ] Fast passages before "Or" (by design, both inside silence): default
      old f1593–1636 in 7 f (up to 8.9×), camera old f1593–1646 in 15 f
      (up to 5×). Watch in motion: reads as a deliberate rush, no stutter,
      no object popping. FLAG with frames if it jars; do not fail on rate
      alone.
- [ ] Last word "view." f3203–3213, then landed grid holds to f3236.

## C. The three lines (intelligibility; Hadi chooses, review only flags)

- A: "That way, every arrow carries the long part they all have in common."
  ASR heard "a long part" for "the long part" — listen for the weak "the".
- B: "Seen from there, what they share is so large it hides how they differ."
  Word-exact in both ASR passes; check first word not clipped.
- C: "That shows how much they share, but it buries what sets them apart."
  **FLAG stands**: every take blurs "buries what sets" into "buries with
  sets". Fine for choosing the meaning; if Hadi picks C, it needs a
  listening check / reword / solo regeneration before shipping — say so in
  the delivery, do not choose for him.
- [ ] Each line sits at neighbour level: no audible dip or jump against
      "…distant origin" before and "Or bend them…" after (A/B measured
      0.4 dB above neighbours; judge by ear).

## D. Grids and motion (frames from the mp4, one decode pass; 400 px too)

- [ ] A1 f186–334: opens on "together they gave each word a direction",
      edge-on ≥15.1°, fades from f287, gone f334, no hard boundary/sliver,
      lines dissolve at their ends. (A12 timing: ~4 s earlier than v6;
      side view has no grid — flag for Hadi's eye, not a fail.)
- [ ] A2 f748–880: opens as camera rises on "But what makes them all
      boats?", edge-on ≥15.2°, no slanted look.
- [ ] Axis pills/ticks (the W1 fix): pills f721–862, ticks f871–967 now
      world-fixed — labels stay glued to their axes while the camera moves,
      legible at 400 px, no swimming. Audit rerun must read PASS (W1 gone).
- [ ] C1 distant grid f1354–1651: edge-on ≥58°, dissolve f1613–1651 smooth,
      dashes fade in f1644–1701, out f1820–1871.
- [ ] B local grid f1744–2019: pulse peak f1785 exactly on "origin.",
      joint rest at O f1784–1958, constant contrast while on, leaves
      without a boundary edge. Note B-event L 0.01719 is smaller than the
      other local events' 0.04044 — flag if it reads small.
- [ ] C2 f1980–2225 edge-on min 17.6°; fleet window f2133–2548: boats
      perspective-true, no lens-pinned sizes.
- [ ] Look-back/landing f2972–3236: distant grid barely rotates (AX totals
      5.73°/4.57°, max step 0.330°), curved lines + local grid come in while
      straight remain, distant dissolves, landing f3075 no jump, landed
      grid f3075–3236 size/brightness steady, edge-on min 9.54° at f3236
      (inherited Unit 6 #14 view — flag, same as Unit 6's).
- [ ] Camera-dump question settled by U5-W1 (0.077° orientation diff,
      worst f3150): report states artefact or fixed; landing exact either
      way (position diff 7.9e-7 u).

## E. Labels, arrows, photo

- [ ] A05 head-size flags re-measured on the delivered picture: below
      14 px main frame — canoe 10.1, cutter 9.3, houseboat 6.3 (smallest
      2.9), speedboat 10.9 (smallest 3.4); above 30 px base — galleon,
      runabout, longship, carrack, coracle, Mean arrow; one unresolved
      cutter/houseboat overlap f2477. FLAG spans for Hadi (honest world
      sizing, same call as Units 3/4/6); check no head size jumps frame to
      frame through its range.
- [ ] Tags f380–864 and leaders f409–539 attached, no detached cards;
      hearth point f185–991 and joint light f992–3236 track their points,
      no gap; joint bend f1743–2084 not pre-bent on first visible frame.
- [ ] B040 photo (prints f10–40, f287–302): v5 exposure, speedboat label
      legible, underlines aligned, print world-fixed (no swimming).
- [ ] Blink/overshoot spot check on changed ranges: no scale/alpha curve
      hitting 0 and rising within 15 f; first-appearance frames no pop-on.

## F. Joins and music (Unit 5 alone)

- [ ] Join 4→5: Unit 4 v5 last frame vs Unit 5 f1 — composition, mean
      luma within ~0.1 level, no visible step; music restart crossfade
      clean, no gap/click (min 50 ms RMS vs sources).
- [ ] Join 5→6: Unit 5 f3236 vs Unit 6 v5b f1 — landed grid origin/axes/L
      identical (proven in data above), hub px matches, brightness no step.
- [ ] Music: one continuous run inside Unit 5, duck held, no cut/loop;
      bed ends at recording sample 8,027,464 = Unit 6's in-point
      (J03-measured; tail/head RMS −44.0/−44.3 dB). `kit/qa.py join_music`
      on the 5→6 join: no low stretch >1 s below −55 dB under voice.

## G. Joined Units 1–6 assembly and review

Order matters: Hadi picks the line letter after watching A/B/C. Either
assemble after his pick, or assemble with A now and re-assemble on his pick
(stream copy, cheap) — state which was done in the delivery; never present
an A-assembly as final before he chooses.

- [ ] `watch-all/versions-upto.json`: Unit 5 line v5b/3095 f →
      `unit5-ravi-v2/deliver/Unit-05-Ravi-v7-<letter>.mp4` / 3236 f;
      Unit 6 line v4b → `unit6-ravi-v2/deliver/Unit-06-Ravi-v5b.mp4` / 2346 f.
      Units 1–2 locked, U3 v6, U4 v5 lines untouched. `versions.json`
      (final, pre-lock) NOT edited.
- [ ] Assemble `bash watch-all/assemble.sh --upto 6` (stream copy, no slot;
      never plain `assemble.sh`). Output 15,732 f = 8:44.4, 1280×720/30.
- [ ] Chapters regenerated: 0:00 / 0:45.200 / 2:16.800 / 4:32.933 /
      5:38.333 / 7:26.200 (old chapters.txt 7:21.500 is stale — FAIL if
      reused).
- [ ] Verify: join frames bit-identical to sources ±20 at all five joins,
      ends bit-identical, decode clean; mean luma per unit within ~0.1
      level of its source (no YUV round-trip darkening).
- [ ] Loudness whole film ≈ −14.6 LUFS, true peak ≈ −1.8 dBTP; per-join
      music check (`join_music`, ±4 s, 0.5 s steps) at 1→2, 2→3, 3→4, 4→5,
      5→6: no gap/click, no drop >1 s below −55 dB under voice.
- [ ] Watch the two new joins in motion (4→5, 5→6) plus 3→4 (tip shift
      already proven fixed in REV3); grid vocabulary consistent across
      units (same look, per-grid timing), LANGUAGE MODELS sign present in
      every workshop unit.
- [ ] Delivery: all six units + joined film, flags listed, no lock request
      before Hadi watches; Cut 17 only after his locks.
