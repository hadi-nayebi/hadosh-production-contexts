# asset-u04-tray-axes (row 13168 ASSET-U04-TRAY-AXES)

Handwritten teal tray-floor axis labels + bracket from stamped Unit 4 panels
P14/P15/P16 (plans/context/units/unit-04/panels_v5/, desc_v5.json panels 14-16;
B045/B046). No plaque, transparent PNG, code-lettered by make_assets.py with the
vendored OFL hand fonts (Kalam Bold / Patrick Hand, unit-01/fonts), per-letter
jitter seeded from the text. Existing opening label-size / label-longer-history
plaques do not match the panel and were not reused.

- label-size.png — "Size", teal (P14, right axis)
- label-history.png — "History", teal (P14, back axis)
- label-speed-up.png — up arrow + "SPEED", dark teal (P15)
- bracket-3.png — "[ size, history, speed ]", dark green (P14/P15)
- bracket-4.png — "[ size, history, speed, ? ]", orange "?" (P16)
- axis-arrow-right.png / axis-arrow-back.png / axis-arrow-up.png — thin
  hand-drawn teal axis arrows (right / back up-left / up, P14-P16)

Asset only: placement, timing, motion and tray-perspective skew stay in JSON
(APPLY rows 11171 / 11181). Rebuild: python3 make_assets.py (AXES_OUT overrides
the output dir).
