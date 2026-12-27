#!/bin/bash
# U2-COMPARE-BLINDSPOT: reproduce REV-KIT-BUILD-NO-CI-GATE-3 R2a on a throwaway copy; live tree never written.
set -u
SRC=$(cd "$(dirname "$0")/../.." && pwd -P)
W="$SRC/work/u2-compare-blindspot"
T=$(mktemp -d "$W/tree-XXXX"); trap 'rm -rf "$T"' EXIT
mkdir -p "$T/unit2-build/dump"
cp "$SRC/unit2-build/compare_gen_fix1.py" "$T/unit2-build/"; cp -r "$SRC/unit2-build/spec" "$T/unit2-build/"
ln "$SRC"/unit2-build/dump/fix1.* "$T/unit2-build/dump/"
fresh() { cp "$SRC"/unit2-build/dump/gen.* "$T/unit2-build/dump/"; }
plant() { python3 - "$T" "$@" <<'PY'
import json, sys, numpy as np
T, f0, f1, dx = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4]); names = sys.argv[5:]
h = json.load(open(T + '/unit2-build/dump/gen.json'))
F, K, _ = h['shapes']['mw.f32']
a = np.memmap(T + '/unit2-build/dump/gen.mw.f32', dtype=np.float32, mode='r+').reshape(F, K, 3, 4)
for n in names:
    i = h['keys'].index(n); a[f0-1:f1, i, 0, 3] += dx; print('  planted', repr(n), h['types'][n], f0, f1, dx)
a.flush()
PY
}
run() { echo "== $1"; ( cd "$T" && python3 unit2-build/compare_gen_fix1.py unit2-build/dump --gen gen --ref fix1 --out "$T/p.json" ) 2>&1 | grep -E '^COMPARE|FAIL' | head -6 | cut -c1-400; }
SUB=('Trade | galleon plaque' 'Clay | galleon.001' 'Face | galleon.001' 'Ink | galleon.001' 'Ivory glaze | galleon.001' 'Trade | print galleon' 'Sticker | galleon.001' 'Galleon | Cut board.001' 'Galleon | Ocean enamel and brass gunports.001' 'Galleon | Rigging and square sails.001')
fresh; run "P0 honest (no plant)"
fresh; plant 739 745 0.05 'B013 | Card galleon'; run "P1 R2a repro: EMPTY card row only (children untouched)"
fresh; plant 739 745 0.05 'B013 | Card galleon' "${SUB[@]}"; run "P2 realistic: card + whole subtree moved (what Blender would dump)"
fresh; plant 739 745 0.05 'Clay | galleon.001'; run "P3 one rendered MESH child only"
fresh; plant 739 745 0.05 'Ink | galleon.001'; run "P4 one rendered FONT child only"
fresh; plant 739 739 0.001 'Clay | galleon.001'; run "P5 sensitivity: 1 mm one frame on MESH child"
