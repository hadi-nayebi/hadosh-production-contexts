# Unit 5 v7b landing + 5→6 join recheck

Prepared Dec 24, 2026 (job REV5b-prep), before the splice lands.
Review worker rules: pass / fail / flag with evidence, change nothing,
extract frames in one decode pass per film, judge legibility at 400 px
phone width, state zoom factor on any crop measurement.

Files under review when they land:
`unit5-ravi-v2/deliver/Unit-05-Ravi-v7-{A,B,C}b.mp4` (3236 f, 1280×720/30),
spliced from `Unit-05-Ravi-v7-{A,B,C}.mp4`. Join target:
`unit6-ravi-v2/deliver/Unit-06-Ravi-v5b.mp4` f1.

## What the fix claims (builder evidence to verify, not assume)

Source: `project/u5-land/report.json`, `u5_land_fix.py`, `audit-land.json`.

- Mean arrow: head base exactly 30.0 px through the subject period
  f2404–2972 (world size kept), then head+shaft shrink into the tip
  f2972→3236, envelope capped so head base never exceeds 30 px,
  exit factor 0.002 at f3236 (head 0.3 px, effectively gone).
  Changed Mean frames f2973–3236.
- Head base px, old → new (builder table): f2850 30.0→30.0 (unchanged),
  f3000 33.2→30.0, f3050 95.9→30.0, f3075 202.3→30.0, f3100 201.2→29.8,
  f3150 178.8→26.5, f3200 150.2→7.9, f3236 145.9→0.3.
  REV5 measured the f3236 disc at ~140 px full res (~45 px at 400 px)
  covering the grid hub; builder's 145.9 px agrees.
- Blank orange cards f409–538: cause found — A06 moved tag lettering +
  porcelain to the world anchor (depth 0.224) but left the rim
  lens-pinned in front (depth 0.0286), so the filled rim covered
  porcelain + text. Fix: rim takes porcelain loc/scale, eps behind;
  lettering eps in front. Changed tag frames f409–539 and f458–539.
- Motion audit on the fixed scene: OVERALL PASS, 995 objects,
  0 violations, 0 flags (`project/u5-land/audit-land.json`).
- Builder proof frames: `project/u5-land/proof/land-f{1785,2300,2850,
  3050,3075,3200,3236}.png`, `card-f{450,475,500,550,650}.png`,
  `card-v6-f475.png` (v6 comparison). Recheck measures the delivered
  mp4, not only these proofs.

## A. Splice integrity (each letter, vs its own v7 file)

- [ ] Builder report states the exact splice window(s). Changed spans
      are f409–539 (tags) and f2973–3236 (Mean); whatever window(s)
      were rendered, every changed frame is inside and the window
      edges are named. No window named = FAIL (cannot verify).
- [ ] Framemd5 outside the splice window(s) identical to the same
      letter's v7 file, frame by frame. Any differing frame outside
      = FAIL.
- [ ] Inside the window the picture actually changed where the fix
      acts (f450–500 cards, f3050–3236 head): a changed range that
      matches v7 is a FAIL, not noise.
- [ ] Audio identical to v7 per letter (stream copy; AAC packet or
      decoded-waveform equality). Any audio change = FAIL — this fix
      is picture-only.
- [ ] Splice edges (each window start/end, ±10 frames): mean luma
      smooth against neighbours, mean |diff| at the edge comparable
      to adjacent frame pairs (~2 levels is the re-encode noise floor;
      REV6 splice edge read 0.599 levels / 0.316% px >10). A brightness
      step or position jump at an edge = FAIL.
- [ ] Format each file: 3236 frames decoded, 1280×720, 30 fps,
      107.87 s, no black segments, decode clean.
- [ ] Picture identical across A/B/C: framemd5 of the video stream
      equal for all three v7b files. Any difference = FAIL.
- [ ] Loudness each file −14.7 LUFS ±0.3, true peak ≤ −1.5 dBTP
      (v7 measured −14.7 / −1.9; splice must not move it).

## B. Mean head landing (one file; picture is shared)

Frames from the mp4 in one decode pass, full res + 400 px:
f2850, f2972, f3000, f3050, f3075, f3100, f3150, f3200, f3236.

- [ ] Head base px matches the builder table within encode tolerance:
      f2850 30.0 (subject period untouched — compare against v7 f2850,
      must be identical picture), f3050 30.0, f3075 30.0, f3200 ~7.9,
      f3236 ≤0.5 (gone). Head over 30 px base on any visible frame
      f2972–3236 = FAIL.
- [ ] Grid centre/hub clear: hub ends at px [615, 388] (landed origin
      O, L 0.040438 = Unit 6 #14). At f3075, f3200, f3236 nothing gold
      covers the hub or the dashed axes crossing; landed grid lines
      read through the centre. Disc remnant over hub = FAIL.
- [ ] Shrink continuity in motion, not stills: head base px per frame
      f2972–3236 is monotone non-increasing after the 30 px cap bites
      and never jumps frame to frame (plot it; envelope is
      min(smoothstep exit, 30/head_px), monotone by construction —
      verify on pixels/data, the J01b lesson). Tip stays fixed, head
      shrinks backwards into it, shaft thins with the same envelope
      and its end keeps meeting the head base — no detached cone,
      no floating shaft stub at f3200–3236.
- [ ] Landing itself unchanged: f3075 stop, distant-grid dissolve and
      curved/local build f2972–3123 as in REV5 PASS; landed grid
      f3075–3236 steady, edge-on min 9.54° at f3236 (known flag,
      inherited Unit 6 #14 view — flag, not fail).
- [ ] Last word "view." f3203–3213 over a clean landed grid; hold to
      f3236 with no gold disc (REV5 FAIL frame).

## C. Blank orange cards f409–539 (the second fix)

Frames f409, f450, f475, f500, f539, f550, full res + 400 px;
compare f475 against builder's `card-v6-f475.png`.

- [ ] Both cards show their lettering on porcelain inside the rim at
      f450, f475, f500 — text present and legible at full res, reads
      at 400 px. Still blank = FAIL.
- [ ] Rim reads as a border (slightly larger than porcelain), not a
      filled cover; lettering in front, no z-fighting shimmer across
      f409–539 in motion.
- [ ] Cards/leaders stay attached to their boats while the camera
      moves (world anchor, no swimming — the rim was lens-pinned
      before; that is the bug being fixed). Leaders f409–539 and
      f458–539 attached, 1.65 px width as built.
- [ ] Card entry/exit clean: f409 first appearance no pop-on,
      f539–550 exit no blink (scale/alpha to 0 and back within 15 f
      = flag), f550/f650 match v7 picture (outside changed span).

## D. Join 5→6 (the REV5 fail measurement, repeated identically)

- [ ] Pixel diff Unit 5 v7b f3236 vs Unit 6 v5b f1, same method as
      REV6 (state the scale used; REV5 read 5.43% at 640 px, REV6
      5.73% — before-fix baseline). Target: no visible step —
      ≤1% of pixels >10 levels (other fixed joins read 0.05–0.55%)
      and mean luma within ~0.5 level (before: 28.81 vs 24.25).
      A gold disc vanishing at the join, or diff still >1%, = FAIL.
- [ ] Composition match: landed grid origin/axes/L identical (proven
      in data: O (3.792702, 2.224241, 1.026972), L 0.040438, hub
      [615, 388] vs #14's (614.8, 388.1)); dashed axes continuous
      across the join; watch f3230–3236 → Unit 6 f1–7 in motion for
      any jump.
- [ ] Music join: bed ends at recording sample 8,027,464 = Unit 6
      in-point (J03-measured); `kit/qa.py join_music` ±4 s, 0.5 s
      steps: no gap/click, no low stretch >1 s below −55 dB under
      voice (joined film min 50 ms RMS at 5→6 was −45.6 dB, identical
      to sources — must not move).
- [ ] Join 4→5 untouched: v7b f1 framemd5 = v7 f1 (covered by A);
      no re-check needed beyond that.

## E. Joined film re-assembly (after v7b passes)

- [ ] `watch-all/versions-upto.json`: Unit 5 line → v7b file of the
      letter Hadi picks (or A, stated as pending his pick — never
      presented as final before he chooses); Unit 6 line already v5b.
      `versions.json` (final, pre-lock) NOT edited.
- [ ] Re-assemble `bash watch-all/assemble.sh --upto 6` (stream copy):
      15,732 f = 8:44.4, chapters 0:00 / 0:45.200 / 2:16.800 /
      4:32.933 / 5:38.333 / 7:26.200 (regenerated, stale 7:21.500
      = FAIL if reused).
- [ ] Verify: join frames bit-identical to sources ±20 at all five
      joins, ends bit-identical, loudness ≈ −14.6 LUFS, true peak
      ≈ −1.8 dBTP, per-join music check clean; 5→6 join in the
      assembled film matches section D's measurement.
- [ ] Delivery: Unit 5 v7b A/B/C + joined Units 1–6, flags listed
      (C-line word flag, A05 head sizes, A1 grid over tray photo,
      landed edge-on 9.54°), no lock request before Hadi watches.

## Verdict rule

PASS only if A–D all pass. Any FAIL in A (splice/audio/identity),
B (head >30 px, hub covered, jump), C (cards still blank/swimming)
or D (join step remains) holds the delivery and goes back to the
builder with the exact frame and measurement. Flags go to Hadi with
full context (unit, timestamp, words on screen, what each option
looks like, recommendation).
