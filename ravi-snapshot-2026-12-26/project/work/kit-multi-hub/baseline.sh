#!/bin/bash
# usage: baseline.sh OUTDIR  -- dry runs of Units 1-4 specs (full + first chunk) through build_unit's code path
cd ~/workspace/projects/section-zero-blender
out=$1; mkdir -p $out
for a in "unit1-build/spec u1-full" "unit2-build/spec u2-full" "unit3-build/spec u3-full" "unit3-build/spec u3-c1 1-842" "unit4-build/spec u4-full" "unit4-build/spec u4-c1 1-680"; do
  set -- $a
  if [ -n "$3" ]; then python3 kit/dryrun_build.py $1 --range $3 --json > $out/$2.json 2> $out/$2.err; else python3 kit/dryrun_build.py $1 --json > $out/$2.json 2> $out/$2.err; fi
  echo "$2 rc=$?"
done
