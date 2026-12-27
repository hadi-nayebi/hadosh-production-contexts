#!/bin/bash
# U3-INTENDED-DIFF-FIELDS re-pin: unit + c01-c06 through pin_compare --write only.
set -u
cd ~/workspace/projects/section-zero-blender || exit 1
fail=0
run() {
  name=$1; shift
  echo "=== $name: pin_compare $*"
  python3 draft/pin_compare.py "$@" --by U3-INTENDED-DIFF-FIELDS \
    --note "intended-differences known_bad/pattern fields filled (U3-INTENDED-DIFF-FIELDS); re-pin honest compare" --write
  rc=$?
  echo "=== $name rc=$rc"
  [ $rc -ne 0 ] && fail=1
}
run unit u3 unit3-build/compare_gen_u3.py unit3-build/dump-gen gen v6 U3-COMPARE
run c01 u3 unit3-build/compare_gen_u3.py unit3-build/dump-gen gen v6 U3-COMPARE --chunk c01
run c02 u3 unit3-build/compare_gen_u3.py unit3-build/dump-gen-c02 gen v6 U3-COMPARE --chunk c02
run c03 u3 unit3-build/compare_gen_u3.py unit3-build/dump-gen-c03 gen v6 U3-COMPARE --chunk c03
run c04 u3 unit3-build/compare_gen_u3.py unit3-build/dump-gen-c04 gen v6 U3-COMPARE --chunk c04
run c05 u3 unit3-build/compare_gen_u3.py unit3-build/dump-gen-c05 gen v6 U3-COMPARE --chunk c05
run c06 u3 unit3-build/compare_gen_u3.py unit3-build/dump-gen-c06 gen v6 U3-COMPARE --chunk c06
echo "REPIN fail=$fail"
exit $fail
