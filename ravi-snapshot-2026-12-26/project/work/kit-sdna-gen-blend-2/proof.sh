#!/bin/bash
# KIT-SDNA-GEN-BLEND-2 proof: scratch removed at call end, errors included.
# Each run gets a private TMPDIR under /tmp (hermetic: concurrent workers also write /tmp);
# the private dir must be empty after the run, and no u3-gate-spec-*/sdna-* entry may be added in /tmp.
cd ~/workspace/projects/section-zero-blender
OUT=work/kit-sdna-gen-blend-2
snap() { ls -d /tmp/u3-gate-spec-* /tmp/sdna-test-* /tmp/sdna-bad-* 2>/dev/null | sort; }
run() {  # name, cmd...
  local name=$1; shift
  local T; T=$(mktemp -d /tmp/sdna2-proof-$name-XXXX)
  local before; before=$(snap)
  local used0; used0=$(du -sb "$T" | cut -f1)
  TMPDIR=$T "$@" > $OUT/$name.log 2>&1; local rc=$?
  local left; left=$(find "$T" -mindepth 1 | wc -l); local used1; used1=$(du -sb "$T" | cut -f1)
  local after; after=$(snap)
  local added; added=$(comm -13 <(echo "$before") <(echo "$after") | grep -v '^$' | wc -l)
  echo "$name rc=$rc private_tmp_bytes_before=$used0 after=$used1 entries_left=$left new_/tmp_prefix_entries=$added"
  rmdir "$T" 2>/dev/null || echo "  $name: private dir not empty: $(find $T -mindepth 1 | head -3)"
}
BAD=$(mktemp -d $HOME/workspace/projects/section-zero-blender/work/kit-sdna-gen-blend-2/bad-XXXX)
head -c 4000000 unit3-build/assets/u3_props.blend > $BAD/u3_props_trunc.blend
run gate-cardrange python3 unit3-build/gate_u3_gen.py --dump-dir unit3-build/dump --label v6 --range 2189-2948 --blend unit3-build/Picture-03-GEN-c01.blend --blend unit3-build/assets/u3_props.blend
grep -E "G11|OVERALL" $OUT/gate-cardrange.log | cut -c1-200
run gate-refusal python3 unit3-build/gate_u3_gen.py --dump-dir unit3-build/dump --label v6 --range 2189-2948 --blend $BAD/u3_props_trunc.blend
grep -iE "cannot|G11|OVERALL|Error" $OUT/gate-refusal.log | cut -c1-240 | head -4
run sdna-selftest python3 unit3-build/test_blendread_sdna.py
tail -2 $OUT/sdna-selftest.log
run gate-selftest python3 unit3-build/test_gate_u3_gen.py
tail -1 $OUT/gate-selftest.log
rm -rf "$BAD"
df -B1 /tmp | tail -1
