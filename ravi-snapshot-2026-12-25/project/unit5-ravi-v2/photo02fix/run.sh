#!/bin/bash
set -e
cd ~/workspace/projects/section-zero-blender/unit5-ravi-v2
B=~/workspace/tools/blender-4.3.2/blender
OUT=photo02fix/sig-before.json $B -b -t 1 project/Direction-05-Ravi-v2-labels2.blend --python-exit-code 1 -P photo02fix/sig.py 2>&1 | grep '^SIG'
$B -b -t 1 project/Direction-05-Ravi-v2-labels2.blend --python-exit-code 1 -P photo02fix/fix.py > photo02fix/fix.out 2>&1 || { tail -30 photo02fix/fix.out; exit 1; }
grep -E '^FIXLOG|^SAVED' photo02fix/fix.out
OUT=photo02fix/sig-after.json $B -b -t 1 project/Direction-05-Ravi-v2-labels3.blend --python-exit-code 1 -P photo02fix/sig.py 2>&1 | grep '^SIG'
