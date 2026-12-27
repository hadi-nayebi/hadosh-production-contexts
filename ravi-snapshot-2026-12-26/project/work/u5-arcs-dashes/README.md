# U5-ARCS-DASHES — Unit 5 arcs, dashes, glow, mean arrow

## What was built

`unit5-build/extract_arcs_u5.py` fills `unit5-build/spec/arrows.json` from the accepted
v7 dump (hash-checked) + retime + FINDINGS F3/F6/F9/F10; `kit/arrow_layer.py` plans and
builds the new sections (`arcs`, `dashes`, `glow_runs`, `mean_arrow`, landed
`axis_dashes`). Tip arrows untouched (extractor asserts parsed equality).

- **Arcs**: 13 quadratic-Bezier GN curves (`SZ Arc` group, formula on a resampled line),
  FAR → control → tip. Control morphs from the FAR–tip midpoint (curve = the straight
  shaft, invisible hand-off) to Hub | local over bend_keys GEN 1816–1840 — starts on
  "bend", lands by "local origin." (F10); profile is v7's bend-front fraction
  (arc segment cluster, v7 1743–1785) resampled. Drawn GEN 1814–2155, exactly the
  tip-shaft gap. Tail on FAR, control lands on O (proof.log, blender-proof.log).
- **Common run**: orange FAR→O tube growing with the same profile, drawn 1814–2155.
- **Straight dashes**: 13 FA-J32 GN screen-constant dash sets FAR→tip (moving end empty
  on the tip track), dash/gap/phase/width 20/16/8/2 px, drawn GEN 1715–1942, alpha
  in 1715–1772 and out 1891–1942 (v7 fade windows remapped).
- **Landed dashed axes**: 6 half-axes O ± 1.5L on the film axes (world X/Y/Z),
  L = Grid • local 3 size, length 0.056823, 20/16/8/2 px, GEN 3219–3380,
  axis colours measured off the v7 axis rods, alpha in 3219–3280.
- **Glow runs**: 13 segments re-keyed onto the F3 FAR→tip line by measured fraction,
  drawn GEN 1613–1654, length ~0.07, radius = shaft radius, measured colours/alpha.
- **Mean arrow**: tip-rig arrow FAR → v7 Mean head tip, drawn GEN 2446–3380, declared
  measured head dims, builder-keyed colours; v7 exit thinning carried as alpha.

## Evidence (one log per command)

| Log | Result |
|---|---|
| `extract.log` | bend_keys 1816 s=0 → 1840 s=1; arcs 13, dashes 13, glow 13, landed 6, mean 1; tip_arrows unchanged |
| `plan.log` | plan_layer: arrows 14 (13 boats + mean), arcs/dashes/glow 13 each, axis_dashes 6 |
| `dryrun-c1.log` | dry run chunk 1-576 PASS, all layers ok |
| `dryrun-c4.log` | dry run chunk 1599-2178 (bend chunk) PASS, all layers ok |
| `test-arrow-layer.log` | ARROW LAYER TESTS PASS 197/197 (incl. bend hostile shapes) |
| `proof.log` | bend 1816–1840; arc tails on FAR, controls on O; max one-frame steps: arc canoe 0.01551 u, glow 0.03341 u, mean tip 0.05241 u (entrance growth); camera.json sha256 unchanged vs before/sha256.txt |
| `compare.log` | frozen Units 1–4 equiv (before/after kit): IDENTICAL |
| `blender-proof.log` | evaluated geometry in real Blender (see log) |

## Design choices the reviewer must judge

1. Arc construction is the intended GEN curve, not v7's literal picture: in v7 only
   segment 32 of each 33-rod arc drew at size (a straight front→tip shaft) plus the
   orange common run; segments 0–31 were near-invisible dots at the bend front
   (measure1.log). The GEN curve leaves FAR along the common direction and arrives
   along the local direction, per the grid grammar.
2. Straight-dash dash/gap 20/16 px: the landed-axis FA-J32 vocabulary; v7's deleted
   rods (segment 0.0393 u, radius 0.0006, INSERT-LATER) had no screen-px declaration.
   Width 2 px is above the 1.5 px floor.
3. Dashes overlay the solid shaft/arc as in v7 (fade in/out), they do not replace it.
4. Mean exit thinning is alpha, not radius; head is full-size from entrance under
   alpha ~0.03 (blender-proof.log), growing with the shaft track.
5. Landed alpha reaches full at GEN 3280 (measured colour>0 start remapped), inside
   the brief window 3219–3380.

## Commands

```
nice -n 15 python3 unit5-build/extract_arcs_u5.py
nice -n 15 python3 kit/dryrun_build.py unit5-build/spec --range 1-576
nice -n 15 python3 kit/dryrun_build.py unit5-build/spec --range 1599-2178
nice -n 15 python3 kit/test_arrow_layer.py
nice -n 15 python3 work/u5-arcs-dashes/proof.py
flock render-slot/blender.lock blender -b --factory-startup -t 2 --python work/u5-arcs-dashes/blender_proof.py
```

Backups: `before/` (arrow_layer.py, test_arrow_layer.py, arrows.json, TODO-FILL.tsv,
intended-differences.json, extract_spec_u5.py, sha256.txt).
