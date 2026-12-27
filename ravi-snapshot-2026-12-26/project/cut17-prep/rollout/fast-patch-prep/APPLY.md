# Cut 17 package: opening/fast per-vertex fade patch — apply step for the publish checklist

Prepared Dec 23, 2026, about 20:36 EST (scratch only; nothing outside this folder was touched).

## Why
Unit 4 v4's grid fade (Hadi Dec 23 19:50: the grid "has to disappear and fade out not sharply end")
needs the `opening/fast` CPU rasterizer to honour the per-vertex `fade` attribute
(`origin-grid/prep-u4/fast-new/`, see `origin-grid/prep-u4/README.md`). The Cut 17 `package` step
(`cut17-prep/cut17_steps.py: step_package`) copies the whole Cut 16 package `work/cut16` to
`OUTDIR/package` and lays the `cut17-prep/overlay/` files over it. The overlay has no `fast/`,
so the package inherits Cut 16's unpatched `opening/fast`. Rebuilding Unit 4 from that package
brings the hard grid ends back. The patch must land in the package **before the `sums` step**
(SHA256SUMS covers `opening/fast/__init__.py` and `opening/fast/raster.cpp`; `raster.so` is not
in the inventory).

## What was prepared here (proof the patch is exactly the Unit 4 one)
- `fast/` = copy of `work/cut16/opening/fast` (byte-identical to `origin-grid/prep-u4/fast-orig/`,
  all five files) with `raster.cpp` + `__init__.py` replaced by the `fast-new` versions and
  `raster.cpp` touched so the loader rebuilds `raster.so` on first use
  (`__init__.py load()`: rebuilds when `raster.cpp` is newer than `raster.so`).
- `cmp` against `origin-grid/prep-u4/fast-new/{raster.cpp,__init__.py}`: identical.
- `diff -rq` against `work/cut16/opening/fast`: only those two files differ.
- `python3 -m py_compile fast/__init__.py`: ok.
- Compiled `fast/raster.cpp` with the loader's own flags
  (`g++ -std=c++17 -O3 -ffast-math -fPIC -shared -march=native … -lz`) to `raster-check.so`:
  exports `alphas`, and its SHA-256 `96e81629…` is identical to
  `origin-grid/prep-u4/fast-new/raster.so`. (The `raster.so` inside `fast/` is still the old
  Cut 16 build on purpose — same as the real apply below; it rebuilds on first render.)
- `fast-fade.patch`: the two-file diff. `hashes-before.txt` / `hashes-after.txt`: full hashes.

Hashes (SHA-256):

| File | Before (Cut 16 package) | After (patched) |
|---|---|---|
| `opening/fast/__init__.py` | `e77660ad957a4f88d08222b2c6eec342fcc519dc98a550ca1c960787b04a5b69` | `0c91df4169af772d0a675481b7228c291483f184b35680ec8a0a747a54f49386` |
| `opening/fast/raster.cpp` | `841a611948313b1f3eefac4c60fb15fd5dc830bd8cb6f314c5c185b81508730a` | `50e8d82f20d3d7863a22b8ba872f7b4b025b6219f4bc95a92c0058ab06937177` |
| `opening/fast/README.md` | `306d575a…` (unchanged) | same |
| `opening/fast/validate.py` | `3e6cd1f8…` (unchanged) | same |
| `opening/fast/raster.so` | `375eb1bb…` (not in SHA256SUMS) | rebuilt on first use → `96e81629…` on this machine |

## Exact apply step (publish checklist)
Do **not** patch `work/cut16/opening/fast` in place — that is the published Cut 16 package source.
Patch the built package instead. Because `run_cut17.sh` runs `package … sums verify` in one go,
split the run at the `package` step. `run_cut17.sh` has no stop-after-step option, so run the
step commands directly (exactly what the script runs, with the patch inserted after `package`;
`EFF` = `final/inputs-effective.json` and the assemble report/gate come from the script's first
pass — do a dry run of the full script first, then this sequence for the final):

```sh
cd ~/workspace/projects/section-zero-blender/cut17-prep
PY=$HOME/workspace/tools/audioenv/bin/python
OUT=final; EFF=$OUT/inputs-effective.json
$PY cut17_steps.py $EFF $OUT package --final
# --- patch opening/fast in the package (backup name mirrors u4_v4_fade.sh) ---
PKG=$OUT/package; F=$PKG/opening/fast
[ -e "$PKG/opening/fast.bak-pre-fade" ] || cp -a "$F" "$PKG/opening/fast.bak-pre-fade"
cp --remove-destination ../origin-grid/prep-u4/fast-new/raster.cpp \
                        ../origin-grid/prep-u4/fast-new/__init__.py "$F/"
touch "$F/raster.cpp"
# --- verify (must print the two "after" hashes above) ---
sha256sum "$F/__init__.py" "$F/raster.cpp"
# expect: 0c91df41…  __init__.py   50e8d82f…  raster.cpp
cmp ../origin-grid/prep-u4/fast-new/raster.cpp "$F/raster.cpp" && \
cmp ../origin-grid/prep-u4/fast-new/__init__.py "$F/__init__.py" && echo PATCH-OK
# --- remaining steps ---
for s in production guides transcript audio master sums verify; do
  $PY cut17_steps.py $EFF $OUT $s --final || break
done
```

Notes:
- The backup `opening/fast.bak-pre-fade` sits **inside** the package folder. Check whether
  `deliver.py inventory` (sums step) picks it up: if it does, move the backup out of the package
  (`mv "$PKG/opening/fast.bak-pre-fade" "$OUT/fast.bak-pre-fade"`) before `sums`, so SHA256SUMS
  does not gain five extra files. (Not tested here — no package build was run.)
- After `sums`, confirm `grep opening/fast $OUT/package/SHA256SUMS` shows the two "after" hashes.
- First package render of Unit 3/4 rebuilds `raster.so` (needs `g++` + zlib headers, per
  `opening/fast/README.md`); the rebuilt `.so` should hash `96e81629…` on this machine and export
  `alphas` (`nm -D opening/fast/raster.so | grep -w alphas`).
- Behaviour without a `fade` attribute is unchanged (faces with all alphas ≥ 0.999 take the old
  path), so Units 1–3 renders from the patched package are unaffected; Unit 4 v4's scene carries
  the `fade` attribute and needs this patch.

## Alternative (needs a one-line script change, not done here)
Put the two patched files in `cut17-prep/overlay/opening/fast/` and widen the overlay copy in
`cut17_steps.py step_package` from `ov.rglob('*.py')` to also copy `*.cpp`. As it stands the
overlay copies only `*.py`: overlaying `__init__.py` alone would crash the loader (`alphas`
missing from the old `raster.so`), so do not overlay one file without the other.
