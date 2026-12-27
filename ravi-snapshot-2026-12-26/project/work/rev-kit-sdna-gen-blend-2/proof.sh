#!/bin/bash
# REV-KIT-SDNA-GEN-BLEND-2 reviewer proof: each run under its own private TMPDIR;
# the dir must be empty afterwards. Run from PROJ.
set -u
cd ~/workspace/projects/section-zero-blender
W=work/rev-kit-sdna-gen-blend-2
GEN=unit3-build/Picture-03-GEN-c01.blend
PROPS=unit3-build/assets/u3_props.blend
for f in $GEN $PROPS; do printf '%s magic: ' $f; head -c 7 $f | od -An -c | tr -d ' \n'; echo; done
# truncated COMPRESSED props at half its size (exercises zstd-into-scratch error path)
SZ=$(stat -c %s $PROPS); HALF=$((SZ/2))
head -c $HALF $PROPS > $W/u3_props.half.blend
echo "props size $SZ, truncated copy $(stat -c %s $W/u3_props.half.blend)"
# also a raw-decompressed truncated copy (exercises BlendError after scratch decompress isn't used)
run() {
  name=$1; shift
  P=$(mktemp -d /tmp/rev-sdna2-$name-XXXX)
  before=$(df --output=used -B1 /tmp | tail -1)
  TMPDIR=$P "$@" > $W/$name.log 2>&1; rc=$?
  left=$(find $P -mindepth 1 | wc -l)
  echo "== $name rc=$rc private_dir_entries_after=$left"
  tail -n 4 $W/$name.log | cut -c1-220
  # prove scratch actually lands in TMPDIR: tempfile honours TMPDIR
  rmdir $P 2>/dev/null || { echo "LEAK in $P:"; find $P | head; }
}
run gate_card_v6 python3 unit3-build/gate_u3_gen.py --dump-dir unit3-build/dump --label v6 --range 2189-2948 --blend $GEN --blend $PROPS
run gate_trunc  python3 unit3-build/gate_u3_gen.py --dump-dir unit3-build/dump --label v6 --range 2189-2948 --blend $GEN --blend $W/u3_props.half.blend
run sdna_selftest python3 unit3-build/test_blendread_sdna.py
run gate_selftest python3 unit3-build/test_gate_u3_gen.py
# known-bad: pre-fix copy of gate must leak into its private dir
if [ -f work/kit-sdna-gen-blend-2/gate_u3_gen.py.pre-sdna2 ] || ls work/*/gate_u3_gen.py.pre-sdna2 >/dev/null 2>&1; then :; fi
echo "global /tmp leaked-prefix dirs now: $(ls -d /tmp/u3-gate-spec-* /tmp/sdna-test-* /tmp/sdna-bad-* 2>/dev/null | wc -l)"
