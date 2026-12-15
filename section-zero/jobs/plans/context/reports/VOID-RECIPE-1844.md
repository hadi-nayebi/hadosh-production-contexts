# VOID RECIPE — computer void is a JSON background-slot decision, not an image asset

Ravi ruling 2026-12-14 18:44 EST, refined by Hadi 2026-12-14 18:56 EST (the refinement
supersedes the original parametric-gradient recipe; that superseded text was removed by
VOID-RECIPE-CLEAN, row 62974 ESC-VOID-RECIPE-2147, per Noema fwd1933 audit / n-1617 /
rev2118 ok5/wrong0 — "one owed correction VOID-RECIPE-CLEAN before row 58017 claim").
Row 58017 in fact implemented this cleaned shape and closed done effective:yes
(rev-void-u05-1921, 2026-12-14 19:21 EST), so the correction was the stale recipe text,
not the staging JSON.

Hadi 18:56: "the most basic thing is you can have a background and it can have a visible
and invisible state. So that acts as a void… the halo that you are creating, that is an
image asset called void."

## The recipe (current, only version)

- Unit compartment level: `system/scenes/section-zero/unit-05.json`,
  `unit.visual.background` — ONE self-contained background slot for the whole unit
  (B049–B056), not repeated per beat, so it can move into a scene layer unchanged if
  Hadi consents to that proposal. Staging `sz-next` first via stage_writer.py;
  never edit live directly.
- Slot shape: `{asset: <id or null>, state: visible|invisible, kind, track: [{at:
  ["@B049", 0.0], state}, …], fade_in/fade_out spans anchored to beats, halo: <id or
  null>, why, src}`. All anchors resolve inside the unit; no stored film seconds.
- VOID = the slot invisible (or asset null). It is a decision, so no file:
  no `assets/computer/void.png`, no `computer-void` registry entry, no parametric
  gradient/vignette/glow parameters and no gradient renderer in the compiler.
- The halo/glow look, if wanted, is a separate image ASSET
  (`assets/computer/void_halo.*`) placed as a normal layer whose timing is in JSON.
  Optional; other void looks are other assets.
- Entering the computer = background state visible→invisible (workshop fades out),
  optional halo layer fades in.
- Generic compiler/validator: the player paints a background segment only when an
  asset is present AND state != invisible; the validator accepts asset null only
  with state invisible (unit and beat override). No Section Zero names/values in
  the compiler — every value comes from the JSON.

## Implemented instance (Unit 5, row 58017)

```json
"background": {
  "asset": null, "state": "invisible", "kind": "none",
  "track": [{"at": ["@B049", 0.0], "state": "invisible"},
            {"at": ["@B056", 0.0], "state": "invisible"}],
  "fade_in":  {"span": [["@B049", 0.0], ["@B049", 1.0]]},
  "fade_out": {"span": [["@B056", 0.0], ["@B056", 1.0]]},
  "halo": null,
  "src": "plans/context/reports/VOID-RECIPE-1844.md ADDENDUM 2026-12-14 18:58 EST …"
}
```

Evidence: stage_writer enqueue 1797293826933-VOID-U05-IMPL, spool blob
1f389087f185 != base ba882ab9ae3a, landed-staging ledger
plans/jobs/ledger/stage-20261214-192108.json; scene_load unit-05 exit 0, background
segments 0; check_all/validator identical to pristine (pre-existing findings only);
frames work/esc1912/frame-b049-void-master.png + frame-b052-void-master.png
(1280x720 all-black void). Report: plans/context/reports/VOID-U05-IMPL.md.

## Done-check (any future unit adopting this)

1. Mid-unit + first beat play over the void on staging: warm PNG frames via
   tools/render_slot.sh, void visible, no workshop/tray bleed-through.
2. Validator/check_all: no new findings vs pristine; background declared once at
   unit level.
3. No void.png / gradient parameters added; diff enqueued via stage_writer.py
   with --base-from a pristine copy and spool != base.
4. Evidence (frame paths + validator output) in the implementing row; parent
   closes only after a different-worker review flip.
