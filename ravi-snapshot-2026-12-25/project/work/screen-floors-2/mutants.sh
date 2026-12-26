#!/bin/bash
# self-probe: each mutant of check_screen_floors.py must make test_screen_floors.py fail
cd ~/workspace/projects/section-zero-blender
M=$PWD/work/screen-floors-2/mtree/unit3-build; rm -rf $M; mkdir -p $M
cp unit3-build/check_screen_floors.py unit3-build/test_screen_floors.py $M/
(cd $M && python3 test_screen_floors.py >/dev/null 2>&1) && echo "baseline unmutated copy PASSES" || { echo "BASELINE FAILS - probe invalid"; exit 1; }
run() { name=$1; shift; cp unit3-build/check_screen_floors.py $M/check_screen_floors.py; python3 - "$@" <<PY
import sys; p='$M/check_screen_floors.py'; s=open(p).read(); a,b=sys.argv[1],sys.argv[2]
assert s.count(a)>=1,a; open(p,'w').write(s.replace(a,b,1))
PY
  [ $? -eq 0 ] || { echo "NOT APPLIED $name"; return; }
  (cd $M && python3 test_screen_floors.py >/dev/null 2>&1) && echo "SURVIVED $name" || echo "killed $name"; }
run old-50pct-cutoff "    small = ramp_frames(drawn, frac)" "    small = drawn & (frac < 0.5)"
run bound-31 "if g - f <= T:" "if g - f <= T + 1:"
run no-bound "if g - f <= T:" "if True:"
run parked-exempt "    return drawn & prev_diff & next_diff" "    return drawn & (prev_diff | next_diff)"
run every-small-exempt "    return drawn & prev_diff & next_diff" "    return drawn & (frac < 0.999)"
run eps-huge "RAMP_EPS = 1e-4" "RAMP_EPS = 0.5"
run range-ignored "        drawn = drawn & in_range" "        drawn = drawn"
run range-ramp-local "    exempt = transit_exempt(drawn, frac)" "    exempt = transit_exempt(drawn & (in_range if in_range is not None else True), frac)"
run empty-chunk-fails "            pass   # chunk with no head/line" "            problems.append('x')   # chunk with no head/line"
run no-rod-pattern 'LINE_PATTERNS = [r"^Shaft \| ", r"^Rod \| ",' 'LINE_PATTERNS = [r"^Shaft \| ",'
run no-head-pattern 'r"^Arrowhead(\.\d+)?$", r"^Arrowhead \| ",' 'r"^Arrowhead(\.\d+)?$",'
run long-grow-all-exempt "                if f + 1 < g and frac[f + 1] > frac[f]:
                    ex[f:f + T] = True" "                if f + 1 < g and frac[f + 1] > frac[f]:
                    ex[f:g] = True"
run long-grow-none-exempt "                    ex[f:f + T] = True" "                    pass"
run long-shrink-none-exempt "                    ex[g - T:g] = True" "                    pass"
