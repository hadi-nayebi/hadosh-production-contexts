# LANGUAGE MODELS sign audit — Units 4, 5, 6 (Dec 23, 2026)

Read-only audit. Sources: Cut 16 project tree scenes (`work/cut16/…`) and the
published per-unit movies (`cut14-build/out/Direction-04-Cut-14.mp4`,
`work/cut14-movies/Direction-Unit-05-Cut-10.mp4`,
`work/cut14-movies/Direction-Unit-06-Cut-13.mp4`). Method: adapted
`unit3-inventory/scripts/sign_visibility.py` (see `audit.py` here) — every
frame, sign bounding-box projection into the scene camera, plus sampled
published frames on the contact sheets.

## Unit 4 · The third number (1,908 frames) — sign PRESENT, already published

- Workshop is in shot for essentially the whole unit (tray on the desk,
  shelves/dictionary/CRT behind), until the camera dives into the CRT at the
  end (~f1850–1908, dark dot).
- Scene `opening/Picture-04.blend` contains `B007 | LANGUAGE MODELS`
  (parent `Models | panel` → `B007 | On the back bench`), not hidden.
  Bounding box is inside the camera view on local frames **48–1849**
  (1,802 frames). In the published Cut 14 movie the sign is clearly readable
  from ~f100 through f1800, and partially ("MODELS") at f1849 — see
  `unit04-contact-sheet.png`. This matches the Cut 14 work: Unit 4 was
  re-rendered for the sign then (memory: back bench visible f50–1887).
- **Upgrade consequence: splicing only.** Published frames and the current
  scene already agree on the sign, so changed segments can be spliced into
  published frames like Unit 2. No sign-driven re-render. (Still seam-check
  before splicing, per the Unit 3 lesson — other set details could differ.)
- If a full re-render were ever needed for other reasons: 1,908 frames,
  216 camera-move frames. At Unit 3 v1's measured full-render cost
  (962 s / 4,084 frames ≈ 0.24 s/frame) ≈ **8 min**; worst case if every
  moving frame cost ~5 s ≈ 18 min + held frames near-zero.

## Unit 5 · Inside the computer (3,075 frames) — no sign, workshop only in photos

- No `LANGUAGE MODELS` object in `unit-05/Direction-05.blend` at all.
- The workshop is never a live set in this unit. It appears only inside two
  "Memory" photo insets (textured planes, `B033-exposure.png` /
  `B040-exposure.png`): the tray photo early (sampled f50–f150) and the
  speed-arrows photo around f600–f700 (see `unit05-early-contact-sheet.png`).
  In the first, the back bench/sign area is out of the photo's crop; in the
  second, shelves are visible behind the arrows but no sign is readable.
  Everything else is abstract dark concept space.
- **Upgrade consequence: splicing only; no sign work needed** under the rule
  as stated ("stays in every later unit *set in the workshop*" — Unit 5 is
  set inside the computer; the photos are memories of Units 3–4 moments).
  Flag for Hadi only if he wants the sign visible inside the second photo —
  that would mean regenerating one exposure texture from the current set,
  not re-rendering the unit.
- Full re-render if ever needed: export renderer, measured ~0.05–0.08
  s/frame → **~3–4 min** for 3,075 frames (934 camera-move frames).

## Unit 6 · Three at a time (2,340 frames) — no sign, no workshop

- No `LANGUAGE MODELS` object in `unit-06/Direction-06.blend`.
- No workshop anywhere in the sampled published frames (f1–f2339): the whole
  unit is abstract concept space (arrows, boat/house clusters on dark).
  See `unit06-contact-sheet.png`.
- **Upgrade consequence: splicing only.** The sign rule does not apply —
  there is no workshop to put it in.
- Full re-render if ever needed: export renderer ~0.05–0.08 s/frame →
  **~2–3 min** for 2,340 frames (531 camera-move frames).

## Bottom line for estimates

No unit needs a sign-driven full re-render. Unit 4 already has the sign in
both scene and published frames (done in Cut 14); Units 5–6 are not set in
the workshop. Budget each upgrade as splice-only for the sign, and put any
full-render contingency at ~8 min (U4) / ~4 min (U5) / ~3 min (U6).
